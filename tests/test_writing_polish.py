from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint36_writing_polish import run_sprint36
from writing_package.evidence_traceability import build_evidence_traceability, build_metric_traceability
from writing_package.literature_plan import generate_literature_plan


def test_sprint36_runner_generates_core_docs(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    summary = run_sprint36(root, root / "docs", root / "reports" / "writing_package")

    assert summary["claim_count"] > 0
    assert (root / "docs" / "claim_to_evidence_matrix.md").exists()
    assert (root / "docs" / "metric_traceability_table.md").exists()
    assert (root / "docs" / "literature_review_plan.md").exists()
    assert (root / "docs" / "polished_methodology_section_en.md").exists()
    assert (root / "docs" / "polished_results_section_en.md").exists()
    assert (root / "docs" / "polished_discussion_section_en.md").exists()
    assert (root / "docs" / "figure_and_table_plan.md").exists()
    assert (root / "docs" / "submission_readiness_checklist.md").exists()
    assert (root / "docs" / "reviewer_questions_and_answers.md").exists()


def test_metric_traceability_table_includes_router_f1(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    build_metric_traceability(root, root / "docs", root / "reports" / "writing_package")
    text = (root / "docs" / "metric_traceability_table.md").read_text(encoding="utf-8")

    assert "router_f1" in text
    assert "0.9157" in text


def test_literature_plan_contains_placeholders_and_no_fake_bibliography(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = generate_literature_plan(root, root / "docs", root / "reports" / "writing_package")
    text = (root / "docs" / "literature_review_plan.md").read_text(encoding="utf-8")

    assert result["literature_topics"] >= 10
    assert "[CITATION_NEEDED:" in text
    assert "References" not in text
    assert "fake_bibliography_created" in (root / "reports" / "writing_package" / "literature_review_plan.json").read_text(encoding="utf-8")


def test_high_risk_prohibited_claims_are_flagged(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = build_evidence_traceability(root, root / "docs", root / "reports" / "writing_package")

    assert result["high_risk_claim_count"] >= 1
    matrix = (root / "docs" / "claim_to_evidence_matrix.md").read_text(encoding="utf-8").lower()
    assert "high" in matrix
    assert "safer wording" in matrix


def test_real_project_writing_polish_outputs_exist() -> None:
    for rel in [
        "docs/claim_to_evidence_matrix.md",
        "docs/metric_traceability_table.md",
        "docs/literature_review_plan.md",
        "docs/citation_placeholder_matrix.md",
        "docs/related_work_structure.md",
        "docs/polished_methodology_section_en.md",
        "docs/polished_results_section_en.md",
        "docs/polished_discussion_section_en.md",
        "docs/figure_and_table_plan.md",
        "docs/submission_readiness_checklist.md",
        "docs/reviewer_questions_and_answers.md",
        "reports/writing_package/sprint36_summary.json",
    ]:
        assert (PROJECT_ROOT / rel).exists()


def test_missing_citations_are_marked_as_placeholders() -> None:
    text = (PROJECT_ROOT / "docs" / "citation_placeholder_matrix.md").read_text(encoding="utf-8")

    assert "[CITATION_NEEDED:" in text
    assert "These placeholders must be replaced" in text


def _minimal_root(root: Path) -> Path:
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "writing_package").mkdir(parents=True, exist_ok=True)
    (root / "PROJECT_STATUS.md").write_text("233 passed\nSprint-36\nnot production ready", encoding="utf-8")
    for rel in [
        "application_report_tr.md",
        "technical_whitepaper_en.md",
        "academic_paper_outline_en.md",
        "contribution_and_novelty.md",
        "portfolio_case_study.md",
        "limitations_and_non_claims_master.md",
        "future_work_roadmap.md",
    ]:
        (root / "docs" / rel).write_text("Cyber TGNN AI is not production-ready and does not claim APT detection.", encoding="utf-8")
    (root / "reports" / "writing_package" / "project_facts.json").write_text(json.dumps({"facts": {}}), encoding="utf-8")
    return root
