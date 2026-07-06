from bwp_optimizer.parser import aggregate_service, parse_delay_histograms, parse_flow_text


SAMPLE = """Flow 1 (1.0.0.2:4000 -> 7.0.0.2:1234) proto UDP
  Tx Packets: 100
  Tx Bytes:   10000
  TxOffered:  1.0 Mbps
  Rx Bytes:   9900
  Throughput: 0.99 Mbps
  Mean delay:  1.5 ms
  Mean jitter:  0.2 ms
  Rx Packets: 99
Flow 2 (1.0.0.2:4001 -> 7.0.0.3:1235) proto UDP
  Tx Packets: 200
  Tx Bytes:   20000
  TxOffered:  2.0 Mbps
  Rx Bytes:   20000
  Throughput: 2.0 Mbps
  Mean delay:  3.0 ms
  Mean jitter:  0.4 ms
  Rx Packets: 200
"""


def test_parse_and_classify_flows():
    flows = parse_flow_text(SAMPLE)
    assert [flow["service"] for flow in flows] == ["urllc", "embb"]
    assert flows[0]["delivery_ratio"] == 0.99
    assert flows[1]["throughput_mbps"] == 2.0


def test_aggregate_service():
    flows = parse_flow_text(SAMPLE)
    flows[0]["delay_bins"] = [(1.0, 95), (2.0, 4), (4.0, 1)]
    urllc = aggregate_service(flows, "urllc")
    assert urllc["rx_packets"] == 99
    assert urllc["mean_delay_ms"] == 1.5
    assert urllc["p95_delay_ms"] == 1.0
    assert urllc["p99_delay_ms"] == 2.0
    assert urllc["deadline_5ms_ratio"] == 1.0


def test_parse_delay_histogram(tmp_path):
    xml = tmp_path / "flow.xml"
    xml.write_text(
        """<FlowMonitor>
        <FlowStats><Flow flowId="1"><delayHistogram nBins="2">
        <bin index="0" start="0" width="0.0001" count="9" />
        <bin index="1" start="0.0001" width="0.0001" count="1" />
        </delayHistogram></Flow></FlowStats>
        <Ipv4FlowClassifier><Flow flowId="1" destinationPort="1234" />
        </Ipv4FlowClassifier></FlowMonitor>""",
        encoding="utf-8",
    )
    assert parse_delay_histograms(xml) == {1: [(0.1, 9), (0.2, 1)]}
