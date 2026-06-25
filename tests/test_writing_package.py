from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from writing_package.claim_safe_writer import audit_claim_safe_text
from writing_package.project_fact_collector import collect_project_facts
from writing_package.report_assembler import assemble_writing_package


def test_project_fact_collector_returns_structured_data(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = collect_project_facts(root, tmp_path / "reports")

    assert "facts" in result
    assert "validation_count" in result["facts"]
    assert (tmp_path / "reports" / "project_facts.json").exists()


def test_missing_facts_are_marked_unknown_not_fabricated(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)
    (root / "reports" / "decision_router" / "router_summary.json").unlink()

    result = collect_project_facts(root, tmp_path / "reports")

    assert result["facts"]["decision_router_metrics"] == "unknown"
    assert "decision_router_metrics" in result["missing_facts"]


def test_writing_package_runner_creates_required_documents(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    summary = assemble_writing_package(root, root / "docs", tmp_path / "reports")

    assert summary["documents_generated"] >= 10
    for rel in [
        "docs/application_report_tr.md",
        "docs/technical_whitepaper_en.md",
        "docs/academic_paper_outline_en.md",
        "docs/project_abstracts.md",
        "docs/limitations_and_non_claims_master.md",
    ]:
        assert (root / rel).exists()


def test_limitations_master_contains_required_non_claims() -> None:
    text = (PROJECT_ROOT / "docs" / "limitations_and_non_claims_master.md").read_text(encoding="utf-8").lower()

    assert "not production-ready" in text
    assert "does not claim apt detection" in text
    assert "does not perform actor attribution" in text
    assert "does not replace siem/soar" in text


def test_generated_docs_do_not_contain_prohibited_positive_claims() -> None:
    docs = {}
    for rel in [
        "application_report_tr.md",
        "technical_whitepaper_en.md",
        "academic_paper_outline_en.md",
        "academic_paper_outline_tr.md",
        "project_abstracts.md",
        "pitch_narrative_tr.md",
        "portfolio_case_study.md",
        "contribution_and_novelty.md",
        "limitations_and_non_claims_master.md",
        "future_work_roadmap.md",
    ]:
        docs[rel] = (PROJECT_ROOT / "docs" / rel).read_text(encoding="utf-8")

    audit = audit_claim_safe_text(docs)

    assert audit["status"] == "pass"


def test_writing_package_reports_exist() -> None:
    assert (PROJECT_ROOT / "reports" / "writing_package" / "sprint35_summary.json").exists()
    assert (PROJECT_ROOT / "reports" / "writing_package" / "generated_documents_manifest.json").exists()
    assert (PROJECT_ROOT / "reports" / "writing_package" / "claim_safe_writing_audit.json").exists()


def _minimal_root(root: Path) -> Path:
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "decision_router").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "pilot_sample_e2e").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "release_packaging").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "release_candidate").mkdir(parents=True, exist_ok=True)
    (root / "PROJECT_STATUS.md").write_text("Sprint-35\n227 passed\nnot production ready", encoding="utf-8")
    (root / "README.md").write_text("README", encoding="utf-8")
    (root / "reports" / "decision_router" / "router_summary.json").write_text(
        json.dumps({"router_f1": 0.9, "best_single_model_f1": 0.8, "high_confidence_precision": 0.95}),
        encoding="utf-8",
    )
    (root / "reports" / "pilot_sample_e2e" / "sample_pilot_e2e_summary.json").write_text(
        json.dumps({"pilot_sample_e2e_status": "completed", "sample_files_generated": 6}),
        encoding="utf-8",
    )
    (root / "reports" / "release_packaging" / "sprint34_summary.json").write_text(
        json.dumps({"release_bundle_created": True}),
        encoding="utf-8",
    )
    return root
