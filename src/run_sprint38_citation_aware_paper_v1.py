from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from writing_package.citation_injector import (
    build_claim_citation_map,
    count_citations_in_text,
    count_placeholders_in_text,
    load_bibtex_keys,
    load_references,
)
from writing_package.citation_quality_audit import generate_citation_quality_audit
from writing_package.introduction_writer import write_introduction
from writing_package.paper_v1_assembler import (
    assemble_paper_v1,
    write_limitations_note,
    write_manual_verification_checklist,
)
from writing_package.related_work_writer import write_related_work


def run_sprint38(
    docs_dir: str | Path = PROJECT_ROOT / "docs",
    references_dir: str | Path = PROJECT_ROOT / "references",
    report_dir: str | Path = PROJECT_ROOT / "reports" / "literature_integration",
    quick: bool = False,
) -> dict[str, object]:
    docs_path = Path(docs_dir)
    references_path = Path(references_dir)
    report_path = Path(report_dir)
    docs_path.mkdir(parents=True, exist_ok=True)
    report_path.mkdir(parents=True, exist_ok=True)

    references = load_references(references_path)
    bibtex_keys = load_bibtex_keys(references_path)
    claim_map = build_claim_citation_map(references)

    related_work_path = write_related_work(docs_path, references)
    introduction_path = write_introduction(docs_path, references)
    paper_path = assemble_paper_v1(docs_path, references_path)
    audit = generate_citation_quality_audit(docs_path, report_path, references)
    checklist_path = write_manual_verification_checklist(docs_path)
    limitations_path = write_limitations_note(docs_path)

    paper_text = paper_path.read_text(encoding="utf-8", errors="ignore")
    manual_verification_count = len(audit["manual_verification_required_references"])
    summary = {
        "references_loaded": len(references),
        "citation_keys_loaded": len(bibtex_keys),
        "claim_groups_supported": len([claim for claim, payload in claim_map.items() if payload["supported"]]),
        "citations_inserted": count_citations_in_text(paper_text),
        "manual_verification_required_count": manual_verification_count,
        "citation_placeholders_remaining": count_placeholders_in_text(paper_text),
        "paper_v1_created": paper_path.exists(),
        "related_work_created": related_work_path.exists(),
        "introduction_created": introduction_path.exists(),
        "citation_quality_audit_created": (report_path / "citation_quality_audit.json").exists(),
        "manual_verification_checklist_created": checklist_path.exists(),
        "limitations_note_created": limitations_path.exists(),
        "academic_submission_ready": False,
        "final_interpretation": "Citation-integrated draft v1 created for review, but it is not submission-ready until references are manually verified and real pilot validation is completed.",
        "recommended_next_step": "Manually verify K3, K24, all arXiv/final-venue metadata, and conduct real pilot validation before academic submission.",
    }
    (report_path / "sprint38_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Sprint-38 citation-aware paper draft v1.")
    parser.add_argument("--docs-dir", default=str(PROJECT_ROOT / "docs"))
    parser.add_argument("--references-dir", default=str(PROJECT_ROOT / "references"))
    parser.add_argument("--report-dir", default=str(PROJECT_ROOT / "reports" / "literature_integration"))
    parser.add_argument("--quick", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = run_sprint38(args.docs_dir, args.references_dir, args.report_dir, quick=args.quick)
    for key in [
        "references_loaded",
        "citations_inserted",
        "claim_groups_supported",
        "manual_verification_required_count",
        "citation_placeholders_remaining",
        "paper_v1_created",
        "academic_submission_ready",
    ]:
        print(f"{key}={summary[key]}")
    print(f"output_dir={args.docs_dir}")


if __name__ == "__main__":
    main()
