from __future__ import annotations

from pathlib import Path


TITLE = "Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support"
WARNING_BLOCK = (
    "> Draft status warning: This draft is citation-integrated but not submission-ready until flagged references are "
    "manually verified and real pilot validation is completed. The system is presented as a defensive analyst-support "
    "MVP, not as a production platform or automated response system."
)


def assemble_paper_v1(docs_dir: str | Path, references_dir: str | Path) -> Path:
    docs_path = Path(docs_dir)
    references_path = Path(references_dir)
    docs_path.mkdir(parents=True, exist_ok=True)

    abstract = _extract_abstract(_read(docs_path / "project_abstracts.md"))
    introduction = _strip_first_heading(_read(docs_path / "introduction_citation_integrated_en.md"))
    related_work = _strip_first_heading(_read(docs_path / "related_work_citation_integrated_en.md"))
    methodology = _read(docs_path / "polished_methodology_section_en.md")
    results = _read(docs_path / "polished_results_section_en.md")
    discussion = _read(docs_path / "polished_discussion_section_en.md")
    limitations = _read(docs_path / "limitations_and_non_claims_master.md")
    future_work = _read(docs_path / "future_work_roadmap.md")
    references = _read(references_path / "manual_references.bib")

    sections = [
        f"# {TITLE}",
        "",
        WARNING_BLOCK,
        "",
        "## Abstract",
        "",
        abstract,
        "",
        "## 1. Introduction",
        "",
        introduction,
        "",
        "## 2. Related Work",
        "",
        related_work,
        "",
        "## 3. Methodology",
        "",
        methodology,
        "",
        "## 4. System Architecture",
        "",
        "Cyber TGNN AI is organized as a read-only research workflow: telemetry adapters normalize exported logs, graph builders construct event-centered and entity-expanded graph views, temporal builders generate ordered edge streams, and downstream evaluation components produce decision-support reports. The architecture preserves a cautious separation between evidence generation, model comparison, analyst-facing explanation, and claim-control documentation.",
        "",
        "## 5. Experimental Setup",
        "",
        "The current draft summarizes controlled local experiments, synthetic pilot samples, CICIDS-style benchmark plumbing, and real exported telemetry triage outputs already documented in the project reports. These experiments support pipeline validation and local research comparison only. They do not establish production readiness or real-world detection certainty.",
        "",
        "## 6. Results",
        "",
        results,
        "",
        "## 7. Discussion",
        "",
        discussion,
        "",
        "## 8. Threats to Validity",
        "",
        "The main threats to validity are synthetic or limited telemetry scale, dependency-safe prototype choices, possible benchmark artifacts, unverified citation metadata, and the absence of manually validated real pilot outcomes. These threats limit external validity and prevent submission-readiness claims at this stage.",
        "",
        "## 9. Limitations and Non-Claims",
        "",
        limitations,
        "",
        "## 10. Future Work",
        "",
        future_work,
        "",
        "## 11. Conclusion",
        "",
        "Cyber TGNN AI demonstrates a claim-controlled, graph-temporal analyst-support MVP for defensive security telemetry research. The citation-integrated draft provides a stronger academic scaffold, but the work remains a draft until references are manually verified and real pilot validation is completed.",
        "",
        "## References",
        "",
        "```bibtex",
        references.strip(),
        "```",
        "",
    ]

    output_path = docs_path / "paper_v1_citation_integrated_en.md"
    output_path.write_text("\n".join(sections), encoding="utf-8")
    return output_path


def write_limitations_note(docs_dir: str | Path) -> Path:
    docs_path = Path(docs_dir)
    text = """# Paper v1 Limitations Note

This is a paper draft v1.

It is not submission-ready. Literature integration exists, but manual verification remains for flagged references and all citation metadata should be checked before academic submission.

Real pilot validation is still missing. Current experiments and demos support prototype validation, not production performance claims.

Cyber TGNN AI is a defensive analyst-support MVP. It does not claim production readiness, confirmed compromise detection, actor attribution, automated response, SIEM/SOAR replacement, or full neural TGN/TGAT implementation.
"""
    output_path = docs_path / "paper_v1_limitations_note.md"
    output_path.write_text(text, encoding="utf-8")
    return output_path


def write_manual_verification_checklist(docs_dir: str | Path) -> Path:
    docs_path = Path(docs_dir)
    text = """# Manual Reference Verification Checklist

- [ ] K3 NoDoze original venue page, DOI, and PDF status checked.
- [ ] K24 DeepLog original venue page, DOI, and PDF status checked.
- [ ] All arXiv-only references checked for final venue versions if available.
- [ ] All BibTeX fields checked against official source metadata.
- [ ] All DOI and URL fields checked.
- [ ] No fake citation introduced.
- [ ] No prohibited claim introduced.
- [ ] Real pilot validation status checked and kept separate from prototype validation.
- [ ] Academic submission readiness remains false until manual citation verification and real pilot validation are complete.
"""
    output_path = docs_path / "manual_reference_verification_checklist.md"
    output_path.write_text(text, encoding="utf-8")
    return output_path


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").strip() if path.exists() else ""


def _strip_first_heading(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].startswith("#"):
        return "\n".join(lines[1:]).strip()
    return text.strip()


def _extract_abstract(text: str) -> str:
    if not text:
        return (
            "Cyber TGNN AI is a defensive research MVP for graph-temporal security telemetry correlation and "
            "evidence-aware SOC analyst support. This draft summarizes its architecture, local evaluations, "
            "limitations, and citation-backed positioning."
        )
    lines = [line for line in text.splitlines() if line.strip() and not line.startswith("#")]
    return "\n".join(lines[:4]).strip()
