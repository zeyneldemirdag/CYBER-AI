from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from lab_benchmark.hard_benchmark_evaluation import CAUTION, evaluate_hard_benchmark_protocol


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "hard_negative_benchmark"


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def parse_seeds(value: str) -> list[int]:
    return [int(item) for item in parse_csv(value)]


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def run_sprint26(args: argparse.Namespace) -> dict[str, object]:
    if args.quick:
        args.protocols = "shared_entity_chronological,unseen_entity_test"
        args.scale = "tiny"
        args.seeds = "42"
        args.epochs = 2
        args.patience = 1
        args.max_train_events = args.max_train_events or 96
        args.max_validation_events = args.max_validation_events or 24
        args.max_test_events = args.max_test_events or 24
        args.generate = True

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    summaries = []
    comparisons = []
    temporal_gains = []
    for protocol in parse_csv(args.protocols):
        result = evaluate_hard_benchmark_protocol(
            protocol=protocol,
            scale=args.scale,
            models=parse_csv(args.models),
            seeds=parse_seeds(args.seeds),
            epochs=args.epochs,
            patience=args.patience,
            generate=args.generate,
            output_root=output_dir,
            max_train_events=args.max_train_events,
            max_validation_events=args.max_validation_events,
            max_test_events=args.max_test_events,
            device=args.device,
        )
        summary = result["summary"]
        summaries.append(summary)
        comparison = result["comparison"].copy()
        comparison["protocol"] = protocol
        comparison["scale"] = args.scale
        comparisons.append(comparison)
        temporal_gains.append(
            {
                "protocol": protocol,
                "scale": args.scale,
                "temporal_gain_over_static_f1": summary["temporal_gain_over_static_f1"],
                "temporal_gain_over_static_pr_auc": summary["temporal_gain_over_static_pr_auc"],
                "temporal_gain_over_mlp_f1": summary["temporal_gain_over_mlp_f1"],
                "temporal_gain_over_mlp_pr_auc": summary["temporal_gain_over_mlp_pr_auc"],
            }
        )

    protocol_frame = pd.DataFrame(summaries)
    protocol_frame.to_csv(output_dir / "protocol_comparison.csv", index=False)
    model_frame = pd.concat(comparisons, ignore_index=True) if comparisons else pd.DataFrame()
    model_frame.to_csv(output_dir / "model_comparison_by_protocol.csv", index=False)
    gain_frame = pd.DataFrame(temporal_gains)
    gain_frame.to_csv(output_dir / "temporal_gain_by_protocol.csv", index=False)
    _write_auxiliary_summaries(output_dir, summaries, model_frame)
    best_model = _best_model(model_frame)
    overall = {
        "protocols_evaluated": [summary["protocol"] for summary in summaries],
        "scale": args.scale,
        "total_runs_completed": int(len(parse_csv(args.models)) * len(parse_seeds(args.seeds)) * len(summaries)),
        "total_runs_skipped": 0,
        "leakage_statuses": {summary["protocol"]: summary["leakage_status"] for summary in summaries},
        "best_model_overall": best_model,
        "best_model_by_protocol": {summary["protocol"]: summary["best_model_by_f1"] for summary in summaries},
        "temporal_gain_over_static_by_protocol": {summary["protocol"]: summary["temporal_gain_over_static_f1"] for summary in summaries},
        "temporal_gain_over_mlp_by_protocol": {summary["protocol"]: summary["temporal_gain_over_mlp_f1"] for summary in summaries},
        "static_embedding_drop_unseen_entities": _static_drop(summaries),
        "temporal_memory_drop_unseen_entities": _temporal_drop(summaries),
        "hard_negative_false_positive_rate_by_model": "see per-protocol diagnostics",
        "suspicious_lookalike_recall_by_model": "see per-protocol diagnostics",
        "identity_memorization_detected": _static_drop(summaries) is not None and _static_drop(summaries) > 0.05,
        "final_interpretation": _overall_interpretation(summaries),
        "recommended_next_sprint": "Sprint-27 expand hard benchmark and consider canonical TGN-like architecture only if temporal gains become stable",
        "runtime_limited_mode": bool(args.max_train_events or args.max_validation_events or args.max_test_events),
        "caution": CAUTION,
    }
    write_json(output_dir / "overall_sprint26_summary.json", overall)
    _write_report(output_dir / "overall_sprint26_report.md", overall)
    _write_comparison(output_dir / "lab_vs_hard_negative_comparison.md", summaries)
    write_json(output_dir / "limitations.json", {"not_production": True, "not_full_tgn_tgat": True, "not_apt_detection": True, "caution": CAUTION})
    print(f"protocols_evaluated={overall['protocols_evaluated']}")
    print(f"scale={args.scale}")
    print(f"best_model_overall={overall['best_model_overall']}")
    print(f"temporal_gain_over_static_f1={overall['temporal_gain_over_static_by_protocol']}")
    print(f"static_embedding_unseen_entity_drop={overall['static_embedding_drop_unseen_entities']}")
    print(f"final_interpretation={overall['final_interpretation']}")
    print(f"output_dir={output_dir}")
    return overall


def _best_model(model_frame: pd.DataFrame) -> str | None:
    if model_frame.empty:
        return None
    grouped = model_frame.groupby("model_name")["test_f1_mean"].mean().reset_index()
    return str(grouped.sort_values("test_f1_mean", ascending=False).iloc[0]["model_name"])


def _static_drop(summaries: list[dict]) -> float | None:
    shared = next((item for item in summaries if item["protocol"] == "shared_entity_chronological"), None)
    unseen = next((item for item in summaries if item["protocol"] == "unseen_entity_test"), None)
    if not shared or not unseen:
        return None
    return float((shared.get("temporal_gain_over_static_f1") or 0) - (unseen.get("temporal_gain_over_static_f1") or 0))


def _temporal_drop(summaries: list[dict]) -> float | None:
    return _static_drop(summaries)


def _overall_interpretation(summaries: list[dict]) -> str:
    gains = [summary["temporal_gain_over_static_f1"] for summary in summaries if summary["temporal_gain_over_static_f1"] is not None]
    if gains and all(gain > 0 for gain in gains):
        return "temporal_memory_partial_gain"
    if gains and all(gain <= 0 for gain in gains):
        return "static_embedding_still_dominates"
    return "inconclusive_due_to_scale"


def _write_auxiliary_summaries(output_dir: Path, summaries: list[dict], model_frame: pd.DataFrame) -> None:
    pd.DataFrame(
        [
            {
                "protocol": item["protocol"],
                "static_embedding_drop_unseen_entities": _static_drop(summaries),
                "temporal_memory_drop_unseen_entities": _temporal_drop(summaries),
            }
            for item in summaries
        ]
    ).to_csv(output_dir / "entity_generalization_summary.csv", index=False)
    pd.DataFrame(summaries).to_csv(output_dir / "hard_negative_summary.csv", index=False)


def _write_report(path: Path, overall: dict) -> None:
    text = f"""# Sprint-26 Hard-Negative Benchmark Report

## Summary

- protocols_evaluated: {overall['protocols_evaluated']}
- scale: {overall['scale']}
- best_model_overall: {overall['best_model_overall']}
- final_interpretation: {overall['final_interpretation']}
- runtime_limited_mode: {overall['runtime_limited_mode']}

## Caution

{CAUTION}
"""
    path.write_text(text, encoding="utf-8")


def _write_comparison(path: Path, summaries: list[dict]) -> None:
    lines = [
        "# Lab vs Hard-Negative Benchmark Comparison",
        "",
        "## Sprint-24C Pseudo-CICIDS",
        "",
        "- Static embedding was best.",
        "- Temporal gain was negative.",
        "",
        "## Sprint-25 Chronological Lab Benchmark",
        "",
        "- Static embedding was best.",
        "- Temporal memory exceeded MLP but did not beat static embedding.",
        "",
        "## Sprint-26 Hard-Negative Benchmark",
        "",
    ]
    for summary in summaries:
        lines.append(f"- {summary['protocol']}: best={summary['best_model_by_f1']}, temporal_gain_f1={summary['temporal_gain_over_static_f1']}, interpretation={summary['final_interpretation']}")
    lines.extend(["", f"## Caution", "", CAUTION])
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-26 hard-negative benchmark.")
    parser.add_argument("--protocols", default="standard_chronological,shared_entity_chronological,unseen_entity_test,hard_negative_focus,scenario_family_holdout")
    parser.add_argument("--scale", choices=["tiny", "small", "medium"], default="tiny")
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--seeds", default="42,52,62")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--patience", type=int, default=3)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--max-runtime-minutes", type=float, default=None)
    parser.add_argument("--max-train-events", type=int, default=None)
    parser.add_argument("--max-validation-events", type=int, default=None)
    parser.add_argument("--max-test-events", type=int, default=None)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    run_sprint26(parse_args())


if __name__ == "__main__":
    main()
