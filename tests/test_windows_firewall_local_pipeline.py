import json
from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from dataset_adapters.windows_firewall_adapter import (
    WindowsFirewallManagementAdapter,
    WindowsFirewallPacketLogAdapter,
)
from anomaly.windows_firewall_context_calibration import calibrate_windows_firewall_packets


def test_management_adapter_anonymizes_private_identifiers(tmp_path: Path):
    raw = tmp_path / "management.json"
    raw.write_text(
        json.dumps(
            [
                {
                    "timestamp": "2026-06-20T00:00:00+03:00",
                    "event_id": 2097,
                    "record_id": 1,
                    "computer": "PRIVATE-PC",
                    "system_user_id": "S-1-5-19",
                    "event_data": {
                        "RuleId": "private-rule-id",
                        "RuleName": "Private Rule Name",
                        "ModifyingUser": "S-1-5-21-private",
                        "ModifyingApplication": "C:\\Windows\\System32\\svchost.exe",
                    },
                }
            ]
        ),
        encoding="utf-8",
    )

    adapter = WindowsFirewallManagementAdapter()
    transformed = adapter.transform(adapter.load(raw))
    row = transformed.iloc[0]

    assert row["event_type"] == "firewall_rule_added"
    assert row["action"] == "rule_added"
    assert row["label"] == "unknown"
    assert row["host"].startswith("host:") and "PRIVATE-PC" not in row["host"]
    assert row["user"].startswith("sid:") and "private" not in row["user"]
    assert row["rule_id"].startswith("rule:") and "private-rule-id" not in row["rule_id"]
    assert row["modifying_application_name"] == "svchost.exe"


def test_packet_adapter_preserves_drop_without_confirming_attack(tmp_path: Path):
    raw = tmp_path / "pfirewall.log"
    raw.write_text(
        "#Version: 1.5\n"
        "#Fields: date time action protocol src-ip dst-ip src-port dst-port size tcpflags tcpsyn tcpack tcpwin icmptype icmpcode info path\n"
        "2026-06-20 00:10:00 DROP TCP 203.0.113.8 192.0.2.5 51515 445 60 S 1 0 8192 - - - RECEIVE\n",
        encoding="utf-8",
    )

    adapter = WindowsFirewallPacketLogAdapter()
    transformed = adapter.transform(adapter.load(raw))
    row = transformed.iloc[0]

    assert row["action"] == "block"
    assert row["label"] == "unknown"
    assert row["attack_type"] == "firewall_drop"
    assert row["src_ip"] == "203.0.113.8"
    assert row["dst_port"] == "445"


def test_packet_adapter_handles_header_only_log(tmp_path: Path):
    raw = tmp_path / "pfirewall.log"
    raw.write_text(
        "#Version: 1.5\n"
        "#Fields: date time action protocol src-ip dst-ip src-port dst-port size tcpflags tcpsyn tcpack tcpwin icmptype icmpcode info path\n",
        encoding="utf-8",
    )

    adapter = WindowsFirewallPacketLogAdapter()
    loaded = adapter.load(raw)

    assert loaded.empty


def test_packet_adapter_preserves_repeated_packet_rows(tmp_path: Path):
    raw = tmp_path / "pfirewall.log"
    raw.write_text(
        "#Fields: date time action protocol src-ip dst-ip src-port dst-port size tcpflags tcpsyn tcpack tcpwin icmptype icmpcode info path pid\n"
        "2026-06-20 00:10:00 DROP UDP 192.168.1.1 239.255.255.250 41351 1900 323 - - - - - - - RECEIVE 780\n"
        "2026-06-20 00:10:00 DROP UDP 192.168.1.1 239.255.255.250 41351 1900 323 - - - - - - - RECEIVE 780\n",
        encoding="utf-8",
    )

    adapter = WindowsFirewallPacketLogAdapter()
    transformed = adapter.transform(adapter.load(raw))

    assert len(transformed) == 2
    assert transformed["raw_event_index"].tolist() == [1, 2]


def test_ssdp_drop_burst_is_contextually_reduced_without_attack_claim():
    frame = pd.DataFrame(
        [
            {
                "source_log_id": "log:1",
                "timestamp": "2026-06-20T00:10:00",
                "src_ip": "192.168.1.1",
                "dst_ip": "239.255.255.250",
                "protocol": "UDP",
                "src_port": "41351",
                "dst_port": "1900",
                "anomaly_score": 82.0,
                "anomaly_level": "critical",
            }
        ]
    )

    calibrated = calibrate_windows_firewall_packets(frame)
    row = calibrated.iloc[0]

    assert row["packet_context"] == "routine_ssdp_multicast_drop"
    assert row["calibrated_score"] == 42.0
    assert row["review_priority"] == "deprioritized_network_noise"
    assert "not confirmed" in row["decision_note"].lower()
