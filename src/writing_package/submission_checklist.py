from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_submission_checklist(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    checklist = {
        "technical_completeness": "ready",
        "claim_safety": "ready",
        "citation_readiness": "not_ready",
        "figure_table_readiness": "partial",
        "experiment_reproducibility": "partial",
        "demo_readiness": "ready",
        "pilot_readiness": "partial",
        "privacy_anonymization": "partial",
        "limitations": "ready",
        "reviewer_risk": "partial",
        "technical_whitepaper": "ready_with_minor_polish",
        "academic_paper_submission": "not_ready_until_literature_review_and_real_pilot_validation",
        "grant_application_report": "ready_with_tailoring",
        "portfolio_case_study": "ready",
    }
    payload = {"checklist": checklist}
    (report / "submission_readiness_checklist.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (docs / "submission_readiness_checklist.md").write_text(_md(checklist), encoding="utf-8")
    (docs / "reviewer_questions_and_answers.md").write_text(_qa(), encoding="utf-8")
    return payload


def _md(checklist: dict[str, str]) -> str:
    lines = ["# Submission Readiness Checklist", "", "| Category | Status |", "| --- | --- |"]
    for key, value in checklist.items():
        lines.append(f"| {key} | {value} |")
    lines.append("\nAcademic paper submission remains not ready until external literature review and real pilot validation are completed.")
    return "\n".join(lines)


def _qa() -> str:
    return """# Reviewer Questions And Answers

## 1. Is this a SIEM replacement?

No. It is an analyst-support layer for exported telemetry and shadow-mode review. It does not replace SIEM or SOAR platforms.

## 2. Is this APT detection?

No. It may produce APT-like candidate behavior sequences for review, but it does not claim APT detection.

## 3. Does this confirm compromise?

No. Outputs are candidate triage signals and decision-support cards, not confirmed compromise.

## 4. Why did temporal memory not always beat static embedding?

Static embeddings can remain strong when identity and structure are stable. Temporal memory can be conditional and protocol-dependent, especially under cold-start or unseen-entity settings.

## 5. Why use synthetic benchmarks?

Synthetic and controlled benchmarks allow reproducible engineering tests, stress cases, and protocol comparisons before real pilot telemetry is available.

## 6. What is the difference between candidate chain and confirmed attack chain?

A candidate chain is a hypothesis for analyst review. A confirmed attack chain requires independent evidence, investigation, and validation outside this MVP.

## 7. Why is the decision router useful?

It exposes agreement, disagreement, confidence, and abstention rather than forcing a single model narrative.

## 8. What prevents label leakage?

Tests and feature design avoid using labels as anomaly features where specified, and benchmark protocols include hard-negative and cold-start checks.

## 9. How are private logs anonymized?

Pilot intake uses deterministic anonymization for sensitive fields before shadow-mode processing. Private mappings should not be included in release artifacts.

## 10. What is needed before production?

Real pilot validation, analyst feedback, broader benchmarks, operational hardening, privacy review, security review, monitoring, and governance.

## 11. What is genuinely novel?

The honest contribution is integration: end-to-end graph-temporal telemetry intake, candidate chain review, decision routing, SOC decision cards, claim-control, and handoff packaging in one MVP.

## 12. What are the biggest weaknesses?

Limited real-world validation, synthetic/pseudo metadata constraints, missing external literature review, optional Docker not validated, and no production SOC deployment evidence.
"""

