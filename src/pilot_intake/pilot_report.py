from __future__ import annotations

import json
from pathlib import Path


LIMITATIONS = [
    "exported files only",
    "no live SIEM integration",
    "no production claim",
    "no confirmed compromise",
    "no APT detection",
    "no automated response",
    "anonymization may remove some useful context",
]


def generate_pilot_report(
    manifest: dict,
    schemas: dict,
    validation: dict,
    anonymization: dict,
    pipeline: dict,
    drift: dict,
    report_dir: str | Path,
) -> dict[str, object]:
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    readiness = _readiness(validation, pipeline)
    summary = {
        "files_detected": manifest.get("file_count", 0),
        "schema_types": [item.get("detected_source_type") for item in schemas.get("schemas", [])],
        "intake_status": validation.get("summary", {}),
        "anonymized_files": anonymization.get("file_count", 0),
        "shadow_pipeline_status": pipeline.get("status", "skipped"),
        "drift_status": drift.get("status", "insufficient_data"),
        "pilot_readiness_status": readiness,
        "limitations": LIMITATIONS,
    }
    (report / "pilot_validation_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    (report / "pilot_limitations.json").write_text(json.dumps({"limitations": LIMITATIONS}, indent=2), encoding="utf-8")
    (report / "pilot_validation_report.md").write_text(_markdown(summary), encoding="utf-8")
    (report / "pilot_readiness_checklist.md").write_text(_checklist(summary), encoding="utf-8")
    return summary


def _readiness(validation: dict, pipeline: dict) -> str:
    counts = validation.get("summary", {})
    if counts.get("not_ready", 0):
        return "not_ready"
    if pipeline.get("status") == "completed":
        return "ready_with_warnings" if counts.get("ready_with_warnings", 0) else "ready"
    return "ready_with_warnings"


def _markdown(summary: dict[str, object]) -> str:
    return f"""# Pilot External Telemetry Validation Report

## Input Files

- files_detected: {summary['files_detected']}

## Schema Detection

- schema_types: {summary['schema_types']}

## Anonymization

- anonymized_files: {summary['anonymized_files']}
- Sensitive identifiers are deterministically anonymized in public outputs.

## Intake Validation

- intake_status: {summary['intake_status']}

## Shadow-Mode Pipeline

- shadow_pipeline_status: {summary['shadow_pipeline_status']}

## Distribution Drift

- drift_status: {summary['drift_status']}

## Decision Router Eligibility

Pilot outputs are eligible only after sufficient clean logs, graph outputs, and temporal edges exist. This sprint does not retrain or claim production detection.

## Limitations

{chr(10).join(f'- {item}' for item in LIMITATIONS)}

## Recommended Next Steps

- provide richer telemetry
- include DNS/proxy/endpoint logs
- include analyst labels if available
- validate with real SOC analyst feedback
- run dashboard export after pilot outputs
"""


def _checklist(summary: dict[str, object]) -> str:
    return f"""# Pilot Readiness Checklist

- Files detected: {summary['files_detected']}
- Schemas detected: {summary['schema_types']}
- Anonymization complete: {summary['anonymized_files']}
- Shadow pipeline status: {summary['shadow_pipeline_status']}
- Drift status: {summary['drift_status']}
- Pilot readiness: {summary['pilot_readiness_status']}

Do not treat pilot outputs as confirmed compromise, APT detection, actor attribution, or production detection.
"""
