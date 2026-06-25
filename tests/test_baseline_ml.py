import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from ml.evaluate_baseline import evaluate_baseline
from ml.feature_builder import add_edge_aggregation_features, build_log_features, get_feature_columns
from graph_builder import build_graph_tables


CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "clean_logs.csv"


def test_build_log_features_creates_binary_target_correctly():
    features = build_log_features(CLEAN_LOGS)

    normal_targets = set(features.loc[features["label"] == "normal", "binary_target"])
    attack_targets = set(features.loc[features["label"] == "attack", "binary_target"])

    assert normal_targets == {0}
    assert attack_targets == {1}


def test_get_feature_columns_excludes_metadata_and_leakage_columns():
    features = build_log_features(CLEAN_LOGS)
    feature_columns = get_feature_columns(features)

    excluded = {"label", "attack_type", "attack_type_encoded", "binary_target", "source_log_id", "timestamp"}
    assert excluded.isdisjoint(feature_columns)
    assert "event_type_encoded" in feature_columns
    assert "action_encoded" in feature_columns


def test_graph_edge_aggregation_features_are_added(tmp_path):
    graph_dir = tmp_path / "entity_expanded"
    build_graph_tables(CLEAN_LOGS, graph_dir, include_entity_edges=True)

    features = build_log_features(CLEAN_LOGS)
    features = add_edge_aggregation_features(features, graph_dir / "edge_table.csv")

    for column in ["edge_count", "unique_edge_types", "entity_edge_count", "event_edge_count"]:
        assert column in features.columns
        assert features[column].notna().all()

    assert features["edge_count"].max() > 0
    assert features["entity_edge_count"].max() > 0


def test_evaluate_baseline_creates_reports(tmp_path):
    graph_dir = tmp_path / "entity_expanded"
    output_dir = tmp_path / "baseline_sample"
    build_graph_tables(CLEAN_LOGS, graph_dir, include_entity_edges=True)

    evaluate_baseline(CLEAN_LOGS, graph_dir / "edge_table.csv", output_dir)

    metrics_path = output_dir / "metrics.json"
    predictions_path = output_dir / "predictions.csv"
    split_metadata_path = output_dir / "split_metadata.json"

    assert metrics_path.exists()
    assert predictions_path.exists()
    assert split_metadata_path.exists()

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert "logistic_regression" in metrics
    assert "random_forest" in metrics

    predictions = pd.read_csv(predictions_path)
    expected_prediction_columns = {
        "logistic_regression_prediction",
        "logistic_regression_probability",
        "random_forest_prediction",
        "random_forest_probability",
    }
    assert expected_prediction_columns.issubset(predictions.columns)

    split_metadata = json.loads(split_metadata_path.read_text(encoding="utf-8"))
    assert "split_type" in split_metadata
    assert "fallback_used" in split_metadata
