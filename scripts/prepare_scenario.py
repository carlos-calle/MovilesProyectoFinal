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
    text = replace_checked(
        text,
        "    uint32_t lambdaBe = 10000;",
        "    uint32_t lambdaBe = 10000;\n"
        "    uint16_t urllcFiveQi = 80;",
        1,
    )
    text = replace_checked(
        text,
        '    cmd.AddValue("simTime", "Simulation time", simTime);',
        '    cmd.AddValue("urllcFiveQi",\n'
        '                 "5QI for short-packet traffic (80 or 85)",\n'
        "                 urllcFiveQi);\n"
        '    cmd.AddValue("simTime", "Simulation time", simTime);',
        1,
    )
    text = replace_checked(
        text,
        "    NS_ABORT_IF(centralFrequencyBand2 < 0.5e9 && centralFrequencyBand2 > 100e9);",
        "    NS_ABORT_IF(centralFrequencyBand2 < 0.5e9 && centralFrequencyBand2 > 100e9);\n"
        "    NS_ABORT_MSG_IF(urllcFiveQi != 80 && urllcFiveQi != 85,\n"
        '                    "urllcFiveQi must be 80 (Non-GBR proxy) or 85 (Delay-Critical GBR)");',
        1,
    )
    text = replace_checked(
        text,
        '    nrHelper->SetGnbBwpManagerAlgorithmAttribute("NGBR_LOW_LAT_EMBB",\n'
        "                                                 UintegerValue(bwpIdForLowLat));",
        '    nrHelper->SetGnbBwpManagerAlgorithmAttribute("NGBR_LOW_LAT_EMBB",\n'
        "                                                 UintegerValue(bwpIdForLowLat));\n"
        '    nrHelper->SetGnbBwpManagerAlgorithmAttribute("DGBR_ELECTRICITY",\n'
        "                                                 UintegerValue(bwpIdForLowLat));",
        1,
    )
    text = replace_checked(
        text,
        '    nrHelper->SetUeBwpManagerAlgorithmAttribute("NGBR_LOW_LAT_EMBB", UintegerValue(bwpIdForLowLat));',
        '    nrHelper->SetUeBwpManagerAlgorithmAttribute("NGBR_LOW_LAT_EMBB", UintegerValue(bwpIdForLowLat));\n'
        '    nrHelper->SetUeBwpManagerAlgorithmAttribute("DGBR_ELECTRICITY",\n'
        "                                                UintegerValue(bwpIdForLowLat));",
        1,
    )
    text = replace_checked(
        text,
        "    // The bearer that will carry low latency traffic\n"
        "    NrQosFlow lowLatFlow(NrQosFlow::NGBR_LOW_LAT_EMBB);",
        "    // The QoS profile is selectable to isolate the effect of standardized 5QI 85.\n"
        "    NrGbrQosInformation urllcGbrInfo;\n"
        "    // FlowMonitor accounts for the 20-byte IPv4 and 8-byte UDP headers.\n"
        "    constexpr uint32_t ipv4UdpHeaderBytes = 28;\n"
        "    const uint64_t urllcBitrate = static_cast<uint64_t>(lambdaULL) *\n"
        "                                  (udpPacketSizeULL + ipv4UdpHeaderBytes) * 8;\n"
        "    urllcGbrInfo.gbrDl = urllcBitrate;\n"
        "    urllcGbrInfo.mbrDl = urllcBitrate;\n"
        "    NrQosFlow lowLatFlow =\n"
        "        urllcFiveQi == 85\n"
        "            ? NrQosFlow(NrQosFlow::DGBR_ELECTRICITY, urllcGbrInfo)\n"
        "            : NrQosFlow(NrQosFlow::NGBR_LOW_LAT_EMBB);",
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
        "// Project changes: eMBB bearer, selectable 5QI 80/85, and XML histograms.\n\n"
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
