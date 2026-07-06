"""Genera las figuras iniciales de la campana."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    data = pd.read_csv(ROOT / "results/processed/summary.csv")
    output = ROOT / "results/figures"
    output.mkdir(parents=True, exist_ok=True)

    urllc = data[data.service == "urllc"]
    embb = data[data.service == "embb"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for name, group in urllc.groupby("configuration"):
        group = group.sort_values("embb_load_pps")
        axes[0].plot(group.embb_load_pps, group.p99_delay_ms_mean, marker="o", label=name)
    axes[0].set(title="Retardo URLLC", xlabel="Carga eMBB [paquetes/s]", ylabel="P99 aproximado [ms]")
    axes[0].grid(alpha=0.3)

    for name, group in embb.groupby("configuration"):
        group = group.sort_values("embb_load_pps")
        axes[1].plot(group.embb_load_pps, group.throughput_mbps_mean, marker="o", label=name)
    axes[1].set(title="Throughput eMBB", xlabel="Carga eMBB [paquetes/s]", ylabel="Throughput [Mbps]")
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output / "latency_throughput.png", dpi=180)
    print(output / "latency_throughput.png")


if __name__ == "__main__":
    main()
