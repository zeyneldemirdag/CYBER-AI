import argparse
import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from lab_benchmark.lab_leakage_audit import run_lab_leakage_audit
from lab_benchmark.lab_neural_exporter import export_lab_neural_temporal_dataset
from lab_benchmark.lab_scaling_generator import generate_scaled_lab_benchmark
from lab_benchmark.lab_splitter import create_lab_chronological_split
from lab_benchmark.lab_evaluation import compute_temporal_benefit
from run_sprint25_lab_benchmark_evaluation import run_sprint25


def test_lab_scaling_generator_and_split(tmp_path):
    result = generate_scaled_lab_benchmark("tiny", tmp_path, seed=42)
    events = result["events"]
    train, validation, test, summary = create_lab_chronological_split(events)

    assert len(events) == 142
    assert train["timestamp"].max() <= validation["timestamp"].max()
    assert summary["scenario_id_overlap_count"] == 0


def test_lab_neural_export_excludes_evaluation_only_features(tmp_path):
    events = generate_scaled_lab_benchmark("tiny", tmp_path, seed=42)["events"]
    export = export_lab_neural_temporal_dataset(events, "tiny", tmp_path)
    schema = json.loads((export["dataset_dir"] / "feature_schema.json").read_text(encoding="utf-8"))

    assert "stage_hint_for_evaluation_only" not in schema["feature_names"]
    assert "scenario_id_for_evaluation_only" not in schema["feature_names"]
    assert "label_binary" not in schema["feature_names"]
    assert (export["dataset_dir"] / "train_events.csv").exists()
    assert (export["dataset_dir"] / "validation_events.csv").exists()
    assert (export["dataset_dir"] / "test_events.csv").exists()


def test_lab_leakage_audit_fails_for_stage_hint_feature(tmp_path):
    events = generate_scaled_lab_benchmark("tiny", tmp_path, seed=42)["events"]
    export = export_lab_neural_temporal_dataset(events, "tiny", tmp_path)
    temporal = pd.read_csv(export["dataset_dir"] / "temporal_events.csv")
    audit = run_lab_leakage_audit(temporal, ["stage_hint_for_evaluation_only"], {"scenario_id_overlap_count": 0}, tmp_path / "audit")

    assert audit["status"] == "fail"


def test_temporal_gain_calculation(tmp_path):
    frame = pd.DataFrame(
        [
            {"model_name": "static_embedding", "seed": 42, "test_f1": 0.7, "test_pr_auc": 0.6, "status": "completed"},
            {"model_name": "temporal_memory", "seed": 42, "test_f1": 0.8, "test_pr_auc": 0.7, "status": "completed"},
            {"model_name": "mlp", "seed": 42, "test_f1": 0.5, "test_pr_auc": 0.4, "status": "completed"},
        ]
    )
    benefit = compute_temporal_benefit(frame, tmp_path)

    assert benefit["temporal_gain_f1"] == 0.10000000000000009
    assert (tmp_path / "temporal_benefit_summary.json").exists()


def test_quick_runner_creates_reports(tmp_path):
    args = argparse.Namespace(
        scale="tiny",
        generate_scale=True,
        models="mlp,static_embedding,temporal_memory",
        seeds="42",
        epochs=2,
        patience=1,
        train_ratio=0.70,
        validation_ratio=0.15,
        test_ratio=0.15,
        max_train_events=None,
        max_validation_events=None,
        max_test_events=None,
        quick=True,
        device="cpu",
        output_dir=str(tmp_path / "reports" / "lab_benchmark_evaluation"),
    )
    summary = run_sprint25(args)
    scale_dir = Path(args.output_dir) / "tiny"

    assert summary["scale"] == "tiny"
    assert (scale_dir / "lab_evaluation_summary.json").exists()
    assert (scale_dir / "per_scenario_type_metrics.csv").exists()
    assert (scale_dir / "benign_lookalike_false_positive_report.csv").exists()
    assert (Path(args.output_dir) / "lab_vs_cicids_comparison.md").exists()
