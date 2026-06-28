import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sprint48_reviewer_release_files_exist() -> None:
    required = [
        "docs/sprint48_github_reviewer_release.md",
        "docs/reviewer_one_page_summary.md",
        "reports/release_review/sprint48_reviewer_release_summary.json",
        "reports/release_review/public_release_checklist.csv",
        "reports/release_review/reviewer_navigation_map.csv",
    ]

    for relative_path in required:
        assert (PROJECT_ROOT / relative_path).exists()


def test_sprint48_summary_preserves_release_boundaries() -> None:
    summary = json.loads(
        (PROJECT_ROOT / "reports" / "release_review" / "sprint48_reviewer_release_summary.json").read_text(encoding="utf-8")
    )

    assert summary["status"] == "completed"
    assert summary["private_review_ready"] is True
    assert summary["public_release_ready"] is False
    assert summary["validation_result"] == "329 passed"
    assert summary["non_claims_preserved"]["production_readiness"] is False
    assert summary["non_claims_preserved"]["confirmed_attack"] is False


def test_public_release_checklist_keeps_private_data_out_of_scope() -> None:
    with (PROJECT_ROOT / "reports" / "release_review" / "public_release_checklist.csv").open(encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    statuses = {row["item"]: row["status"] for row in rows}
    assert statuses["private_repository_review"] == "ready"
    assert statuses["public_repository_release"] == "not_ready"
    assert statuses["raw_private_telemetry"] == "excluded_by_policy"
    assert statuses["production_readiness_claim"] == "not_claimed"


def test_reviewer_summary_contains_cautious_one_page_language() -> None:
    text = (PROJECT_ROOT / "docs" / "reviewer_one_page_summary.md").read_text(encoding="utf-8").lower()

    assert "329 passed" in text
    assert "does not confirm attacks" in text
    assert "replace siem/soar" in text
    assert "web_demo/index.html" in text


def test_readme_and_project_status_record_sprint48() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    status = (PROJECT_ROOT / "PROJECT_STATUS.md").read_text(encoding="utf-8")

    assert "Sprint-1 through Sprint-48" in readme
    assert "329 passed" in readme
    assert "Sprint-48 GitHub Reviewer Release Package Status" in status
    assert "329 passed" in status
