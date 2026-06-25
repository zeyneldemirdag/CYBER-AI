from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd

from neural_temporal.dependency_check import check_neural_temporal_dependencies
from neural_temporal.evaluation import save_evaluation_outputs, select_threshold_from_validation
from neural_temporal.experiment_dataset import limit_frame, load_experiment_dataset
from neural_temporal.memory_leakage_check import run_memory_leakage_audit
from neural_temporal.model_comparison import summarize_model_comparison
from neural_temporal.models import MLPEventBaseline, NeuralTemporalMemoryBaseline, StaticEmbeddingBaseline
from neural_temporal.reproducibility import set_global_seed
from neural_temporal.training import predict_probabilities, train_model


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = PROJECT_ROOT / "data" / "neural_temporal" / "cicids2017_stratified"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "neural_temporal_baseline"
FINAL_WORDING = (
    "This experiment evaluates a PyTorch neural temporal memory baseline on a deterministic pseudo-temporal "
    "CICIDS2017 representation. It does not establish performance on real chronological network telemetry and "
    "should not be presented as a full TGN/TGAT benchmark."
)


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_seeds(value: str) -> list[int]:
    return [int(item) for item in _parse_csv(value)]


def _device(name: str):
    import torch

    if name == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if name == "auto" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def _build_model(model_name: str, bundle, args):
    if model_name == "mlp":
        return MLPEventBaseline(len(bundle.feature_names), args.hidden_dim, args.dropout)
    if model_name == "static_embedding":
        return StaticEmbeddingBaseline(
            len(bundle.feature_names),
            bundle.node_count,
            bundle.edge_type_count,
            args.embedding_dim,
            args.hidden_dim,
            args.dropout,
        )
    if model_name == "temporal_memory":
        return NeuralTemporalMemoryBaseline(
            len(bundle.feature_names),
            bundle.node_count,
            bundle.edge_type_count,
            args.memory_dim,
            args.embedding_dim,
            args.hidden_dim,
            args.dropout,
        )
    raise ValueError(f"Unsupported model: {model_name}")


def _count_params(model) -> int:
    return sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad)


def _compact_limited_node_indices(frames: list[pd.DataFrame]) -> tuple[list[pd.DataFrame], int]:
    """Remap only the selected split rows to dense node IDs for bounded-memory experiments."""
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


def run_neural_temporal_baseline(args: argparse.Namespace) -> dict[str, object]:
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    dependency_status = check_neural_temporal_dependencies()
    _write_json(output_dir / "dependency_status.json", dependency_status)
    if not dependency_status["torch_available"]:
        payload = {"skipped": True, "reason": "torch_unavailable"}
        _write_json(output_dir / "skipped_missing_torch.json", payload)
        print("skipped=True")
        return payload

    import torch

    if args.quick:
        args.seeds = "42"
        args.epochs = 2
        args.patience = 1
        args.max_train_events = args.max_train_events or 2048
        args.max_validation_events = args.max_validation_events or 512
        args.max_test_events = args.max_test_events or 512
        args.models = args.models or "mlp,static_embedding,temporal_memory"

    models = _parse_csv(args.models)
    if args.skip_temporal_memory:
        models = [model for model in models if model != "temporal_memory"]
    seeds = _parse_seeds(args.seeds)
    device = _device(args.device)
    bundle = load_experiment_dataset(args.dataset_dir)
    train = limit_frame(bundle.train, args.max_train_events)
    validation = limit_frame(bundle.validation, args.max_validation_events)
    test = limit_frame(bundle.test, args.max_test_events)
    original_node_count = bundle.node_count
    if any(limit is not None and limit > 0 for limit in [args.max_train_events, args.max_validation_events, args.max_test_events]):
        [train, validation, test], compact_node_count = _compact_limited_node_indices([train, validation, test])
        bundle.node_count = compact_node_count

    dataset_summary = {
        "dataset_dir": str(args.dataset_dir),
        "train_rows": len(train),
        "validation_rows": len(validation),
        "test_rows": len(test),
        "feature_count": len(bundle.feature_names),
        "node_count": bundle.node_count,
        "original_node_count": original_node_count,
        "node_index_compacted_for_limited_run": bundle.node_count != original_node_count,
        "edge_type_count": bundle.edge_type_count,
        "feature_names": bundle.feature_names,
        "normalization_fit": "train_only",
    }
    _write_json(output_dir / "dataset_summary.json", dataset_summary)
    config = vars(args).copy()
    config["device_resolved"] = str(device)
    _write_json(output_dir / "experiment_config.json", config)
    leakage_audit = run_memory_leakage_audit(output_dir)

    per_seed_rows = []
    reproducibility = []
    for seed in seeds:
        reproducibility.append(set_global_seed(seed))
        for model_name in models:
            model = _build_model(model_name, bundle, args)
            model_output = output_dir / model_name / f"seed_{seed}"
            parameter_count = _count_params(model)
            started = time.time()
            train_info = train_model(
                model,
                model_name,
                train,
                validation,
                bundle.feature_names,
                model_output,
                device,
                epochs=args.epochs,
                patience=args.patience,
                learning_rate=args.learning_rate,
                weight_decay=args.weight_decay,
                batch_events=args.batch_events,
            )
            validation_probs = predict_probabilities(model, validation, bundle.feature_names, device, model_name, history_frame=train)
            threshold_info = select_threshold_from_validation(validation["label_binary"].to_numpy(dtype=int), validation_probs)
            _write_json(model_output / "threshold_selection.json", {"selected_on": "validation", **threshold_info})
            validation_metrics = save_evaluation_outputs(
                model_output,
                "validation",
                model_name,
                seed,
                validation,
                validation_probs,
                threshold_info["threshold"],
            )
            test_history = pd.concat([train, validation], ignore_index=True)
            test_probs = predict_probabilities(model, test, bundle.feature_names, device, model_name, history_frame=test_history)
            inference_started = time.time()
            test_metrics = save_evaluation_outputs(
                model_output,
                "test",
                model_name,
                seed,
                test,
                test_probs,
                threshold_info["threshold"],
            )
            per_seed_rows.append(
                {
                    "model_name": model_name,
                    "seed": seed,
                    "validation_f1": validation_metrics["f1"],
                    "validation_pr_auc": validation_metrics["pr_auc"],
                    "test_accuracy": test_metrics["accuracy"],
                    "test_precision": test_metrics["precision"],
                    "test_recall": test_metrics["recall"],
                    "test_f1": test_metrics["f1"],
                    "test_pr_auc": test_metrics["pr_auc"],
                    "test_roc_auc": test_metrics["roc_auc"],
                    "best_validation_threshold": threshold_info["threshold"],
                    "training_time_seconds": train_info["training_time_seconds"],
                    "inference_time_seconds": round(time.time() - inference_started, 3),
                    "parameter_count": parameter_count,
                    "epochs_ran": train_info["epochs_ran"],
                }
            )
            print(f"completed model={model_name} seed={seed} elapsed={round(time.time() - started, 2)}s")

    limitations = {
        "pseudo_timestamps": "pseudo timestamps do not represent real chronology",
        "pseudo_entity_ids": "pseudo entity IDs do not represent real network identity",
        "flow_feature_only": "flow-feature-only CICIDS2017 limits graph meaning",
        "pseudo_temporal_benchmark": "model comparison tests implementation behavior on a pseudo-temporal benchmark representation",
        "real_world_performance": "results do not establish real-world deployment performance",
        "not_full_tgn_tgat": "this is not full TGN/TGAT",
        "not_apt_detection": "this is not APT detection",
        "production_calibration": "no production calibration",
        "external_validation": "no external dataset validation yet",
        "final_wording": FINAL_WORDING,
    }
    best_summary = summarize_model_comparison(output_dir, per_seed_rows, limitations)
    _write_json(output_dir / "reproducibility_report.json", {"runs": reproducibility})
    result = {
        "selected_dataset": Path(args.dataset_dir).name,
        "models_completed": models,
        "seeds_completed": seeds,
        "best_model_by_test_f1": best_summary.get("best_by_test_f1", {}).get("model_name"),
        "best_model_by_test_pr_auc": best_summary.get("best_by_test_pr_auc", {}).get("model_name"),
        "leakage_audit_status": leakage_audit["status"],
        "pseudo_metadata_used": True,
        "output_dir": str(output_dir),
        "caution": FINAL_WORDING,
    }
    print(f"selected_dataset={result['selected_dataset']}")
    print(f"models_completed={result['models_completed']}")
    print(f"seeds_completed={result['seeds_completed']}")
    print(f"best_model_by_test_f1={result['best_model_by_test_f1']}")
    print(f"best_model_by_test_pr_auc={result['best_model_by_test_pr_auc']}")
    print(f"leakage_audit_status={result['leakage_audit_status']}")
    print(f"pseudo_metadata_used={result['pseudo_metadata_used']}")
    print(f"output_dir={result['output_dir']}")
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-24B PyTorch neural temporal memory baselines.")
    parser.add_argument("--dataset-dir", default=str(DEFAULT_DATASET_DIR))
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--seeds", default="42,52,62")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--patience", type=int, default=3)
    parser.add_argument("--batch-events", type=int, default=256)
    parser.add_argument("--memory-dim", type=int, default=64)
    parser.add_argument("--embedding-dim", type=int, default=32)
    parser.add_argument("--hidden-dim", type=int, default=64)
    parser.add_argument("--dropout", type=float, default=0.2)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--weight-decay", type=float, default=0.0001)
    parser.add_argument("--max-train-events", type=int, default=None)
    parser.add_argument("--max-validation-events", type=int, default=None)
    parser.add_argument("--max-test-events", type=int, default=None)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--skip-temporal-memory", action="store_true")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    run_neural_temporal_baseline(parse_args())


if __name__ == "__main__":
    main()
