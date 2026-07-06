"""Selecciona configuraciones factibles bajo restricciones URLLC."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    config = json.loads((ROOT / "configs/campaign.json").read_text(encoding="utf-8"))
    limits = config["optimization"]
    with (ROOT / "results/processed/summary.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    indexed = {
        (row["configuration"], row["embb_load_pps"], row["service"]): row for row in rows
    }
    candidates_by_load: dict[int, list[dict[str, float | int | str]]] = {}
    for (name, load, service), urllc in indexed.items():
        if service != "urllc":
            continue
        embb = indexed.get((name, load, "embb"))
        if not embb:
            continue
        feasible = (
            float(urllc["p99_delay_ms_mean"]) <= limits["max_urllc_p99_delay_ms"]
            and float(urllc["delivery_ratio_mean"]) >= limits["min_urllc_delivery_ratio"]
        )
        if feasible:
            candidates_by_load.setdefault(int(load), []).append(
                {
                    "throughput": float(embb["throughput_mbps_mean"]),
                    "name": name,
                    "share": int(urllc["urllc_share_percent"]),
                    "p99": float(urllc["p99_delay_ms_mean"]),
                    "delivery": float(urllc["delivery_ratio_mean"]),
                }
            )

    if not candidates_by_load:
        raise SystemExit("Ninguna configuracion cumple las restricciones URLLC")

    winners: Counter[str] = Counter()
    print("Mejor configuracion factible por nivel de carga")
    for load, candidates in sorted(candidates_by_load.items()):
        best = max(candidates, key=lambda item: (item["throughput"], -item["share"]))
        winners[str(best["name"])] += 1
        print(f"\nCarga eMBB: {load} paquetes/s")
        print(f"  configuracion: {best['name']}")
        print(f"  throughput:    {best['throughput']:.3f} Mbps")
        print(f"  P99 URLLC:     {best['p99']:.3f} ms")
        print(f"  entrega URLLC: {best['delivery']:.5f}")

    robust, victories = winners.most_common(1)[0]
    print(f"\nConfiguracion mas robusta: {robust} ({victories}/{sum(winners.values())} cargas)")


if __name__ == "__main__":
    main()
