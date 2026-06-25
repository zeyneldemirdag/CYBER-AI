import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from gnn.evaluate_tgnn import evaluate_tgnn
from gnn.tgnn_dataset import build_tgnn_event_dataset, get_tgnn_feature_columns
from run_sprint13_tgnn_prototype import run_sprint13_tgnn_prototype


def test_tgnn_event_dataset_contains_temporal_memory_features():
    dataset = build_tgnn_event_dataset(
        PROJECT_ROOT / "data" / "processed" / "clean_logs.csv",
        PROJECT_ROOT / "data" / "graph" / "temporal_edges.csv",
    )
    feature_columns = get_tgnn_feature_columns(dataset)

    assert not dataset.empty
    assert "binary_target" in dataset.columns
    assert "event_memory_0" in dataset.columns
    assert "source_memory_0" in dataset.columns
    assert "target_memory_0" in dataset.columns
    assert "time_delta_minutes" in feature_columns
    assert dataset["binary_target"].isin([0, 1]).all()


def test_evaluate_tgnn_writes_metrics_and_predictions():
    output_dir = PROJECT_ROOT / "reports" / "tgnn_sample"
    metrics = evaluate_tgnn(
        PROJECT_ROOT / "data" / "processed" / "clean_logs.csv",
        PROJECT_ROOT / "data" / "graph" / "temporal_edges.csv",
        output_dir,
    )

    assert "tgnn_memory_logistic_regression" in metrics
    assert "tgnn_memory_random_forest" in metrics
    assert (output_dir / "tgnn_event_dataset.csv").exists()
    assert (output_dir / "metrics.json").exists()
    assert (output_dir / "predictions.csv").exists()


def test_tgnn_cloudflare_single_class_is_safely_skipped():
    output_dir = PROJECT_ROOT / "reports" / "tgnn_cloudflare"
    metrics = evaluate_tgnn(
        PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv",
        PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv",
        output_dir,
    )
    saved_metrics = json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))

    assert "skipped" in metrics
    assert saved_metrics["status"] == "skipped"
    assert saved_metrics["metadata"]["full_tgnn_training"] is False


def test_sprint13_tgnn_runner_creates_reports():
    results = run_sprint13_tgnn_prototype()

    assert "sample" in results
    assert "cicids" in results
    assert "cloudflare" in results
    assert (PROJECT_ROOT / "reports" / "tgnn_sample" / "metrics.json").exists()
    assert (PROJECT_ROOT / "reports" / "tgnn_cicids" / "metrics.json").exists()
    assert (PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "metadata.json").exists()
    assert pd.read_csv(PROJECT_ROOT / "reports" / "tgnn_sample" / "tgnn_event_dataset.csv").shape[0] > 0
