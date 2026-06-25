from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from pilot_intake.pilot_demo_runner import run_sample_pilot_demo


def run_sprint32(args: argparse.Namespace) -> dict[str, object]:
    raw_dir = Path(args.raw_dir)
    report_dir = Path(args.report_dir)
    anonymized_dir = PROJECT_ROOT / "data" / "pilot" / "anonymized" / raw_dir.name
    processed_dir = PROJECT_ROOT / "data" / "pilot" / "processed" / raw_dir.name
    graph_dir = PROJECT_ROOT / "data" / "pilot" / "graph" / raw_dir.name

    summary = run_sample_pilot_demo(
        raw_dir=raw_dir,
        report_dir=report_dir,
        anonymized_dir=anonymized_dir,
        processed_dir=processed_dir,
        graph_dir=graph_dir,
        regenerate=args.regenerate,
        run_shadow=args.run_shadow_pipeline,
        shift_timestamps=args.shift_timestamps,
    )
    summary["output_dir"] = str(report_dir)
    summary["anonymized_dir"] = str(anonymized_dir)
    summary["processed_dir"] = str(processed_dir)
    summary["graph_dir"] = str(graph_dir)
    return summary


def _print_summary(summary: dict[str, object]) -> None:
    keys = [
        "sample_files_generated",
        "files_detected",
        "schemas_detected",
        "files_ready",
        "files_anonymized",
        "shadow_pipeline_status",
        "graph_outputs_created",
        "drift_status",
        "pilot_sample_e2e_status",
        "output_dir",
    ]
    for key in keys:
        value = summary.get(key)
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)
        print(f"{key}={value}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-32 pilot sample pack end-to-end validation.")
    parser.add_argument("--raw-dir", default="data/pilot/raw/sample_pack")
    parser.add_argument("--report-dir", default="reports/pilot_sample_e2e")
    parser.add_argument("--regenerate", action="store_true")
    parser.add_argument("--run-shadow-pipeline", action="store_true")
    parser.add_argument("--shift-timestamps", action="store_true")
    parser.add_argument("--max-rows", type=int, default=None, help="Reserved for compatibility with pilot runners.")
    parser.add_argument("--quick", action="store_true", help="Reserved for compatibility; sample pack remains deterministic.")
    return parser.parse_args()


if __name__ == "__main__":
    result = run_sprint32(parse_args())
    _print_summary(result)
