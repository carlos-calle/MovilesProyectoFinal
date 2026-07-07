"""Ejecuta la matriz de escenarios contra ns-3/5G-LENA."""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .parser import aggregate_service, parse_flow_file
from .stats import describe_mean


ROOT = Path(__file__).resolve().parents[2]


def band_centers(center_hz: float, total_hz: float, first_hz: float) -> tuple[float, float]:
    lower = center_hz - total_hz / 2
    return lower + first_hz / 2, lower + first_hz + (total_hz - first_hz) / 2


def build_command(sim: dict[str, Any], config: dict[str, Any], load: int, run: int, out: Path) -> str:
    total_hz = sim["total_bandwidth_mhz"] * 1e6
    center_hz = sim["center_frequency_ghz"] * 1e9
    split = config["urllc_share_percent"] / 100
    first_hz = total_hz if config["mode"] == "shared" else total_hz * split
    second_hz = total_hz - first_hz
    center1, center2 = band_centers(center_hz, total_hz, first_hz)

    ns3_dir = ROOT / "external/ns-3-dev"
    relative_output = os.path.relpath(out, ns3_dir)
    if " " in relative_output:
        raise ValueError("La ruta relativa de resultados no debe contener espacios")

    values: dict[str, Any] = {
        "simTime": f'{sim["duration_ms"]}ms',
        "ueNumPergNb": config.get("ue_per_gnb", sim["ue_per_gnb"]),
        "packetSizeUll": sim["urllc_packet_bytes"],
        "packetSizeBe": sim["embb_packet_bytes"],
        "lambdaUll": sim["urllc_packets_per_second"],
        "lambdaBe": load,
        "urllcFiveQi": config.get("urllc_five_qi", 80),
        "doubleOperationalBand": 0 if config["mode"] == "shared" else 1,
        "centralFrequencyBand1": int(center1),
        "bandwidthBand1": int(first_hz),
        "numerologyBwp1": config["urllc_numerology"],
        "centralFrequencyBand2": int(center2 if second_hz else center_hz),
        "bandwidthBand2": int(second_hz if second_hz else total_hz),
        "numerologyBwp2": config["embb_numerology"],
        "totalTxPower": sim["tx_power_dbm"],
        "RngRun": run,
        "outputDir": relative_output,
        "simTag": "flows.txt",
    }
    arguments = " ".join(f"--{key}={value}" for key, value in values.items())
    return f"scratch/urllc-embb-bwp {arguments}"


def write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    keys = (
        "configuration",
        "study",
        "mode",
        "urllc_share_percent",
        "urllc_five_qi",
        "ue_per_gnb",
        "embb_load_pps",
        "service",
    )
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(tuple(row[key] for key in keys), []).append(row)

    output: list[dict[str, Any]] = []
    for group_key, samples in grouped.items():
        record = dict(zip(keys, group_key))
        record["samples"] = len(samples)
        for metric in (
            "throughput_mbps",
            "mean_delay_ms",
            "mean_jitter_ms",
            "delivery_ratio",
            "p95_delay_ms",
            "p99_delay_ms",
            "p999_delay_ms",
            "deadline_5ms_ratio",
        ):
            values = [float(sample[metric]) for sample in samples]
            ratio = metric in ("delivery_ratio", "deadline_5ms_ratio")
            statistics = describe_mean(values, upper_bound=1.0 if ratio else None)
            for statistic, value in statistics.items():
                record[f"{metric}_{statistic}"] = value
        output.append(record)
    return output


def execute_simulation(ns3_dir: Path, command: str, out: Path, run_name: str) -> str:
    """Ejecuta un punto ya compilado y conserva su salida de consola."""

    completed = subprocess.run(
        ["./ns3", "run", "--no-build", "-j", "1", command],
        cwd=ns3_dir,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    (out / "console.log").write_text(completed.stdout, encoding="utf-8")
    if completed.returncode:
        raise RuntimeError(f"Fallo {run_name}; revise {out / 'console.log'}")
    return run_name


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=ROOT / "configs/campaign.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, help="Limita la cantidad de simulaciones")
    parser.add_argument(
        "--runs-per-point",
        type=int,
        help="Usa solo las primeras N corridas de cada punto (util para desarrollo)",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reutiliza salidas completas que ya existen",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=1,
        help="Cantidad de simulaciones independientes en paralelo",
    )
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs debe ser mayor o igual que 1")

    campaign = json.loads(args.config.read_text(encoding="utf-8"))
    sim = campaign["simulation"]
    ns3_dir = ROOT / "external/ns-3-dev"
    if not (ns3_dir / "ns3").exists():
        raise SystemExit("Primero ejecute ./scripts/bootstrap_5g_lena.sh")

    experiments: list[dict[str, Any]] = []
    count = 0
    for config in campaign["configurations"]:
        loads = config.get("embb_packets_per_second", sim["embb_packets_per_second"])
        for load in loads:
            configured_runs = config.get("runs", sim["runs"])
            runs = (
                configured_runs[: args.runs_per_point]
                if args.runs_per_point
                else configured_runs
            )
            for run in runs:
                count += 1
                if args.limit and count > args.limit:
                    break
                run_name = f'{config["name"]}_load{load}_run{run}'
                out = ROOT / "results/raw" / run_name
                out.mkdir(parents=True, exist_ok=True)
                command = build_command(sim, config, load, run, out)
                print(f"[{count}] {command}")
                experiments.append(
                    {
                        "config": config,
                        "load": load,
                        "run": run,
                        "run_name": run_name,
                        "out": out,
                        "command": command,
                    }
                )
            if args.limit and count >= args.limit:
                break
        if args.limit and count >= args.limit:
            break

    if args.dry_run:
        return

    pending = []
    for experiment in experiments:
        out = experiment["out"]
        complete_output = (out / "flows.txt").exists() and (out / "flows.txt.xml").exists()
        if not (args.resume and complete_output):
            pending.append(experiment)

    if pending:
        print(f"Ejecutando {len(pending)} simulaciones con {args.jobs} job(s)")
        with ThreadPoolExecutor(max_workers=args.jobs) as executor:
            futures = {
                executor.submit(
                    execute_simulation,
                    ns3_dir,
                    experiment["command"],
                    experiment["out"],
                    experiment["run_name"],
                ): experiment
                for experiment in pending
            }
            for future in as_completed(futures):
                print(f"  completada: {future.result()}")

    rows: list[dict[str, Any]] = []
    for experiment in experiments:
        config = experiment["config"]
        out = experiment["out"]
        flows = parse_flow_file(out / "flows.txt", out / "flows.txt.xml")
        for service in ("urllc", "embb"):
            record = aggregate_service(flows, service)
            record.update(
                {
                    "configuration": config["name"],
                    "study": config.get("study", "bwp_search"),
                    "mode": config["mode"],
                    "urllc_share_percent": config["urllc_share_percent"],
                    "urllc_five_qi": config.get("urllc_five_qi", 80),
                    "ue_per_gnb": config.get("ue_per_gnb", sim["ue_per_gnb"]),
                    "urllc_numerology": config["urllc_numerology"],
                    "embb_numerology": config["embb_numerology"],
                    "embb_load_pps": experiment["load"],
                    "run": experiment["run"],
                }
            )
            rows.append(record)

    write_rows(ROOT / "results/processed/runs.csv", rows)
    write_rows(ROOT / "results/processed/summary.csv", summarize(rows))
    print(f"Resultados: {ROOT / 'results/processed/summary.csv'}")


if __name__ == "__main__":
    main()
