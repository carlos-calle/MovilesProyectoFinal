import pandas as pd
import pytest

from bwp_optimizer.analysis import (
    build_paired_validation,
    build_qos_sensitivity,
    build_sla_sensitivity,
    build_ue_sensitivity,
    is_pareto_efficient,
    render_report,
)


def test_pareto_front_rejects_dominated_points():
    rows = pd.DataFrame(
        [
            {"urllc_p99_mean_ms": 2.0, "embb_throughput_mean_mbps": 100.0},
            {"urllc_p99_mean_ms": 1.0, "embb_throughput_mean_mbps": 100.0},
            {"urllc_p99_mean_ms": 1.5, "embb_throughput_mean_mbps": 110.0},
        ]
    )
    assert is_pareto_efficient(rows).tolist() == [False, True, True]


def test_qos_sensitivity_matches_q85_with_its_q80_twin():
    rows = []
    for configuration, five_qi, p99, throughput in (
        ("shared_mu1", 80, 2.0, 100.0),
        ("shared_mu1_q85", 85, 1.8, 99.5),
    ):
        rows.extend(
            [
                {
                    "configuration": configuration,
                    "embb_load_pps": 4000,
                    "service": "urllc",
                    "run": 1,
                    "urllc_five_qi": five_qi,
                    "p99_delay_ms": p99,
                    "delivery_ratio": 0.999,
                    "throughput_mbps": 10.0,
                },
                {
                    "configuration": configuration,
                    "embb_load_pps": 4000,
                    "service": "embb",
                    "run": 1,
                    "urllc_five_qi": five_qi,
                    "p99_delay_ms": 3.0,
                    "delivery_ratio": 0.998,
                    "throughput_mbps": throughput,
                },
            ]
        )

    result = build_qos_sensitivity(pd.DataFrame(rows)).iloc[0]
    assert result["architecture"] == "shared_mu1"
    assert result["urllc_p99_delta_q85_minus_q80_ms"] == pytest.approx(-0.2)
    assert result["embb_throughput_delta_q85_minus_q80_mbps"] == pytest.approx(-0.5)


def test_paired_validation_matches_equal_run_numbers():
    rows = []
    for run, baseline_p99, candidate_p99 in ((1, 2.0, 1.0), (2, 2.0, 1.5)):
        for configuration, p99, throughput in (
            ("shared_mu1", baseline_p99, 100.0),
            ("split_20_80", candidate_p99, 101.0),
        ):
            rows.extend(
                [
                    {
                        "configuration": configuration,
                        "embb_load_pps": 4000,
                        "service": "urllc",
                        "run": run,
                        "p99_delay_ms": p99,
                        "delivery_ratio": 0.999,
                        "throughput_mbps": 10.0,
                    },
                    {
                        "configuration": configuration,
                        "embb_load_pps": 4000,
                        "service": "embb",
                        "run": run,
                        "p99_delay_ms": 3.0,
                        "delivery_ratio": 0.998,
                        "throughput_mbps": throughput,
                    },
                ]
            )
    result = build_paired_validation(pd.DataFrame(rows)).iloc[0]
    assert result["samples"] == 2
    assert result["urllc_p99_delta_ms_mean"] == pytest.approx(-0.75)
    assert result["embb_throughput_delta_mbps_mean"] == pytest.approx(1.0)


def test_sla_sensitivity_requires_compliance_in_every_load():
    rows = []
    for load, baseline_p99, candidate_p99 in (
        (4000, 2.0, 1.4),
        (8000, 2.1, 1.6),
    ):
        rows.extend(
            [
                {
                    "configuration": "shared_mu1",
                    "embb_load_pps": load,
                    "urllc_p99_ci95_high_ms": baseline_p99,
                    "urllc_delivery_ci95_low": 0.997,
                    "embb_throughput_mean_mbps": 100.0,
                    "urllc_p99_mean_ms": baseline_p99,
                    "urllc_share_percent": 100,
                    "pareto_efficient": False,
                },
                {
                    "configuration": "split_20_80",
                    "embb_load_pps": load,
                    "urllc_p99_ci95_high_ms": candidate_p99,
                    "urllc_delivery_ci95_low": 0.999,
                    "embb_throughput_mean_mbps": 99.0,
                    "urllc_p99_mean_ms": candidate_p99,
                    "urllc_share_percent": 20,
                    "pareto_efficient": True,
                },
            ]
        )
    sensitivity = build_sla_sensitivity(
        pd.DataFrame(rows),
        p99_thresholds_ms=[1.5, 2.5],
        delivery_thresholds=[0.998],
    )
    strict, relaxed = sensitivity.itertuples(index=False)
    assert strict.feasible_count == 0
    assert strict.recommended_configuration == "ninguna"
    assert relaxed.feasible_count == 1
    assert relaxed.recommended_configuration == "split_20_80"


def test_ue_sensitivity_uses_three_matching_runs():
    rows = []
    for run in (1, 2, 3, 4):
        for configuration, p99, throughput in (
            ("shared_mu1_ue4", 2.0, 100.0),
            ("split_20_80_ue4", 1.0, 101.0),
        ):
            for service in ("urllc", "embb"):
                rows.append(
                    {
                        "configuration": configuration,
                        "embb_load_pps": 4000,
                        "service": service,
                        "run": run,
                        "p99_delay_ms": p99,
                        "delivery_ratio": 0.999,
                        "throughput_mbps": throughput,
                    }
                )
    result = build_ue_sensitivity(pd.DataFrame(rows)).iloc[0]
    assert result["ue_per_gnb"] == 4
    assert result["samples"] == 3
    assert result["urllc_p99_delta_ms_mean"] == pytest.approx(-1.0)


def test_report_keeps_sla_table_outside_ue_section():
    comparison = pd.DataFrame(
        [
            {
                "configuration": "shared_mu1",
                "mode": "shared",
                "urllc_share_percent": 100,
                "embb_load_pps": 4000,
                "samples": 3,
                "urllc_p99_mean_ms": 2.0,
                "urllc_p99_ci95_low_ms": 2.0,
                "urllc_p99_ci95_high_ms": 2.0,
                "urllc_delivery_mean": 0.998,
                "urllc_delivery_ci95_low": 0.997,
                "urllc_delivery_ci95_high": 0.999,
                "embb_throughput_mean_mbps": 100.0,
                "embb_throughput_ci95_low_mbps": 99.0,
                "embb_throughput_ci95_high_mbps": 101.0,
                "embb_delivery_mean": 0.998,
                "embb_p99_mean_ms": 2.0,
                "embb_throughput_delta_vs_baseline_mbps": 0.0,
                "urllc_p99_reduction_vs_baseline_percent": 0.0,
                "urllc_sla_conservative_ci95": True,
                "pareto_efficient": False,
            },
            {
                "configuration": "split_20_80",
                "mode": "split",
                "urllc_share_percent": 20,
                "embb_load_pps": 4000,
                "samples": 3,
                "urllc_p99_mean_ms": 1.3,
                "urllc_p99_ci95_low_ms": 1.0,
                "urllc_p99_ci95_high_ms": 1.6,
                "urllc_delivery_mean": 0.999,
                "urllc_delivery_ci95_low": 0.998,
                "urllc_delivery_ci95_high": 1.0,
                "embb_throughput_mean_mbps": 100.0,
                "embb_throughput_ci95_low_mbps": 99.0,
                "embb_throughput_ci95_high_mbps": 101.0,
                "embb_delivery_mean": 0.998,
                "embb_p99_mean_ms": 2.0,
                "embb_throughput_delta_vs_baseline_mbps": 0.0,
                "urllc_p99_reduction_vs_baseline_percent": 35.0,
                "urllc_sla_conservative_ci95": True,
                "pareto_efficient": True,
            },
        ]
    )
    sla_sensitivity = pd.DataFrame(
        [
            {
                "max_urllc_p99_delay_ms": 2.0,
                "min_urllc_delivery_ratio": 0.998,
                "feasible_configurations": "split_20_80",
                "feasible_count": 1,
                "recommended_configuration": "split_20_80",
                "split_20_80_feasible": True,
            }
        ]
    )
    ue_sensitivity = pd.DataFrame(
        [
            {
                "ue_per_gnb": 4,
                "embb_load_pps": 4000,
                "samples": 3,
                "urllc_p99_delta_ms_mean": -0.6,
                "urllc_p99_delta_ms_ci95_low": -1.0,
                "urllc_p99_delta_ms_ci95_high": 0.2,
                "embb_throughput_delta_mbps_mean": 0.0,
                "embb_throughput_delta_mbps_ci95_low": 0.0,
                "embb_throughput_delta_mbps_ci95_high": 0.0,
            }
        ]
    )

    report = render_report(
        comparison,
        {"max_urllc_p99_delay_ms": 5.0, "min_urllc_delivery_ratio": 0.99},
        sla_sensitivity=sla_sensitivity,
        ue_sensitivity=ue_sensitivity,
    )

    sla_row = report.index("| split_20_80 | 1.600 | 0.99800 |")
    ue_heading = report.index("## Sensibilidad al numero de UEs")
    assert sla_row < ue_heading
