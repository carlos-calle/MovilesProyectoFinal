"""Genera figuras con IC95, comparacion al baseline y frontera de Pareto."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analysis import (
    BASELINE,
    build_comparison,
    build_paired_validation,
    build_qos_sensitivity,
    build_sla_sensitivity,
    build_ue_sensitivity,
    select_study,
)


ROOT = Path(__file__).resolve().parents[2]


def _errorbar(axes, group: pd.DataFrame, metric: str, label: str) -> None:
    group = group.sort_values("embb_load_pps")
    mean = group[f"{metric}_mean"].to_numpy()
    low = group[f"{metric}_ci95_low"].to_numpy()
    high = group[f"{metric}_ci95_high"].to_numpy()
    axes.errorbar(
        group.embb_load_pps,
        mean,
        yerr=np.vstack((mean - low, high - mean)),
        marker="o",
        capsize=3,
        linewidth=1.6,
        label=label,
    )


def main() -> None:
    complete_data = pd.read_csv(ROOT / "results/processed/summary.csv")
    runs = pd.read_csv(ROOT / "results/processed/runs.csv")
    data = select_study(complete_data, "bwp_search")
    config = json.loads((ROOT / "configs/campaign.json").read_text(encoding="utf-8"))
    comparison = build_comparison(data, config["optimization"])
    output = ROOT / "results/figures"
    output.mkdir(parents=True, exist_ok=True)

    urllc = data[data.service == "urllc"]
    embb = data[data.service == "embb"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for name, group in urllc.groupby("configuration"):
        _errorbar(axes[0], group, "p99_delay_ms", name)
    axes[0].axhline(
        config["optimization"]["max_urllc_p99_delay_ms"],
        color="black",
        linestyle="--",
        linewidth=1,
        label="SLA URLLC",
    )
    axes[0].set(
        title="Retardo URLLC (media e IC95)",
        xlabel="Carga eMBB [paquetes/s]",
        ylabel="P99 aproximado [ms]",
    )
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=8)

    for name, group in embb.groupby("configuration"):
        _errorbar(axes[1], group, "throughput_mbps", name)
    axes[1].set(
        title="Throughput eMBB (media e IC95)",
        xlabel="Carga eMBB [paquetes/s]",
        ylabel="Throughput [Mbps]",
    )
    axes[1].grid(alpha=0.3)
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    first = output / "latency_throughput.png"
    fig.savefig(first, dpi=180)
    plt.close(fig)

    loads = sorted(comparison.embb_load_pps.unique())
    fig, axes_array = plt.subplots(1, len(loads), figsize=(5 * len(loads), 4.7), squeeze=False)
    for axes, load in zip(axes_array[0], loads):
        group = comparison[comparison.embb_load_pps == load]
        for _, row in group.iterrows():
            marker = "*" if row["pareto_efficient"] else "o"
            size = 150 if row["pareto_efficient"] else 65
            axes.scatter(
                row["urllc_p99_mean_ms"],
                row["embb_throughput_mean_mbps"],
                marker=marker,
                s=size,
            )
            axes.annotate(
                row["configuration"],
                (row["urllc_p99_mean_ms"], row["embb_throughput_mean_mbps"]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8,
            )
        axes.set(
            title=f"Carga {load} paq/s",
            xlabel="P99 URLLC [ms] (menor es mejor)",
            ylabel="Throughput eMBB [Mbps] (mayor es mejor)",
        )
        axes.grid(alpha=0.3)
    fig.suptitle("Frontera de Pareto (estrella = punto no dominado)")
    fig.tight_layout()
    pareto_path = output / "pareto_tradeoff.png"
    fig.savefig(pareto_path, dpi=180)
    plt.close(fig)

    alternatives = comparison[comparison.configuration != BASELINE]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for name, group in alternatives.groupby("configuration"):
        group = group.sort_values("embb_load_pps")
        axes[0].plot(
            group.embb_load_pps,
            group.urllc_p99_reduction_vs_baseline_percent,
            marker="o",
            label=name,
        )
        axes[1].plot(
            group.embb_load_pps,
            group.embb_throughput_change_vs_baseline_percent,
            marker="o",
            label=name,
        )
    axes[0].axhline(0, color="black", linewidth=1)
    axes[0].set(
        title="Reduccion de P99 URLLC frente al baseline",
        xlabel="Carga eMBB [paquetes/s]",
        ylabel="Mejora [%]",
    )
    axes[1].axhline(0, color="black", linewidth=1)
    axes[1].set(
        title="Cambio de throughput eMBB frente al baseline",
        xlabel="Carga eMBB [paquetes/s]",
        ylabel="Cambio [%]",
    )
    for axes in axes:
        axes.grid(alpha=0.3)
        axes.legend(fontsize=8)
    fig.tight_layout()
    comparison_path = output / "baseline_comparison.png"
    fig.savefig(comparison_path, dpi=180)
    plt.close(fig)

    generated = [first, pareto_path, comparison_path]
    paired = build_paired_validation(runs)
    if not paired.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        for axes_item, metric, title, ylabel in (
            (
                axes[0],
                "urllc_p99_delta_ms",
                "Delta pareado de P99 URLLC",
                "P99(20/80) - P99(baseline) [ms]",
            ),
            (
                axes[1],
                "embb_throughput_delta_mbps",
                "Delta pareado de throughput eMBB",
                "Throughput(20/80) - baseline [Mbps]",
            ),
        ):
            mean = paired[f"{metric}_mean"].to_numpy()
            low = paired[f"{metric}_ci95_low"].to_numpy()
            high = paired[f"{metric}_ci95_high"].to_numpy()
            axes_item.errorbar(
                paired.embb_load_pps,
                mean,
                yerr=np.vstack((mean - low, high - mean)),
                marker="o",
                capsize=4,
                linewidth=1.6,
            )
            axes_item.axhline(0, color="black", linewidth=1)
            axes_item.set(
                title=title,
                xlabel="Carga eMBB [paquetes/s]",
                ylabel=ylabel,
            )
            axes_item.grid(alpha=0.3)
        fig.tight_layout()
        paired_path = output / "paired_validation.png"
        fig.savefig(paired_path, dpi=180)
        plt.close(fig)
        generated.append(paired_path)

    qos = build_qos_sensitivity(runs)
    if not qos.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        styles = {
            "shared_mu1": {"marker": "o", "markerfacecolor": "none", "markersize": 9},
            "split_20_80": {"marker": "x", "markersize": 8},
        }
        for name, group in qos.groupby("architecture"):
            group = group.sort_values("embb_load_pps")
            axes[0].plot(
                group.embb_load_pps,
                group.urllc_p99_delta_q85_minus_q80_ms,
                label=name,
                **styles.get(name, {"marker": "o"}),
            )
            axes[1].plot(
                group.embb_load_pps,
                group.embb_throughput_delta_q85_minus_q80_mbps,
                label=name,
                **styles.get(name, {"marker": "o"}),
            )
        axes[0].set(
            title="Efecto de 5QI 85 sobre P99 del flujo corto",
            xlabel="Carga eMBB [paquetes/s]",
            ylabel="P99(85) - P99(80) [ms]",
        )
        axes[1].set(
            title="Efecto de 5QI 85 sobre throughput eMBB",
            xlabel="Carga eMBB [paquetes/s]",
            ylabel="Throughput(85) - Throughput(80) [Mbps]",
        )
        for axes_item in axes:
            axes_item.axhline(0, color="black", linewidth=1)
            axes_item.grid(alpha=0.3)
            axes_item.legend(fontsize=8)
        fig.tight_layout()
        qos_path = output / "qos_sensitivity.png"
        fig.savefig(qos_path, dpi=180)
        plt.close(fig)
        generated.append(qos_path)

    numerology = build_paired_validation(
        runs,
        baseline="split_20_80_mu1",
        candidate="split_20_80",
    )
    if not numerology.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        for axes_item, metric, title, ylabel in (
            (
                axes[0],
                "urllc_p99_delta_ms",
                "Efecto pareado de mu=2 sobre P99",
                "P99(mu2) - P99(mu1) [ms]",
            ),
            (
                axes[1],
                "embb_throughput_delta_mbps",
                "Efecto pareado de mu=2 sobre eMBB",
                "Throughput(mu2) - Throughput(mu1) [Mbps]",
            ),
        ):
            mean = numerology[f"{metric}_mean"].to_numpy()
            low = numerology[f"{metric}_ci95_low"].to_numpy()
            high = numerology[f"{metric}_ci95_high"].to_numpy()
            axes_item.errorbar(
                numerology.embb_load_pps,
                mean,
                yerr=np.vstack((mean - low, high - mean)),
                marker="o",
                capsize=4,
            )
            axes_item.axhline(0, color="black", linewidth=1)
            axes_item.set(
                title=title,
                xlabel="Carga eMBB [paquetes/s]",
                ylabel=ylabel,
            )
            axes_item.grid(alpha=0.3)
        fig.tight_layout()
        numerology_path = output / "numerology_ablation.png"
        fig.savefig(numerology_path, dpi=180)
        plt.close(fig)
        generated.append(numerology_path)

    sensitivity_config = config["sla_sensitivity"]
    sla = build_sla_sensitivity(
        comparison,
        sensitivity_config["p99_thresholds_ms"],
        sensitivity_config["delivery_thresholds"],
    )
    p99_limits = sensitivity_config["p99_thresholds_ms"]
    delivery_limits = sensitivity_config["delivery_thresholds"]
    matrix = (
        sla.pivot(
            index="max_urllc_p99_delay_ms",
            columns="min_urllc_delivery_ratio",
            values="feasible_count",
        )
        .reindex(index=p99_limits, columns=delivery_limits)
        .to_numpy()
    )
    fig, axes = plt.subplots(figsize=(8.2, 5.2))
    image = axes.imshow(matrix, aspect="auto", cmap="viridis", vmin=0)
    for row_index, p99_limit in enumerate(p99_limits):
        for column_index, delivery_limit in enumerate(delivery_limits):
            cell = sla[
                (sla.max_urllc_p99_delay_ms == p99_limit)
                & (sla.min_urllc_delivery_ratio == delivery_limit)
            ].iloc[0]
            label = str(cell["recommended_configuration"])
            axes.text(
                column_index,
                row_index,
                label,
                ha="center",
                va="center",
                color="white" if matrix[row_index, column_index] < 4 else "black",
                fontsize=8,
            )
    axes.set(
        title="Seleccion bajo umbrales SLA conservadores (IC95)",
        xlabel="Entrega URLLC minima",
        ylabel="P99 URLLC maximo [ms]",
        xticks=range(len(delivery_limits)),
        yticks=range(len(p99_limits)),
        xticklabels=[f"{value:.3f}" for value in delivery_limits],
        yticklabels=[f"{value:g}" for value in p99_limits],
    )
    colorbar = fig.colorbar(image, ax=axes)
    colorbar.set_label("Configuraciones factibles en las cuatro cargas")
    fig.tight_layout()
    sla_path = output / "sla_sensitivity.png"
    fig.savefig(sla_path, dpi=180)
    plt.close(fig)
    generated.append(sla_path)

    ue_sensitivity = build_ue_sensitivity(runs)
    if not ue_sensitivity.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        for load, group in ue_sensitivity.groupby("embb_load_pps"):
            group = group.sort_values("ue_per_gnb")
            for axes_item, metric in (
                (axes[0], "urllc_p99_delta_ms"),
                (axes[1], "embb_throughput_delta_mbps"),
            ):
                mean = group[f"{metric}_mean"].to_numpy()
                low = group[f"{metric}_ci95_low"].to_numpy()
                high = group[f"{metric}_ci95_high"].to_numpy()
                axes_item.errorbar(
                    group.ue_per_gnb,
                    mean,
                    yerr=np.vstack((mean - low, high - mean)),
                    marker="o",
                    capsize=3,
                    label=f"{int(load)} paq/s",
                )
        axes[0].set(
            title="Efecto de 20/80 sobre P99 al escalar UEs",
            xlabel="UEs por gNB",
            ylabel="P99(20/80) - P99(baseline) [ms]",
            xticks=[4, 6, 8],
        )
        axes[1].set(
            title="Efecto de 20/80 sobre throughput al escalar UEs",
            xlabel="UEs por gNB",
            ylabel="Throughput(20/80) - baseline [Mbps]",
            xticks=[4, 6, 8],
        )
        for axes_item in axes:
            axes_item.axhline(0, color="black", linewidth=1)
            axes_item.grid(alpha=0.3)
            axes_item.legend(fontsize=8)
        fig.tight_layout()
        ue_path = output / "ue_sensitivity.png"
        fig.savefig(ue_path, dpi=180)
        plt.close(fig)
        generated.append(ue_path)

    for path in generated:
        print(path)


if __name__ == "__main__":
    main()
