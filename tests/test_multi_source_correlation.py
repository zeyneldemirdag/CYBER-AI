import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_sprint22_multi_source_correlation as runner
from correlation import (
    build_correlation_clusters,
    build_correlation_event_table,
    compute_pairwise_correlations,
    generate_correlation_graph_tables,
    normalize_host,
    normalize_ip,
    normalize_path,
    normalize_user,
    resolve_event_entities,
)


def synthetic_clean_logs() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["log:000001", "2026-06-12T09:00:00", "198.51.100.10", "lab_web_service", "unknown_user", "lab-web", "connect", "blocked", "attack", "wordpress_probe"],
            ["log:000002", "2026-06-12T09:03:00", "198.51.100.10", "lab-web", "admin", "lab-web", "failed_login", "failed", "attack", "ssh_bruteforce_attempt"],
            ["log:000003", "2026-06-12T09:09:00", "198.51.100.10", "lab-web", "admin", "lab-web", "login", "success", "normal", "none"],
            ["log:000004", "2026-06-12T09:12:00", "10.10.1.30", "win-server-01", "admin", "win-server-01", "login", "success", "normal", "none"],
            ["log:000005", "2026-06-12T11:30:00", "203.0.113.50", "lab_web_service", "unknown_user", "lab-web", "connect", "allowed", "normal", "none"],
            ["log:000006", "2026-06-12T11:35:00", "203.0.113.50", "lab_web_service", "unknown_user", "lab-web", "connect", "allowed", "normal", "none"],
        ],
        columns=["source_log_id", "timestamp", "src_ip", "dst_ip", "user", "host", "event_type", "action", "label", "attack_type"],
    )


def write_inputs(tmp_path: Path) -> tuple[Path, Path, Path]:
    clean_logs = tmp_path / "lab_clean_logs.csv"
    edge_table = tmp_path / "edge_table.csv"
    temporal_edges = tmp_path / "temporal_edges.csv"
    synthetic_clean_logs().to_csv(clean_logs, index=False)
    pd.DataFrame(
        [
            ["ip:198.51.100.10", "event:log:000001", "connect", "2026-06-12T09:00:00", "attack", "wordpress_probe", "log:000001"],
            ["ip:198.51.100.10", "event:log:000002", "failed_login", "2026-06-12T09:03:00", "attack", "ssh_bruteforce_attempt", "log:000002"],
        ],
        columns=["source", "target", "edge_type", "timestamp", "label", "attack_type", "source_log_id"],
    ).to_csv(edge_table, index=False)
    pd.DataFrame(
        [
            ["ip:198.51.100.10", "event:log:000001", "connect", "2026-06-12T09:00:00", "window_000000", "attack", "wordpress_probe", "log:000001"],
            ["ip:198.51.100.10", "event:log:000002", "failed_login", "2026-06-12T09:03:00", "window_000000", "attack", "ssh_bruteforce_attempt", "log:000002"],
        ],
        columns=["source", "target", "edge_type", "timestamp", "window_id", "label", "attack_type", "source_log_id"],
    ).to_csv(temporal_edges, index=False)
    return clean_logs, edge_table, temporal_edges


def test_entity_normalization_is_conservative():
    assert normalize_ip(" 198.51.100.10 ") == "198.51.100.10"
    assert normalize_user("DOMAIN/Admin") == "admin"
    assert normalize_user("admin@example.local") == "admin"
    assert normalize_host(" LOCALHOST ") == "localhost"
    assert normalize_path("/Admin//Login?x=1") == "/admin/login"
    entities = resolve_event_entities({"src_ip": "1.1.1.1", "user": "DOMAIN/Alice", "host": "Host-1"})
    assert "ip:1.1.1.1" in entities["entity_keys"]
    assert "user:alice" in entities["entity_keys"]


def test_unified_event_table_detects_sources(tmp_path):
    clean_logs, edge_table, temporal_edges = write_inputs(tmp_path)

    events = build_correlation_event_table(clean_logs, edge_table, temporal_edges)

    assert {"nginx", "linux_auth", "windows_security"}.issubset(set(events["telemetry_source"]))
    assert {"window_5m", "window_15m", "window_30m", "window_60m"}.issubset(events.columns)


def test_pairwise_scores_and_sequence_rules_are_explainable(tmp_path):
    clean_logs, edge_table, temporal_edges = write_inputs(tmp_path)
    events = build_correlation_event_table(clean_logs, edge_table, temporal_edges)

    correlations = compute_pairwise_correlations(events, max_window_minutes=60, minimum_score=0)

    assert correlations["correlation_score"].between(0, 100).all()
    related = correlations[(correlations["event_id_a"] == "corr_event:000001") & (correlations["event_id_b"] == "corr_event:000002")].iloc[0]
    unrelated_same_ip = correlations[(correlations["event_id_a"] == "corr_event:000005") & (correlations["event_id_b"] == "corr_event:000006")].iloc[0]
    assert related["correlation_score"] > unrelated_same_ip["correlation_score"]
    assert related["correlation_level"] != "low"
    assert unrelated_same_ip["correlation_level"] != "critical"
    assert "web_probe_to_failed_login" in related["sequence_rule_ids"]
    assert "does not establish common actor identity" in related["caution_note"]


def test_cluster_builder_and_correlation_graph_are_cautious(tmp_path):
    clean_logs, edge_table, temporal_edges = write_inputs(tmp_path)
    events = build_correlation_event_table(clean_logs, edge_table, temporal_edges)
    correlations = compute_pairwise_correlations(events, max_window_minutes=60, minimum_score=30)

    cluster_events, cluster_summary = build_correlation_clusters(events, correlations, minimum_edge_score=40)
    node_df, edge_df, graph_clusters = generate_correlation_graph_tables(events, correlations, cluster_events)

    assert not cluster_summary.empty
    assert cluster_summary["telemetry_sources"].str.contains("nginx").any()
    assert cluster_summary["analyst_summary"].str.len().gt(0).all()
    assert cluster_summary["caution_note"].str.contains("not confirmed incident attribution").all()
    assert "POSSIBLY_RELATED_TO" in set(edge_df["edge_type"])
    assert "SAME_ACTOR" not in set(edge_df["edge_type"])
    assert "CONFIRMED_RELATED" not in set(edge_df["edge_type"])
    assert not graph_clusters.empty


def test_runner_creates_reports_and_safe_skip(tmp_path):
    clean_logs, edge_table, temporal_edges = write_inputs(tmp_path)
    output_dir = tmp_path / "reports" / "lab_correlation"
    graph_output_dir = tmp_path / "graph" / "lab_correlation"

    summary = runner.run_multi_source_correlation(
        clean_logs=clean_logs,
        edge_table=edge_table,
        temporal_edges=temporal_edges,
        output_dir=output_dir,
        graph_output_dir=graph_output_dir,
        minimum_pair_score=30,
        minimum_cluster_edge_score=40,
    )

    assert summary["total_events"] == 6
    assert (output_dir / "correlation_summary.json").exists()
    assert (output_dir / "pairwise_correlations.csv").exists()
    assert (output_dir / "correlation_cluster_summary.csv").exists()
    assert (graph_output_dir / "correlation_edge_table.csv").exists()
    saved = json.loads((output_dir / "correlation_summary.json").read_text(encoding="utf-8"))
    assert saved["multi_source_cluster_count"] >= 1

    skipped = runner.run_multi_source_correlation(
        clean_logs=tmp_path / "missing.csv",
        edge_table=edge_table,
        temporal_edges=temporal_edges,
        output_dir=tmp_path / "skip_reports",
        graph_output_dir=graph_output_dir,
    )
    assert skipped["skipped"] is True
    assert (tmp_path / "skip_reports" / "skipped_missing_files.json").exists()
