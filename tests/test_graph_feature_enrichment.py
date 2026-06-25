import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from graph_builder import build_graph_tables
from ml.compare_baselines import compare_baselines
from ml.evaluate_baseline import evaluate_baseline
from ml.feature_builder import add_advanced_graph_features, build_log_features, get_feature_columns
from temporal_builder import build_temporal_edges


CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "clean_logs.csv"


def _build_expanded_graph(tmp_path: Path) -> Path:
    graph_dir = tmp_path / "entity_expanded"
    build_graph_tables(CLEAN_LOGS, graph_dir, include_entity_edges=True)
    build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)
    return graph_dir


def test_add_advanced_graph_features_adds_expected_columns(tmp_path):
    graph_dir = _build_expanded_graph(tmp_path)
    features = build_log_features(CLEAN_LOGS)
    enriched = add_advanced_graph_features(
        features,
        CLEAN_LOGS,
        graph_dir / "edge_table.csv",
        graph_dir / "temporal_edges.csv",
    )

    expected_columns = {
        "edge_count",
        "unique_edge_types",
        "entity_edge_count",
        "event_edge_count",
        "user_host_interaction_count",
        "src_dst_interaction_count",
        "user_dst_interaction_count",
        "host_dst_interaction_count",
        "window_edge_count",
        "window_unique_sources",
        "window_unique_targets",
        "window_unique_edge_types",
        "src_ip_out_degree",
        "dst_ip_in_degree",
        "user_out_degree",
        "host_out_degree",
        "prior_failed_logins_same_user_5m",
        "prior_failed_logins_same_src_ip_5m",
        "successful_login_after_failures_5m",
        "lateral_after_login_10m",
    }
    assert expected_columns.issubset(enriched.columns)
    assert enriched[list(expected_columns)].notna().all().all()


def test_sequence_features_only_use_prior_events(tmp_path):
    clean_path = tmp_path / "sequence_clean_logs.csv"
    pd.DataFrame(
        [
            {
                "source_log_id": "log:000001",
                "timestamp": "2026-05-01T10:00:00",
                "src_ip": "10.0.0.1",
                "dst_ip": "10.0.0.2",
                "user": "alice",
                "host": "host-a",
                "event_type": "login",
                "action": "success",
                "label": "normal",
                "attack_type": "none",
            },
            {
                "source_log_id": "log:000002",
                "timestamp": "2026-05-01T10:01:00",
                "src_ip": "10.0.0.1",
                "dst_ip": "10.0.0.2",
                "user": "alice",
                "host": "host-a",
                "event_type": "failed_login",
                "action": "denied",
                "label": "attack",
                "attack_type": "credential_access",
            },
            {
                "source_log_id": "log:000003",
                "timestamp": "2026-05-01T10:02:00",
                "src_ip": "10.0.0.1",
                "dst_ip": "10.0.0.2",
                "user": "alice",
                "host": "host-a",
                "event_type": "login",
                "action": "success",
                "label": "attack",
                "attack_type": "credential_access",
            },
            {
                "source_log_id": "log:000004",
                "timestamp": "2026-05-01T10:03:00",
                "src_ip": "10.0.0.2",
                "dst_ip": "10.0.0.3",
                "user": "alice",
                "host": "host-b",
                "event_type": "lateral_connection",
                "action": "allowed",
                "label": "attack",
                "attack_type": "lateral_movement",
            },
        ]
    ).to_csv(clean_path, index=False)

    features = build_log_features(clean_path)
    enriched = add_advanced_graph_features(features, clean_path)

    first_row = enriched[enriched["source_log_id"] == "log:000001"].iloc[0]
    third_row = enriched[enriched["source_log_id"] == "log:000003"].iloc[0]
    fourth_row = enriched[enriched["source_log_id"] == "log:000004"].iloc[0]

    assert first_row["prior_failed_logins_same_user_5m"] == 0
    assert first_row["successful_login_after_failures_5m"] == 0
    assert third_row["prior_failed_logins_same_user_5m"] == 1
    assert third_row["successful_login_after_failures_5m"] == 1
    assert fourth_row["lateral_after_login_10m"] == 1


def test_get_feature_columns_includes_enriched_features_and_excludes_leakage(tmp_path):
    graph_dir = _build_expanded_graph(tmp_path)
    enriched = add_advanced_graph_features(
        build_log_features(CLEAN_LOGS),
        CLEAN_LOGS,
        graph_dir / "edge_table.csv",
        graph_dir / "temporal_edges.csv",
    )
    enriched["logistic_regression_prediction"] = 0
    enriched["random_forest_probability"] = 0.5

    feature_columns = get_feature_columns(enriched)

    assert "window_edge_count" in feature_columns
    assert "successful_login_after_failures_5m" in feature_columns
    assert "attack_type" not in feature_columns
    assert "attack_type_encoded" not in feature_columns
    assert "logistic_regression_prediction" not in feature_columns
    assert "random_forest_probability" not in feature_columns


def test_evaluate_baseline_graph_enriched_creates_reports_and_metadata(tmp_path):
    graph_dir = _build_expanded_graph(tmp_path)
    output_dir = tmp_path / "baseline_sample_graph_enriched"

    evaluate_baseline(
        CLEAN_LOGS,
        graph_dir / "edge_table.csv",
        output_dir,
        feature_mode="graph_enriched",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
    )

    assert (output_dir / "metrics.json").exists()
    assert (output_dir / "predictions.csv").exists()
    metadata = json.loads((output_dir / "metadata.json").read_text(encoding="utf-8"))
    split_metadata = json.loads((output_dir / "split_metadata.json").read_text(encoding="utf-8"))

    assert metadata["feature_mode"] == "graph_enriched"
    assert metadata["used_edge_features"] is True
    assert metadata["used_temporal_features"] is True
    assert split_metadata["feature_mode"] == "graph_enriched"


def test_compare_baselines_creates_json_and_csv_outputs(tmp_path):
    graph_dir = _build_expanded_graph(tmp_path)
    baseline_dir = tmp_path / "baseline_sample"
    graph_output_dir = tmp_path / "baseline_sample_graph_enriched"
    comparison_json = tmp_path / "baseline_sample_comparison.json"

    evaluate_baseline(CLEAN_LOGS, graph_dir / "edge_table.csv", baseline_dir)
    evaluate_baseline(
        CLEAN_LOGS,
        graph_dir / "edge_table.csv",
        graph_output_dir,
        feature_mode="graph_enriched",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
    )
    compare_baselines(baseline_dir, graph_output_dir, comparison_json)

    assert comparison_json.exists()
    assert comparison_json.with_suffix(".csv").exists()

    comparison = json.loads(comparison_json.read_text(encoding="utf-8"))
    assert "logistic_regression" in comparison
    assert "delta_f1" in comparison["logistic_regression"]
