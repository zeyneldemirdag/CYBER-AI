import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_sprint24b_neural_temporal_baseline as runner
from neural_temporal.experiment_dataset import load_experiment_dataset
from neural_temporal.memory_leakage_check import run_memory_leakage_audit
from neural_temporal.models import MLPEventBaseline, NeuralTemporalMemoryBaseline, StaticEmbeddingBaseline

torch = pytest.importorskip("torch")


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
    for idx in range(24):
        split = "train" if idx < 14 else "validation" if idx < 19 else "test"
        rows.append(
            {
                "event_index": idx,
                "source_log_id": f"log:{idx:06d}",
                "timestamp": f"2026-06-12T09:{idx:02d}:00",
                "timestamp_numeric": 1000 + idx,
                "src_node_index": idx % 5,
                "dst_node_index": (idx + 1) % 5,
                "edge_type_index": idx % 2,
                "label_binary": 1 if idx % 3 else 0,
                "attack_type": "probe" if idx % 3 else "none",
                "split": split,
                **{name: float(idx % 4) for name in feature_names},
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(dataset_dir / "temporal_events.csv", index=False)
    frame[frame["split"] == "train"].to_csv(dataset_dir / "train_events.csv", index=False)
    frame[frame["split"] == "validation"].to_csv(dataset_dir / "validation_events.csv", index=False)
    frame[frame["split"] == "test"].to_csv(dataset_dir / "test_events.csv", index=False)
    pd.DataFrame({"node_id": [f"node:{idx}" for idx in range(5)], "node_index": range(5), "node_type": ["IP"] * 5}).to_csv(dataset_dir / "node_index.csv", index=False)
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


def test_dataset_loader_preserves_order_and_train_only_normalization(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)

    bundle = load_experiment_dataset(dataset_dir)

    assert bundle.train["event_index"].is_monotonic_increasing
    assert bundle.feature_names and "label_binary" not in bundle.feature_names
    assert (dataset_dir / "normalization_statistics.json").exists()
    stats = json.loads((dataset_dir / "normalization_statistics.json").read_text(encoding="utf-8"))
    assert set(stats) == set(bundle.feature_names)


def test_model_forward_passes_work(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    bundle = load_experiment_dataset(dataset_dir)
    frame = bundle.train.head(4)
    features = torch.tensor(frame[bundle.feature_names].values, dtype=torch.float32)
    src = torch.tensor(frame["src_node_index"].values, dtype=torch.long)
    dst = torch.tensor(frame["dst_node_index"].values, dtype=torch.long)
    edge_type = torch.tensor(frame["edge_type_index"].values, dtype=torch.long)
    delta = torch.tensor(frame["source_node_event_count_before"].values, dtype=torch.float32)
    ts = torch.tensor(frame["timestamp_numeric"].values, dtype=torch.float32)

    mlp = MLPEventBaseline(len(bundle.feature_names))
    static = StaticEmbeddingBaseline(len(bundle.feature_names), bundle.node_count, bundle.edge_type_count)
    temporal = NeuralTemporalMemoryBaseline(len(bundle.feature_names), bundle.node_count, bundle.edge_type_count)

    assert mlp(features).shape == (4,)
    assert static(features, src, dst, edge_type, delta, delta, ts).shape == (4,)
    memory = temporal.initial_memory(torch.device("cpu"))
    logits, updated = temporal.forward_sequence(
        {
            "features": features,
            "src_node_index": src,
            "dst_node_index": dst,
            "edge_type_index": edge_type,
            "delta_src": delta,
            "delta_dst": delta,
            "timestamp_numeric": ts,
        },
        memory,
    )
    assert logits.shape == (4,)
    assert not torch.equal(memory, updated)


def test_memory_prediction_occurs_before_update_and_label_not_in_message(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    bundle = load_experiment_dataset(dataset_dir)
    row = bundle.train.head(1)
    model = NeuralTemporalMemoryBaseline(len(bundle.feature_names), bundle.node_count, bundle.edge_type_count)
    memory = model.initial_memory(torch.device("cpu"))
    src = torch.tensor(row["src_node_index"].values, dtype=torch.long)
    dst = torch.tensor(row["dst_node_index"].values, dtype=torch.long)
    features = torch.tensor(row[bundle.feature_names].values, dtype=torch.float32)
    edge_type = torch.tensor(row["edge_type_index"].values, dtype=torch.long)
    delta = torch.tensor(row["source_node_event_count_before"].values, dtype=torch.float32)
    ts = torch.tensor(row["timestamp_numeric"].values, dtype=torch.float32)

    src_mem, dst_mem = model.read_pre_event_memory(memory, src, dst)
    _, message = model.predict_from_memory(features, src_mem, dst_mem, edge_type, delta, delta, ts)
    updated = model.update_memory_after_prediction(memory, src, dst, message)

    assert torch.equal(memory[src], torch.zeros_like(memory[src]))
    assert not torch.equal(updated[src], memory[src])
    assert "label_binary" not in bundle.feature_names


def test_memory_leakage_audit_passes(tmp_path):
    audit = run_memory_leakage_audit(tmp_path)

    assert audit["status"] in {"pass", "pass_with_warnings"}
    assert audit["checks"]["shuffled_training_disabled"] is True
    assert (tmp_path / "memory_leakage_audit.json").exists()


def test_runner_quick_mode_and_safe_skip(tmp_path, monkeypatch):
    dataset_dir = write_dataset_dir(tmp_path)
    output_dir = tmp_path / "reports" / "neural_temporal_baseline"
    args = argparse.Namespace(
        dataset_dir=str(dataset_dir),
        models="mlp,static_embedding",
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
        max_train_events=12,
        max_validation_events=4,
        max_test_events=4,
        device="cpu",
        quick=True,
        skip_temporal_memory=False,
        output_dir=str(output_dir),
    )

    result = runner.run_neural_temporal_baseline(args)

    assert result["models_completed"]
    assert (output_dir / "model_comparison.csv").exists()
    assert (output_dir / "mlp" / "seed_42" / "test_metrics.json").exists()
    assert (output_dir / "mlp" / "seed_42" / "predictions_test.csv").exists()
    assert (output_dir / "mlp" / "seed_42" / "threshold_selection.json").exists()
    threshold = json.loads((output_dir / "mlp" / "seed_42" / "threshold_selection.json").read_text(encoding="utf-8"))
    assert threshold["selected_on"] == "validation"

    monkeypatch.setattr(runner, "check_neural_temporal_dependencies", lambda: {"torch_available": False})
    skipped = runner.run_neural_temporal_baseline(args)
    assert skipped["skipped"] is True
    assert (output_dir / "skipped_missing_torch.json").exists()
