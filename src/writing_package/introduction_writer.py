from __future__ import annotations

from pathlib import Path

from writing_package.citation_injector import Reference, citation_for_claim


def write_introduction(docs_dir: str | Path, references: dict[str, Reference]) -> Path:
    docs_path = Path(docs_dir)
    docs_path.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Introduction",
        "",
        f"Security operations teams often work with fragmented telemetry, high alert volume, and limited time for contextual investigation. Prior analyst-support and triage studies motivate systems that organize evidence, preserve human review, and avoid overconfident automation {citation_for_claim('C1', references)}.",
        "",
        f"Cyber TGNN AI addresses this setting as a defensive research MVP for graph-temporal security telemetry correlation. Instead of treating alerts as isolated rows, the project converts exported telemetry into event-centered graphs, temporal edge streams, candidate behavior chains, and analyst-facing decision cards. This design is motivated by prior work on security-event correlation, provenance-based investigation, and graph-based security modeling {citation_for_claim('C2', references, max_refs=5)} {citation_for_claim('C3', references, max_refs=5)}.",
        "",
        f"The temporal component is motivated by dynamic graph learning and inductive graph learning: security telemetry changes over time, and new entities can appear during evaluation. The current system includes a lightweight TGNN-style MVP and neural temporal baselines, while full canonical TGN/TGAT training remains future work {citation_for_claim('C5', references)} {citation_for_claim('C6', references)}.",
        "",
        f"For analyst-facing use, Cyber TGNN AI emphasizes calibrated confidence, uncertainty, abstention, and cautious routing rather than automatic response. This follows work showing that model uncertainty can degrade under shift and that abstention can be preferable to unsupported decisions {citation_for_claim('C8', references)}.",
        "",
        f"Finally, the project treats privacy and pilot intake as first-class constraints. File-based intake, deterministic anonymization, and sensitive-field review are motivated by privacy-preserving log anonymization research {citation_for_claim('C9', references)}.",
        "",
        "This paper draft makes the following claim-safe contributions:",
        "",
        "1. A file-based telemetry intake and anonymization workflow.",
        "2. A graph-temporal representation pipeline for security events.",
        "3. Candidate multi-stage behavior chain construction.",
        "4. Neural temporal baseline and robustness evaluation.",
        "5. Evidence-aware decision router producing analyst-facing SOC decision cards.",
        "6. Release, handoff, and claim-control audit package.",
        "",
        "The system is not claimed to be production-ready, to identify confirmed compromises, to attribute actors, to replace SIEM/SOAR platforms, or to implement a full neural TGN/TGAT system.",
        "",
    ]
    output_path = docs_path / "introduction_citation_integrated_en.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
