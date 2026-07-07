"""Selecciona configuraciones factibles y resume el compromiso de Pareto."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

from .analysis import build_comparison, select_study


ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    config = json.loads((ROOT / "configs/campaign.json").read_text(encoding="utf-8"))
    summary = pd.read_csv(ROOT / "results/processed/summary.csv")
    comparison = build_comparison(select_study(summary, "bwp_search"), config["optimization"])
    feasible = comparison[comparison.urllc_sla_conservative_ci95]
    if feasible.empty:
        raise SystemExit("Ninguna configuracion cumple el SLA URLLC usando IC95")

    winners: Counter[str] = Counter()
    print("Mejor media factible por nivel de carga (SLA evaluado con IC95)")
    for load, candidates in feasible.groupby("embb_load_pps"):
        best = candidates.sort_values(
            ["embb_throughput_mean_mbps", "urllc_p99_mean_ms", "urllc_share_percent"],
            ascending=[False, True, True],
        ).iloc[0]
        winners[str(best["configuration"])] += 1
        print(f"\nCarga eMBB: {int(load)} paquetes/s")
        print(f"  configuracion: {best['configuration']}")
        print(
            "  throughput:    "
            f"{best['embb_throughput_mean_mbps']:.3f} Mbps "
            f"[IC95 {best['embb_throughput_ci95_low_mbps']:.3f}, "
            f"{best['embb_throughput_ci95_high_mbps']:.3f}]"
        )
        print(
            "  P99 URLLC:     "
            f"{best['urllc_p99_mean_ms']:.3f} ms "
            f"[IC95 {best['urllc_p99_ci95_low_ms']:.3f}, "
            f"{best['urllc_p99_ci95_high_ms']:.3f}]"
        )
        print(
            "  entrega URLLC: "
            f"{best['urllc_delivery_mean']:.5f} "
            f"[IC95 {best['urllc_delivery_ci95_low']:.5f}, "
            f"{best['urllc_delivery_ci95_high']:.5f}]"
        )

    pareto_counts = (
        feasible.groupby("configuration")["pareto_efficient"].sum().sort_values(ascending=False)
    )
    mean_wins = pd.Series(winners, dtype=int)
    ranking = pd.DataFrame({"pareto": pareto_counts, "wins": mean_wins}).fillna(0)
    ranking = ranking.sort_values(["pareto", "wins"], ascending=False)
    recommended = str(ranking.index[0])
    load_count = comparison.embb_load_pps.nunique()
    print(
        f"\nRecomendacion Pareto: {recommended} "
        f"({int(ranking.loc[recommended, 'pareto'])}/{load_count} cargas no dominadas; "
        f"{int(ranking.loc[recommended, 'wins'])}/{load_count} mejores medias)."
    )
    print("Trate las diferencias con IC95 solapados como no concluyentes.")


if __name__ == "__main__":
    main()
