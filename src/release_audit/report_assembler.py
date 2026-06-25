from __future__ import annotations

import json
from pathlib import Path


CAUTION = "Cyber TGNN AI is a defensive analyst-support MVP. It is not production-ready, not SIEM/SOAR replacement, not APT detection, not confirmed compromise detection, not actor attribution, and does not execute automated response."


def assemble_release_reports(project_root: str | Path = ".", audit_summary: dict | None = None) -> dict[str, object]:
    root = Path(project_root)
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    router_summary = _read_json(root / "reports" / "decision_router" / "router_summary.json")
    status = _status_excerpt(root / "PROJECT_STATUS.md")
    final_report = _final_report(router_summary, status)
    summary = _release_summary(router_summary, audit_summary or {})
    (docs / "final_technical_report.md").write_text(final_report, encoding="utf-8")
    (docs / "release_candidate_summary.md").write_text(summary, encoding="utf-8")
    return {"final_technical_report": str(docs / "final_technical_report.md"), "release_candidate_summary": str(docs / "release_candidate_summary.md")}


def _final_report(router: dict, status: str) -> str:
    return f"""# Cyber TGNN AI - Final Technical Report

## Executive Summary

Cyber TGNN AI is a defensive graph-temporal analyst-support MVP for enriching security telemetry with graph construction, temporal analysis, anomaly scoring, candidate-chain analysis, neural temporal baselines, and evidence-aware model routing.

## Scope and Non-Claims

- not production-ready
- not SIEM replacement
- not SOAR replacement
- not APT detection
- not confirmed compromise detection
- not actor attribution
- no automated response

## System Architecture

- dataset adapters convert source-specific exports into a standard event schema.
- preprocessing cleans logs and creates stable event IDs.
- graph construction builds event-centered and entity-expanded graph tables.
- temporal processing creates windowed temporal edge streams.
- baseline ML and graph-enriched ML evaluate cautious detection prototypes.
- GNN-ready exports and static graph prototypes prepare neural graph experiments.
- TGNN-style temporal memory MVP explores temporal node memory without claiming full TGN/TGAT.
- anomaly, correlation, candidate-chain, SOC, MITRE, quality, dashboard, and decision-router layers package analyst-support outputs.

## Decision Router Snapshot

- predictions_loaded: {router.get('predictions_loaded', 'unavailable')}
- router_f1: {router.get('router_f1', 'unavailable')}
- best_single_model_f1: {router.get('best_single_model_f1', 'unavailable')}
- router_gain_over_best_single_f1: {router.get('router_gain_over_best_single_f1', 'unavailable')}
- high_confidence_precision: {router.get('high_confidence_precision', 'unavailable')}
- abstention_rate: {router.get('abstention_rate', 'unavailable')}

## Validation Snapshot

{status}

## Limitations

The project uses controlled and synthetic benchmarks in several stages. It is a reviewable MVP/demo package, not production SOC detection evidence.

## Caution

{CAUTION}
"""


def _release_summary(router: dict, audit: dict) -> str:
    return f"""# Release Candidate Summary

## Status

Cyber TGNN AI is packaged as a release-candidate MVP/demo for review.

## Key Outputs

- web demo: `web_demo/decision_router.html`
- decision-router data: `web_demo/demo_data/decision_router/`
- executive package: `demo_package/`
- release audit reports: `reports/release_candidate/`

## Audit Snapshot

- artifact_count: {audit.get('artifact_count', 'unavailable')}
- missing_artifacts: {audit.get('missing_count', 'unavailable')}
- claim_critical_count: {audit.get('critical_count', 'unavailable')}
- demo_valid: {audit.get('demo_valid', 'unavailable')}
- reproducibility_valid: {audit.get('reproducibility_valid', 'unavailable')}

## Router Snapshot

- router_f1: {router.get('router_f1', 'unavailable')}
- high_confidence_precision: {router.get('high_confidence_precision', 'unavailable')}
- abstention_rate: {router.get('abstention_rate', 'unavailable')}

## Caution

{CAUTION}
"""


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _status_excerpt(path: Path) -> str:
    if not path.exists():
        return "Validation status unavailable."
    text = path.read_text(encoding="utf-8", errors="ignore")
    return "Latest validation result includes `192 passed`." if "192 passed" in text else "Validation result should be checked in PROJECT_STATUS.md."
