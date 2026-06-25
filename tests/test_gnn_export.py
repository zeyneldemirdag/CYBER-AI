import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from gnn.graph_exporter import REQUIRED_FILES, export_gnn_graph
from gnn.validate_gnn_export import validate_gnn_export


SAMPLE_GRAPH = PROJECT_ROOT / "data" / "graph" / "entity_expanded"
CICIDS_GRAPH = PROJECT_ROOT / "data" / "graph" / "cicids_entity_expanded"


def _export_graph(graph_dir: Path, output_dir: Path, graph_name: str) -> dict:
    return export_gnn_graph(
        graph_dir / "node_table.csv",
        graph_dir / "edge_table.csv",
        graph_dir / "temporal_edges.csv",
        output_dir,
        graph_name,
    )


def test_export_gnn_graph_creates_required_files(tmp_path):
    output_dir = tmp_path / "sample"
    _export_graph(SAMPLE_GRAPH, output_dir, "sample")

    for file_name in REQUIRED_FILES:
        assert (output_dir / file_name).exists()


def test_node_mapping_indices_are_deterministic_and_continuous(tmp_path):
    output_dir = tmp_path / "sample"
    _export_graph(SAMPLE_GRAPH, output_dir, "sample")
    mapping = json.loads((output_dir / "node_mapping.json").read_text(encoding="utf-8"))

    assert list(mapping.keys()) == sorted(mapping.keys())
    assert sorted(mapping.values()) == list(range(len(mapping)))


def test_edge_index_indices_are_valid(tmp_path):
    output_dir = tmp_path / "sample"
    _export_graph(SAMPLE_GRAPH, output_dir, "sample")

    node_features = pd.read_csv(output_dir / "node_features.csv")
    edge_index = pd.read_csv(output_dir / "edge_index.csv")
    node_indices = set(node_features["node_idx"])

    assert set(edge_index["source_idx"]).issubset(node_indices)
    assert set(edge_index["target_idx"]).issubset(node_indices)


def test_node_and_edge_features_have_required_columns(tmp_path):
    output_dir = tmp_path / "sample"
    _export_graph(SAMPLE_GRAPH, output_dir, "sample")

    node_features = pd.read_csv(output_dir / "node_features.csv")
    edge_features = pd.read_csv(output_dir / "edge_features.csv")

    expected_node_columns = {
        "in_degree",
        "out_degree",
        "total_degree",
        "is_ip",
        "is_user",
        "is_host",
        "is_event",
    }
    expected_edge_columns = {
        "edge_type_encoded",
        "is_entity_edge",
        "is_event_edge",
        "window_id",
    }
    assert expected_node_columns.issubset(node_features.columns)
    assert expected_edge_columns.issubset(edge_features.columns)
    assert set(node_features["is_ip"].unique()).issubset({0, 1})
    assert set(edge_features["is_entity_edge"].unique()).issubset({0, 1})
    assert edge_features["window_id"].notna().all()


def test_labels_are_binary_and_sample_export_validates(tmp_path):
    output_dir = tmp_path / "sample"
    _export_graph(SAMPLE_GRAPH, output_dir, "sample")

    labels = pd.read_csv(output_dir / "labels.csv")
    assert set(labels["binary_target"].unique()).issubset({0, 1})
    assert validate_gnn_export(output_dir)["valid"] is True


def test_cicids_export_validates(tmp_path):
    output_dir = tmp_path / "cicids"
    _export_graph(CICIDS_GRAPH, output_dir, "cicids")

    assert validate_gnn_export(output_dir)["valid"] is True
