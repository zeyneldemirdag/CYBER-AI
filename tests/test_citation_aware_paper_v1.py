from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint38_citation_aware_paper_v1 import run_sprint38


def test_manual_references_have_merged_k1_k39_backbone() -> None:
    rows = list(csv.DictReader((PROJECT_ROOT / "references" / "manual_references.csv").open(encoding="utf-8")))
    ref_ids = {row["ref_id"] for row in rows}

    assert len(rows) >= 39
    assert all(f"K{i}" in ref_ids for i in range(1, 40))
    assert "hassan2019nodoze" in (PROJECT_ROOT / "references" / "manual_references.bib").read_text(encoding="utf-8")
    assert "du2017deeplog" in (PROJECT_ROOT / "references" / "manual_references.bib").read_text(encoding="utf-8")


def test_sprint38_runner_generates_citation_integrated_outputs() -> None:
    summary = run_sprint38()

    assert summary["references_loaded"] >= 39
    assert summary["paper_v1_created"] is True
    assert summary["related_work_created"] is True
    assert summary["introduction_created"] is True
    assert summary["citation_quality_audit_created"] is True
    assert summary["academic_submission_ready"] is False
    assert (PROJECT_ROOT / "docs" / "related_work_citation_integrated_en.md").exists()
    assert (PROJECT_ROOT / "docs" / "introduction_citation_integrated_en.md").exists()
    assert (PROJECT_ROOT / "docs" / "paper_v1_citation_integrated_en.md").exists()
    assert (PROJECT_ROOT / "reports" / "literature_integration" / "citation_quality_audit.json").exists()


def test_citation_audit_flags_manual_verification_and_submission_not_ready() -> None:
    audit = json.loads(
        (PROJECT_ROOT / "reports" / "literature_integration" / "citation_quality_audit.json").read_text(
            encoding="utf-8"
        )
    )
    checklist = (PROJECT_ROOT / "docs" / "manual_reference_verification_checklist.md").read_text(encoding="utf-8")

    assert audit["academic_submission_ready"] is False
    assert "K3" in audit["manual_verification_required_references"]
    assert "K24" in audit["manual_verification_required_references"]
    assert "K3 NoDoze" in checklist
    assert "K24 DeepLog" in checklist


def test_paper_draft_has_citations_without_fake_reference_keys() -> None:
    paper = (PROJECT_ROOT / "docs" / "paper_v1_citation_integrated_en.md").read_text(encoding="utf-8")
    bib = (PROJECT_ROOT / "references" / "manual_references.bib").read_text(encoding="utf-8")
    known_keys = set(re.findall(r"@\w+\{([^,]+),", bib))
    body = paper.split("## References", maxsplit=1)[0]
    cited_keys = set(re.findall(r"@([A-Za-z0-9_:-]+)", body))

    assert cited_keys
    assert cited_keys.issubset(known_keys)
    assert "not submission-ready" in paper
    assert "full neural TGN/TGAT" in paper


def test_prohibited_project_claims_are_not_introduced() -> None:
    docs = [
        PROJECT_ROOT / "docs" / "paper_v1_citation_integrated_en.md",
        PROJECT_ROOT / "docs" / "introduction_citation_integrated_en.md",
        PROJECT_ROOT / "docs" / "related_work_citation_integrated_en.md",
        PROJECT_ROOT / "docs" / "paper_v1_limitations_note.md",
    ]
    combined = "\n".join(path.read_text(encoding="utf-8").lower() for path in docs if path.exists())
    prohibited_claim_patterns = [
        r"cyber tgnn ai (is|is a|is now) production-ready",
        r"cyber tgnn ai detects confirmed compromise",
        r"cyber tgnn ai performs actor attribution",
        r"cyber tgnn ai replaces siem",
        r"cyber tgnn ai replaces soar",
        r"cyber tgnn ai implements a full neural tgn/tgat",
    ]

    for pattern in prohibited_claim_patterns:
        assert re.search(pattern, combined) is None
