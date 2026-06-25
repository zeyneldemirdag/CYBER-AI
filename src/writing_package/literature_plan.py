from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


TOPICS = [
    ("siem_alert_triage", "Security information and event management SIEM alert triage", "Frame SOC alert triage context.", "Related Work: SIEM Alert Triage", "survey"),
    ("soc_alert_fatigue", "SOC analyst alert fatigue", "Motivate analyst-support and abstention.", "Introduction and Related Work", "industry report"),
    ("graph_cyber_analytics", "Graph-based cybersecurity analytics survey", "Position graph representation choices.", "Related Work: Graph-Based Analytics", "survey"),
    ("heterogeneous_gnn_cyber", "Heterogeneous graph neural networks cyber threat detection", "Compare graph learning approaches.", "Related Work", "method paper"),
    ("temporal_gnn", "Temporal graph neural networks dynamic graphs", "Position TGNN-style memory carefully.", "Related Work: Temporal Graph Learning", "method paper"),
    ("dynamic_graph_anomaly", "Dynamic graph anomaly detection security telemetry", "Context anomaly scoring.", "Related Work", "method paper"),
    ("security_log_correlation", "Security log correlation multi-source telemetry", "Support correlation framing.", "Related Work", "survey"),
    ("mitre_enrichment", "MITRE ATT&CK alert enrichment defensive recommendations", "Position possible mapping language.", "Related Work", "standard/framework"),
    ("xai_cybersecurity", "Explainable AI for cybersecurity analyst support", "Support SOC decision card framing.", "Related Work", "survey"),
    ("human_loop_soc", "Human-in-the-loop SOC decision support machine learning", "Position analyst-in-the-loop.", "Discussion", "method paper"),
    ("confidence_uncertainty", "Confidence calibration uncertainty machine learning security systems", "Support decision router uncertainty.", "Methodology", "method paper"),
    ("cold_start_graph", "Cold-start inductive graph learning unseen nodes", "Support Sprint-27 framing.", "Related Work", "method paper"),
    ("ids_dataset_limits", "Intrusion detection dataset limitations CICIDS benchmark", "Explain dataset limitations.", "Threats to Validity", "benchmark paper"),
    ("synthetic_cyber_data", "Synthetic cybersecurity datasets lab telemetry benchmark", "Frame synthetic lab benchmark limits.", "Experimental Setup", "benchmark paper"),
    ("privacy_telemetry", "Privacy preserving anonymized security telemetry sharing", "Frame anonymization and pilot intake.", "Data Intake", "standard/framework"),
]


def generate_literature_plan(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    topics = [
        {
            "topic": name,
            "search_query": query,
            "why_needed": why,
            "target_section": section,
            "expected_source_type": source_type,
            "citation_placeholder_id": f"[CITATION_NEEDED: {query.lower()}]",
        }
        for name, query, why, section, source_type in TOPICS
    ]
    payload = {"literature_topics": topics, "fake_bibliography_created": False}
    (report / "literature_review_plan.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (docs / "literature_review_plan.md").write_text(_plan_md(topics), encoding="utf-8")
    (docs / "citation_placeholder_matrix.md").write_text(_placeholder_md(topics), encoding="utf-8")
    (docs / "related_work_structure.md").write_text(_related_work_md(topics), encoding="utf-8")
    return {"literature_topics": len(topics), "topics": topics}


def _plan_md(topics: list[dict[str, str]]) -> str:
    lines = ["# Literature Review Plan", "", "No external citations are invented here. Each row is a search plan and citation placeholder.", "", "| Topic | Search Query | Why Needed | Target Section | Source Type | Placeholder |", "| --- | --- | --- | --- | --- | --- |"]
    for row in topics:
        lines.append(f"| {row['topic']} | {row['search_query']} | {row['why_needed']} | {row['target_section']} | {row['expected_source_type']} | {row['citation_placeholder_id']} |")
    return "\n".join(lines)


def _placeholder_md(topics: list[dict[str, str]]) -> str:
    lines = ["# Citation Placeholder Matrix", "", "These placeholders must be replaced after external literature review. They are not references.", "", "| Placeholder | Search Query | Target Section |", "| --- | --- | --- |"]
    for row in topics:
        lines.append(f"| {row['citation_placeholder_id']} | {row['search_query']} | {row['target_section']} |")
    return "\n".join(lines)


def _related_work_md(topics: list[dict[str, str]]) -> str:
    sections = [
        "SIEM Alert Triage and SOC Alert Fatigue",
        "Graph-Based Cybersecurity Analytics",
        "Temporal Graph Learning for Security Telemetry",
        "Intrusion Detection Benchmarks and Dataset Limitations",
        "Explainable and Human-in-the-Loop Cybersecurity AI",
        "Confidence Calibration and Model Uncertainty",
        "Privacy and Anonymization in Security Telemetry",
        "Positioning of Cyber TGNN AI",
    ]
    lines = ["# Related Work Structure", ""]
    for section in sections:
        placeholders = [row["citation_placeholder_id"] for row in topics if section.lower().split()[0] in row["target_section"].lower() or section.lower().split()[0] in row["why_needed"].lower()]
        if not placeholders:
            placeholders = ["[CITATION_NEEDED: external literature review]"]
        lines.extend(
            [
                f"## {section}",
                "",
                "What to discuss: summarize established work relevant to this topic after literature review.",
                "",
                "Why it matters: this section prevents overclaiming and positions Cyber TGNN AI against prior work.",
                "",
                "How Cyber TGNN AI differs: present it as an integrated defensive MVP/demo and analyst-support workflow, not as a production detector.",
                "",
                "Citation placeholders:",
                *[f"- {placeholder}" for placeholder in placeholders[:3]],
                "",
                "Do-not-claim notes: do not claim production readiness, APT detection, confirmed compromise, actor attribution, complete TGN/TGAT, or SIEM/SOAR replacement.",
                "",
            ]
        )
    return "\n".join(lines)

