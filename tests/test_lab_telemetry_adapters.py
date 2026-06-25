import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_sprint21_lab_telemetry as lab_runner
from dataset_adapters import LinuxAuthLogAdapter, NginxAccessLogAdapter, WindowsSecurityEventAdapter
from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA


def test_nginx_access_adapter_outputs_standard_schema():
    adapter = NginxAccessLogAdapter()
    raw = adapter.load(PROJECT_ROOT / "data" / "raw" / "lab" / "nginx_access_sample.log")
    adapted = adapter.transform(raw)

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert "attack" in set(adapted["label"])
    assert "sensitive_file_probe" in set(adapted["attack_type"])


def test_linux_auth_adapter_outputs_login_and_failed_login_events():
    adapter = LinuxAuthLogAdapter()
    raw = adapter.load(PROJECT_ROOT / "data" / "raw" / "lab" / "linux_auth_sample.log")
    adapted = adapter.transform(raw)

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert "failed_login" in set(adapted["event_type"])
    assert "login" in set(adapted["event_type"])
    assert "ssh_bruteforce_attempt" in set(adapted["attack_type"])


def test_windows_security_adapter_outputs_standard_schema():
    adapter = WindowsSecurityEventAdapter()
    raw = adapter.load(PROJECT_ROOT / "data" / "raw" / "lab" / "windows_security_sample.csv")
    adapted = adapter.transform(raw)

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert "failed_login" in set(adapted["event_type"])
    assert "windows_failed_logon" in set(adapted["attack_type"])


def test_lab_telemetry_pipeline_creates_outputs(tmp_path, monkeypatch):
    adapted_output = tmp_path / "adapted_lab_logs.csv"
    clean_output = tmp_path / "lab_clean_logs.csv"
    graph_dir = tmp_path / "graph" / "lab"
    temporal_output = graph_dir / "temporal_edges.csv"
    report_dir = tmp_path / "reports" / "lab_telemetry"

    monkeypatch.setattr(lab_runner, "ADAPTED_OUTPUT", adapted_output)
    monkeypatch.setattr(lab_runner, "CLEAN_OUTPUT", clean_output)
    monkeypatch.setattr(lab_runner, "GRAPH_DIR", graph_dir)
    monkeypatch.setattr(lab_runner, "TEMPORAL_OUTPUT", temporal_output)
    monkeypatch.setattr(lab_runner, "REPORT_DIR", report_dir)
    monkeypatch.setattr(lab_runner, "SUMMARY_OUTPUT", report_dir / "lab_pipeline_summary.json")

    summary = lab_runner.run_lab_telemetry_pipeline()

    assert summary["adapted_rows"] == 28
    assert summary["clean_rows"] == 28
    assert summary["temporal_edges"] > 0
    assert adapted_output.exists()
    assert clean_output.exists()
    assert (graph_dir / "node_table.csv").exists()
    assert (graph_dir / "edge_table.csv").exists()
    assert temporal_output.exists()

    saved_summary = json.loads((report_dir / "lab_pipeline_summary.json").read_text(encoding="utf-8"))
    temporal = pd.read_csv(temporal_output)
    assert saved_summary["label_distribution"]["attack"] > 0
    assert temporal["window_id"].notna().all()
