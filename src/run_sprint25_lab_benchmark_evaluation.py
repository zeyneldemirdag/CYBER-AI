from __future__ import annotations

import argparse
import json
from pathlib import Path

from lab_benchmark.lab_model_comparison import run_lab_model_comparison
from lab_benchmark.lab_neural_exporter import export_lab_neural_temporal_dataset
from lab_benchmark.lab_scaling_generator import load_or_generate_scale


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "lab_benchmark_evaluation"
CAUTION = "Real chronological lab benchmark evaluation uses synthetic controlled telemetry. It is suitable for prototype validation, not production performance claims."


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def parse_seeds(value: str) -> list[int]:
    return [int(item) for item in parse_csv(value)]


def run_sprint25(args: argparse.Namespace) -> dict[str, object]:
    if args.quick:
        args.scale = "tiny"
        args.seeds = "42"
        args.epochs = 2
        args.patience = 1
        args.max_train_events = args.max_train_events or 96
        args.max_validation_events = args.max_validation_events or 24
        args.max_test_events = args.max_test_events or 24
    events, metadata = load_or_generate_scale(args.scale, generate_scale=args.generate_scale, project_root=PROJECT_ROOT)
    export = export_lab_neural_temporal_dataset(events, args.scale, PROJECT_ROOT, args.train_ratio, args.validation_ratio, args.test_ratio)
    output_root = Path(args.output_dir)
    scale_dir = output_root / args.scale
    scale_dir.mkdir(parents=True, exist_ok=True)
    comparison = run_lab_model_comparison(
        export["dataset_dir"],
        scale_dir,
        parse_csv(args.models),
        parse_seeds(args.seeds),
        epochs=args.epochs,
        patience=args.patience,
        device_name=args.device,
        max_train_events=args.max_train_events,
        max_validation_events=args.max_validation_events,
        max_test_events=args.max_test_events,
    )
    benefit = comparison["temporal_benefit"]
    leakage = export["leakage_audit"]
    summary = {
        "scale": args.scale,
        "total_events": int(export["row_count"]),
        "total_scenarios": int(events["scenario_id"].nunique()),
        "leakage_status": leakage["status"],
        "best_model_by_mean_f1": comparison["best_by_f1"].get("model_name"),
        "best_model_by_mean_pr_auc": comparison["best_by_pr_auc"].get("model_name"),
        "temporal_gain_f1": benefit["temporal_gain_f1"],
        "temporal_gain_pr_auc": benefit["temporal_gain_pr_auc"],
        "final_interpretation": benefit["final_interpretation"],
        "runtime_limited_mode": bool(args.max_train_events or args.max_validation_events or args.max_test_events),
        "metadata": metadata,
        "caution": CAUTION,
    }
    write_json(scale_dir / "lab_evaluation_summary.json", summary)
    write_json(scale_dir / "limitations.json", {"not_production": True, "not_full_tgn_tgat": True, "not_apt_detection": True, "caution": CAUTION})
    _write_lab_report(scale_dir / "lab_evaluation_report.md", summary)
    _write_lab_vs_cicids(output_root / "lab_vs_cicids_comparison.md", summary)
    overall = {
        "scales_evaluated": [args.scale],
        "best_scale": args.scale,
        "total_runs_completed": int(len(comparison["per_seed"])),
        "total_runs_skipped": 0,
        "best_model_overall": summary["best_model_by_mean_f1"],
        "temporal_gain_summary": benefit,
        "leakage_statuses": {args.scale: leakage["status"]},
        "final_interpretation": summary["final_interpretation"],
        "recommended_next_sprint": "Sprint-26 expand lab benchmark or add real SIEM exports before stronger neural temporal claims",
        "caution": CAUTION,
    }
    write_json(output_root / "overall_sprint25_summary.json", overall)
    print(f"scale={summary['scale']}")
    print(f"total_events={summary['total_events']}")
    print(f"total_scenarios={summary['total_scenarios']}")
    print(f"leakage_status={summary['leakage_status']}")
    print(f"best_model_by_mean_f1={summary['best_model_by_mean_f1']}")
    print(f"best_model_by_mean_pr_auc={summary['best_model_by_mean_pr_auc']}")
    print(f"temporal_gain_f1={summary['temporal_gain_f1']}")
    print(f"temporal_gain_pr_auc={summary['temporal_gain_pr_auc']}")
    print(f"final_interpretation={summary['final_interpretation']}")
    print(f"output_dir={scale_dir}")
    return summary


def _write_lab_report(path: Path, summary: dict[str, object]) -> None:
    text = f"""# Sprint-25 Lab Benchmark Evaluation Report

## Summary

- scale: {summary['scale']}
- total_events: {summary['total_events']}
- total_scenarios: {summary['total_scenarios']}
- leakage_status: {summary['leakage_status']}
- best_model_by_mean_f1: {summary['best_model_by_mean_f1']}
- best_model_by_mean_pr_auc: {summary['best_model_by_mean_pr_auc']}
- temporal_gain_f1: {summary['temporal_gain_f1']}
- temporal_gain_pr_auc: {summary['temporal_gain_pr_auc']}
- final_interpretation: {summary['final_interpretation']}

## Caution

{CAUTION}
"""
    path.write_text(text, encoding="utf-8")


def _write_lab_vs_cicids(path: Path, summary: dict[str, object]) -> None:
    text = f"""# Lab Benchmark vs Pseudo-CICIDS Comparison

## Sprint-24C Pseudo-CICIDS Summary

- Static embedding was best in completed runtime-limited pseudo-temporal runs.
- temporal_gain_f1 was negative.
- temporal_gain_pr_auc was negative.

## Sprint-25 Lab Benchmark Summary

- best_model: {summary['best_model_by_mean_f1']}
- temporal_gain_f1: {summary['temporal_gain_f1']}
- temporal_gain_pr_auc: {summary['temporal_gain_pr_auc']}
- leakage_status: {summary['leakage_status']}
- interpretation: {summary['final_interpretation']}

## Interpretation

Lab benchmark results are synthetic and controlled. They are more temporally meaningful than pseudo-CICIDS plumbing, but they still do not establish production detection performance.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-25 real chronological lab benchmark evaluation.")
    parser.add_argument("--scale", choices=["tiny", "small", "medium", "large", "large_if_feasible"], default="tiny")
    parser.add_argument("--generate-scale", action="store_true")
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--seeds", default="42,52,62")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--patience", type=int, default=3)
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--validation-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--max-train-events", type=int, default=None)
    parser.add_argument("--max-validation-events", type=int, default=None)
    parser.add_argument("--max-test-events", type=int, default=None)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    run_sprint25(parse_args())


if __name__ == "__main__":
    main()
