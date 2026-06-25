from __future__ import annotations

import json
import time
import traceback
from pathlib import Path

import pandas as pd
import torch

from .ablation_config import filter_structural_features
from .evaluation import save_evaluation_outputs, select_threshold_from_validation
from .experiment_dataset import TemporalDatasetBundle, limit_frame
from .models import MLPEventBaseline, NeuralTemporalMemoryBaseline, StaticEmbeddingBaseline
from .reproducibility import set_global_seed
from .runtime_profiler import count_parameters, events_per_second
from .training import predict_probabilities, train_model


FINAL_WORDING = (
    "This study evaluates robustness on a deterministic pseudo-temporal CICIDS2017 representation. "
    "Positive or negative temporal gains do not establish real-world temporal detection performance."
)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def compact_node_indices(frames: list[pd.DataFrame], mask_node_identity: bool = False) -> tuple[list[pd.DataFrame], int]:
    if mask_node_identity:
        compacted = []
        for frame in frames:
            updated = frame.copy()
            updated["src_node_index"] = 0
            updated["dst_node_index"] = 0
            compacted.append(updated)
        return compacted, 1

    used_nodes: set[int] = set()
    for frame in frames:
        used_nodes.update(frame["src_node_index"].astype(int).tolist())
        used_nodes.update(frame["dst_node_index"].astype(int).tolist())
    node_map = {node_id: dense_id for dense_id, node_id in enumerate(sorted(used_nodes))}
    compacted = []
    for frame in frames:
        updated = frame.copy()
        updated["src_node_index"] = updated["src_node_index"].map(node_map).astype(int)
        updated["dst_node_index"] = updated["dst_node_index"].map(node_map).astype(int)
        compacted.append(updated)
    return compacted, len(node_map)


def _build_model(model_name: str, feature_count: int, node_count: int, edge_type_count: int, row: dict, args):
    if model_name == "mlp":
        return MLPEventBaseline(feature_count, args.hidden_dim, args.dropout)
    if model_name == "static_embedding":
        return StaticEmbeddingBaseline(feature_count, node_count, edge_type_count, args.embedding_dim, args.hidden_dim, args.dropout)
    if model_name == "temporal_memory":
        return NeuralTemporalMemoryBaseline(
            feature_count,
            node_count,
            edge_type_count,
            int(row.get("memory_dim") or args.memory_dim),
            args.embedding_dim,
            args.hidden_dim,
            args.dropout,
            use_time_encoding=bool(row.get("use_time_encoding", True)),
            use_edge_type_embedding=bool(row.get("use_edge_type_embedding", True)),
            update_memory=bool(row.get("update_memory", True)),
            use_node_memory=bool(row.get("use_node_memory", True)),
        )
    raise ValueError(f"Unsupported model: {model_name}")


def run_ablation_experiment(row: dict, bundle: TemporalDatasetBundle, args, output_dir: str | Path, started_at: float | None = None) -> dict[str, object]:
    output_dir = Path(output_dir)
    experiment_id = str(row["experiment_id"])
    run_dir = output_dir / "runs" / experiment_id
    run_dir.mkdir(parents=True, exist_ok=True)
    write_json(run_dir / "config.json", row)

    if started_at is not None and args.max_runtime_minutes is not None:
        elapsed_minutes = (time.perf_counter() - started_at) / 60.0
        if elapsed_minutes >= args.max_runtime_minutes:
            status = {"status": "skipped_runtime_limit", "skip_reason": "max_runtime_minutes reached before run"}
            write_json(run_dir / "status.json", status)
            return _skipped_row(row, status)

    try:
        set_global_seed(int(row["seed"]))
        train = limit_frame(bundle.train, int(row["train_events"]))
        validation = limit_frame(bundle.validation, int(row["validation_events"]))
        test = limit_frame(bundle.test, int(row["test_events"]))
        [train, validation, test], node_count = compact_node_indices([train, validation, test], bool(row.get("mask_node_identity", False)))
        feature_names = filter_structural_features(bundle.feature_names, bool(row.get("use_structural_features", True)))
        device = _device(args.device)
        model = _build_model(str(row["model_name"]), len(feature_names), node_count, bundle.edge_type_count, row, args).to(device)
        parameter_count = count_parameters(model)

        training_started = time.perf_counter()
        train_info = train_model(
            model,
            str(row["model_name"]),
            train,
            validation,
            feature_names,
            run_dir,
            device,
            epochs=args.epochs,
            patience=args.patience,
            learning_rate=args.learning_rate,
            weight_decay=args.weight_decay,
            batch_events=args.batch_events,
            history_replay=bool(row.get("history_replay", True)),
        )
        training_seconds = round(time.perf_counter() - training_started, 3)

        validation_history = train if row["model_name"] == "temporal_memory" and bool(row.get("history_replay", True)) else None
        validation_started = time.perf_counter()
        validation_probs = predict_probabilities(model, validation, feature_names, device, str(row["model_name"]), history_frame=validation_history)
        validation_seconds = round(time.perf_counter() - validation_started, 3)
        threshold_info = select_threshold_from_validation(validation["label_binary"].to_numpy(dtype=int), validation_probs)
        write_json(run_dir / "threshold_selection.json", {"selected_on": "validation", **threshold_info})
        validation_metrics = save_evaluation_outputs(run_dir, "validation", str(row["model_name"]), int(row["seed"]), validation, validation_probs, threshold_info["threshold"])

        test_history = pd.concat([train, validation], ignore_index=True) if row["model_name"] == "temporal_memory" and bool(row.get("history_replay", True)) else None
        test_started = time.perf_counter()
        test_probs = predict_probabilities(model, test, feature_names, device, str(row["model_name"]), history_frame=test_history)
        test_seconds = round(time.perf_counter() - test_started, 3)
        test_metrics = save_evaluation_outputs(run_dir, "test", str(row["model_name"]), int(row["seed"]), test, test_probs, threshold_info["threshold"])

        runtime_profile = {
            "training_seconds": training_seconds,
            "validation_seconds": validation_seconds,
            "test_seconds": test_seconds,
            "peak_memory_mb": None,
            "cuda_peak_memory_mb": _cuda_peak_memory_mb(device),
            "parameter_count": parameter_count,
            "train_events_per_second": events_per_second(len(train), training_seconds),
        }
        write_json(run_dir / "runtime_profile.json", runtime_profile)
        write_json(run_dir / "limitations.json", {"caution": FINAL_WORDING})
        write_json(run_dir / "status.json", {"status": "completed"})

        return {
            **_base_result(row),
            "epochs_completed": train_info["epochs_ran"],
            "best_epoch": train_info["best_epoch"],
            "validation_threshold": threshold_info["threshold"],
            "validation_f1": validation_metrics["f1"],
            "validation_pr_auc": validation_metrics["pr_auc"],
            "test_accuracy": test_metrics["accuracy"],
            "test_precision": test_metrics["precision"],
            "test_recall": test_metrics["recall"],
            "test_f1": test_metrics["f1"],
            "test_pr_auc": test_metrics["pr_auc"],
            "test_roc_auc": test_metrics["roc_auc"],
            "positive_prediction_rate": test_metrics["positive_prediction_rate"],
            "parameter_count": parameter_count,
            "training_seconds": training_seconds,
            "validation_seconds": validation_seconds,
            "test_seconds": test_seconds,
            "peak_memory_mb": None,
            "status": "completed",
            "skip_reason": "",
        }
    except Exception as exc:
        status = {"status": "failed", "skip_reason": str(exc), "traceback": traceback.format_exc(limit=5)}
        write_json(run_dir / "status.json", status)
        return _skipped_row(row, status)


def _device(name: str) -> torch.device:
    if name == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if name == "auto" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def _cuda_peak_memory_mb(device: torch.device) -> float | None:
    if device.type != "cuda":
        return None
    return round(float(torch.cuda.max_memory_allocated() / (1024 * 1024)), 3)


def _base_result(row: dict) -> dict[str, object]:
    return {
        "experiment_id": row["experiment_id"],
        "model_name": row["model_name"],
        "scale_name": row["scale_name"],
        "ablation_name": row["ablation_name"],
        "train_events": row["train_events"],
        "validation_events": row["validation_events"],
        "test_events": row["test_events"],
        "seed": row["seed"],
    }


def _skipped_row(row: dict, status: dict) -> dict[str, object]:
    return {
        **_base_result(row),
        "epochs_completed": 0,
        "best_epoch": 0,
        "validation_threshold": None,
        "validation_f1": None,
        "validation_pr_auc": None,
        "test_accuracy": None,
        "test_precision": None,
        "test_recall": None,
        "test_f1": None,
        "test_pr_auc": None,
        "test_roc_auc": None,
        "positive_prediction_rate": None,
        "parameter_count": None,
        "training_seconds": None,
        "validation_seconds": None,
        "test_seconds": None,
        "peak_memory_mb": None,
        "status": status["status"],
        "skip_reason": status.get("skip_reason", ""),
    }
