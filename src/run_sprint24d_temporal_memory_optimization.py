from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import math
import pandas as pd
import torch

from lab_benchmark.lab_benchmark_exporter import export_lab_benchmark
from neural_temporal.experiment_dataset import limit_frame, load_experiment_dataset
from neural_temporal.identity_mitigation import apply_identity_mitigation
from neural_temporal.memory_batching import build_conflict_aware_microbatches, validate_microbatch_chronology
from neural_temporal.models import NeuralTemporalMemoryBaseline
from neural_temporal.optimized_temporal_training import train_temporal_memory_optimized
from neural_temporal.reproducibility import set_global_seed
from neural_temporal.timestamp_artifact_audit import run_timestamp_artifact_audit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = PROJECT_ROOT / "data" / "neural_temporal" / "cicids2017_stratified"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "neural_temporal_optimization"
CAUTION = "Optimization and mitigation results are based on pseudo-temporal CICIDS2017 representation and do not establish real chronological network detection performance."


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def device_from(name: str) -> torch.device:
    if name == "auto" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device(name if name == "cuda" and torch.cuda.is_available() else "cpu")


def run_sprint24d(args: argparse.Namespace) -> dict[str, object]:
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    set_global_seed(args.seed)
    bundle = load_experiment_dataset(args.dataset_dir)
    effective_train = min(args.train_events, 1024)
    effective_validation = min(args.validation_events, 256)
    effective_test = min(args.test_events, 256)
    runtime_limited_mode = (effective_train, effective_validation, effective_test) != (args.train_events, args.validation_events, args.test_events)
    train = limit_frame(bundle.train, effective_train)
    validation = limit_frame(bundle.validation, effective_validation)
    test = limit_frame(bundle.test, effective_test)

    timestamp_audit = run_timestamp_artifact_audit(train, validation, test, output_dir)
    microbatches = build_conflict_aware_microbatches(train, max_batch_size=256)
    microbatch_validation = validate_microbatch_chronology(train, microbatches)
    write_json(output_dir / "microbatch_validation.json", microbatch_validation)

    modes = ["event_by_event", "conflict_aware_microbatch"] if args.batch_mode == "both" else [args.batch_mode]
    runtime_rows = []
    mode_results = {}
    started = time.perf_counter()
    for mode in modes:
        if _runtime_exceeded(started, args.max_runtime_minutes):
            continue
        model = NeuralTemporalMemoryBaseline(len(bundle.feature_names), _node_count(train, validation, test), bundle.edge_type_count, memory_dim=32, embedding_dim=16, hidden_dim=32, dropout=0.1)
        result = train_temporal_memory_optimized(
            model,
            *_compact_for_training(train, validation, test),
            feature_names=bundle.feature_names,
            output_dir=output_dir / "runs" / mode,
            device=device_from("cpu"),
            mode=mode,
            epochs=args.epochs,
            patience=args.patience,
            max_batch_size=256,
        )
        runtime_rows.append(result["runtime_profile"])
        mode_results[mode] = result

    runtime_frame = pd.DataFrame(runtime_rows)
    runtime_frame.to_csv(output_dir / "runtime_profile_comparison.csv", index=False)
    runtime_summary = _runtime_summary(runtime_frame)
    write_json(output_dir / "runtime_profile_summary.json", runtime_summary)

    identity_rows = []
    for strategy in parse_csv(args.identity_strategies):
        local_train, report = apply_identity_mitigation(train, strategy, {"bucket_count": 64, "top_k": 128, "seed": args.seed}, split="train")
        local_validation, _ = apply_identity_mitigation(validation, strategy, {"bucket_count": 64, "top_k": 128, "seed": args.seed}, split="validation")
        local_test, _ = apply_identity_mitigation(test, strategy, {"bucket_count": 64, "top_k": 128, "seed": args.seed}, split="test")
        if strategy == "identity_free":
            report["diagnostic_note"] = "represented as node identity masking for the current temporal model interface"
        if _runtime_exceeded(started, args.max_runtime_minutes):
            identity_rows.append({"strategy": strategy, **report, "run_status": "skipped_runtime_limit"})
            continue
        model = NeuralTemporalMemoryBaseline(len(bundle.feature_names), _node_count(local_train, local_validation, local_test), bundle.edge_type_count, memory_dim=16, embedding_dim=8, hidden_dim=16, dropout=0.1)
        result = train_temporal_memory_optimized(
            model,
            *_compact_for_training(local_train, local_validation, local_test),
            feature_names=bundle.feature_names,
            output_dir=output_dir / "identity_runs" / strategy,
            device=device_from("cpu"),
            mode="conflict_aware_microbatch",
            epochs=max(1, min(args.epochs, 2)),
            patience=1,
            max_batch_size=256,
        )
        identity_rows.append({"strategy": strategy, **report, "run_status": "completed", "validation_f1": result["validation_f1"], "test_f1": result["test_f1"]})

    identity_frame = pd.DataFrame(identity_rows)
    identity_frame.to_csv(output_dir / "identity_mitigation_results.csv", index=False)
    identity_summary = _identity_summary(identity_frame)
    write_json(output_dir / "identity_mitigation_summary.json", _json_safe(identity_summary))

    lab_summary = None
    if not args.skip_lab_benchmark_generation:
        lab_summary = export_lab_benchmark(PROJECT_ROOT, seed=args.seed)

    speedup = runtime_summary.get("measured_speedup")
    optimization_summary = {
        "event_by_event_runtime": _runtime_for(runtime_frame, "event_by_event"),
        "microbatch_runtime": _runtime_for(runtime_frame, "conflict_aware_microbatch"),
        "measured_speedup": speedup,
        "microbatch_chronology_status": microbatch_validation["status"],
        "best_identity_mitigation_strategy_by_validation_f1": identity_summary.get("best_strategy_by_validation_f1"),
        "identity_dependency_detected": identity_summary.get("identity_dependency_detected"),
        "timestamp_artifact_risk": timestamp_audit["artifact_risk"],
        "pseudo_metadata_used": True,
        "runtime_limited_mode": runtime_limited_mode,
        "requested_events": {"train": args.train_events, "validation": args.validation_events, "test": args.test_events},
        "effective_events": {"train": effective_train, "validation": effective_validation, "test": effective_test},
        "recommended_next_step": "Sprint-25 Real Chronological Lab Benchmark Evaluation",
        "lab_benchmark_summary": lab_summary,
        "caution": CAUTION,
    }
    write_json(output_dir / "optimization_summary.json", optimization_summary)
    _write_readiness_report(output_dir / "sprint25_readiness_report.md", optimization_summary)
    write_json(output_dir / "limitations.json", {"not_full_tgn_tgat": True, "not_production": True, "not_apt_detection": True, "caution": CAUTION})
    print(f"output_dir={output_dir}")
    print(f"microbatch_chronology_status={microbatch_validation['status']}")
    print(f"timestamp_artifact_risk={timestamp_audit['artifact_risk']}")
    print(f"runtime_limited_mode={runtime_limited_mode}")
    print(f"caution={CAUTION}")
    return optimization_summary


def _compact_for_training(train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    used = sorted(set(pd.concat([train["src_node_index"], train["dst_node_index"], validation["src_node_index"], validation["dst_node_index"], test["src_node_index"], test["dst_node_index"]]).astype(int).tolist()))
    node_map = {node: idx for idx, node in enumerate(used)}
    frames = []
    for frame in [train, validation, test]:
        local = frame.copy()
        local["src_node_index"] = local["src_node_index"].astype(int).map(node_map)
        local["dst_node_index"] = local["dst_node_index"].astype(int).map(node_map)
        frames.append(local)
    return frames[0], frames[1], frames[2]


def _node_count(*frames: pd.DataFrame) -> int:
    values = pd.concat([frame["src_node_index"] for frame in frames] + [frame["dst_node_index"] for frame in frames]).astype(int)
    return max(1, int(values.nunique()))


def _runtime_exceeded(started: float, max_minutes: float | None) -> bool:
    return bool(max_minutes is not None and ((time.perf_counter() - started) / 60.0) > max_minutes)


def _runtime_for(frame: pd.DataFrame, mode: str) -> float | None:
    row = frame[frame["mode"] == mode]
    return None if row.empty else float(row.iloc[0]["training_seconds"])


def _runtime_summary(frame: pd.DataFrame) -> dict[str, object]:
    event_runtime = _runtime_for(frame, "event_by_event")
    micro_runtime = _runtime_for(frame, "conflict_aware_microbatch")
    speedup = None
    if event_runtime and micro_runtime:
        speedup = round(event_runtime / micro_runtime, 3) if micro_runtime else None
    return {"measured_speedup": speedup, "modes_completed": frame["mode"].tolist() if not frame.empty else []}


def _identity_summary(frame: pd.DataFrame) -> dict[str, object]:
    status_column = "run_status" if "run_status" in frame.columns else "status"
    completed = frame[frame[status_column] == "completed"].copy() if not frame.empty else pd.DataFrame()
    if completed.empty or "validation_f1" not in completed:
        return {"best_strategy_by_validation_f1": None, "identity_dependency_detected": None}
    best = completed.sort_values("validation_f1", ascending=False).iloc[0].to_dict()
    none = completed[completed["strategy"] == "none"]
    mask = completed[completed["strategy"] == "mask_all"]
    dependency = None
    if not none.empty and not mask.empty:
        dependency = float(none.iloc[0]["validation_f1"] - mask.iloc[0]["validation_f1"]) > 0.1
    return {"best_strategy_by_validation_f1": best.get("strategy"), "identity_dependency_detected": dependency, "rows": completed.to_dict("records")}


def _json_safe(value):
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def _write_readiness_report(path: Path, summary: dict[str, object]) -> None:
    text = f"""# Sprint-25 Readiness Report

## Answers

1. Temporal memory runtime is still constrained on CPU; runtime-limited mode was `{summary['runtime_limited_mode']}`.
2. Conflict-aware batching chronology status: `{summary['microbatch_chronology_status']}`.
3. Pseudo-node identity dependence detected: `{summary['identity_dependency_detected']}`.
4. Timestamp/file-order artifact risk: `{summary['timestamp_artifact_risk']}`.
5. CICIDS pseudo-temporal results are insufficient because timestamps and entity identities are deterministic benchmark plumbing, not real chronology/topology.
6. A synthetic chronological lab benchmark is generated or planned under `data/raw/lab_benchmark/` and `reports/lab_benchmark/`.
7. Sprint-25 should evaluate MLP/static/temporal memory models on the lab benchmark and compare correlation/anomaly/chain outputs.
8. Prohibited claims remain: full TGN/TGAT, production readiness, APT detection, confirmed attacks, SIEM/SOAR replacement, and real-world performance from pseudo CICIDS data.

## Recommended Sprint-25

Real Chronological Lab Benchmark Evaluation.

## Caution

{CAUTION}
"""
    path.write_text(text, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-24D temporal memory optimization and lab benchmark preparation.")
    parser.add_argument("--dataset-dir", default=str(DEFAULT_DATASET_DIR))
    parser.add_argument("--train-events", type=int, default=5000)
    parser.add_argument("--validation-events", type=int, default=1000)
    parser.add_argument("--test-events", type=int, default=1000)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--patience", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batch-mode", choices=["event_by_event", "conflict_aware_microbatch", "both"], default="both")
    parser.add_argument("--identity-strategies", default="none,mask_all,hash_bucket,frequency_cap,node_dropout_train_only,identity_free")
    parser.add_argument("--max-runtime-minutes", type=float, default=30)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--skip-lab-benchmark-generation", action="store_true")
    return parser.parse_args()


def main() -> None:
    run_sprint24d(parse_args())


if __name__ == "__main__":
    main()
