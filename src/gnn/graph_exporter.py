import argparse
import json
from pathlib import Path

import pandas as pd


ENTITY_EDGE_TYPES = {
    "user_to_host",
    "src_ip_to_dst_ip",
    "user_to_dst_ip",
    "host_to_dst_ip",
}
EVENT_EDGE_TYPES = {
    "failed_login",
    "login",
    "connect",
    "lateral_connection",
    "unknown_event",
}
REQUIRED_FILES = [
    "node_mapping.json",
    "edge_index.csv",
    "node_features.csv",
    "edge_features.csv",
    "labels.csv",
    "graph_metadata.json",
]


def export_gnn_graph(
    nodes_path: str | Path,
    edges_path: str | Path,
    temporal_edges_path: str | Path | None,
    output_dir: str | Path,
    graph_name: str,
) -> dict:
    nodes = pd.read_csv(nodes_path)
    edges = pd.read_csv(edges_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    node_mapping = _build_node_mapping(nodes)
    valid_edges, dropped_edges = _build_edge_index(edges, node_mapping)
    valid_edges = _merge_temporal_windows(valid_edges, temporal_edges_path)

    node_features = _build_node_features(nodes, node_mapping, valid_edges)
    edge_features = _build_edge_features(valid_edges)
    labels = _build_labels(edges)

    _write_json(output_dir / "node_mapping.json", node_mapping)
    valid_edges[["source_idx", "target_idx", "edge_type", "timestamp", "source_log_id"]].to_csv(
        output_dir / "edge_index.csv",
        index=False,
    )
    node_features.to_csv(output_dir / "node_features.csv", index=False)
    edge_features.to_csv(output_dir / "edge_features.csv", index=False)
    labels.to_csv(output_dir / "labels.csv", index=False)

    metadata = _build_metadata(
        graph_name=graph_name,
        nodes=nodes,
        edges=edges,
        valid_edges=valid_edges,
        labels=labels,
        dropped_edges=dropped_edges,
        created_files=REQUIRED_FILES,
    )
    _write_json(output_dir / "graph_metadata.json", metadata)
    return metadata


def _build_node_mapping(nodes: pd.DataFrame) -> dict[str, int]:
    node_ids = sorted(nodes["node_id"].astype(str).unique())
    return {node_id: index for index, node_id in enumerate(node_ids)}


def _build_edge_index(edges: pd.DataFrame, node_mapping: dict[str, int]) -> tuple[pd.DataFrame, int]:
    edges = edges.copy()
    edges["source_idx"] = edges["source"].map(node_mapping)
    edges["target_idx"] = edges["target"].map(node_mapping)
    valid_edges = edges.dropna(subset=["source_idx", "target_idx"]).copy()
    dropped_edges = int(len(edges) - len(valid_edges))
    valid_edges["source_idx"] = valid_edges["source_idx"].astype(int)
    valid_edges["target_idx"] = valid_edges["target_idx"].astype(int)
    valid_edges["timestamp"] = valid_edges["timestamp"].astype(str)
    return (
        valid_edges.sort_values(["timestamp", "source_idx", "target_idx", "edge_type", "source_log_id"]).reset_index(
            drop=True
        ),
        dropped_edges,
    )


def _merge_temporal_windows(edges: pd.DataFrame, temporal_edges_path: str | Path | None) -> pd.DataFrame:
    edges = edges.copy()
    edges["window_id"] = ""
    if temporal_edges_path is None or not Path(temporal_edges_path).exists():
        return edges

    temporal_edges = pd.read_csv(temporal_edges_path)
    required_columns = ["source", "target", "edge_type", "timestamp", "source_log_id", "window_id"]
    if temporal_edges.empty or any(column not in temporal_edges.columns for column in required_columns):
        return edges

    temporal_edges = temporal_edges[required_columns].copy()
    temporal_edges["timestamp"] = temporal_edges["timestamp"].astype(str)
    merge_columns = ["source", "target", "edge_type", "timestamp", "source_log_id"]
    edges = edges.drop(columns=["window_id"]).merge(
        temporal_edges,
        how="left",
        on=merge_columns,
    )
    edges["window_id"] = edges["window_id"].fillna("")
    return edges


def _build_node_features(nodes: pd.DataFrame, node_mapping: dict[str, int], edges: pd.DataFrame) -> pd.DataFrame:
    nodes = nodes.copy()
    nodes["node_idx"] = nodes["node_id"].map(node_mapping).astype(int)
    node_type_mapping = {value: index for index, value in enumerate(sorted(nodes["node_type"].astype(str).unique()))}
    nodes["node_type_encoded"] = nodes["node_type"].map(node_type_mapping).astype(int)

    out_degree = edges.groupby("source_idx").size().to_dict()
    in_degree = edges.groupby("target_idx").size().to_dict()
    nodes["in_degree"] = nodes["node_idx"].map(in_degree).fillna(0).astype(int)
    nodes["out_degree"] = nodes["node_idx"].map(out_degree).fillna(0).astype(int)
    nodes["total_degree"] = nodes["in_degree"] + nodes["out_degree"]
    nodes["is_ip"] = (nodes["node_type"] == "IP").astype(int)
    nodes["is_user"] = (nodes["node_type"] == "User").astype(int)
    nodes["is_host"] = (nodes["node_type"] == "Host").astype(int)
    nodes["is_event"] = (nodes["node_type"] == "Event").astype(int)

    return nodes[
        [
            "node_idx",
            "node_id",
            "node_type",
            "raw_value",
            "node_type_encoded",
            "in_degree",
            "out_degree",
            "total_degree",
            "is_ip",
            "is_user",
            "is_host",
            "is_event",
        ]
    ].sort_values("node_idx")


def _build_edge_features(edges: pd.DataFrame) -> pd.DataFrame:
    edge_type_mapping = {value: index for index, value in enumerate(sorted(edges["edge_type"].astype(str).unique()))}
    edge_features = edges[
        ["source_idx", "target_idx", "edge_type", "timestamp", "source_log_id", "window_id"]
    ].copy()
    edge_features["edge_type_encoded"] = edge_features["edge_type"].map(edge_type_mapping).astype(int)
    edge_features["is_entity_edge"] = edge_features["edge_type"].isin(ENTITY_EDGE_TYPES).astype(int)
    edge_features["is_event_edge"] = edge_features["edge_type"].isin(EVENT_EDGE_TYPES).astype(int)
    return edge_features[
        [
            "source_idx",
            "target_idx",
            "edge_type",
            "edge_type_encoded",
            "timestamp",
            "source_log_id",
            "is_entity_edge",
            "is_event_edge",
            "window_id",
        ]
    ]


def _build_labels(edges: pd.DataFrame) -> pd.DataFrame:
    labels = edges[["source_log_id", "label", "attack_type"]].drop_duplicates("source_log_id").copy()
    labels["label"] = labels["label"].fillna("unknown").astype(str).str.strip().str.lower()
    labels["attack_type"] = labels["attack_type"].fillna("unknown").astype(str).str.strip().str.lower()
    labels["binary_target"] = labels["label"].apply(lambda label: 0 if label == "normal" else 1)
    return labels[["source_log_id", "binary_target", "label", "attack_type"]].sort_values("source_log_id")


def _build_metadata(
    graph_name: str,
    nodes: pd.DataFrame,
    edges: pd.DataFrame,
    valid_edges: pd.DataFrame,
    labels: pd.DataFrame,
    dropped_edges: int,
    created_files: list[str],
) -> dict:
    return {
        "graph_name": graph_name,
        "total_nodes": int(len(nodes)),
        "total_edges": int(len(valid_edges)),
        "total_labels": int(len(labels)),
        "node_type_counts": _counts(nodes["node_type"]),
        "edge_type_counts": _counts(valid_edges["edge_type"]),
        "label_counts": _counts(labels["label"]),
        "attack_type_counts": _counts(labels["attack_type"]),
        "has_temporal_windows": bool(valid_edges["window_id"].astype(str).str.strip().ne("").any()),
        "dropped_edges_missing_nodes": dropped_edges,
        "created_files": created_files,
    }


def _counts(series: pd.Series) -> dict[str, int]:
    return {str(key): int(value) for key, value in series.value_counts().to_dict().items()}


def _write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export graph CSV files into deterministic GNN-ready files.")
    parser.add_argument("--nodes", required=True, help="Path to node_table.csv.")
    parser.add_argument("--edges", required=True, help="Path to edge_table.csv.")
    parser.add_argument("--temporal-edges", default=None, help="Optional path to temporal_edges.csv.")
    parser.add_argument("--output-dir", required=True, help="Directory for GNN-ready export files.")
    parser.add_argument("--graph-name", required=True, help="Graph name to store in metadata.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    export_gnn_graph(args.nodes, args.edges, args.temporal_edges, args.output_dir, args.graph_name)


if __name__ == "__main__":
    main()
