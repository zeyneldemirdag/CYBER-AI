from __future__ import annotations

from pathlib import Path

from writing_package.citation_injector import Reference, citation_for_ref_ids, manual_verification_note


RELATED_WORK_SECTIONS = [
    (
        "SOC Alert Fatigue and Analyst-Support Systems",
        ["K1", "K2", "K3", "K4"],
        "Prior work on SOC usability, large-scale alert triage, provenance triage, and contextual security-event analysis shows that analyst-facing systems must reduce overload while keeping human review in the loop.",
    ),
    (
        "Security Telemetry Correlation and Provenance-Based Investigation",
        ["K5", "K6", "K7", "K8", "K9", "K10", "K11", "K12"],
        "Security telemetry correlation and provenance-based investigation systems motivate moving beyond isolated alerts toward connected evidence chains, causal context, and candidate multi-stage behavior summaries.",
    ),
    (
        "Graph-Based and Heterogeneous Security Event Modeling",
        ["K12", "K13", "K14", "K15", "K16"],
        "Graph-based intrusion detection and heterogeneous graph learning provide a foundation for representing entities, events, and relationships in security telemetry without treating logs as independent rows.",
    ),
    (
        "Temporal Graph Learning and Inductive Generalization",
        ["K17", "K18", "K19", "K20", "K21", "K22", "K23"],
        "Temporal graph learning work motivates modeling event streams as time-ordered interactions and highlights the importance of inductive generalization when new entities appear during evaluation.",
    ),
    (
        "Log Anomaly Detection and Evaluation Pitfalls",
        ["K24", "K25", "K26", "K27", "K28"],
        "Deep log anomaly detection research provides useful sequence-modeling baselines, while evaluation studies warn that benchmark design, leakage, and log preprocessing choices can materially affect conclusions.",
    ),
    (
        "Calibration, Uncertainty, and Abstention for Analyst-Facing Systems",
        ["K29", "K30", "K31", "K32", "K33"],
        "Calibration, predictive uncertainty, and abstention research supports evidence-aware routing: a defensive system should communicate uncertainty and escalate ambiguous cases instead of forcing overconfident conclusions.",
    ),
    (
        "Privacy-Preserving Log Anonymization",
        ["K34", "K35", "K36", "K37", "K38", "K39"],
        "Privacy-preserving log anonymization work motivates deterministic anonymization, sensitive-field review, and utility-preserving transformations before external pilot analysis or academic sharing.",
    ),
]


def write_related_work(docs_dir: str | Path, references: dict[str, Reference]) -> Path:
    docs_path = Path(docs_dir)
    docs_path.mkdir(parents=True, exist_ok=True)
    lines = ["# Related Work", ""]
    for heading, ref_ids, paragraph in RELATED_WORK_SECTIONS:
        refs = [references[ref_id] for ref_id in ref_ids if ref_id in references]
        lines.extend(
            [
                f"## {heading}",
                "",
                f"{paragraph} {citation_for_ref_ids(ref_ids, references)}",
            ]
        )
        note = manual_verification_note(refs)
        if note:
            lines.append(note)
        lines.append("")
    lines.extend(
        [
            "Cyber TGNN AI is therefore positioned as a defensive analyst-support MVP that combines graph-temporal telemetry representation, cautious evidence routing, and documentation for later validation. It is not presented as a production SOC platform, a confirmed-compromise detector, an attribution system, or a replacement for SIEM/SOAR tooling.",
            "",
        ]
    )
    output_path = docs_path / "related_work_citation_integrated_en.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
