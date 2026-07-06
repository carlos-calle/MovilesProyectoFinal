"""Parser de la salida de FlowMonitor producida por el escenario."""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


FLOW_RE = re.compile(r"Flow\s+(?P<flow_id>\d+)\s+\(.*?->\s+[^:]+:(?P<port>\d+)\)")


def _number(block: str, label: str, default: float = 0.0) -> float:
    match = re.search(rf"^\s*{re.escape(label)}:\s+([0-9.eE+-]+)", block, re.MULTILINE)
    return float(match.group(1)) if match else default


def parse_flow_text(text: str) -> list[dict[str, Any]]:
    flows: list[dict[str, Any]] = []
    blocks = re.findall(r"Flow\s+\d+.*?(?=\nFlow\s+\d+|\Z)", text, re.DOTALL)
    for block in blocks:
        header = FLOW_RE.search(block)
        if not header:
            continue
        port = int(header.group("port"))
        if port not in (1234, 1235):
            continue
        tx_packets = int(_number(block, "Tx Packets"))
        rx_packets = int(_number(block, "Rx Packets"))
        flows.append(
            {
                "flow_id": int(header.group("flow_id")),
                "service": "urllc" if port == 1234 else "embb",
                "destination_port": port,
                "tx_packets": tx_packets,
                "rx_packets": rx_packets,
                "lost_packets": max(0, tx_packets - rx_packets),
                "delivery_ratio": rx_packets / tx_packets if tx_packets else 0.0,
                "throughput_mbps": _number(block, "Throughput"),
                "mean_delay_ms": _number(block, "Mean delay"),
                "mean_jitter_ms": _number(block, "Mean jitter"),
            }
        )
    if not flows:
        raise ValueError("No se encontraron flujos URLLC/eMBB en la salida")
    return flows


def _quantile(bins: list[tuple[float, int]], q: float) -> float:
    total = sum(count for _, count in bins)
    if not total:
        return 0.0
    target = math.ceil(q * total)
    cumulative = 0
    for upper_ms, count in sorted(bins):
        cumulative += count
        if cumulative >= target:
            return upper_ms
    return max(upper for upper, _ in bins)


def parse_delay_histograms(path: Path) -> dict[int, list[tuple[float, int]]]:
    root = ET.parse(path).getroot()
    relevant_ids = {
        int(flow.attrib["flowId"])
        for flow in root.findall(".//Ipv4FlowClassifier/Flow")
        if int(flow.attrib.get("destinationPort", 0)) in (1234, 1235)
    }
    histograms: dict[int, list[tuple[float, int]]] = {}
    for flow in root.findall("./FlowStats/Flow"):
        flow_id = int(flow.attrib["flowId"])
        if flow_id not in relevant_ids:
            continue
        bins = []
        histogram = flow.find("delayHistogram")
        if histogram is not None:
            for item in histogram.findall("bin"):
                upper_ms = (float(item.attrib["start"]) + float(item.attrib["width"])) * 1000
                bins.append((upper_ms, int(item.attrib["count"])))
        histograms[flow_id] = bins
    return histograms


def parse_flow_file(path: Path, xml_path: Path | None = None) -> list[dict[str, Any]]:
    flows = parse_flow_text(path.read_text(encoding="utf-8"))
    if xml_path is not None:
        histograms = parse_delay_histograms(xml_path)
        for flow in flows:
            flow["delay_bins"] = histograms.get(flow["flow_id"], [])
    return flows


def aggregate_service(flows: list[dict[str, Any]], service: str) -> dict[str, Any]:
    selected = [flow for flow in flows if flow["service"] == service]
    if not selected:
        raise ValueError(f"No hay flujos para {service}")
    tx = sum(flow["tx_packets"] for flow in selected)
    rx = sum(flow["rx_packets"] for flow in selected)
    weights = [max(1, flow["rx_packets"]) for flow in selected]
    total_weight = sum(weights)
    delay_bins = [item for flow in selected for item in flow.get("delay_bins", [])]
    delay_samples = sum(count for _, count in delay_bins)
    deadline_samples = sum(count for upper, count in delay_bins if upper <= 5.0)
    return {
        "service": service,
        "flow_count": len(selected),
        "tx_packets": tx,
        "rx_packets": rx,
        "lost_packets": max(0, tx - rx),
        "delivery_ratio": rx / tx if tx else 0.0,
        "throughput_mbps": sum(flow["throughput_mbps"] for flow in selected),
        "mean_delay_ms": sum(
            flow["mean_delay_ms"] * weight for flow, weight in zip(selected, weights)
        )
        / total_weight,
        "mean_jitter_ms": sum(
            flow["mean_jitter_ms"] * weight for flow, weight in zip(selected, weights)
        )
        / total_weight,
        "p95_delay_ms": _quantile(delay_bins, 0.95),
        "p99_delay_ms": _quantile(delay_bins, 0.99),
        "p999_delay_ms": _quantile(delay_bins, 0.999),
        "deadline_5ms_ratio": deadline_samples / delay_samples if delay_samples else 0.0,
    }
