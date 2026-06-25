from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from lab_benchmark.hard_negative_generator import generate_hard_negative_events
from lab_benchmark.inductive_protocols import apply_inductive_protocol
from neural_temporal.cold_start import apply_cold_start_strategy, assign_cold_start_status, identify_unseen_entities, initialize_node_memory
from neural_temporal.cold_start_diagnostics import compute_first_k_event_metrics
from neural_temporal.feature_based_initialization import build_initialization_features
from neural_temporal.type_aware_memory import build_node_type_table
from run_sprint27_inductive_cold_start import run_sprint27


def test_unseen_entity_identification_works() -> None:
    train = pd.DataFrame({"src_ip": ["10.0.0.1"], "dst_ip": ["10.0.0.2"]})
    validation = pd.DataFrame({"src_ip": ["10.0.0.1"], "dst_ip": ["10.0.0.3"]})
    test = pd.DataFrame({"src_ip": ["10.0.0.4"], "dst_ip": ["10.0.0.2"]})

    result = identify_unseen_entities(train, validation, test)

    assert result["validation_unseen_count"] == 1
    assert result["test_unseen_count"] == 1


def test_cold_start_status_columns_are_created() -> None:
    events = pd.DataFrame({"src_ip": ["10.0.0.1", "10.0.0.9"], "dst_ip": ["10.0.0.2", "10.0.0.3"]})

    output = assign_cold_start_status(events, {"10.0.0.1", "10.0.0.2"})

    for column in ["src_is_unseen", "dst_is_unseen", "src_cold_start_type", "dst_cold_start_type", "cold_start_event"]:
        assert column in output.columns
    assert bool(output.loc[1, "cold_start_event"])


def test_zero_memory_strategy_is_deterministic() -> None:
    metadata = pd.DataFrame({"node_id": ["10.0.0.1", "user:alice"]})

    first = initialize_node_memory("zero_memory", metadata, {"memory_dim": 4, "seed": 42})
    second = initialize_node_memory("zero_memory", metadata, {"memory_dim": 4, "seed": 7})

    assert first.shape == second.shape == (2, 4)
    assert float(first.sum()) == 0.0
    assert float(second.sum()) == 0.0


def test_learned_unknown_strategy_uses_shared_unknown_initialization() -> None:
    metadata = pd.DataFrame({"node_id": ["10.0.0.1", "user:alice"]})

    memory = initialize_node_memory("learned_unknown", metadata, {"memory_dim": 4, "seed": 42})

    assert memory.shape == (2, 4)
    assert bool((memory[0] == memory[1]).all())


def test_type_aware_strategy_differs_by_node_type() -> None:
    metadata = pd.DataFrame({"node_id": ["10.0.0.1", "user:alice"], "node_index": [0, 1]})

    memory = initialize_node_memory("type_aware", metadata, {"memory_dim": 4, "seed": 42})

    assert memory.shape == (2, 4)
    assert not bool((memory[0] == memory[1]).all())


def test_feature_initializer_excludes_labels_and_evaluation_metadata() -> None:
    events = pd.DataFrame(
        {
            "timestamp": ["2026-06-13T10:00:00"],
            "src_node_index": [0],
            "dst_node_index": [1],
            "telemetry_source": ["firewall"],
            "event_type": ["connect"],
            "label": ["attack"],
            "attack_type": ["ddos"],
            "scenario_id": ["scenario-1"],
            "stage_hint_for_evaluation_only": ["secret_hint"],
            "explanation_for_evaluation_only": ["do not use"],
        }
    )
    node_types = build_node_type_table(pd.DataFrame({"node_id": ["10.0.0.1", "host:web"], "node_index": [0, 1]}))

    _, feature_names = build_initialization_features(events, node_types)

    forbidden = {"label", "attack_type", "scenario_id", "stage_hint_for_evaluation_only", "explanation_for_evaluation_only"}
    assert not forbidden.intersection(feature_names)


def test_first_k_event_metrics_are_computed() -> None:
    predictions = pd.DataFrame(
        {
            "model_name": ["m", "m", "m"],
            "true_label": [0, 1, 1],
            "predicted_label": [0, 1, 0],
            "first_seen_position": [1, 2, 5],
        }
    )

    metrics = compute_first_k_event_metrics(predictions, [1, 3])

    assert set(metrics["k"]) == {1, 3}
    assert "f1" in metrics.columns


def test_mixed_unseen_entity_protocol_creates_unseen_test_entities() -> None:
    events = generate_hard_negative_events("tiny")

    split = apply_inductive_protocol(events, "mixed_unseen_entity_test")

    assert split.test_unseen_entities
    assert split.events[split.events["split"] == "test"]["src_ip"].str.startswith("unseen_").any()


def test_quick_runner_creates_summary_and_sprint26_comparison(tmp_path: Path) -> None:
    args = argparse.Namespace(
        protocols="mixed_unseen_entity_test",
        scale="tiny",
        generate=True,
        models="mlp,static_embedding,temporal_memory",
        cold_start_strategies="zero_memory,type_aware",
        seeds="42",
        epochs=2,
        patience=1,
        quick=True,
        max_runtime_minutes=None,
        max_train_events=48,
        max_validation_events=16,
        max_test_events=16,
        device="cpu",
        output_dir=str(tmp_path),
    )

    run_sprint27(args)

    assert (tmp_path / "overall_sprint27_summary.json").exists()
    assert (tmp_path / "sprint26_vs_sprint27_comparison.md").exists()
