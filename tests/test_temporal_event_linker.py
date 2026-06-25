import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from correlation.temporal_event_linker import (
    build_candidate_event_chains,
    build_event_event_graph_edges,
    build_temporal_event_links,
)
from run_splunk_temporal_event_chains import run_splunk_temporal_event_chains


def fixture_frames():
    clean = pd.DataFrame(
        [
            ["log:000001", "2026-06-20T10:00:00", "process_create", "alice", "host-a", "1.1.1.1", "2.2.2.2"],
            ["log:000002", "2026-06-20T10:01:00", "file_create", "alice", "host-a", "1.1.1.1", "2.2.2.2"],
            ["log:000003", "2026-06-20T10:02:00", "network_connection", "bob", "host-a", "3.3.3.3", "4.4.4.4"],
            ["log:000004", "2026-06-20T12:00:00", "process_create", "carol", "host-a", "5.5.5.5", "6.6.6.6"],
        ],
        columns=["source_log_id", "timestamp", "event_type", "user", "host", "src_ip", "dst_ip"],
    )
    clean["event_id"] = [1, 11, 3, 1]
    nodes = pd.DataFrame(
        [
            ["event:log:000001", "Event"], ["event:log:000002", "Event"],
            ["event:log:000003", "Event"], ["event:log:000004", "Event"],
            ["process:p1", "Process"], ["file:f1", "File"], ["host:host-a", "Host"],
            ["process:p2", "Process"], ["process:p3", "Process"],
            ["user:unknown_user", "User"],
        ],
        columns=["node_id", "node_type"],
    )
    edges = pd.DataFrame(
        [
            ["process:p1", "event:log:000001", "PROCESS_EVENT", "log:000001"],
            ["host:host-a", "event:log:000001", "HOST_EVENT", "log:000001"],
            ["user:unknown_user", "event:log:000001", "USER_EVENT", "log:000001"],
            ["process:p1", "file:f1", "PROCESS_CREATED_FILE", "log:000002"],
            ["file:f1", "event:log:000002", "FILE_EVENT", "log:000002"],
            ["host:host-a", "event:log:000002", "HOST_EVENT", "log:000002"],
            ["user:unknown_user", "event:log:000002", "USER_EVENT", "log:000002"],
            ["process:p2", "event:log:000003", "PROCESS_EVENT", "log:000003"],
            ["host:host-a", "event:log:000003", "HOST_EVENT", "log:000003"],
            ["user:unknown_user", "event:log:000003", "USER_EVENT", "log:000003"],
            ["process:p3", "event:log:000004", "PROCESS_EVENT", "log:000004"],
            ["host:host-a", "event:log:000004", "HOST_EVENT", "log:000004"],
        ],
        columns=["source", "target", "edge_type", "source_log_id"],
    )
    return clean, nodes, edges


def test_linker_creates_explicit_event_edge_from_shared_process_and_time():
    clean, nodes, edges = fixture_frames()

    links = build_temporal_event_links(clean, nodes, edges, max_window_minutes=30, minimum_link_score=35)

    linked_pair = links[(links["source_event_id"] == "log:000001") & (links["target_event_id"] == "log:000002")]
    assert len(linked_pair) == 1
    assert "Process" in linked_pair.iloc[0]["shared_entity_types"]
    assert linked_pair.iloc[0]["behavior_transition"] == "process_execution_to_file_activity"
    assert "not a confirmed attack chain" in linked_pair.iloc[0]["caution_note"]


def test_common_host_only_and_out_of_window_events_do_not_form_links():
    clean, nodes, edges = fixture_frames()

    links = build_temporal_event_links(clean, nodes, edges, max_window_minutes=30, minimum_link_score=35)

    pairs = set(zip(links["source_event_id"], links["target_event_id"]))
    assert ("log:000002", "log:000003") not in pairs
    assert all("log:000004" not in pair for pair in pairs)


def test_candidate_chain_and_graph_edge_outputs_are_directional():
    clean, nodes, edges = fixture_frames()
    links = build_temporal_event_links(clean, nodes, edges, max_window_minutes=30, minimum_link_score=35)

    membership, summary = build_candidate_event_chains(clean, links, minimum_chain_link_score=35)
    graph_edges = build_event_event_graph_edges(links)

    assert not summary.empty
    assert set(membership["event_id"]) == {"log:000001", "log:000002"}
    assert summary.iloc[0]["link_count"] == 1
    assert summary.iloc[0]["average_link_score"] > 0
    assert set(graph_edges["edge_type"]) == {"POSSIBLY_PRECEDES"}
    assert graph_edges.iloc[0]["source"] == "event:log:000001"


def test_runner_writes_scenario_reports(tmp_path: Path):
    clean, nodes, edges = fixture_frames()
    processed_root = tmp_path / "processed"
    graph_root = tmp_path / "graph"
    scenario = "scenario_one"
    (processed_root / scenario).mkdir(parents=True)
    (graph_root / scenario).mkdir(parents=True)
    clean.to_csv(processed_root / scenario / "clean_events.csv", index=False)
    nodes.assign(raw_value=nodes["node_id"]).to_csv(graph_root / scenario / "node_table.csv", index=False)
    edges.assign(timestamp="2026-06-20T10:00:00", label="unknown", attack_type="unknown").to_csv(
        graph_root / scenario / "edge_table.csv", index=False
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": [{"scenario_id": scenario, "mitre_technique": "T0000"}]}), encoding="utf-8")

    summary = run_splunk_temporal_event_chains(
        manifest_path=manifest,
        processed_root=processed_root,
        graph_root=graph_root,
        output_root=tmp_path / "reports",
        event_graph_root=tmp_path / "event_graph",
        minimum_link_score=35,
        minimum_chain_link_score=35,
    )

    assert summary["scenario_count"] == 1
    assert summary["total_temporal_event_links"] == 1
    assert (tmp_path / "reports" / scenario / "temporal_event_links.csv").exists()
    assert (tmp_path / "event_graph" / scenario / "event_event_edge_table.csv").exists()
