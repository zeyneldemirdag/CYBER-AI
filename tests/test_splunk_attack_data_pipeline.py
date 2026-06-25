import hashlib
import json
from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from dataset_adapters.splunk_xml_event_adapter import SplunkXmlEventAdapter
from gnn.windows_process_graph import expand_windows_process_graph
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs


SYSMON_EVENT = """<Event xmlns='http://schemas.microsoft.com/win/2004/08/events/event'><System><Provider Name='Microsoft-Windows-Sysmon'/><EventID>1</EventID><TimeCreated SystemTime='2026-06-20T00:00:00Z'/><EventRecordID>1</EventRecordID><Channel>Microsoft-Windows-Sysmon/Operational</Channel><Computer>lab-host</Computer></System><EventData><Data Name='UtcTime'>2026-06-20 00:00:00.000</Data><Data Name='ProcessGuid'>{process-guid}</Data><Data Name='Image'>C:\\Windows\\System32\\cmd.exe</Data><Data Name='ParentProcessGuid'>{parent-guid}</Data><Data Name='ParentImage'>C:\\Windows\\explorer.exe</Data><Data Name='User'>LAB\\analyst</Data><Data Name='CommandLine'>cmd.exe /c whoami</Data></EventData></Event>"""

MULTILINE_SECURITY_EVENT = """<Event xmlns='http://schemas.microsoft.com/win/2004/08/events/event'><System><Provider Name='Microsoft-Windows-Security-Auditing'/><EventID>4672</EventID><TimeCreated SystemTime='2026-06-20T00:00:00.123456700Z'/><EventRecordID>2</EventRecordID><Channel>Security</Channel><Computer>lab-host</Computer></System><EventData><Data Name='SubjectUserName'>analyst</Data><Data Name='PrivilegeList'>SeBackupPrivilege
SeRestorePrivilege
SeDebugPrivilege</Data></EventData></Event>"""


def test_splunk_xml_adapter_preserves_scenario_scope_without_event_attack_label(tmp_path: Path):
    source = tmp_path / "sysmon.log"
    source.write_text(SYSMON_EVENT + "\n", encoding="utf-8")
    adapter = SplunkXmlEventAdapter("scenario:test", "T1082", "windows_sysmon")

    transformed = adapter.transform(adapter.load(source))
    row = transformed.iloc[0]

    assert row["event_type"] == "process_create"
    assert row["process_name"] == "cmd.exe"
    assert row["label"] == "unknown"
    assert row["attack_type"] == "unknown"
    assert row["scenario_mitre_technique"] == "T1082"
    assert row["scenario_label_scope"] == "scenario_level_only"
    assert adapter.parse_warning_count == 0


def test_splunk_xml_adapter_reassembles_multiline_event_records(tmp_path: Path):
    source = tmp_path / "security.log"
    source.write_text(MULTILINE_SECURITY_EVENT + "\n" + SYSMON_EVENT + "\n", encoding="utf-8")
    adapter = SplunkXmlEventAdapter("scenario:test", "T1135", "windows_security")

    raw = adapter.load(source)

    assert len(raw) == 2
    assert raw.iloc[0]["event_data"]["PrivilegeList"].splitlines() == [
        "SeBackupPrivilege",
        "SeRestorePrivilege",
        "SeDebugPrivilege",
    ]
    assert adapter.parse_warning_count == 0


def test_process_graph_adds_process_binary_parent_and_host_relationships(tmp_path: Path):
    source = tmp_path / "sysmon.log"
    source.write_text(SYSMON_EVENT + "\n", encoding="utf-8")
    adapter = SplunkXmlEventAdapter("scenario:test", "T1082", "windows_sysmon")
    adapted = adapter.transform(adapter.load(source))
    adapted_path = tmp_path / "adapted.csv"
    clean_path = tmp_path / "clean.csv"
    graph_dir = tmp_path / "graph"
    adapted.to_csv(adapted_path, index=False)
    preprocess_logs(adapted_path, clean_path)
    build_graph_tables(clean_path, graph_dir)

    nodes, edges = expand_windows_process_graph(clean_path, graph_dir)

    assert {"Process", "Binary"}.issubset(set(nodes["node_type"]))
    assert {"BINARY_INSTANCE", "PARENT_OF", "PROCESS_ON_HOST", "USER_STARTED_PROCESS"}.issubset(set(edges["edge_type"]))


def test_preprocessing_accepts_mixed_sysmon_and_security_timestamp_formats(tmp_path: Path):
    adapter = SplunkXmlEventAdapter("scenario:test", "T1135", "windows_security")
    raw = adapter.load(PROJECT_ROOT / "data" / "raw" / "splunk_attack_data" / "t1135_rapid_auth_multiple_hosts_security.log")
    if raw.empty:
        pytest.skip("Optional mixed Windows telemetry is not downloaded")
    adapted = adapter.transform(raw).head(20)
    adapted.loc[adapted.index[0], "timestamp"] = "2023-03-23T19:21:40.155578200Z"
    adapted.loc[adapted.index[1], "timestamp"] = "2023-03-23 19:21:39.719"
    adapted_path = tmp_path / "adapted.csv"
    clean_path = tmp_path / "clean.csv"
    adapted.to_csv(adapted_path, index=False)

    clean = preprocess_logs(adapted_path, clean_path)

    assert len(clean) == len(adapted)
    assert clean["timestamp"].notna().all()
    assert clean["timestamp"].is_monotonic_increasing


def test_downloaded_splunk_manifest_files_match_official_hashes():
    root = PROJECT_ROOT / "data" / "raw" / "splunk_attack_data"
    manifest = json.loads((root / "dataset_manifest.json").read_text(encoding="utf-8"))
    if not all((root / record["name"]).exists() for record in manifest["files"]):
        pytest.skip("Optional Splunk Attack Data log files are not downloaded")

    for record in manifest["files"]:
        path = root / record["name"]
        assert path.exists()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
