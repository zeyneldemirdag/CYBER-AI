import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from graph_builder import build_graph_tables
from graph_summary import summarize_graph
from visualize_graph import visualize_graph


CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "clean_logs.csv"
ENTITY_EDGE_TYPES = {
    "user_to_host",
    "src_ip_to_dst_ip",
    "user_to_dst_ip",
    "host_to_dst_ip",
}


def test_default_graph_builder_preserves_event_centered_edge_count(tmp_path):
    clean_df = pd.read_csv(CLEAN_LOGS)
    _, edges = build_graph_tables(CLEAN_LOGS, tmp_path / "event_centered", include_entity_edges=False)

    assert len(edges) == len(clean_df) * 4
    assert ENTITY_EDGE_TYPES.isdisjoint(set(edges["edge_type"]))


def test_entity_expanded_graph_adds_direct_entity_edges(tmp_path):
    _, event_edges = build_graph_tables(CLEAN_LOGS, tmp_path / "event_centered", include_entity_edges=False)
    _, expanded_edges = build_graph_tables(CLEAN_LOGS, tmp_path / "entity_expanded", include_entity_edges=True)
    entity_edges = expanded_edges[expanded_edges["edge_type"].isin(ENTITY_EDGE_TYPES)]

    assert len(expanded_edges) > len(event_edges)
    assert ENTITY_EDGE_TYPES.issubset(set(entity_edges["edge_type"]))
    assert entity_edges["source"].notna().all()
    assert entity_edges["target"].notna().all()
    assert (entity_edges["source"].astype(str).str.strip() != "").all()
    assert (entity_edges["target"].astype(str).str.strip() != "").all()
    assert not (entity_edges["source"] == entity_edges["target"]).any()


def test_graph_summary_and_visualization_outputs(tmp_path):
    outdir = tmp_path / "entity_expanded"
    report_path = tmp_path / "reports" / "sample_graph.png"
    build_graph_tables(CLEAN_LOGS, outdir, include_entity_edges=True)

    summary_path = outdir / "graph_summary.json"
    summarize_graph(outdir / "node_table.csv", outdir / "edge_table.csv", summary_path)
    visualize_graph(outdir / "node_table.csv", outdir / "edge_table.csv", report_path, max_edges=40)

    assert summary_path.exists()
    assert report_path.exists()
    assert report_path.stat().st_size > 0

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert "total_nodes" in summary
    assert "total_edges" in summary
    assert "node_type_counts" in summary
    assert "edge_type_counts" in summary
    assert summary["has_entity_edges"] is True
