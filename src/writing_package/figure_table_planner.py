from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_figure_table_plan(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    figures = [
        _item("Figure", "Overall architecture pipeline", "Show end-to-end MVP flow.", "README.md, docs/architecture_overview.md", "generated_or_planned", "Methodology"),
        _item("Figure", "Telemetry intake and anonymization workflow", "Explain pilot file safety workflow.", "docs/pilot_data_privacy_and_anonymization.md", "planned", "Data Intake"),
        _item("Figure", "Graph-temporal representation schema", "Show event/entity/temporal edge concepts.", "data/graph/, docs/final_technical_report.md", "planned", "Methodology"),
        _item("Figure", "Multi-source correlation flow", "Explain correlation layer.", "reports/lab_correlation/", "planned", "Methodology"),
        _item("Figure", "APT-like candidate chain logic", "Clarify candidate chain vs confirmed chain.", "reports/apt_like_correlation/", "planned", "Methodology"),
        _item("Figure", "Neural baseline comparison protocol", "Show controlled baseline setup.", "reports/neural_temporal_baseline/", "planned", "Experiments"),
        _item("Figure", "Decision router workflow", "Show model agreement/routing.", "reports/decision_router/", "planned", "Decision Router"),
        _item("Figure", "SOC decision card dashboard", "Show dashboard UI.", "web_demo/decision_router.html", "generated", "Dashboard"),
        _item("Figure", "Pilot intake shadow-mode workflow", "Show sample E2E flow.", "reports/pilot_sample_e2e/", "generated_or_planned", "Pilot Validation"),
        _item("Figure", "Release/handoff package flow", "Show review packaging.", "reports/handoff/, reports/release_packaging/", "generated_or_planned", "Release"),
    ]
    tables = [
        _item("Table", "Supported telemetry sources", "List source adapters.", "src/dataset_adapters/", "generated_or_planned", "System Overview"),
        _item("Table", "Sprint/module summary", "Summarize project scope.", "PROJECT_STATUS.md", "planned", "Overview"),
        _item("Table", "Model comparison summary", "Summarize local model reports.", "reports/*/metrics.json", "planned", "Results"),
        _item("Table", "Decision router metrics", "Trace router metrics.", "reports/decision_router/router_summary.json", "generated", "Results"),
        _item("Table", "Benchmark protocol comparison", "Compare hard-negative/cold-start protocols.", "reports/hard_negative_benchmark/, reports/inductive_cold_start/", "planned", "Experiments"),
        _item("Table", "Claim/non-claim matrix", "Preserve claim safety.", "docs/claim_to_evidence_matrix.md", "generated", "Limitations"),
        _item("Table", "Limitations and mitigation", "Show known risks.", "docs/limitations_and_non_claims_master.md", "generated", "Discussion"),
        _item("Table", "Future work roadmap", "Show next steps.", "docs/future_work_roadmap.md", "generated", "Future Work"),
    ]
    payload = {"figures": figures, "tables": tables, "figure_count": len(figures), "table_count": len(tables)}
    (report / "figure_table_plan.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (docs / "figure_and_table_plan.md").write_text(_md(figures, tables), encoding="utf-8")
    return payload


def _item(kind: str, title: str, purpose: str, inputs: str, status: str, location: str) -> dict[str, str]:
    return {"kind": kind, "title": title, "purpose": purpose, "input_files_needed": inputs, "generated_or_missing": status, "recommended_location": location}


def _md(figures: list[dict[str, str]], tables: list[dict[str, str]]) -> str:
    lines = ["# Figure And Table Plan", "", "## Figures", "", "| Title | Purpose | Inputs | Status | Location |", "| --- | --- | --- | --- | --- |"]
    for row in figures:
        lines.append(f"| {row['title']} | {row['purpose']} | `{row['input_files_needed']}` | {row['generated_or_missing']} | {row['recommended_location']} |")
    lines.extend(["", "## Tables", "", "| Title | Purpose | Inputs | Status | Location |", "| --- | --- | --- | --- | --- |"])
    for row in tables:
        lines.append(f"| {row['title']} | {row['purpose']} | `{row['input_files_needed']}` | {row['generated_or_missing']} | {row['recommended_location']} |")
    return "\n".join(lines)

