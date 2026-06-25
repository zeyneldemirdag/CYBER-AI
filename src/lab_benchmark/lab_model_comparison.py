from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
import torch

from neural_temporal.evaluation import compute_metrics, select_threshold_from_validation
from neural_temporal.experiment_dataset import load_experiment_dataset, limit_frame
from neural_temporal.models import MLPEventBaseline, NeuralTemporalMemoryBaseline, StaticEmbeddingBaseline
from neural_temporal.reproducibility import set_global_seed
from neural_temporal.runtime_profiler import count_parameters
from neural_temporal.training import predict_probabilities, train_model

from .lab_evaluation import compute_temporal_benefit, grouped_prediction_metrics, write_special_reports


def run_lab_model_comparison(
    dataset_dir: str | Path,
    output_dir: str | Path,
    models: list[str],
    seeds: list[int],
    epochs: int = 10,
    patience: int = 3,
    device_name: str = "cpu",
    max_train_events: int | None = None,
    max_validation_events: int | None = None,
    max_test_events: int | None = None,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "predictions").mkdir(exist_ok=True)
    (output_dir / "confusion_matrices").mkdir(exist_ok=True)
    bundle = load_experiment_dataset(dataset_dir)
    train = _compact_nodes(limit_frame(bundle.train, max_train_events))
    validation = _compact_nodes(limit_frame(bundle.validation, max_validation_events))
    test = _compact_nodes(limit_frame(bundle.test, max_test_events))
    node_count = int(max(train["src_node_index"].max(), train["dst_node_index"].max(), validation["src_node_index"].max(), validation["dst_node_index"].max(), test["src_node_index"].max(), test["dst_node_index"].max()) + 1)
    device = _device(device_name)
    per_seed_rows = []
    all_predictions = []
    runtime_rows = []
    for seed in seeds:
        set_global_seed(seed)
        for model_name in models:
            model = _build_model(model_name, len(bundle.feature_names), node_count, bundle.edge_type_count)
            run_dir = output_dir / "runs" / model_name / f"seed_{seed}"
            started = time.perf_counter()
            train_info = train_model(model, model_name, train, validation, bundle.feature_names, run_dir, device, epochs=epochs, patience=patience, batch_events=128)
            training_seconds = round(time.perf_counter() - started, 3)
            val_history = train if model_name == "temporal_memory" else None
            val_probs = predict_probabilities(model, validation, bundle.feature_names, device, model_name, history_frame=val_history)
            threshold = select_threshold_from_validation(validation["label_binary"].to_numpy(dtype=int), val_probs)["threshold"]
            test_history = pd.concat([train, validation], ignore_index=True) if model_name == "temporal_memory" else None
            test_started = time.perf_counter()
            test_probs = predict_probabilities(model, test, bundle.feature_names, device, model_name, history_frame=test_history)
            test_seconds = round(time.perf_counter() - test_started, 3)
            metrics = compute_metrics(test["label_binary"].to_numpy(dtype=int), test_probs, threshold)
            predictions = _prediction_frame(test, test_probs, threshold, model_name, seed)
            predictions.to_csv(output_dir / "predictions" / f"{model_name}_seed_{seed}_test.csv", index=False)
            pd.DataFrame([metrics["confusion_matrix"]]).to_csv(output_dir / "confusion_matrices" / f"{model_name}_seed_{seed}.csv", index=False)
            all_predictions.append(predictions)
            per_seed_rows.append(
                {
                    "model_name": model_name,
                    "seed": seed,
                    "test_accuracy": metrics["accuracy"],
                    "test_precision": metrics["precision"],
                    "test_recall": metrics["recall"],
                    "test_f1": metrics["f1"],
                    "test_pr_auc": metrics["pr_auc"],
                    "test_roc_auc": metrics["roc_auc"],
                    "positive_prediction_rate": metrics["positive_prediction_rate"],
                    "validation_threshold": threshold,
                    "parameter_count": count_parameters(model),
                    "training_seconds": training_seconds,
                    "test_seconds": test_seconds,
                    "status": "completed",
                    "epochs_completed": train_info["epochs_ran"],
                }
            )
            runtime_rows.append({"model_name": model_name, "seed": seed, "training_seconds": training_seconds, "test_seconds": test_seconds})
    per_seed = pd.DataFrame(per_seed_rows)
    per_seed.to_csv(output_dir / "per_seed_metrics.csv", index=False)
    comparison = per_seed.groupby("model_name").agg(
        test_f1_mean=("test_f1", "mean"),
        test_f1_std=("test_f1", "std"),
        test_pr_auc_mean=("test_pr_auc", "mean"),
        test_pr_auc_std=("test_pr_auc", "std"),
        test_precision_mean=("test_precision", "mean"),
        test_recall_mean=("test_recall", "mean"),
        training_seconds_mean=("training_seconds", "mean"),
        seed_count=("seed", "nunique"),
    ).reset_index().fillna(0)
    comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    (output_dir / "model_comparison.json").write_text(json.dumps(comparison.to_dict("records"), indent=2), encoding="utf-8")
    pd.DataFrame(runtime_rows).to_csv(output_dir / "runtime_summary.csv", index=False)
    predictions_all = pd.concat(all_predictions, ignore_index=True) if all_predictions else pd.DataFrame()
    grouped_prediction_metrics(predictions_all, "scenario_type_for_evaluation_only").to_csv(output_dir / "per_scenario_type_metrics.csv", index=False)
    grouped_prediction_metrics(predictions_all, "telemetry_source").to_csv(output_dir / "per_telemetry_source_metrics.csv", index=False)
    grouped_prediction_metrics(predictions_all, "stage_hint_for_evaluation_only").to_csv(output_dir / "per_stage_hint_metrics.csv", index=False)
    write_special_reports(predictions_all, output_dir)
    benefit = compute_temporal_benefit(per_seed, output_dir)
    best_f1 = comparison.sort_values("test_f1_mean", ascending=False).head(1).to_dict("records")[0] if not comparison.empty else {}
    best_pr = comparison.sort_values("test_pr_auc_mean", ascending=False).head(1).to_dict("records")[0] if not comparison.empty else {}
    return {"per_seed": per_seed, "comparison": comparison, "temporal_benefit": benefit, "best_by_f1": best_f1, "best_by_pr_auc": best_pr}


def _build_model(model_name: str, input_dim: int, node_count: int, edge_type_count: int):
    if model_name == "mlp":
        return MLPEventBaseline(input_dim, hidden_dim=32, dropout=0.1)
    if model_name == "static_embedding":
        return StaticEmbeddingBaseline(input_dim, node_count, edge_type_count, embedding_dim=16, hidden_dim=32, dropout=0.1)
    if model_name == "temporal_memory":
        return NeuralTemporalMemoryBaseline(input_dim, node_count, edge_type_count, memory_dim=16, embedding_dim=8, hidden_dim=16, dropout=0.1)
    raise ValueError(f"Unsupported model: {model_name}")


def _device(name: str) -> torch.device:
    if name == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if name == "auto" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def _prediction_frame(test: pd.DataFrame, probs, threshold: float, model_name: str, seed: int) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "event_index": test["event_index"],
            "true_label": test["label_binary"].astype(int),
            "predicted_probability": probs,
            "predicted_label": (probs >= threshold).astype(int),
            "model_name": model_name,
            "seed": seed,
            "scenario_type_for_evaluation_only": test["scenario_type_for_evaluation_only"],
            "stage_hint_for_evaluation_only": test["stage_hint_for_evaluation_only"],
            "telemetry_source": test["telemetry_source"],
        }
    )


def _compact_nodes(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.copy()
