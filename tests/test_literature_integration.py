from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint37_literature_integration import run_sprint37


def test_deep_research_ingestion_outputs_references(tmp_path: Path) -> None:
    root = _copy_minimal_project(tmp_path)

    summary = run_sprint37(root)

    assert summary["records_parsed"] == 12
    assert summary["bibtex_entries_extracted"] == 12
    assert (root / "references" / "manual_references.csv").exists()
    assert (root / "references" / "manual_references.bib").exists()


def test_manual_references_csv_has_expected_columns_and_k28(tmp_path: Path) -> None:
    root = _copy_minimal_project(tmp_path)
    run_sprint37(root)

    rows = list(csv.DictReader((root / "references" / "manual_references.csv").open(encoding="utf-8")))

    assert rows[0]["ref_id"] == "K28"
    assert "LogBERT" in rows[0]["title"]
    assert rows[0]["reviewed_status"] == "skimmed"
    assert rows[0]["verification_notes"]


def test_missing_k_entries_are_warned_not_fabricated(tmp_path: Path) -> None:
    root = _copy_minimal_project(tmp_path)
    summary = run_sprint37(root)

    assert "K1" in summary["missing_ref_ids"]
    warnings = (root / "reports" / "literature_integration" / "deep_research_ingestion_warnings.csv").read_text(encoding="utf-8")
    assert "missing_reference_entry" in warnings
    assert "not fabricated" in warnings


def test_real_project_literature_integration_summary_exists() -> None:
    summary_path = PROJECT_ROOT / "reports" / "literature_integration" / "deep_research_ingestion_summary.json"
    payload = json.loads(summary_path.read_text(encoding="utf-8"))

    assert payload["human_verification_required"] is True
    assert payload["records_parsed"] == 39
    assert payload["missing_ref_ids"] == []
    assert payload["citation_coverage"]["matched_placeholder_count"] > 0


def _copy_minimal_project(root: Path) -> Path:
    (root / "references").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)
    source = PROJECT_ROOT / "deep-research-report.md"
    (root / "deep-research-report.md").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    (root / "docs" / "citation_placeholder_matrix.md").write_text(
        "[CITATION_NEEDED: confidence calibration uncertainty machine learning security systems]\n"
        "[CITATION_NEEDED: privacy preserving anonymized security telemetry sharing]\n",
        encoding="utf-8",
    )
    return root
