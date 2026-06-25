from __future__ import annotations

import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sprint45_project_review_doc_exists_and_preserves_non_claims() -> None:
    text = (PROJECT_ROOT / "docs" / "sprint45_project_review_and_gap_analysis.md").read_text(encoding="utf-8")
    lowered = text.lower()

    assert "sprint-45 project review" in lowered
    assert "does not confirm attacks" in lowered
    assert "detect apt activity" in lowered
    assert "replace siem/soar" in lowered
    assert "real pilot validation is still missing" in lowered


def test_sprint45_gap_summary_is_claim_safe() -> None:
    summary = json.loads(
        (PROJECT_ROOT / "reports" / "project_review" / "sprint45_gap_analysis_summary.json").read_text(encoding="utf-8")
    )

    assert summary["status"] == "completed"
    assert summary["model_training_performed"] is False
    assert summary["response_action_performed"] is False
    assert summary["confirmed_attack_claim"] is False
    assert summary["academic_submission_ready"] is False
    assert "production readiness" in summary["prohibited_claims"]


def test_sprint45_claim_readiness_matrix_contains_required_boundaries() -> None:
    with (PROJECT_ROOT / "reports" / "project_review" / "claim_readiness_matrix.csv").open(
        "r", encoding="utf-8", newline=""
    ) as csv_file:
        rows = list(csv.DictReader(csv_file))

    claim_areas = {row["claim_area"]: row for row in rows}
    assert claim_areas["End-to-end graph-temporal pipeline"]["not_allowed"] == "false"
    assert claim_areas["Production SOC detection"]["not_allowed"] == "true"
    assert claim_areas["APT detection or actor attribution"]["not_allowed"] == "true"
    assert claim_areas["SIEM/SOAR replacement"]["not_allowed"] == "true"


def test_sprint45_priority_backlog_has_ten_ranked_items() -> None:
    with (PROJECT_ROOT / "reports" / "project_review" / "sprint45_priority_backlog.csv").open(
        "r", encoding="utf-8", newline=""
    ) as csv_file:
        rows = list(csv.DictReader(csv_file))

    assert len(rows) == 10
    assert rows[0]["item"] == "Controlled real pilot"
    assert rows[1]["item"] == "Feedback-driven false-positive analysis"


def test_project_status_records_sprint45_and_validation_result() -> None:
    status = (PROJECT_ROOT / "PROJECT_STATUS.md").read_text(encoding="utf-8")

    assert "Sprint-45 Full Project Review And Gap Analysis Status" in status
    assert "Status: completed" in status
    assert "324 passed" in status
