from pathlib import Path

from bwp_optimizer.run_campaign import build_command, summarize


def test_command_and_summary_keep_qos_profile():
    simulation = {
        "duration_ms": 100,
        "ue_per_gnb": 2,
        "center_frequency_ghz": 3.5,
        "total_bandwidth_mhz": 100,
        "tx_power_dbm": 35,
        "urllc_packet_bytes": 100,
        "embb_packet_bytes": 1252,
        "urllc_packets_per_second": 500,
    }
    configuration = {
        "name": "split_20_80_q85",
        "mode": "split",
        "urllc_share_percent": 20,
        "urllc_numerology": 2,
        "embb_numerology": 1,
        "urllc_five_qi": 85,
    }
    command = build_command(simulation, configuration, 4000, 1, Path("results/test"))
    assert "--urllcFiveQi=85" in command

    metric = {
        "configuration": configuration["name"],
        "study": "qos_sensitivity",
        "mode": "split",
        "urllc_share_percent": 20,
        "urllc_five_qi": 85,
        "ue_per_gnb": 2,
        "embb_load_pps": 4000,
        "service": "urllc",
        "throughput_mbps": 10,
        "mean_delay_ms": 1,
        "mean_jitter_ms": 0.1,
        "delivery_ratio": 0.999,
        "p95_delay_ms": 1,
        "p99_delay_ms": 2,
        "p999_delay_ms": 3,
        "deadline_5ms_ratio": 1,
    }
    summary = summarize([metric])[0]
    assert summary["study"] == "qos_sensitivity"
    assert summary["urllc_five_qi"] == 85
