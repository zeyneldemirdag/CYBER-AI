from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from pilot_intake.anonymizer import anonymize_file
from pilot_intake.intake_manifest import build_intake_manifest
from pilot_intake.intake_validator import validate_file
from pilot_intake.schema_detector import detect_schema
from run_sprint31_external_telemetry_validation import run_sprint31


def test_manifest_detects_csv_and_json_files(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    _write_cloudflare_json(raw / "cloudflare.json")
    pd.DataFrame({"timestamp": ["2026-06-14T10:00:00"], "src_ip": ["1.1.1.1"]}).to_csv(raw / "events.csv", index=False)

    manifest = build_intake_manifest(raw, tmp_path / "reports")

    formats = {item["detected_format"] for item in manifest["files"]}
    assert {"csv", "json"}.issubset(formats)


def test_schema_detector_identifies_cloudflare_like_sample(tmp_path: Path) -> None:
    path = tmp_path / "cloudflare.json"
    _write_cloudflare_json(path)

    result = detect_schema(path)

    assert result["detected_source_type"] == "cloudflare_firewall"
    assert result["compatible_adapter"] is True


def test_schema_detector_identifies_wazuh_like_sample(tmp_path: Path) -> None:
    path = tmp_path / "wazuh.json"
    path.write_text(
        json.dumps(
            [
                {
                    "timestamp": "2026-06-14T10:00:00",
                    "rule": {"level": 8, "description": "sshd authentication failed"},
                    "agent": {"name": "host-a", "ip": "10.0.0.5"},
                    "data": {"srcip": "8.8.8.8", "user": "root"},
                }
            ]
        ),
        encoding="utf-8",
    )

    result = detect_schema(path)

    assert result["detected_source_type"] == "wazuh_alerts"


def test_anonymizer_maps_same_ip_consistently_and_hides_raw_values(tmp_path: Path) -> None:
    source = tmp_path / "events.csv"
    pd.DataFrame({"timestamp": ["2026-06-14T10:00:00", "2026-06-14T10:01:00"], "src_ip": ["10.0.0.1", "10.0.0.1"], "dst_ip": ["8.8.8.8", "8.8.8.8"]}).to_csv(source, index=False)

    summary = anonymize_file(source, tmp_path / "anon.csv", "generic_firewall")
    anonymized = pd.read_csv(tmp_path / "anon.csv")

    assert anonymized["src_ip"].nunique() == 1
    assert "10.0.0.1" not in json.dumps(summary)
    assert summary["raw_values_in_public_summary"] is False


def test_timestamp_shifting_preserves_ordering(tmp_path: Path) -> None:
    source = tmp_path / "events.csv"
    pd.DataFrame({"timestamp": ["2026-06-14T10:00:00", "2026-06-14T10:01:00"], "src_ip": ["1.1.1.1", "2.2.2.2"]}).to_csv(source, index=False)

    anonymize_file(source, tmp_path / "anon.csv", "generic_firewall", shift_timestamps=True)
    anonymized = pd.read_csv(tmp_path / "anon.csv")

    assert pd.to_datetime(anonymized["timestamp"]).is_monotonic_increasing


def test_intake_validator_blocks_secret_like_fields(tmp_path: Path) -> None:
    path = tmp_path / "bad.csv"
    pd.DataFrame({"timestamp": ["2026-06-14T10:00:00"], "src_ip": ["1.1.1.1"], "password": ["secret"]}).to_csv(path, index=False)

    result = validate_file(path)

    assert result["status"] == "not_ready"
    assert "secret_or_credential_field_detected" in result["critical"]


def test_no_pilot_files_safe_skip_creates_report(tmp_path: Path) -> None:
    args = _args(tmp_path)

    result = run_sprint31(args)

    assert result["status"] == "skipped"
    assert (tmp_path / "reports" / "pilot_validation" / "skipped_no_pilot_files.json").exists()


def test_shadow_mode_pipeline_creates_summary_for_supported_sample(tmp_path: Path) -> None:
    args = _args(tmp_path)
    args.run_shadow_pipeline = True
    _write_cloudflare_json(Path(args.raw_dir) / "cloudflare.json")

    result = run_sprint31(args)

    assert result["shadow_pipeline_status"] == "completed"
    assert (tmp_path / "reports" / "pilot_validation" / "shadow_mode" / "pilot_pipeline_summary.json").exists()
    assert (tmp_path / "data" / "pilot" / "graph" / "temporal_edges.csv").exists()


def test_pilot_validation_report_is_created(tmp_path: Path) -> None:
    args = _args(tmp_path)
    args.run_shadow_pipeline = True
    _write_cloudflare_json(Path(args.raw_dir) / "cloudflare.json")

    run_sprint31(args)

    assert (tmp_path / "reports" / "pilot_validation" / "pilot_validation_report.md").exists()
    assert (tmp_path / "reports" / "pilot_validation" / "pilot_readiness_checklist.md").exists()


def _args(root: Path) -> argparse.Namespace:
    return argparse.Namespace(
        raw_dir=str(root / "data" / "pilot" / "raw"),
        anonymized_dir=str(root / "data" / "pilot" / "anonymized"),
        processed_dir=str(root / "data" / "pilot" / "processed"),
        graph_dir=str(root / "data" / "pilot" / "graph"),
        report_dir=str(root / "reports" / "pilot_validation"),
        shift_timestamps=False,
        allow_private_mapping=False,
        max_rows=None,
        safe_skip_unsupported=True,
        run_shadow_pipeline=False,
        quick=False,
    )


def _write_cloudflare_json(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            [
                {
                    "datetime": "2026-06-14T10:00:00Z",
                    "clientIP": "203.0.113.10",
                    "clientRequestHTTPHost": "example.com",
                    "clientRequestPath": "/wp-login.php",
                    "action": "block",
                    "source": "waf",
                    "ruleId": "r1",
                    "userAgent": "scanner",
                },
                {
                    "datetime": "2026-06-14T10:01:00Z",
                    "clientIP": "203.0.113.11",
                    "clientRequestHTTPHost": "example.com",
                    "clientRequestPath": "/",
                    "action": "allow",
                    "source": "firewall",
                    "ruleId": "r2",
                    "userAgent": "browser",
                },
            ]
        ),
        encoding="utf-8",
    )
