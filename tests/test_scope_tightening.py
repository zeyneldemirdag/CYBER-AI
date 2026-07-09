import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sprint49_scope_summary_preserves_core_boundaries() -> None:
    summary = json.loads(
        (PROJECT_ROOT / "reports" / "scope_tightening" / "sprint49_scope_tightening_summary.json").read_text(
            encoding="utf-8"
        )
    )

    assert summary["status"] == "completed"
    assert summary["core_claim"] == "graph-temporal analyst-support MVP, not validated production detector"
    assert summary["production_detector_claim"] is False
    assert summary["confirmed_attack_claim"] is False
    assert summary["siem_soar_replacement_claim"] is False


def test_cicids2017_pseudo_metadata_is_limited_to_benchmark_plumbing() -> None:
    text = (PROJECT_ROOT / "docs" / "sprint49_scope_tightening.md").read_text(encoding="utf-8").lower()

    assert "deterministic pseudo metadata" in text
    assert "benchmark plumbing" in text
    assert "not evidence of real network topology" in text
    assert "real-world temporal detection performance" in text


def test_data_source_evidence_matrix_marks_ad_quality_as_side_case() -> None:
    with (PROJECT_ROOT / "reports" / "scope_tightening" / "data_source_evidence_matrix.csv").open(
        encoding="utf-8", newline=""
    ) as csv_file:
        rows = list(csv.DictReader(csv_file))

    rows_by_source = {row["source_family"]: row for row in rows}
    ad_row = rows_by_source["Advertising traffic-quality lab data"]

    assert ad_row["boundary_status"] == "side_case_not_core_claim"
    assert "core cybersecurity detection claims" in ad_row["cannot_support"]


def test_claim_boundary_matrix_blocks_overstrong_claims() -> None:
    with (PROJECT_ROOT / "reports" / "scope_tightening" / "claim_boundary_matrix.csv").open(
        encoding="utf-8", newline=""
    ) as csv_file:
        rows = list(csv.DictReader(csv_file))

    rows_by_claim = {row["claim_area"]: row for row in rows}
    assert rows_by_claim["Core system identity"]["not_allowed"] == "production-ready attack detection"
    assert "real network topology" in rows_by_claim["CICIDS2017 usage"]["not_allowed"]
    assert rows_by_claim["SIEM/SOAR positioning"]["not_allowed"] == "SIEM/SOAR replacement"


def test_readme_and_status_record_sprint49_and_current_validation() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    status = (PROJECT_ROOT / "PROJECT_STATUS.md").read_text(encoding="utf-8")

    assert "Sprint-1 through Sprint-49" in readme
    assert "334 passed" in readme
    assert "Sprint-49 Scope Tightening and Real-Data Evidence Boundaries Status" in status
    assert "334 passed" in status

