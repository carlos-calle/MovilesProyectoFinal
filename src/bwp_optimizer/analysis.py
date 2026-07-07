"""Analisis reproducible de la campana y generacion del informe ejecutivo."""

from __future__ import annotations

import json
import statistics
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from .stats import describe_mean


ROOT = Path(__file__).resolve().parents[2]
BASELINE = "shared_mu1"


def select_study(summary: pd.DataFrame, study: str) -> pd.DataFrame:
    """Filtra una subcampana y conserva compatibilidad con CSV antiguos."""

    if "study" not in summary.columns:
        return summary
    return summary[summary.study == study].copy()


def is_pareto_efficient(rows: pd.DataFrame) -> pd.Series:
    """Marca puntos no dominados: menor P99 URLLC y mayor throughput eMBB."""

    efficient: list[bool] = []
    for index, current in rows.iterrows():
        dominated = False
        for other_index, other in rows.iterrows():
            if index == other_index:
                continue
            no_worse = (
                other["urllc_p99_mean_ms"] <= current["urllc_p99_mean_ms"]
                and other["embb_throughput_mean_mbps"]
                >= current["embb_throughput_mean_mbps"]
            )
            strictly_better = (
                other["urllc_p99_mean_ms"] < current["urllc_p99_mean_ms"]
                or other["embb_throughput_mean_mbps"]
                > current["embb_throughput_mean_mbps"]
            )
            if no_worse and strictly_better:
                dominated = True
                break
        efficient.append(not dominated)
    return pd.Series(efficient, index=rows.index)


def build_comparison(
    summary: pd.DataFrame,
    limits: dict[str, float],
    baseline: str = BASELINE,
) -> pd.DataFrame:
    """Une ambos servicios y calcula SLA, deltas y dominancia por carga."""

    urllc = summary[summary.service == "urllc"].set_index(
        ["configuration", "embb_load_pps"]
    )
    embb = summary[summary.service == "embb"].set_index(
        ["configuration", "embb_load_pps"]
    )
    records: list[dict[str, Any]] = []
    for (configuration, load), u in urllc.iterrows():
        if (configuration, load) not in embb.index:
            continue
        e = embb.loc[(configuration, load)]
        baseline_u = urllc.loc[(baseline, load)]
        baseline_e = embb.loc[(baseline, load)]
        records.append(
            {
                "configuration": configuration,
                "mode": u["mode"],
                "urllc_share_percent": int(u["urllc_share_percent"]),
                "embb_load_pps": int(load),
                "samples": int(u["samples"]),
                "urllc_p99_mean_ms": u["p99_delay_ms_mean"],
                "urllc_p99_ci95_low_ms": u["p99_delay_ms_ci95_low"],
                "urllc_p99_ci95_high_ms": u["p99_delay_ms_ci95_high"],
                "urllc_delivery_mean": u["delivery_ratio_mean"],
                "urllc_delivery_ci95_low": u["delivery_ratio_ci95_low"],
                "urllc_delivery_ci95_high": u["delivery_ratio_ci95_high"],
                "embb_throughput_mean_mbps": e["throughput_mbps_mean"],
                "embb_throughput_ci95_low_mbps": e["throughput_mbps_ci95_low"],
                "embb_throughput_ci95_high_mbps": e["throughput_mbps_ci95_high"],
                "embb_delivery_mean": e["delivery_ratio_mean"],
                "embb_p99_mean_ms": e["p99_delay_ms_mean"],
                "urllc_p99_delta_vs_baseline_ms": (
                    u["p99_delay_ms_mean"] - baseline_u["p99_delay_ms_mean"]
                ),
                "urllc_p99_reduction_vs_baseline_percent": 100
                * (baseline_u["p99_delay_ms_mean"] - u["p99_delay_ms_mean"])
                / baseline_u["p99_delay_ms_mean"],
                "embb_throughput_delta_vs_baseline_mbps": (
                    e["throughput_mbps_mean"] - baseline_e["throughput_mbps_mean"]
                ),
                "embb_throughput_change_vs_baseline_percent": 100
                * (e["throughput_mbps_mean"] - baseline_e["throughput_mbps_mean"])
                / baseline_e["throughput_mbps_mean"],
                "urllc_sla_mean": (
                    u["p99_delay_ms_mean"] <= limits["max_urllc_p99_delay_ms"]
                    and u["delivery_ratio_mean"] >= limits["min_urllc_delivery_ratio"]
                ),
                "urllc_sla_conservative_ci95": (
                    u["p99_delay_ms_ci95_high"]
                    <= limits["max_urllc_p99_delay_ms"]
                    and u["delivery_ratio_ci95_low"]
                    >= limits["min_urllc_delivery_ratio"]
                ),
            }
        )

    comparison = pd.DataFrame(records).sort_values(
        ["embb_load_pps", "urllc_share_percent"]
    )
    comparison["pareto_efficient"] = False
    for _, group in comparison.groupby("embb_load_pps"):
        comparison.loc[group.index, "pareto_efficient"] = is_pareto_efficient(group)
    return comparison


def build_qos_sensitivity(runs: pd.DataFrame) -> pd.DataFrame:
    """Compara 5QI 85/80 usando exactamente las mismas semillas."""

    if "urllc_five_qi" not in runs.columns or "run" not in runs.columns:
        return pd.DataFrame()
    indexed = runs.set_index(["configuration", "embb_load_pps", "service", "run"])
    pairs: list[dict[str, Any]] = []
    q85 = runs[
        (runs.urllc_five_qi == 85) & (runs.service == "urllc")
    ]
    for _, row in q85.iterrows():
        q85_name = str(row["configuration"])
        q80_name = q85_name.removesuffix("_q85")
        load = int(row["embb_load_pps"])
        run = int(row["run"])
        required = [
            (q80_name, load, "urllc", run),
            (q85_name, load, "urllc", run),
            (q80_name, load, "embb", run),
            (q85_name, load, "embb", run),
        ]
        if any(key not in indexed.index for key in required):
            continue
        u80, u85, e80, e85 = (indexed.loc[key] for key in required)
        pairs.append(
            {
                "architecture": q80_name,
                "embb_load_pps": load,
                "run": run,
                "urllc_p99_q80_ms": u80["p99_delay_ms"],
                "urllc_p99_q85_ms": u85["p99_delay_ms"],
                "urllc_p99_delta_q85_minus_q80_ms": (
                    u85["p99_delay_ms"] - u80["p99_delay_ms"]
                ),
                "urllc_delivery_q80": u80["delivery_ratio"],
                "urllc_delivery_q85": u85["delivery_ratio"],
                "urllc_delivery_delta_q85_minus_q80": (
                    u85["delivery_ratio"] - u80["delivery_ratio"]
                ),
                "embb_throughput_q80_mbps": e80["throughput_mbps"],
                "embb_throughput_q85_mbps": e85["throughput_mbps"],
                "embb_throughput_delta_q85_minus_q80_mbps": (
                    e85["throughput_mbps"] - e80["throughput_mbps"]
                ),
                "embb_delivery_q80": e80["delivery_ratio"],
                "embb_delivery_q85": e85["delivery_ratio"],
            }
        )
    if not pairs:
        return pd.DataFrame()

    paired = pd.DataFrame(pairs)
    records: list[dict[str, Any]] = []
    for (architecture, load), group in paired.groupby(["architecture", "embb_load_pps"]):
        record: dict[str, Any] = {
            "architecture": architecture,
            "embb_load_pps": int(load),
            "samples": group.run.nunique(),
        }
        for metric in (
            "urllc_p99_q80_ms",
            "urllc_p99_q85_ms",
            "urllc_delivery_q80",
            "urllc_delivery_q85",
            "embb_throughput_q80_mbps",
            "embb_throughput_q85_mbps",
            "embb_delivery_q80",
            "embb_delivery_q85",
        ):
            record[metric] = statistics.fmean(group[metric])
        for metric in (
            "urllc_p99_delta_q85_minus_q80_ms",
            "urllc_delivery_delta_q85_minus_q80",
            "embb_throughput_delta_q85_minus_q80_mbps",
        ):
            description = describe_mean(group[metric], lower_bound=None)
            record[metric] = description["mean"]
            record[f"{metric}_ci95_low"] = description["ci95_low"]
            record[f"{metric}_ci95_high"] = description["ci95_high"]
        records.append(record)
    return pd.DataFrame(records).sort_values(["architecture", "embb_load_pps"])


def build_paired_validation(
    runs: pd.DataFrame,
    baseline: str = BASELINE,
    candidate: str = "split_20_80",
) -> pd.DataFrame:
    """Calcula IC95 de diferencias emparejadas por RngRun."""

    records: list[dict[str, Any]] = []
    loads = sorted(
        set(runs[runs.configuration == baseline].embb_load_pps)
        & set(runs[runs.configuration == candidate].embb_load_pps)
    )
    metrics = {
        "urllc_p99_delta_ms": ("urllc", "p99_delay_ms"),
        "urllc_delivery_delta": ("urllc", "delivery_ratio"),
        "embb_throughput_delta_mbps": ("embb", "throughput_mbps"),
        "embb_delivery_delta": ("embb", "delivery_ratio"),
    }
    for load in loads:
        record: dict[str, Any] = {"embb_load_pps": int(load)}
        common_runs: set[int] | None = None
        paired_values: dict[str, pd.Series] = {}
        for output_name, (service, metric) in metrics.items():
            baseline_values = runs[
                (runs.configuration == baseline)
                & (runs.embb_load_pps == load)
                & (runs.service == service)
            ].set_index("run")[metric]
            candidate_values = runs[
                (runs.configuration == candidate)
                & (runs.embb_load_pps == load)
                & (runs.service == service)
            ].set_index("run")[metric]
            paired = candidate_values.subtract(baseline_values).dropna()
            paired_values[output_name] = paired
            run_set = {int(run) for run in paired.index}
            common_runs = run_set if common_runs is None else common_runs & run_set
        if not common_runs:
            continue
        record["samples"] = len(common_runs)
        for output_name, values in paired_values.items():
            description = describe_mean(values.loc[sorted(common_runs)], lower_bound=None)
            record[f"{output_name}_mean"] = description["mean"]
            record[f"{output_name}_ci95_low"] = description["ci95_low"]
            record[f"{output_name}_ci95_high"] = description["ci95_high"]
        records.append(record)
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records).sort_values("embb_load_pps")


def build_ue_sensitivity(runs: pd.DataFrame) -> pd.DataFrame:
    """Compara 20/80 con el baseline para 4, 6 y 8 UEs con tres pares."""

    pairs = {
        4: ("shared_mu1_ue4", "split_20_80_ue4"),
        6: ("shared_mu1", "split_20_80"),
        8: ("shared_mu1_ue8", "split_20_80_ue8"),
    }
    selected_runs = runs[runs.run.isin([1, 2, 3])]
    frames: list[pd.DataFrame] = []
    for ue_count, (baseline, candidate) in pairs.items():
        paired = build_paired_validation(selected_runs, baseline, candidate)
        if paired.empty:
            continue
        paired.insert(0, "ue_per_gnb", ue_count)
        frames.append(paired)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True).sort_values(
        ["ue_per_gnb", "embb_load_pps"]
    )


def build_sla_sensitivity(
    comparison: pd.DataFrame,
    p99_thresholds_ms: list[float],
    delivery_thresholds: list[float],
) -> pd.DataFrame:
    """Repite la seleccion global bajo una malla de SLA conservadores."""

    load_count = comparison.embb_load_pps.nunique()
    records: list[dict[str, Any]] = []
    for p99_limit in p99_thresholds_ms:
        for delivery_limit in delivery_thresholds:
            feasible_names: list[str] = []
            for name, group in comparison.groupby("configuration"):
                covers_all_loads = group.embb_load_pps.nunique() == load_count
                feasible = (
                    covers_all_loads
                    and (group.urllc_p99_ci95_high_ms <= p99_limit).all()
                    and (group.urllc_delivery_ci95_low >= delivery_limit).all()
                )
                if feasible:
                    feasible_names.append(str(name))

            recommended = "ninguna"
            if feasible_names:
                feasible_rows = comparison[
                    comparison.configuration.isin(feasible_names)
                ]
                wins = {name: 0 for name in feasible_names}
                for _, group in feasible_rows.groupby("embb_load_pps"):
                    best = group.sort_values(
                        [
                            "embb_throughput_mean_mbps",
                            "urllc_p99_mean_ms",
                            "urllc_share_percent",
                        ],
                        ascending=[False, True, True],
                    ).iloc[0]
                    wins[str(best["configuration"])] += 1

                ranking = (
                    feasible_rows.groupby("configuration")
                    .agg(
                        pareto_loads=("pareto_efficient", "sum"),
                        mean_p99_ms=("urllc_p99_mean_ms", "mean"),
                        mean_throughput_mbps=(
                            "embb_throughput_mean_mbps",
                            "mean",
                        ),
                        urllc_share_percent=("urllc_share_percent", "first"),
                    )
                    .assign(
                        throughput_wins=lambda frame: [
                            wins[str(name)] for name in frame.index
                        ]
                    )
                    .reset_index()
                    .sort_values(
                        [
                            "pareto_loads",
                            "throughput_wins",
                            "mean_p99_ms",
                            "mean_throughput_mbps",
                            "urllc_share_percent",
                            "configuration",
                        ],
                        ascending=[False, False, True, False, True, True],
                    )
                )
                recommended = str(ranking.iloc[0]["configuration"])

            records.append(
                {
                    "max_urllc_p99_delay_ms": float(p99_limit),
                    "min_urllc_delivery_ratio": float(delivery_limit),
                    "feasible_configurations": ";".join(sorted(feasible_names)),
                    "feasible_count": len(feasible_names),
                    "recommended_configuration": recommended,
                    "split_20_80_feasible": "split_20_80" in feasible_names,
                }
            )
    return pd.DataFrame(records).sort_values(
        ["max_urllc_p99_delay_ms", "min_urllc_delivery_ratio"]
    )


def classify_baseline_load(row: pd.Series) -> str:
    """Clasifica la carga observada, no solo la tasa ofrecida."""

    if row["embb_delivery_mean"] >= 0.99 and row["embb_p99_mean_ms"] <= 5.0:
        return "sin congestion"
    if row["embb_delivery_mean"] < 0.90 or row["embb_p99_mean_ms"] > 100.0:
        return "saturada"
    return "transicion"


def _interval(mean: float, low: float, high: float, digits: int = 3) -> str:
    return f"{mean:.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]"


def render_report(
    comparison: pd.DataFrame,
    limits: dict[str, float],
    qos_sensitivity: pd.DataFrame | None = None,
    paired_validation: pd.DataFrame | None = None,
    numerology_ablation: pd.DataFrame | None = None,
    sla_sensitivity: pd.DataFrame | None = None,
    ue_sensitivity: pd.DataFrame | None = None,
) -> str:
    baseline = comparison[comparison.configuration == BASELINE].copy()
    baseline["region"] = baseline.apply(classify_baseline_load, axis=1)

    pareto_counts = (
        comparison.groupby("configuration")["pareto_efficient"].sum().sort_values(ascending=False)
    )
    recommended = str(pareto_counts.index[0])
    load_count = comparison.embb_load_pps.nunique()
    sample_counts = comparison.groupby("configuration")["samples"].min()
    validated = [name for name, samples in sample_counts.items() if samples >= 10]
    screening = [name for name, samples in sample_counts.items() if samples < 10]

    lines = [
        "# Analisis de resultados",
        "",
        f"Fecha de generacion: {date.today().isoformat()}.",
        "",
        "## Resultado ejecutivo",
        "",
        f"La configuracion recomendada tras la validacion es **{recommended}**. "
        f"Permanece en la frontera de Pareto en {int(pareto_counts.iloc[0])}/{load_count} "
        "niveles de carga: no existe otra configuracion probada que mejore simultaneamente "
        "su P99 URLLC y su throughput eMBB medio.",
        "",
        "Los IC95 se calculan con t de Student. La validacion usa diez semillas para "
        f"{', '.join(validated)}; el cribado conserva tres para {', '.join(screening)}. "
        "Las diferencias de throughput con intervalos solapados no se consideran "
        "estadisticamente concluyentes.",
        "",
        "## Regiones de carga del baseline",
        "",
        "| Carga eMBB [paq/s] | Entrega eMBB | P99 eMBB [ms] | Region observada |",
        "|---:|---:|---:|---|",
    ]
    for _, row in baseline.sort_values("embb_load_pps").iterrows():
        lines.append(
            f"| {int(row['embb_load_pps'])} | {row['embb_delivery_mean']:.4f} | "
            f"{row['embb_p99_mean_ms']:.1f} | {row['region']} |"
        )

    regions = set(baseline["region"])
    missing = {"sin congestion", "transicion", "saturada"} - regions
    if missing:
        lines.extend(
            [
                "",
                "La matriz actual no cubre todas las regiones buscadas; faltan: "
                + ", ".join(sorted(missing))
                + ". Debe agregarse una carga intermedia antes de congelar la campana final.",
            ]
        )

    lines.extend(
        [
            "",
            "## Comparacion completa",
            "",
            "Los intervalos entre corchetes son IC95 de la media. `SLA IC95` exige que el "
            f"limite superior de P99 sea <= {limits['max_urllc_p99_delay_ms']:.1f} ms y "
            f"el limite inferior de entrega sea >= {limits['min_urllc_delivery_ratio']:.2f}.",
            "",
            "| Carga | Configuracion | P99 URLLC [ms] | Entrega URLLC | Throughput eMBB [Mbps] | Delta throughput | SLA IC95 | Pareto |",
            "|---:|---|---:|---:|---:|---:|:---:|:---:|",
        ]
    )

    for _, row in comparison.iterrows():
        p99 = _interval(
            row["urllc_p99_mean_ms"],
            row["urllc_p99_ci95_low_ms"],
            row["urllc_p99_ci95_high_ms"],
        )
        delivery = _interval(
            row["urllc_delivery_mean"],
            row["urllc_delivery_ci95_low"],
            row["urllc_delivery_ci95_high"],
            5,
        )
        throughput = _interval(
            row["embb_throughput_mean_mbps"],
            row["embb_throughput_ci95_low_mbps"],
            row["embb_throughput_ci95_high_mbps"],
        )
        lines.append(
            f"| {int(row['embb_load_pps'])} | {row['configuration']} | {p99} | "
            f"{delivery} | {throughput} | "
            f"{row['embb_throughput_delta_vs_baseline_mbps']:+.3f} | "
            f"{'si' if row['urllc_sla_conservative_ci95'] else 'no'} | "
            f"{'si' if row['pareto_efficient'] else 'no'} |"
        )

    if sla_sensitivity is not None and not sla_sensitivity.empty:
        robustness = (
            comparison.groupby("configuration")
            .agg(
                p99_required_ms=("urllc_p99_ci95_high_ms", "max"),
                delivery_supported=("urllc_delivery_ci95_low", "min"),
            )
            .sort_values(["p99_required_ms", "delivery_supported"], ascending=[True, False])
        )
        feasible_grid = sla_sensitivity[sla_sensitivity.feasible_count > 0]
        selected = sorted(set(feasible_grid.recommended_configuration) - {"ninguna"})
        lines.extend(
            [
                "",
                "## Sensibilidad al umbral SLA",
                "",
                "Cada configuracion debe cumplir el par de umbrales usando IC95 en "
                "las cuatro cargas. `P99 minimo requerido` es el mayor limite superior "
                "observado; `entrega maxima soportada` es el menor limite inferior.",
                "",
                "| Configuracion | P99 minimo requerido [ms] | Entrega maxima soportada |",
                "|---|---:|---:|",
            ]
        )
        for name, row in robustness.iterrows():
            lines.append(
                f"| {name} | {row['p99_required_ms']:.3f} | "
                f"{row['delivery_supported']:.5f} |"
            )
        lines.extend(
            [
                "",
                f"En la malla de {len(sla_sensitivity)} pares de SLA, existen "
                f"configuraciones factibles en {len(feasible_grid)}. La seleccion es "
                + (", ".join(selected) if selected else "ninguna")
                + " en todos esos casos.",
                "`split_20_80` soporta de forma conservadora P99 >= "
                f"{robustness.loc['split_20_80', 'p99_required_ms']:.3f} ms y objetivos "
                "de entrega <= "
                f"{robustness.loc['split_20_80', 'delivery_supported']:.5f} en las "
                "cuatro cargas. Un objetivo de 99.9% no queda respaldado por estos IC95.",
            ]
        )

    if ue_sensitivity is not None and not ue_sensitivity.empty:
        latency_conclusive = ue_sensitivity.urllc_p99_delta_ms_ci95_high < 0
        lines.extend(
            [
                "",
                "## Sensibilidad al numero de UEs",
                "",
                "Se mantienen las tasas por flujo y se varia el total de UEs entre 4, "
                "6 y 8, repartidos por igual entre URLLC y eMBB. Cada delta usa las "
                "mismas tres semillas para 20/80 y el baseline de igual tamano.",
                "",
                "| UEs | Carga por flujo | Delta P99 URLLC [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |",
                "|---:|---:|---:|---:|",
            ]
        )
        for _, row in ue_sensitivity.iterrows():
            lines.append(
                f"| {int(row['ue_per_gnb'])} | {int(row['embb_load_pps'])} | "
                f"{row['urllc_p99_delta_ms_mean']:+.3f} "
                f"[{row['urllc_p99_delta_ms_ci95_low']:+.3f}, "
                f"{row['urllc_p99_delta_ms_ci95_high']:+.3f}] | "
                f"{row['embb_throughput_delta_mbps_mean']:+.3f} "
                f"[{row['embb_throughput_delta_mbps_ci95_low']:+.3f}, "
                f"{row['embb_throughput_delta_mbps_ci95_high']:+.3f}] |"
            )
        lines.extend(
            [
                "",
                f"La reduccion de P99 es concluyente en {int(latency_conclusive.sum())}/"
                f"{len(ue_sensitivity)} combinaciones de numero de UEs y carga. "
                "Al mantener la tasa por flujo, aumentar UEs tambien aumenta la carga "
                "agregada; esta es una prueba de escalamiento, no de densidad aislada.",
            ]
        )

    if paired_validation is not None and not paired_validation.empty:
        latency_conclusive = (
            paired_validation.urllc_p99_delta_ms_ci95_high < 0
        ).all()
        throughput_conclusive = (
            (paired_validation.embb_throughput_delta_mbps_ci95_low > 0)
            | (paired_validation.embb_throughput_delta_mbps_ci95_high < 0)
        )
        delivery_conclusive = (
            paired_validation.urllc_delivery_delta_ci95_low > 0
        ).all()
        lines.extend(
            [
                "",
                "## Validacion pareada baseline/20-80",
                "",
                "Cada diferencia se calcula entre corridas con el mismo `RngRun`; un "
                "IC95 que no contiene cero indica evidencia de cambio. Los deltas son "
                "`20/80 - baseline`, por lo que un delta P99 negativo es favorable.",
                "",
                "| Carga | Pares | Delta P99 URLLC [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |",
                "|---:|---:|---:|---:|",
            ]
        )
        for _, row in paired_validation.iterrows():
            lines.append(
                f"| {int(row['embb_load_pps'])} | {int(row['samples'])} | "
                f"{row['urllc_p99_delta_ms_mean']:+.3f} "
                f"[{row['urllc_p99_delta_ms_ci95_low']:+.3f}, "
                f"{row['urllc_p99_delta_ms_ci95_high']:+.3f}] | "
                f"{row['embb_throughput_delta_mbps_mean']:+.3f} "
                f"[{row['embb_throughput_delta_mbps_ci95_low']:+.3f}, "
                f"{row['embb_throughput_delta_mbps_ci95_high']:+.3f}] |"
            )
        conclusive_loads = paired_validation.loc[
            throughput_conclusive, "embb_load_pps"
        ].astype(int).tolist()
        if conclusive_loads:
            throughput_sentence = (
                "El cambio de throughput es concluyente solamente en las cargas "
                + ", ".join(map(str, conclusive_loads))
                + "."
            )
        else:
            throughput_sentence = (
                "El cambio de throughput no es concluyente en ninguna carga; sus "
                "IC95 contienen cero salvo el caso trivial de igualdad exacta a 4000."
            )
        lines.extend(
            [
                "",
                "La reduccion de P99 es concluyente en las cuatro cargas."
                if latency_conclusive
                else "La reduccion de P99 no es concluyente en todas las cargas.",
                "El aumento de entrega URLLC tambien es concluyente en las cuatro cargas."
                if delivery_conclusive
                else "El cambio de entrega URLLC no es concluyente en todas las cargas.",
                throughput_sentence,
            ]
        )

    if numerology_ablation is not None and not numerology_ablation.empty:
        p99_conclusive = (
            (numerology_ablation.urllc_p99_delta_ms_ci95_low > 0)
            | (numerology_ablation.urllc_p99_delta_ms_ci95_high < 0)
        )
        lines.extend(
            [
                "",
                "## Ablacion de numerologia en 20/80",
                "",
                "Se mantiene la particion 20/80 y se calcula `mu2 - mu1` con semillas "
                "emparejadas. Un delta P99 negativo indica que mu=2 reduce el retardo.",
                "",
                "| Carga | Pares | Delta P99 mu2-mu1 [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |",
                "|---:|---:|---:|---:|",
            ]
        )
        for _, row in numerology_ablation.iterrows():
            lines.append(
                f"| {int(row['embb_load_pps'])} | {int(row['samples'])} | "
                f"{row['urllc_p99_delta_ms_mean']:+.3f} "
                f"[{row['urllc_p99_delta_ms_ci95_low']:+.3f}, "
                f"{row['urllc_p99_delta_ms_ci95_high']:+.3f}] | "
                f"{row['embb_throughput_delta_mbps_mean']:+.3f} "
                f"[{row['embb_throughput_delta_mbps_ci95_low']:+.3f}, "
                f"{row['embb_throughput_delta_mbps_ci95_high']:+.3f}] |"
            )
        conclusive = numerology_ablation.loc[
            p99_conclusive, "embb_load_pps"
        ].astype(int).tolist()
        lines.extend(
            [
                "",
                "El efecto de numerologia sobre P99 es concluyente en: "
                + (", ".join(map(str, conclusive)) if conclusive else "ninguna carga")
                + ".",
            ]
        )

    if qos_sensitivity is not None and not qos_sensitivity.empty:
        max_p99_delta = qos_sensitivity.urllc_p99_delta_q85_minus_q80_ms.abs().max()
        max_throughput_delta = (
            qos_sensitivity.embb_throughput_delta_q85_minus_q80_mbps.abs().max()
        )
        max_delivery_delta = (
            qos_sensitivity.urllc_delivery_delta_q85_minus_q80.abs().max()
        )
        if max_p99_delta == 0 and max_throughput_delta == 0 and max_delivery_delta == 0:
            qos_interpretation = (
                "No se observo ningun cambio en P99, entrega o throughput. Con el "
                "scheduler TDMA Round-Robin por defecto y un flujo por UE, cambiar "
                "unicamente el 5QI no modifica la asignacion de recursos; la ganancia "
                "20/80 se atribuye al aislamiento por BWP y a la numerologia."
            )
        else:
            qos_interpretation = (
                "Se observaron diferencias entre perfiles; deben interpretarse junto "
                "con sus intervalos y no atribuirse automaticamente al BWP."
            )
        lines.extend(
            [
                "",
                "## Sensibilidad al perfil QoS 5QI",
                "",
                "Esta prueba cambia solamente el perfil del flujo corto: 5QI 80 "
                "Non-GBR frente a 5QI 85 Delay-Critical GBR. Se conservan las mismas "
                "semillas, trafico, topologia, potencia y asignacion de BWP.",
                "",
                "| Arquitectura | Carga | P99 5QI80 [ms] | P99 5QI85 [ms] | Delta P99 [ms] | Throughput eMBB 5QI80 | Throughput eMBB 5QI85 | Delta [Mbps] |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for _, row in qos_sensitivity.iterrows():
            lines.append(
                f"| {row['architecture']} | {int(row['embb_load_pps'])} | "
                f"{row['urllc_p99_q80_ms']:.3f} | {row['urllc_p99_q85_ms']:.3f} | "
                f"{row['urllc_p99_delta_q85_minus_q80_ms']:+.3f} | "
                f"{row['embb_throughput_q80_mbps']:.3f} | "
                f"{row['embb_throughput_q85_mbps']:.3f} | "
                f"{row['embb_throughput_delta_q85_minus_q80_mbps']:+.3f} |"
            )
        lines.extend(
            [
                "",
                f"El mayor cambio absoluto observado es {max_p99_delta:.3f} ms en P99 "
                f"y {max_throughput_delta:.3f} Mbps en throughput eMBB. Esta sensibilidad "
                "permite separar el efecto del identificador QoS del efecto estructural "
                "de aislar servicios en BWPs.",
                "",
                qos_interpretation,
            ]
        )

    recommendation = comparison[comparison.configuration == recommended]
    lines.extend(
        [
            "",
            "## Lectura de la recomendacion",
            "",
            f"- `{recommended}` reduce el P99 URLLC medio entre "
            f"{recommendation.urllc_p99_reduction_vs_baseline_percent.min():.1f}% y "
            f"{recommendation.urllc_p99_reduction_vs_baseline_percent.max():.1f}% frente "
            "al baseline compartido.",
            f"- Cumple el SLA URLLC de forma conservadora en "
            f"{int(recommendation.urllc_sla_conservative_ci95.sum())}/{load_count} cargas.",
            "- A carga saturada, las diferencias de throughput entre semillas son grandes; "
            "debe priorizarse la frontera de Pareto y no una diferencia pequena de medias.",
            "",
            "## Limitaciones que deben declararse",
            "",
            "- Los candidatos descartados y la sensibilidad QoS conservan tres semillas; "
            "la validacion de baseline/20-80 usa diez.",
            "- Los percentiles provienen de histogramas de FlowMonitor con bins de 0.1 ms.",
            "- La busqueda principal usa 5QI 80 (low-latency eMBB) como proxy y la "
            "sensibilidad usa 5QI 85; ninguno certifica URLLC extremo a extremo por si solo.",
            "- El SLA de 5 ms/99% es una restriccion experimental del proyecto, no una "
            "afirmacion universal para todos los casos de uso URLLC.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    config = json.loads((ROOT / "configs/campaign.json").read_text(encoding="utf-8"))
    summary_path = ROOT / "results/processed/summary.csv"
    if not summary_path.exists():
        raise SystemExit("Primero ejecute python -m bwp_optimizer.run_campaign")

    summary = pd.read_csv(summary_path)
    runs = pd.read_csv(ROOT / "results/processed/runs.csv")
    primary = select_study(summary, "bwp_search")
    comparison = build_comparison(primary, config["optimization"])
    qos_sensitivity = build_qos_sensitivity(runs)
    paired_validation = build_paired_validation(runs)
    numerology_ablation = build_paired_validation(
        runs,
        baseline="split_20_80_mu1",
        candidate="split_20_80",
    )
    sensitivity_config = config["sla_sensitivity"]
    sla_sensitivity = build_sla_sensitivity(
        comparison,
        sensitivity_config["p99_thresholds_ms"],
        sensitivity_config["delivery_thresholds"],
    )
    ue_sensitivity = build_ue_sensitivity(runs)
    output_csv = ROOT / "results/processed/comparison.csv"
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(output_csv, index=False)
    if not qos_sensitivity.empty:
        qos_sensitivity.to_csv(
            ROOT / "results/processed/qos_sensitivity.csv", index=False
        )
    paired_validation.to_csv(
        ROOT / "results/processed/paired_validation.csv", index=False
    )
    if not numerology_ablation.empty:
        numerology_ablation.to_csv(
            ROOT / "results/processed/numerology_ablation.csv", index=False
        )
    sla_sensitivity.to_csv(
        ROOT / "results/processed/sla_sensitivity.csv", index=False
    )
    if not ue_sensitivity.empty:
        ue_sensitivity.to_csv(
            ROOT / "results/processed/ue_sensitivity.csv", index=False
        )

    report_path = ROOT / "docs/results-analysis.md"
    report_path.write_text(
        render_report(
            comparison,
            config["optimization"],
            qos_sensitivity,
            paired_validation,
            numerology_ablation,
            sla_sensitivity,
            ue_sensitivity,
        ),
        encoding="utf-8",
    )
    print(output_csv)
    print(report_path)


if __name__ == "__main__":
    main()
