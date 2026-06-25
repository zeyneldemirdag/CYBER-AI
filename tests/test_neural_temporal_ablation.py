import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from neural_temporal.ablation_config import ABLATIONS, build_experiment_matrix, selected_ablations, selected_scales
from neural_temporal.artifact_diagnostics import run_artifact_diagnostics
from neural_temporal.experiment_dataset import load_experiment_dataset
from neural_temporal.robustness_analysis import aggregate_results, compute_temporal_gain
from run_sprint24c_neural_temporal_ablation import run_sprint24c

pytest.importorskip("torch")


def write_dataset_dir(tmp_path: Path) -> Path:
    dataset_dir = tmp_path / "data" / "neural_temporal" / "fixture"
    dataset_dir.mkdir(parents=True, exist_ok=True)
    feature_names = [
        "time_delta_from_previous_event",
        "source_node_event_count_before",
        "destination_node_event_count_before",
        "edge_type_frequency_before",
        "source_degree_before",
        "destination_degree_before",
        "event_hour_sin",
        "event_hour_cos",
    ]
    rows = []
    for idx in range(36):
        split = "train" if idx < 20 else "validation" if idx < 28 else "test"
        src = 1 if idx % 4 else 0
        label = 1 if src == 1 else 0
        rows.append(
            {
                "event_index": idx,
                "source_log_id": f"log:{idx:06d}",
                "timestamp": f"2026-06-12T09:{idx:02d}:00",
                "timestamp_numeric": 1000 + idx,
                "src_node_index": src,
                "dst_node_index": (idx + 1) % 6,
                "edge_type_index": idx % 2,
                "label_binary": label,
                "attack_type": "node_artifact_attack" if label else "none",
                "split": split,
                **{name: float((idx + len(name)) % 5) for name in feature_names},
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(dataset_dir / "temporal_events.csv", index=False)
    frame[frame["split"] == "train"].to_csv(dataset_dir / "train_events.csv", index=False)
    frame[frame["split"] == "validation"].to_csv(dataset_dir / "validation_events.csv", index=False)
    frame[frame["split"] == "test"].to_csv(dataset_dir / "test_events.csv", index=False)
    pd.DataFrame({"node_id": [f"node:{idx}" for idx in range(6)], "node_index": range(6), "node_type": ["IP"] * 6}).to_csv(dataset_dir / "node_index.csv", index=False)
    pd.DataFrame({"edge_type": ["connect", "login"], "edge_type_index": [0, 1]}).to_csv(dataset_dir / "edge_type_index.csv", index=False)
    (dataset_dir / "feature_schema.json").write_text(
        json.dumps(
            {
                "feature_names": feature_names,
                "target_names": ["label_binary"],
                "categorical_encodings": {},
                "normalization_plan": "train only",
                "feature_count": len(feature_names),
                "label_excluded_from_features": True,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return dataset_dir


def test_experiment_matrix_is_deterministic_and_ablation_flags_are_scoped():
    scales = selected_scales("tiny,small")
    ablations = selected_ablations("full_temporal_memory,no_time_encoding,no_node_memory")
    first = build_experiment_matrix(["mlp", "temporal_memory"], scales, ablations, [42, 52])
    second = build_experiment_matrix(["mlp", "temporal_memory"], scales, ablations, [42, 52])

    assert first == second
    assert len(scales) == 2
    assert ABLATIONS["no_time_encoding"].use_time_encoding is False
    assert ABLATIONS["no_time_encoding"].use_edge_type_embedding is True
    assert ABLATIONS["no_node_memory"].use_node_memory is False


def test_temporal_gain_and_aggregation_outputs(tmp_path):
    rows = pd.DataFrame(
        [
            {"model_name": "static_embedding", "scale_name": "tiny", "ablation_name": "baseline", "test_f1_mean": 0.7, "test_pr_auc_mean": 0.6, "seed_count": 3},
            {"model_name": "mlp", "scale_name": "tiny", "ablation_name": "baseline", "test_f1_mean": 0.5, "test_pr_auc_mean": 0.4, "seed_count": 3},
            {"model_name": "temporal_memory", "scale_name": "tiny", "ablation_name": "full_temporal_memory", "test_f1_mean": 0.8, "test_pr_auc_mean": 0.75, "seed_count": 3},
        ]
    )
    gain = compute_temporal_gain(rows)

    assert gain["temporal_gain_f1"] == pytest.approx(0.1)
    results = pd.DataFrame(
        [
            {
                "status": "completed",
                "model_name": "mlp",
                "scale_name": "tiny",
                "ablation_name": "baseline",
                "test_f1": 0.5,
                "test_pr_auc": 0.4,
                "test_precision": 0.5,
                "test_recall": 0.5,
                "training_seconds": 1.0,
                "parameter_count": 10,
                "seed": 42,
            }
        ]
    )
    summary = aggregate_results(results, tmp_path)
    assert summary["completed_run_count"] == 1
    assert (tmp_path / "robustness_summary.json").exists()


def test_quick_runner_creates_partial_reports_and_test_discipline(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    output_dir = tmp_path / "reports" / "neural_temporal_ablation"
    args = argparse.Namespace(
        dataset_dir=str(dataset_dir),
        models="mlp,static_embedding,temporal_memory",
        scales="tiny",
        ablations="full_temporal_memory,no_time_encoding,no_node_memory",
        seeds="42",
        epochs=2,
        patience=1,
        batch_events=8,
        memory_dim=16,
        embedding_dim=8,
        hidden_dim=16,
        dropout=0.1,
        learning_rate=0.001,
        weight_decay=0.0,
        device="cpu",
        max_total_runs=4,
        max_runtime_minutes=None,
        quick=True,
        skip_artifact_diagnostics=False,
        output_dir=str(output_dir),
    )

    result = run_sprint24c(args)

    assert result["completed_run_count"] >= 1
    assert (output_dir / "ablation_results.csv").exists()
    assert (output_dir / "robustness_summary.json").exists()
    discipline = json.loads((output_dir / "test_set_discipline.json").read_text(encoding="utf-8"))
    assert discipline["test_used_for_model_selection"] is False
    assert discipline["test_used_for_hyperparameter_tuning"] is False


def test_runtime_limit_writes_safe_partial_report(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    output_dir = tmp_path / "reports" / "limited"
    args = argparse.Namespace(
        dataset_dir=str(dataset_dir),
        models="mlp,temporal_memory",
        scales="tiny",
        ablations="full_temporal_memory",
        seeds="42,52",
        epochs=1,
        patience=1,
        batch_events=8,
        memory_dim=16,
        embedding_dim=8,
        hidden_dim=16,
        dropout=0.1,
        learning_rate=0.001,
        weight_decay=0.0,
        device="cpu",
        max_total_runs=None,
        max_runtime_minutes=0.0001,
        quick=False,
        skip_artifact_diagnostics=True,
        output_dir=str(output_dir),
    )

    run_sprint24c(args)
    results = pd.read_csv(output_dir / "ablation_results.csv")

    assert "skipped_runtime_limit" in set(results["status"]) or "completed" in set(results["status"])


def test_artifact_diagnostics_detect_node_identity_path(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    bundle = load_experiment_dataset(dataset_dir)
    args = argparse.Namespace(
        epochs=1,
        patience=1,
        batch_events=8,
        memory_dim=16,
        embedding_dim=8,
        hidden_dim=16,
        dropout=0.1,
        learning_rate=0.001,
        weight_decay=0.0,
        device="cpu",
        max_runtime_minutes=None,
    )
    diagnostics = run_artifact_diagnostics(bundle, args, tmp_path / "diagnostics")

    assert (tmp_path / "diagnostics" / "artifact_diagnostics.json").exists()
    assert (tmp_path / "diagnostics" / "node_identity_ablation.csv").exists()
    assert "model_reliance_on_node_identity_versus_event_features" in diagnostics
