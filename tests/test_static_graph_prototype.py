import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from gnn.compare_static_graph_baseline import compare_static_graph_baseline
from gnn.evaluate_static_graph import evaluate_static_graph
from gnn.static_graph_dataset import build_static_graph_event_dataset, get_static_graph_feature_columns
from ml.evaluate_baseline import evaluate_baseline


SAMPLE_GNN_DIR = PROJECT_ROOT / "data" / "gnn" / "sample"
CICIDS_GNN_DIR = PROJECT_ROOT / "data" / "gnn" / "cicids"
SAMPLE_CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "clean_logs.csv"
SAMPLE_EDGES = PROJECT_ROOT / "data" / "graph" / "entity_expanded" / "edge_table.csv"
SAMPLE_TEMPORAL_EDGES = PROJECT_ROOT / "data" / "graph" / "entity_expanded" / "temporal_edges.csv"


def test_static_graph_dataset_creates_one_row_per_source_log_id():
    dataset = build_static_graph_event_dataset(SAMPLE_GNN_DIR)
    labels = pd.read_csv(SAMPLE_GNN_DIR / "labels.csv")

    assert len(dataset) == labels["source_log_id"].nunique()
    assert dataset["source_log_id"].is_unique


def test_static_graph_dataset_binary_target_is_valid():
    dataset = build_static_graph_event_dataset(SAMPLE_GNN_DIR)

    assert set(dataset["binary_target"].unique()).issubset({0, 1})


def test_get_static_graph_feature_columns_excludes_leakage_columns():
    dataset = build_static_graph_event_dataset(SAMPLE_GNN_DIR)
    dataset["static_random_forest_prediction"] = 0
    dataset["static_random_forest_probability"] = 0.5

    feature_columns = get_static_graph_feature_columns(dataset)

    excluded = {
        "source_log_id",
        "label",
        "attack_type",
        "binary_target",
        "static_random_forest_prediction",
        "static_random_forest_probability",
    }
    assert excluded.isdisjoint(feature_columns)
    assert "edge_count" in feature_columns
    assert "mean_source_total_degree" in feature_columns


def test_evaluate_static_graph_creates_reports(tmp_path):
    output_dir = tmp_path / "static_graph_sample"

    evaluate_static_graph(SAMPLE_GNN_DIR, output_dir)

    metrics_path = output_dir / "metrics.json"
    predictions_path = output_dir / "predictions.csv"
    assert metrics_path.exists()
    assert predictions_path.exists()

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert "static_logistic_regression" in metrics
    assert "static_random_forest" in metrics

    predictions = pd.read_csv(predictions_path)
    expected_columns = {
        "static_logistic_regression_prediction",
        "static_logistic_regression_probability",
        "static_random_forest_prediction",
        "static_random_forest_probability",
    }
    assert expected_columns.issubset(predictions.columns)


def test_static_graph_comparison_creates_json_and_csv_outputs(tmp_path):
    classical_dir = tmp_path / "baseline_sample_graph_enriched"
    static_graph_dir = tmp_path / "static_graph_sample"
    comparison_json = tmp_path / "static_graph_sample_comparison.json"
    comparison_csv = tmp_path / "static_graph_sample_comparison.csv"

    evaluate_baseline(
        SAMPLE_CLEAN_LOGS,
        SAMPLE_EDGES,
        classical_dir,
        feature_mode="graph_enriched",
        temporal_edges_path=SAMPLE_TEMPORAL_EDGES,
    )
    evaluate_static_graph(SAMPLE_GNN_DIR, static_graph_dir)
    compare_static_graph_baseline(classical_dir, static_graph_dir, comparison_json, comparison_csv)

    assert comparison_json.exists()
    assert comparison_csv.exists()
    comparison = json.loads(comparison_json.read_text(encoding="utf-8"))
    assert "logistic_regression" in comparison
    assert "delta_f1" in comparison["logistic_regression"]


def test_cicids_static_graph_dataset_builds():
    dataset = build_static_graph_event_dataset(CICIDS_GNN_DIR)

    assert not dataset.empty
    assert set(dataset["binary_target"].unique()).issubset({0, 1})
