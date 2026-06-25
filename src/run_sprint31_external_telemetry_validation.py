from __future__ import annotations

import argparse
import json
from pathlib import Path

from pilot_intake.anonymizer import anonymize_file, write_anonymization_summary
from pilot_intake.distribution_drift import run_distribution_drift
from pilot_intake.intake_manifest import build_intake_manifest
from pilot_intake.intake_validator import validate_intake_files
from pilot_intake.pilot_pipeline_runner import run_shadow_pipeline
from pilot_intake.pilot_report import generate_pilot_report
from pilot_intake.schema_detector import detect_schema, write_schema_detection_summary


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def ensure_structure(args: argparse.Namespace) -> None:
    for directory in [args.raw_dir, args.anonymized_dir, args.processed_dir, args.graph_dir, args.report_dir, Path(args.report_dir) / "drift", Path(args.report_dir) / "shadow_mode"]:
        Path(directory).mkdir(parents=True, exist_ok=True)
    readme = Path(args.raw_dir) / "README_PLACE_EXPORTS_HERE.md"
    if not readme.exists():
        readme.write_text(
            """# Pilot Raw Exports

Put exported SIEM/Wazuh/Splunk/Cloudflare/firewall logs here.

- Do not put secrets, credentials, tokens, private keys, or passwords.
- Prefer CSV/JSON exports.
- Live API credentials are not required.
- Files will be analyzed in shadow-mode only.
- Outputs do not confirm compromise or attacks.
""",
            encoding="utf-8",
        )


def run_sprint31(args: argparse.Namespace) -> dict[str, object]:
    ensure_structure(args)
    raw_files = [path for path in sorted(Path(args.raw_dir).glob("*")) if path.is_file() and not path.name.startswith("README")]
    if not raw_files:
        payload = {"status": "skipped", "reason": "no_pilot_files", "raw_dir": str(args.raw_dir)}
        Path(args.report_dir).mkdir(parents=True, exist_ok=True)
        (Path(args.report_dir) / "skipped_no_pilot_files.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print("files_detected=0")
        print("pilot_readiness_status=skipped_no_pilot_files")
        print(f"output_dir={args.report_dir}")
        return payload

    manifest = build_intake_manifest(args.raw_dir, args.report_dir)
    schemas = write_schema_detection_summary(raw_files, args.report_dir)
    validation = validate_intake_files(raw_files, args.report_dir)
    schema_by_file = {Path(item["file_path"]).name: item for item in schemas["schemas"]}
    validation_by_file = {Path(item["file_path"]).name: item for item in validation["files"]}
    anonymized_files = []
    anonymization_summaries = []
    for raw_file in raw_files:
        status = validation_by_file.get(raw_file.name, {}).get("status")
        if status == "not_ready":
            continue
        schema = schema_by_file.get(raw_file.name, {"detected_source_type": "unknown"})
        output = Path(args.anonymized_dir) / f"{raw_file.stem}_anonymized.csv"
        summary = anonymize_file(
            raw_file,
            output,
            str(schema.get("detected_source_type", "unknown")),
            shift_timestamps=args.shift_timestamps,
            save_private_mapping=args.allow_private_mapping,
        )
        anonymized_files.append(output)
        anonymization_summaries.append(summary)
    anonymization = write_anonymization_summary(anonymization_summaries, args.report_dir)
    pipeline = {"status": "skipped", "reason": "run_shadow_pipeline_not_requested"}
    if args.run_shadow_pipeline:
        pipeline = run_shadow_pipeline(anonymized_files, schemas["schemas"], args.processed_dir, args.graph_dir, args.report_dir)
    drift = run_distribution_drift(args.processed_dir, args.graph_dir, args.report_dir)
    report = generate_pilot_report(manifest, schemas, validation, anonymization, pipeline, drift, args.report_dir)
    files_ready = validation["summary"].get("ready", 0)
    files_warn = validation["summary"].get("ready_with_warnings", 0)
    files_blocked = validation["summary"].get("not_ready", 0)
    print(f"files_detected={manifest['file_count']}")
    print(f"files_ready={files_ready}")
    print(f"files_with_warnings={files_warn}")
    print(f"files_blocked={files_blocked}")
    print(f"anonymized_files={len(anonymized_files)}")
    print(f"shadow_pipeline_status={pipeline.get('status')}")
    print(f"drift_status={drift.get('status')}")
    print(f"pilot_readiness_status={report.get('pilot_readiness_status')}")
    print(f"output_dir={args.report_dir}")
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-31 external telemetry validation.")
    parser.add_argument("--raw-dir", default=str(PROJECT_ROOT / "data" / "pilot" / "raw"))
    parser.add_argument("--anonymized-dir", default=str(PROJECT_ROOT / "data" / "pilot" / "anonymized"))
    parser.add_argument("--processed-dir", default=str(PROJECT_ROOT / "data" / "pilot" / "processed"))
    parser.add_argument("--graph-dir", default=str(PROJECT_ROOT / "data" / "pilot" / "graph"))
    parser.add_argument("--report-dir", default=str(PROJECT_ROOT / "reports" / "pilot_validation"))
    parser.add_argument("--shift-timestamps", action="store_true")
    parser.add_argument("--allow-private-mapping", action="store_true")
    parser.add_argument("--max-rows", type=int, default=None)
    parser.add_argument("--safe-skip-unsupported", action="store_true", default=True)
    parser.add_argument("--run-shadow-pipeline", action="store_true")
    parser.add_argument("--quick", action="store_true")
    return parser.parse_args()


def main() -> None:
    run_sprint31(parse_args())


if __name__ == "__main__":
    main()
