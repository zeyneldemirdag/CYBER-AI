from __future__ import annotations

import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROHIBITED_SIGNALS = [
    "production-ready",
    "apt detection",
    "confirmed compromise",
    "confirmed attack",
    "actor attribution",
    "full tgn",
    "full tgat",
    "siem replacement",
    "soar replacement",
    "replaces siem",
    "replaces soar",
]


def build_evidence_traceability(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    claims = _base_claims(root)
    _write_csv(report / "claim_to_evidence_matrix.csv", claims)
    (docs / "claim_to_evidence_matrix.md").write_text(_matrix_md(claims), encoding="utf-8")
    supported = sum(row["evidence_status"] == "supported" for row in claims)
    high_risk = sum(row["risk_level"] == "high" for row in claims)
    summary = {
        "claim_count": len(claims),
        "supported_claim_count": supported,
        "high_risk_claim_count": high_risk,
        "caution": "Traceability suggestions do not remove claims automatically and do not add external citations.",
    }
    (report / "claim_traceability_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return {"claims": claims, **summary}


def build_metric_traceability(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    rows = [
        _metric("validation_count", "233 passed", "Sprint-35/36", "PROJECT_STATUS.md", "Full local pytest validation count.", "Local test coverage is not production validation.", "The current local validation suite reports 233 passed tests."),
        _metric("router_f1", "0.9157", "Sprint-28", "reports/decision_router/router_summary.json", "Evidence-aware router F1 in local controlled reports.", "Depends on existing benchmark setup.", "Router F1 was 0.9157 in the local Sprint-28 report."),
        _metric("best_single_model_f1", "0.8969", "Sprint-28", "reports/decision_router/router_summary.json", "Best single-model F1 baseline.", "Not a real-world SOC benchmark.", "Best single model F1 was 0.8969 in the same local report."),
        _metric("router_gain_over_best_single_f1", "0.0188", "Sprint-28", "reports/decision_router/router_summary.json", "Router gain over best single model.", "Small controlled gain; requires more validation.", "Router improved over best single model by 0.0188 F1 in local evaluation."),
        _metric("high_confidence_precision", "0.9383", "Sprint-28", "reports/decision_router/router_summary.json", "Precision for high-confidence routed cases.", "Calibration and dataset scope limit interpretation.", "High-confidence precision was 0.9383 in local reports."),
        _metric("abstention_rate", "0.1754", "Sprint-28", "reports/decision_router/router_summary.json", "Share of cases routed to abstention/uncertainty.", "Abstention policy is prototype logic.", "The router abstention rate was 0.1754 in local reports."),
        _metric("release_candidate_ready", "True", "Sprint-30", "reports/release_candidate/release_candidate_audit_summary.json", "Release-candidate audit readiness flag.", "Review readiness is not production readiness.", "Release candidate audit reported ready=True."),
        _metric("artifact_count", "100", "Sprint-30", "reports/release_candidate/release_candidate_audit_summary.json", "Audited artifact count.", "Artifact count changes as project evolves.", "Sprint-30 audited 100 artifacts."),
        _metric("missing_expected_artifacts", "0", "Sprint-30", "reports/release_candidate/release_candidate_audit_summary.json", "Expected artifact completeness.", "Only covers expected local artifact list.", "Missing expected artifacts were 0 in Sprint-30."),
        _metric("claim_critical_count", "0", "Sprint-30", "reports/release_candidate/claim_audit.json", "Claim audit critical findings.", "Audit is pattern-based and still needs human review.", "Claim audit critical count was 0."),
        _metric("sample_files_generated", "6", "Sprint-32", "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json", "Synthetic pilot sample files generated.", "Synthetic samples are not real pilot validation.", "Sprint-32 generated 6 synthetic sample files."),
        _metric("files_detected", "6", "Sprint-32", "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json", "Sample files detected by intake workflow.", "Only sample pack scope.", "Sprint-32 detected 6 sample files."),
        _metric("files_anonymized", "6", "Sprint-32", "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json", "Sample files anonymized.", "Synthetic values only.", "Sprint-32 anonymized 6 sample files."),
        _metric("shadow_pipeline_status", "completed", "Sprint-32", "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json", "Shadow-mode sample pipeline status.", "Not live SIEM/SOAR integration.", "Sprint-32 shadow-mode pipeline completed."),
        _metric("release_bundle_created", "True", "Sprint-34", "reports/release_packaging/sprint34_summary.json", "Portable release bundle generated.", "Packaging readiness only.", "Sprint-34 release bundle was created."),
        _metric("claim_safe_status", "pass", "Sprint-35", "reports/writing_package/sprint35_summary.json", "Writing package claim-safety audit result.", "Pattern audit does not replace expert review.", "Sprint-35 claim-safe writing audit passed."),
    ]
    _write_csv(report / "metric_traceability_table.csv", rows)
    (docs / "metric_traceability_table.md").write_text(_metrics_md(rows), encoding="utf-8")
    return {"metrics_traced": len(rows), "metrics": rows}


def _base_claims(root: Path) -> list[dict[str, str]]:
    return [
        _claim("C001", "Cyber TGNN AI provides an end-to-end graph-temporal analyst-support MVP.", "architecture", "docs/technical_whitepaper_en.md", "supported", "low", "Describe it as a defensive MVP/demo, not a production platform."),
        _claim("C002", "The project supports multiple exported telemetry formats through adapters.", "architecture", "src/dataset_adapters/", "supported", "low", "Keep wording tied to exported-file adapters."),
        _claim("C003", "The system generates graph and temporal edge outputs.", "architecture", "data/graph/ and data/pilot/graph/sample_pack/", "supported", "low", "Use graph/temporal output wording."),
        _claim("C004", "The decision router improved over the best single model in local controlled evaluation.", "metric", "reports/decision_router/router_summary.json", "supported", "medium", "State exact local metric and benchmark scope."),
        _claim("C005", "The pilot sample workflow generated and anonymized six synthetic files.", "experiment", "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json", "supported", "low", "Call it synthetic sample validation."),
        _claim("C006", "The release bundle is ready for portable review.", "release", "reports/release_packaging/sprint34_summary.json", "supported", "low", "Use portable review readiness, not product readiness."),
        _claim("C007", "The project is not production-ready.", "limitation", "docs/limitations_and_non_claims_master.md", "supported", "low", "Keep as explicit non-claim."),
        _claim("C008", "The project does not perform APT detection or actor attribution.", "limitation", "docs/limitations_and_non_claims_master.md", "supported", "high", "Keep as non-claim; avoid phrasing that implies detection."),
        _claim("C009", "External literature review is required before academic submission.", "future_work", "docs/technical_whitepaper_en.md", "supported", "low", "Use citation placeholders until external review is done."),
        _claim("C010", "Canonical TGN/TGAT experiments are future work only if justified.", "future_work", "docs/future_work_roadmap.md", "supported", "medium", "Avoid claiming complete TGN/TGAT implementation."),
        _claim("C011", "Production-ready detection is not claimed.", "limitation", "PROJECT_STATUS.md", "supported", "high", "Keep as non-claim and avoid positive production wording."),
        _claim("C012", "Literature positioning requires external citations.", "release", "docs/literature_review_plan.md", "needs_external_literature", "medium", "Add real citations after external literature review."),
    ]


def _claim(claim_id: str, text: str, claim_type: str, evidence_path: str, status: str, risk: str, safer: str) -> dict[str, str]:
    lower = text.lower()
    if any(signal in lower for signal in PROHIBITED_SIGNALS):
        risk = "high"
    return {
        "claim_id": claim_id,
        "claim_text": text,
        "claim_type": claim_type,
        "evidence_source": evidence_path,
        "evidence_path": evidence_path,
        "evidence_status": status,
        "risk_level": risk,
        "safer_rewording": safer,
    }


def _metric(name: str, value: str, sprint: str, report_path: str, interpretation: str, limitation: str, wording: str) -> dict[str, str]:
    return {
        "metric_name": name,
        "value": value,
        "sprint": sprint,
        "report_path": report_path,
        "interpretation": interpretation,
        "limitation": limitation,
        "safe_wording": wording,
    }


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _matrix_md(rows: list[dict[str, str]]) -> str:
    lines = ["# Claim-To-Evidence Matrix", "", "| Claim ID | Type | Claim | Evidence | Status | Risk | Safer Wording |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append(f"| {row['claim_id']} | {row['claim_type']} | {row['claim_text']} | `{row['evidence_path']}` | {row['evidence_status']} | {row['risk_level']} | {row['safer_rewording']} |")
    lines.append("\nHigh-risk rows are not removed automatically; they require cautious wording review.")
    return "\n".join(lines)


def _metrics_md(rows: list[dict[str, str]]) -> str:
    lines = ["# Metric Traceability Table", "", "| Metric | Value | Sprint | Source | Interpretation | Limitation | Safe Wording |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append(f"| {row['metric_name']} | {row['value']} | {row['sprint']} | `{row['report_path']}` | {row['interpretation']} | {row['limitation']} | {row['safe_wording']} |")
    return "\n".join(lines)

