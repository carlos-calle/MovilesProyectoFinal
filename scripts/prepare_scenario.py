#!/usr/bin/env python3
"""Genera el escenario del proyecto desde un ejemplo oficial de 5G-LENA."""

from __future__ import annotations

import argparse
from pathlib import Path


def replace_checked(text: str, old: str, new: str, expected: int) -> str:
    count = text.count(old)
    if count != expected:
        raise RuntimeError(
            f"La API upstream cambio: se esperaban {expected} ocurrencias de {old!r}, hay {count}"
        )
    return text.replace(old, new)


def prepare(ns3_dir: Path) -> Path:
    source = ns3_dir / "contrib/nr/examples/cttc-nr-demo.cc"
    target = ns3_dir / "scratch/urllc-embb-bwp.cc"
    if not source.exists():
        raise FileNotFoundError(f"No existe el ejemplo oficial: {source}")

    text = source.read_text(encoding="utf-8")
    text = replace_checked(
        text,
        '"GBR_CONV_VOICE", UintegerValue(bwpIdForVoice)',
        '"NGBR_VIDEO_TCP_PREMIUM", UintegerValue(bwpIdForVoice)',
        2,
    )
    text = replace_checked(
        text,
        "NrQosFlow voiceFlow(NrQosFlow::GBR_CONV_VOICE);",
        "NrQosFlow voiceFlow(NrQosFlow::NGBR_VIDEO_TCP_PREMIUM);",
        1,
    )
    text = text.replace(
        'NS_LOG_COMPONENT_DEFINE("CttcNrDemo");',
        'NS_LOG_COMPONENT_DEFINE("UrllcEmbbBwpExperiment");',
        1,
    )
    text = replace_checked(
        text,
        'monitor->SetAttribute("DelayBinWidth", DoubleValue(0.001));',
        'monitor->SetAttribute("DelayBinWidth", DoubleValue(0.0001));',
        1,
    )
    text = replace_checked(
        text,
        "monitor->CheckForLostPackets();",
        "monitor->CheckForLostPackets();\n"
        '    monitor->SerializeToXmlFile(outputDir + "/" + simTag + ".xml", true, false);',
        1,
    )
    provenance = (
        "// GENERATED FILE - do not edit directly.\n"
        "// Base: official 5G-LENA cttc-nr-demo.cc (GPL-2.0-only).\n"
        "// Project change: second flow uses the non-GBR eMBB video bearer.\n\n"
    )
    generated = provenance + text
    if not target.exists() or target.read_text(encoding="utf-8") != generated:
        target.write_text(generated, encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ns3-dir", type=Path, required=True)
    args = parser.parse_args()
    print(prepare(args.ns3_dir.resolve()))


if __name__ == "__main__":
    main()
