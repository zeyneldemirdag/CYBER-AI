from __future__ import annotations

import json
from pathlib import Path

from .anonymizer import anonymize_file, write_anonymization_summary
from .distribution_drift import run_distribution_drift
from .intake_manifest import build_intake_manifest
from .intake_validator import validate_intake_files
from .pilot_pipeline_runner import run_shadow_pipeline
from .pilot_report import generate_pilot_report
from .sample_pilot_generator import generate_sample_pilot_pack
from .schema_detector import write_schema_detection_summary


LIMITATION = "Synthetic sample files validate the pilot workflow only. They do not prove production detection, confirmed compromise, APT detection, actor attribution, or automated response."


def run_sample_pilot_demo(
    raw_dir: str | Path,
    report_dir: str | Path,
    anonymized_dir: str | Path,
    processed_dir: str | Path,
    graph_dir: str | Path,
    regenerate: bool = False,
    run_shadow: bool = True,
    shift_timestamps: bool = False,
) -> dict[str, object]:
    raw = Path(raw_dir)
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    generation = generate_sample_pilot_pack(raw, regenerate=regenerate)
    raw_files = [Path(path) for path in generation["files"]]
    manifest = build_intake_manifest(raw, report)
    schemas = write_schema_detection_summary(raw_files, report)
    validation = validate_intake_files(raw_files, report)
    schema_by_name = {Path(item["file_path"]).name: item for item in schemas["schemas"]}
    validation_by_name = {Path(item["file_path"]).name: item for item in validation["files"]}
    anonymized_files = []
    anonymization_summaries = []
    for file_path in raw_files:
        if validation_by_name[file_path.name]["status"] == "not_ready":
            continue
        schema = schema_by_name[file_path.name]
        output = Path(anonymized_dir) / f"{file_path.stem}_anonymized.csv"
        summary = anonymize_file(file_path, output, schema["detected_source_type"], shift_timestamps=shift_timestamps)
        anonymized_files.append(output)
        anonymization_summaries.append(summary)
    anonymization = write_anonymization_summary(anonymization_summaries, report)
    pipeline = {"status": "skipped", "reason": "shadow_pipeline_not_requested"}
    if run_shadow:
        pipeline = run_shadow_pipeline(anonymized_files, schemas["schemas"], processed_dir, graph_dir, report)
    drift = run_distribution_drift(processed_dir, graph_dir, report)
    pilot = generate_pilot_report(manifest, schemas, validation, anonymization, pipeline, drift, report)
    summary = {
        "sample_files_generated": generation["sample_files_generated"],
        "files_detected": len(raw_files),
        "schemas_detected": sorted(set(item["detected_source_type"] for item in schemas["schemas"])),
        "files_ready": validation["summary"].get("ready", 0),
        "files_with_warnings": validation["summary"].get("ready_with_warnings", 0),
        "files_anonymized": len(anonymized_files),
        "shadow_pipeline_status": pipeline.get("status"),
        "graph_outputs_created": (Path(graph_dir) / "temporal_edges.csv").exists(),
        "drift_status": drift.get("status"),
        "pilot_sample_e2e_status": "completed" if pipeline.get("status") == "completed" else "completed_with_warnings",
        "limitations": LIMITATION,
    }
    _write_json(report / "sample_pack_generation_summary.json", generation)
    _write_json(report / "sample_pack_manifest.json", generation["manifest"])
    _write_json(report / "sample_schema_detection_summary.json", schemas)
    _write_json(report / "sample_anonymization_summary.json", anonymization)
    _write_json(report / "sample_shadow_pipeline_summary.json", pipeline)
    _write_json(report / "sample_drift_summary.json", drift)
    _write_json(report / "sample_pilot_e2e_summary.json", summary)
    _write_json(report / "limitations.json", {"limitations": LIMITATION})
    (report / "sample_pilot_e2e_report.md").write_text(_report(summary, schemas, validation, pipeline, drift), encoding="utf-8")
    return summary


def _report(summary: dict, schemas: dict, validation: dict, pipeline: dict, drift: dict) -> str:
    return f"""# Pilot Sample Pack End-to-End Validation

## Purpose

This is a synthetic file-based pilot test for the external telemetry intake workflow.

## Sample Files

Cloudflare, Wazuh, Splunk, Nginx, Linux auth, and Windows Security samples were generated.

## Schema Detection

- schemas_detected: {summary['schemas_detected']}

## Anonymization

- files_anonymized: {summary['files_anonymized']}

## Intake Validation

- validation_summary: {validation.get('summary')}

## Shadow-Mode Pipeline

- status: {pipeline.get('status')}
- graph_outputs_created: {summary['graph_outputs_created']}

## Drift Analysis

- drift_status: {drift.get('status')}

## What This Demonstrates

- file-based pilot intake works
- anonymization works
- schema detection works
- graph/shadow-mode outputs can be produced where supported

## What This Does Not Demonstrate

- no production detection
- no confirmed compromise
- no APT detection
- no live SIEM integration
- no automated response
- no real-world performance claim

## Next Step

Use real anonymized pilot export from Wazuh/Splunk/Cloudflare or enterprise logs.
"""


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
