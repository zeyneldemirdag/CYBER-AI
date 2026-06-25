import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_sprint23_apt_like_correlation as runner
from apt_like import (
    build_candidate_chains,
    generate_apt_like_graph_tables,
    map_cluster_events_to_stages,
    map_event_to_candidate_stages,
)


def cluster_events_fixture() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["cluster:0001", "corr_event:000001", "log:000001", "2026-06-12T09:00:00", "nginx", "connect", "198.51.100.10", "unknown_user", "lab-web", "/wp-login-family", "unknown_process", "wordpress_probe", "attack"],
            ["cluster:0001", "corr_event:000002", "log:000002", "2026-06-12T09:03:00", "linux_auth", "failed_login", "198.51.100.10", "admin", "lab-web", "unknown_path", "sshd", "ssh_bruteforce_attempt", "attack"],
            ["cluster:0001", "corr_event:000003", "log:000003", "2026-06-12T09:09:00", "linux_auth", "login", "198.51.100.10", "admin", "lab-web", "unknown_path", "sshd", "none", "normal"],
            ["cluster:0001", "corr_event:000004", "log:000004", "2026-06-12T09:12:00", "windows_security", "login", "10.10.1.30", "admin", "win-server-01", "unknown_path", "windows_logon", "none", "normal"],
            ["cluster:0002", "corr_event:000005", "log:000005", "2026-06-12T11:30:00", "nginx", "connect", "203.0.113.50", "unknown_user", "lab-web", "unknown_path", "unknown_process", "none", "normal"],
            ["cluster:0002", "corr_event:000006", "log:000006", "2026-06-12T11:35:00", "nginx", "connect", "203.0.113.50", "unknown_user", "lab-web", "unknown_path", "unknown_process", "none", "normal"],
        ],
        columns=[
            "cluster_id",
            "event_id",
            "source_log_id",
            "timestamp",
            "telemetry_source",
            "event_type",
            "src_ip",
            "user",
            "host",
            "request_path",
            "process",
            "attack_type",
            "anomaly_or_label_context",
        ],
    )


def cluster_summary_fixture() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["cluster:0001", 4, "linux_auth|nginx|windows_security", 62.0, 77.0],
            ["cluster:0002", 2, "nginx", 35.0, 42.0],
        ],
        columns=["cluster_id", "event_count", "telemetry_sources", "average_pairwise_score", "max_pairwise_score"],
    )


def write_runner_inputs(tmp_path: Path) -> tuple[Path, Path, Path, Path]:
    unified_events = tmp_path / "unified_events.csv"
    pairwise = tmp_path / "pairwise_correlations.csv"
    cluster_events = tmp_path / "correlation_cluster_events.csv"
    cluster_summary = tmp_path / "correlation_cluster_summary.csv"
    cluster_events_fixture().to_csv(cluster_events, index=False)
    cluster_events_fixture().drop(columns=["anomaly_or_label_context"]).to_csv(unified_events, index=False)
    pd.DataFrame(
        [["corr_event:000001", "corr_event:000002", 71.0], ["corr_event:000002", "corr_event:000003", 70.0]],
        columns=["event_id_a", "event_id_b", "correlation_score"],
    ).to_csv(pairwise, index=False)
    cluster_summary_fixture().to_csv(cluster_summary, index=False)
    return unified_events, pairwise, cluster_events, cluster_summary


def test_event_stage_mapper_uses_like_suffix():
    mappings = map_event_to_candidate_stages(cluster_events_fixture().iloc[0])

    assert mappings
    assert all(mapping["candidate_stage"].endswith("_like") for mapping in mappings)
    assert any(mapping["candidate_stage"] == "reconnaissance_like" for mapping in mappings)


def test_candidate_chain_requires_distinct_stages_and_reports_cautions():
    cluster_events = cluster_events_fixture()
    stages = map_cluster_events_to_stages(cluster_events)
    chain_events, chain_summary = build_candidate_chains(cluster_events, stages, cluster_summary_fixture())

    assert not chain_summary.empty
    primary = chain_summary.sort_values("chain_confidence_score", ascending=False).iloc[0]
    assert primary["observed_stage_count"] >= 2
    assert "no real attribution evidence" in primary["missing_evidence"]
    assert primary["alternative_explanations"]
    assert "does not establish APT activity" in primary["analyst_summary"] or "APT campaign" in primary["analyst_summary"]
    assert "common actor" in primary["caution_note"]

    same_ip_only = chain_summary[chain_summary["cluster_id"] == "cluster:0002"]
    if not same_ip_only.empty:
        assert same_ip_only.iloc[0]["chain_level"] != "critical"


def test_apt_like_graph_uses_only_cautious_edges():
    cluster_events = cluster_events_fixture()
    stages = map_cluster_events_to_stages(cluster_events)
    chain_events, chain_summary = build_candidate_chains(cluster_events, stages, cluster_summary_fixture())

    _, edge_df, membership = generate_apt_like_graph_tables(cluster_events, stages, chain_events, chain_summary)

    assert "EVENT_MAY_INDICATE_STAGE" in set(edge_df["edge_type"])
    assert "STAGE_POSSIBLY_PRECEDES_STAGE" in set(edge_df["edge_type"])
    assert "SAME_ACTOR" not in set(edge_df["edge_type"])
    assert "APT_CAMPAIGN" not in set(edge_df["edge_type"])
    assert "CONFIRMED_ATTACK_CHAIN" not in set(edge_df["edge_type"])
    assert not membership.empty


def test_runner_creates_apt_like_reports_and_safe_skip(tmp_path):
    unified_events, pairwise, cluster_events, cluster_summary = write_runner_inputs(tmp_path)
    output_dir = tmp_path / "reports" / "apt_like_correlation"
    graph_dir = tmp_path / "graph" / "apt_like"

    summary = runner.run_apt_like_correlation(
        unified_events=unified_events,
        pairwise_correlations=pairwise,
        cluster_events=cluster_events,
        cluster_summary=cluster_summary,
        output_dir=output_dir,
        graph_output_dir=graph_dir,
    )

    assert summary["total_candidate_chains"] >= 1
    assert (output_dir / "apt_like_summary.json").exists()
    assert (output_dir / "candidate_chain_summary.csv").exists()
    assert (output_dir / "analyst_investigation_timelines.md").exists()
    assert (graph_dir / "apt_like_edge_table.csv").exists()
    saved = json.loads((output_dir / "apt_like_summary.json").read_text(encoding="utf-8"))
    assert "do not establish APT activity" in saved["caution"]

    skipped = runner.run_apt_like_correlation(
        unified_events=tmp_path / "missing.csv",
        pairwise_correlations=pairwise,
        cluster_events=cluster_events,
        cluster_summary=cluster_summary,
        output_dir=tmp_path / "skip_reports",
        graph_output_dir=graph_dir,
    )
    assert skipped["skipped"] is True
    assert (tmp_path / "skip_reports" / "skipped_missing_files.json").exists()
