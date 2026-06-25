from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from pilot_intake.anonymizer import anonymize_file
from pilot_intake.pilot_demo_runner import run_sample_pilot_demo
from pilot_intake.sample_pilot_generator import SAMPLE_FILES, generate_sample_pilot_pack
from pilot_intake.schema_detector import detect_schema


def test_sample_pilot_generator_creates_expected_files(tmp_path: Path) -> None:
    raw = tmp_path / "sample_pack"

    result = generate_sample_pilot_pack(raw, regenerate=True)

    assert result["sample_files_generated"] == len(SAMPLE_FILES)
    for file_name in SAMPLE_FILES:
        assert (raw / file_name).exists()
    assert (raw / "sample_pack_manifest.json").exists()


def test_sample_pack_contains_no_obvious_secret_values(tmp_path: Path) -> None:
    raw = tmp_path / "sample_pack"
    generate_sample_pilot_pack(raw, regenerate=True)

    combined = "\n".join(path.read_text(encoding="utf-8") for path in raw.iterdir() if path.is_file()).lower()

    forbidden = ["private key", "api_key=", "secret=", "token=", "bearer ", "akia"]
    assert not any(marker in combined for marker in forbidden)


def test_schema_detector_identifies_cloudflare_wazuh_and_splunk_samples(tmp_path: Path) -> None:
    raw = tmp_path / "sample_pack"
    generate_sample_pilot_pack(raw, regenerate=True)

    assert detect_schema(raw / "cloudflare_firewall_sample.json")["detected_source_type"] == "cloudflare_firewall"
    assert detect_schema(raw / "wazuh_alerts_sample.json")["detected_source_type"] == "wazuh_alerts"
    assert detect_schema(raw / "splunk_export_sample.csv")["detected_source_type"] == "splunk_export"


def test_anonymizer_anonymizes_repeated_ip_consistently(tmp_path: Path) -> None:
    source = tmp_path / "events.csv"
    pd.DataFrame(
        {
            "timestamp": ["2026-06-14T10:00:00", "2026-06-14T10:01:00"],
            "src_ip": ["203.0.113.10", "203.0.113.10"],
            "dst_ip": ["10.10.0.5", "10.10.0.5"],
        }
    ).to_csv(source, index=False)

    anonymize_file(source, tmp_path / "events_anonymized.csv", "generic_firewall")
    anonymized = pd.read_csv(tmp_path / "events_anonymized.csv")

    assert anonymized["src_ip"].nunique() == 1
    assert "203.0.113.10" not in anonymized.to_json()


def test_sample_demo_runner_creates_summary_graph_outputs_and_caution_report(tmp_path: Path) -> None:
    raw = tmp_path / "data" / "pilot" / "raw" / "sample_pack"
    anonymized = tmp_path / "data" / "pilot" / "anonymized" / "sample_pack"
    processed = tmp_path / "data" / "pilot" / "processed" / "sample_pack"
    graph = tmp_path / "data" / "pilot" / "graph" / "sample_pack"
    report = tmp_path / "reports" / "pilot_sample_e2e"

    summary = run_sample_pilot_demo(raw, report, anonymized, processed, graph, regenerate=True, run_shadow=True)

    assert (report / "sample_pilot_e2e_summary.json").exists()
    assert (report / "sample_shadow_pipeline_summary.json").exists()
    assert summary["shadow_pipeline_status"] in {"completed", "skipped"}
    assert (graph / "node_table.csv").exists()
    assert (graph / "edge_table.csv").exists()
    assert (graph / "temporal_edges.csv").exists()

    report_text = (report / "sample_pilot_e2e_report.md").read_text(encoding="utf-8").lower()
    assert "no production detection" in report_text
    assert "no confirmed compromise" in report_text
    assert "no automated response" in report_text


def test_sample_demo_runner_reports_unsupported_without_failure(tmp_path: Path) -> None:
    raw = tmp_path / "data" / "pilot" / "raw" / "sample_pack"
    raw.mkdir(parents=True)
    (raw / "unsupported.json").write_text(json.dumps([{"note": "synthetic unsupported shape"}]), encoding="utf-8")
    report = tmp_path / "reports" / "pilot_sample_e2e"

    summary = run_sample_pilot_demo(
        raw,
        report,
        tmp_path / "data" / "pilot" / "anonymized" / "sample_pack",
        tmp_path / "data" / "pilot" / "processed" / "sample_pack",
        tmp_path / "data" / "pilot" / "graph" / "sample_pack",
        regenerate=True,
        run_shadow=True,
    )

    assert summary["pilot_sample_e2e_status"] in {"completed", "completed_with_warnings"}
