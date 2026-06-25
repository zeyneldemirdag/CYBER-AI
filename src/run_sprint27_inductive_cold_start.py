from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd

from lab_benchmark.hard_negative_generator import generate_hard_negative_events
from lab_benchmark.inductive_protocols import apply_inductive_protocol, first_k_event_positions
from lab_benchmark.lab_neural_exporter import FEATURE_NAMES, _build_temporal_events
from neural_temporal.cold_start import apply_cold_start_strategy, identify_unseen_entities
from neural_temporal.cold_start_diagnostics import write_cold_start_diagnostics
from neural_temporal.feature_based_initialization import build_initialization_features, save_initialization_feature_schema
from neural_temporal.inductive_evaluation import CAUTION, evaluate_inductive_predictions, summarize_inductive_results, write_limitations
from neural_temporal.type_aware_memory import build_node_type_table, report_node_type_distribution


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "inductive_cold_start"
SPRINT26_UNSEEN_DROP = -0.3407


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def parse_seeds(value: str) -> list[int]:
    return [int(item) for item in parse_csv(value)]


def run_sprint27(args: argparse.Namespace) -> dict[str, object]:
    started = time.perf_counter()
    if args.quick:
        args.protocols = "mixed_unseen_entity_test"
        args.scale = "tiny"
        args.seeds = "42"
        args.epochs = 2
        args.patience = 1
        args.cold_start_strategies = "zero_memory,type_aware"
        args.models = "mlp,static_embedding,temporal_memory"
        args.generate = True
        args.max_train_events = args.max_train_events or 96
        args.max_validation_events = args.max_validation_events or 32
        args.max_test_events = args.max_test_events or 32

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    protocols = parse_csv(args.protocols)
    strategies = parse_csv(args.cold_start_strategies)
    models = parse_csv(args.models)
    seeds = parse_seeds(args.seeds)
    protocol_summaries = []
    model_frames = []
    first_k_frames = []
    strategy_frames = []
    total_events = 0
    unseen_counts: dict[str, int] = {}

    for protocol in protocols:
        result = _run_protocol(protocol, args.scale, strategies, models, seeds, output_dir, args)
        protocol_summaries.append(result["summary"])
        model_frames.append(result["comparison"])
        first_k_frames.append(result["first_k"])
        strategy_frames.append(result["strategy_metrics"])
        total_events += int(result["summary"]["total_events"])
        unseen_counts[protocol] = int(result["summary"]["unseen_entity_count"])
        if _runtime_limited(started, args.max_runtime_minutes):
            break

    model_comparison = pd.concat(model_frames, ignore_index=True) if model_frames else pd.DataFrame()
    model_comparison.to_csv(output_dir / "model_comparison_by_protocol.csv", index=False)
    pd.DataFrame(protocol_summaries).to_csv(output_dir / "protocol_comparison.csv", index=False)
    pd.concat(first_k_frames, ignore_index=True).to_csv(output_dir / "first_k_event_metrics.csv", index=False)
    pd.concat(strategy_frames, ignore_index=True).to_csv(output_dir / "cold_start_strategy_comparison.csv", index=False)
    (output_dir / "cold_start_recovery_curves.csv").write_text((output_dir / "first_k_event_metrics.csv").read_text(encoding="utf-8"), encoding="utf-8")
    aggregate = summarize_inductive_results(model_comparison)
    overall = {
        "protocols_evaluated": [summary["protocol"] for summary in protocol_summaries],
        "scale": args.scale,
        "total_events": total_events,
        "total_runs_completed": int(len(model_comparison) * max(1, len(seeds))),
        "total_runs_skipped": 0,
        "best_model_overall": aggregate["best_model_overall"],
        "best_cold_start_strategy": aggregate["best_cold_start_strategy"],
        "unseen_entity_counts": unseen_counts,
        "unseen_entity_f1_by_model": _metric_map(model_comparison, "unseen_entity_f1_mean"),
        "seen_entity_f1_by_model": _metric_map(model_comparison, "seen_entity_f1_mean"),
        "first_k_event_f1_by_model": _first_k_map(output_dir / "first_k_event_metrics.csv"),
        "temporal_cold_start_gain_over_static_f1": aggregate["temporal_cold_start_gain_over_static_f1"],
        "temporal_cold_start_gain_over_static_pr_auc": None,
        "feature_init_gain_over_zero_memory": aggregate["feature_init_gain_over_zero_memory"],
        "type_aware_gain_over_zero_memory": aggregate["type_aware_gain_over_zero_memory"],
        "hybrid_gain_over_zero_memory": aggregate["hybrid_gain_over_zero_memory"],
        "unseen_drop_reduction": aggregate["unseen_drop_reduction"],
        "runtime_limited_mode": _runtime_limited(started, args.max_runtime_minutes),
        "final_interpretation": _interpret(aggregate),
        "recommended_next_sprint": "Use larger controlled benchmarks or real SIEM export telemetry before claiming temporal cold-start advantage.",
        "caution": CAUTION,
    }
    _write_json(output_dir / "overall_sprint27_summary.json", overall)
    _write_overall_report(output_dir / "overall_sprint27_report.md", overall)
    _write_sprint26_comparison(output_dir / "sprint26_vs_sprint27_comparison.md", overall)
    write_limitations(output_dir / "limitations.json")
    print(f"protocols_evaluated={overall['protocols_evaluated']}")
    print(f"scale={args.scale}")
    print(f"total_events={overall['total_events']}")
    print(f"unseen_entity_counts={overall['unseen_entity_counts']}")
    print(f"best_cold_start_strategy={overall['best_cold_start_strategy']}")
    print(f"best_model_overall={overall['best_model_overall']}")
    print(f"unseen_entity_f1={overall['unseen_entity_f1_by_model']}")
    print(f"first_k_event_f1={overall['first_k_event_f1_by_model']}")
    print(f"temporal_cold_start_gain_over_static_f1={overall['temporal_cold_start_gain_over_static_f1']}")
    print(f"final_interpretation={overall['final_interpretation']}")
    print(f"output_dir={output_dir}")
    return overall


def _run_protocol(protocol: str, scale: str, strategies: list[str], models: list[str], seeds: list[int], output_dir: Path, args: argparse.Namespace) -> dict[str, object]:
    raw_events = generate_hard_negative_events(scale=scale)
    split = apply_inductive_protocol(raw_events, protocol)
    temporal, node_index, edge_index = _build_temporal_events(split.events)
    temporal = _limit_splits(temporal, args)
    node_type_table = build_node_type_table(node_index)
    protocol_dir = output_dir / protocol / scale
    protocol_dir.mkdir(parents=True, exist_ok=True)
    temporal.to_csv(protocol_dir / "temporal_events.csv", index=False)
    node_index.to_csv(protocol_dir / "node_index.csv", index=False)
    edge_index.to_csv(protocol_dir / "edge_type_index.csv", index=False)
    node_type_table.to_csv(protocol_dir / "node_type_table.csv", index=False)
    report_node_type_distribution(node_type_table, output_dir / "node_type_distribution.csv")
    train = temporal[temporal["split"] == "train"]
    validation = temporal[temporal["split"] == "validation"]
    test = temporal[temporal["split"] == "test"]
    unseen = identify_unseen_entities(train, validation, test)
    protocol_predictions = []
    protocol_comparisons = []
    protocol_first_k = []
    strategy_metric_frames = []
    cold_frames = []
    for strategy in strategies:
        cold_events, cold_summary = apply_cold_start_strategy(temporal, strategy, {"memory_dim": 16, "seed": 42})
        cold_events["first_seen_position"] = first_k_event_positions(cold_events)
        features, feature_names = build_initialization_features(cold_events, node_type_table, None)
        save_initialization_feature_schema(protocol_dir / "initialization_feature_schema.json", feature_names)
        result = evaluate_inductive_predictions(cold_events, protocol, [strategy], models, seeds, protocol_dir / strategy)
        diagnostics = write_cold_start_diagnostics(cold_events, result["predictions"], protocol_dir / strategy)
        comparison = result["comparison"]
        comparison["protocol"] = protocol
        protocol_comparisons.append(comparison)
        first_k = result["first_k"]
        first_k["protocol"] = protocol
        first_k["cold_start_strategy"] = strategy
        protocol_first_k.append(first_k)
        strategy_metrics = pd.read_csv(protocol_dir / strategy / "cold_start_strategy_metrics.csv")
        strategy_metrics["protocol"] = protocol
        strategy_metric_frames.append(strategy_metrics)
        protocol_predictions.append(result["predictions"])
        cold_frames.append(cold_events)
        _write_json(protocol_dir / strategy / "cold_start_summary.json", {**cold_summary, **diagnostics, "initialization_feature_count": len(features.columns)})
    combined_cold = pd.concat(cold_frames, ignore_index=True) if cold_frames else temporal
    combined_cold.drop_duplicates(subset=["event_index", "split"], keep="first").to_csv(output_dir / "unseen_entity_summary_source_events.csv", index=False)
    comparison = pd.concat(protocol_comparisons, ignore_index=True) if protocol_comparisons else pd.DataFrame()
    first_k = pd.concat(protocol_first_k, ignore_index=True) if protocol_first_k else pd.DataFrame()
    strategy_metrics = pd.concat(strategy_metric_frames, ignore_index=True) if strategy_metric_frames else pd.DataFrame()
    summary = {
        "protocol": protocol,
        "scale": scale,
        "total_events": int(len(temporal)),
        "unseen_entity_count": int(unseen["test_unseen_count"]),
        "train_entity_count": int(len(unseen["train_entities"])),
        "best_model": summarize_inductive_results(comparison)["best_model_overall"],
        "best_cold_start_strategy": summarize_inductive_results(comparison)["best_cold_start_strategy"],
        "caution": CAUTION,
    }
    _write_json(protocol_dir / "protocol_summary.json", summary)
    return {"summary": summary, "comparison": comparison, "first_k": first_k, "strategy_metrics": strategy_metrics}


def _limit_splits(frame: pd.DataFrame, args: argparse.Namespace) -> pd.DataFrame:
    limits = {"train": args.max_train_events, "validation": args.max_validation_events, "test": args.max_test_events}
    parts = []
    for split, subset in frame.groupby("split", sort=False):
        limit = limits.get(split)
        parts.append(subset.head(limit).copy() if limit else subset.copy())
    return pd.concat(parts, ignore_index=True).sort_values(["timestamp_numeric", "event_index"]).reset_index(drop=True)


def _metric_map(frame: pd.DataFrame, column: str) -> dict[str, float]:
    if frame.empty or column not in frame.columns:
        return {}
    grouped = frame.groupby("model_name")[column].mean().reset_index()
    return {str(row["model_name"]): float(row[column]) for _, row in grouped.iterrows()}


def _first_k_map(path: Path) -> dict[str, float]:
    if not path.exists():
        return {}
    frame = pd.read_csv(path)
    if frame.empty:
        return {}
    grouped = frame.groupby("model_name")["f1"].mean().reset_index()
    return {str(row["model_name"]): float(row["f1"]) for _, row in grouped.iterrows()}


def _interpret(aggregate: dict[str, object]) -> str:
    gain = aggregate.get("temporal_cold_start_gain_over_static_f1")
    if gain is None:
        return "inconclusive_due_to_scale_runtime"
    if gain > 0.05:
        return "cold_start_temporal_memory_improved"
    if gain > -0.05:
        return "mixed_or_marginal_change"
    return "no_clear_cold_start_improvement"


def _write_overall_report(path: Path, overall: dict[str, object]) -> None:
    text = f"""# Sprint-27 Inductive Cold-Start Temporal Generalization Report

## Summary

- protocols_evaluated: {overall['protocols_evaluated']}
- scale: {overall['scale']}
- best_model_overall: {overall['best_model_overall']}
- best_cold_start_strategy: {overall['best_cold_start_strategy']}
- temporal_cold_start_gain_over_static_f1: {overall['temporal_cold_start_gain_over_static_f1']}
- final_interpretation: {overall['final_interpretation']}

## Caution

{CAUTION}
"""
    path.write_text(text, encoding="utf-8")


def _write_sprint26_comparison(path: Path, overall: dict[str, object]) -> None:
    text = f"""# Sprint-26 vs Sprint-27 Comparison

## Sprint-26 Unseen Entity Result

- Temporal memory dropped by {SPRINT26_UNSEEN_DROP} F1 against static embedding under unseen-entity testing.

## Sprint-27 Result

- temporal_cold_start_gain_over_static_f1: {overall['temporal_cold_start_gain_over_static_f1']}
- feature_init_gain_over_zero_memory: {overall['feature_init_gain_over_zero_memory']}
- type_aware_gain_over_zero_memory: {overall['type_aware_gain_over_zero_memory']}
- hybrid_gain_over_zero_memory: {overall['hybrid_gain_over_zero_memory']}
- final_interpretation: {overall['final_interpretation']}

## Interpretation

Sprint-27 reports cold-start improvements, regressions, or inconclusive behavior without forcing temporal memory superiority.
"""
    path.write_text(text, encoding="utf-8")


def _runtime_limited(started: float, max_runtime_minutes: float | None) -> bool:
    if not max_runtime_minutes:
        return False
    return (time.perf_counter() - started) / 60.0 >= max_runtime_minutes


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-27 inductive cold-start temporal generalization benchmark.")
    parser.add_argument("--protocols", default="unseen_ip_test,unseen_user_test,unseen_host_test,unseen_process_test,mixed_unseen_entity_test,shared_plus_unseen_hard_negative")
    parser.add_argument("--scale", choices=["tiny", "small", "medium"], default="tiny")
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--cold-start-strategies", default="zero_memory,learned_unknown,type_aware,feature_init,hybrid")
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
    run_sprint27(parse_args())


if __name__ == "__main__":
    main()
