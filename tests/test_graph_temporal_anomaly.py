import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, normalize_score, write_anomaly_outputs
from run_sprint16_anomaly_detection import main as run_anomaly_detection


def test_cloudflare_anomaly_dataset_builds_when_files_exist():
    dataset = build_anomaly_dataset(
        clean_logs_path=PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv",
        edge_table_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv",
        temporal_edges_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv",
        tgnn_features_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "tgnn_memory_features.csv",
        source_name="cloudflare",
        triage_output_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_triage_output.csv",
    )

    assert not dataset.empty
    assert dataset["source_name"].eq("cloudflare").all()
    assert "request_path" in dataset.columns


def test_constant_feature_has_zero_anomaly_signal():
    values = pd.Series([12, 12, 12], dtype=float)

    normalized = normalize_score(values)

    assert normalized.eq(0).all()


def test_compute_anomaly_scores_adds_bounded_scores_and_levels():
    dataset = build_anomaly_dataset(
        clean_logs_path=PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv",
        edge_table_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv",
        temporal_edges_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv",
        tgnn_features_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "tgnn_memory_features.csv",
        source_name="cloudflare",
        triage_output_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_triage_output.csv",
    )
    scored = compute_anomaly_scores(dataset)

    assert "anomaly_score" in scored.columns
    assert scored["anomaly_score"].between(0, 100).all()
    assert "anomaly_level" in scored.columns
    assert "anomaly_reasons" in scored.columns
    assert scored.loc[scored["anomaly_score"].idxmax(), "anomaly_reasons"]


def test_write_anomaly_outputs_creates_json_and_summary(tmp_path):
    dataset = build_anomaly_dataset(
        clean_logs_path=PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv",
        edge_table_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv",
        temporal_edges_path=PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv",
        tgnn_features_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "tgnn_memory_features.csv",
        source_name="cloudflare",
        triage_output_path=PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_triage_output.csv",
    )
    scored = compute_anomaly_scores(dataset)
    write_anomaly_outputs(scored, tmp_path, "cloudflare")

    assert (tmp_path / "anomaly_events.json").exists()
    summary_path = tmp_path / "anomaly_summary.json"
    assert summary_path.exists()
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["total_events"] > 0
    assert "average_anomaly_score" in summary
    assert "single-class blocked-event telemetry" in summary["note"]


def test_runner_creates_cloudflare_anomaly_summary_if_inputs_exist():
    run_anomaly_detection()

    summary_path = PROJECT_ROOT / "reports" / "anomaly_cloudflare" / "anomaly_summary.json"
    assert summary_path.exists()
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["source_name"] == "cloudflare"
    assert summary["total_events"] > 0
    assert "single-class blocked-event telemetry" in summary["note"]
