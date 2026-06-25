import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from neural_temporal.identity_mitigation import apply_identity_mitigation
from neural_temporal.memory_batching import build_conflict_aware_microbatches, validate_microbatch_chronology
from neural_temporal.timestamp_artifact_audit import run_timestamp_artifact_audit
from run_sprint24d_temporal_memory_optimization import run_sprint24d

pytest.importorskip("torch")


def synthetic_events(rows: int = 20) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "event_index": list(range(rows)),
            "timestamp_numeric": list(range(rows)),
            "src_node_index": [idx % 4 for idx in range(rows)],
            "dst_node_index": [(idx + 1) % 4 for idx in range(rows)],
            "edge_type_index": [0] * rows,
            "label_binary": [0] * (rows // 2) + [1] * (rows - rows // 2),
            "attack_type": ["none"] * (rows // 2) + ["blocked_probe"] * (rows - rows // 2),
            "time_delta_from_previous_event": [1.0] * rows,
            "source_node_event_count_before": [float(idx % 3) for idx in range(rows)],
            "destination_node_event_count_before": [float(idx % 2) for idx in range(rows)],
            "edge_type_frequency_before": [float(idx) for idx in range(rows)],
            "source_degree_before": [float(idx % 5) for idx in range(rows)],
            "destination_degree_before": [float(idx % 6) for idx in range(rows)],
            "event_hour_sin": [0.0] * rows,
            "event_hour_cos": [1.0] * rows,
        }
    )


def write_dataset_dir(tmp_path: Path) -> Path:
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir(parents=True, exist_ok=True)
    frame = synthetic_events(36)
    frame["source_log_id"] = [f"log:{idx:06d}" for idx in range(len(frame))]
    frame["timestamp"] = [f"2026-06-13T09:{idx:02d}:00" for idx in range(len(frame))]
    frame.iloc[:20].to_csv(dataset_dir / "train_events.csv", index=False)
    frame.iloc[20:28].to_csv(dataset_dir / "validation_events.csv", index=False)
    frame.iloc[28:].to_csv(dataset_dir / "test_events.csv", index=False)
    frame.to_csv(dataset_dir / "temporal_events.csv", index=False)
    pd.DataFrame({"node_id": [f"node:{idx}" for idx in range(4)], "node_index": range(4), "node_type": ["IP"] * 4}).to_csv(dataset_dir / "node_index.csv", index=False)
    pd.DataFrame({"edge_type": ["connect"], "edge_type_index": [0]}).to_csv(dataset_dir / "edge_type_index.csv", index=False)
    features = [
        "time_delta_from_previous_event",
        "source_node_event_count_before",
        "destination_node_event_count_before",
        "edge_type_frequency_before",
        "source_degree_before",
        "destination_degree_before",
        "event_hour_sin",
        "event_hour_cos",
    ]
    (dataset_dir / "feature_schema.json").write_text(json.dumps({"feature_names": features, "label_excluded_from_features": True}, indent=2), encoding="utf-8")
    return dataset_dir


def test_conflict_aware_microbatching_and_validation():
    frame = synthetic_events(12)
    batches = build_conflict_aware_microbatches(frame, max_batch_size=4)
    validation = validate_microbatch_chronology(frame, batches)

    assert validation["chronological_order_preserved"] is True
    assert validation["conflict_violation_count"] == 0
    bad = [frame.iloc[:2].copy()]
    bad[0].loc[1, "src_node_index"] = bad[0].loc[0, "src_node_index"]
    assert validate_microbatch_chronology(frame.iloc[:2], bad)["status"] == "fail"


def test_identity_mitigation_strategies_are_deterministic():
    frame = synthetic_events(10)
    masked, _ = apply_identity_mitigation(frame, "mask_all", {}, "train")
    assert set(masked["src_node_index"]) == {0}
    hashed_a, _ = apply_identity_mitigation(frame, "hash_bucket", {"bucket_count": 3}, "train")
    hashed_b, _ = apply_identity_mitigation(frame, "hash_bucket", {"bucket_count": 3}, "train")
    assert hashed_a["src_node_index"].tolist() == hashed_b["src_node_index"].tolist()
    dropped_train, report = apply_identity_mitigation(frame, "node_dropout_train_only", {"seed": 7, "dropout_probability": 1.0}, "train")
    dropped_val, val_report = apply_identity_mitigation(frame, "node_dropout_train_only", {"seed": 7, "dropout_probability": 1.0}, "validation")
    assert report["changed_rows"] == len(frame)
    assert set(dropped_train["src_node_index"]) == {0}
    assert val_report["status"] == "skipped_non_train_split"
    assert dropped_val["src_node_index"].tolist() == frame["src_node_index"].tolist()


def test_timestamp_artifact_audit_detects_block_order(tmp_path):
    frame = synthetic_events(40)
    audit = run_timestamp_artifact_audit(frame.iloc[:20], frame.iloc[20:30], frame.iloc[30:], tmp_path)

    assert audit["artifact_risk"] in {"medium", "high"}
    assert (tmp_path / "timestamp_artifact_audit.json").exists()
    assert (tmp_path / "chronological_quartile_label_distribution.csv").exists()


def test_optimization_runner_creates_summary_and_limitations(tmp_path):
    dataset_dir = write_dataset_dir(tmp_path)
    output_dir = tmp_path / "reports" / "optimization"
    args = argparse.Namespace(
        dataset_dir=str(dataset_dir),
        train_events=20,
        validation_events=8,
        test_events=8,
        epochs=1,
        patience=1,
        seed=42,
        batch_mode="both",
        identity_strategies="none,mask_all,hash_bucket",
        max_runtime_minutes=5,
        output_dir=str(output_dir),
        skip_lab_benchmark_generation=True,
    )
    summary = run_sprint24d(args)

    assert summary["microbatch_chronology_status"] == "pass"
    assert (output_dir / "optimization_summary.json").exists()
    limitations = json.loads((output_dir / "limitations.json").read_text(encoding="utf-8"))
    assert "pseudo-temporal CICIDS2017" in limitations["caution"]
