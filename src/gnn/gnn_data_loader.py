import json
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from gnn.dependency_check import check_gnn_dependencies
except ModuleNotFoundError:
    from dependency_check import check_gnn_dependencies


NODE_EXCLUDE_COLUMNS = {"node_id", "raw_value", "node_type"}
EDGE_SAFE_COLUMNS = ["edge_type_encoded", "is_entity_edge", "is_event_edge", "window_encoded"]


def load_gnn_export_as_numpy(gnn_dir: str | Path) -> dict:
    gnn_dir = Path(gnn_dir)
    node_features_df = pd.read_csv(gnn_dir / "node_features.csv").sort_values("node_idx").reset_index(drop=True)
    edge_index_df = pd.read_csv(gnn_dir / "edge_index.csv")
    edge_features_df = pd.read_csv(gnn_dir / "edge_features.csv")
    labels = pd.read_csv(gnn_dir / "labels.csv")

    with (gnn_dir / "node_mapping.json").open("r", encoding="utf-8") as mapping_file:
        node_mapping = json.load(mapping_file)
    with (gnn_dir / "graph_metadata.json").open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)

    numeric_node_columns = [
        column
        for column in node_features_df.columns
        if column not in NODE_EXCLUDE_COLUMNS and pd.api.types.is_numeric_dtype(node_features_df[column])
    ]
    node_matrix = node_features_df[numeric_node_columns].fillna(0).to_numpy(dtype=float)

    edge_index = edge_index_df[["source_idx", "target_idx"]].to_numpy(dtype=int).T
    edge_features_prepared = _prepare_edge_features(edge_features_df)
    edge_matrix = edge_features_prepared[EDGE_SAFE_COLUMNS].fillna(0).to_numpy(dtype=float)

    return {
        "node_features": node_matrix,
        "edge_index": edge_index,
        "edge_features": edge_matrix,
        "labels": labels,
        "node_mapping": node_mapping,
        "metadata": metadata,
        "feature_names": numeric_node_columns,
        "edge_feature_names": EDGE_SAFE_COLUMNS,
    }


def try_load_as_pyg_data(gnn_dir: str | Path):
    status = check_gnn_dependencies()
    if not status["gnn_backend_available"]:
        return None, status["message"]

    try:
        import torch
        from torch_geometric.data import Data
    except Exception as exc:
        return None, f"PyG Data loading skipped after import error: {exc}"

    arrays = load_gnn_export_as_numpy(gnn_dir)
    data = Data(
        x=torch.tensor(arrays["node_features"], dtype=torch.float32),
        edge_index=torch.tensor(arrays["edge_index"], dtype=torch.long),
        edge_attr=torch.tensor(arrays["edge_features"], dtype=torch.float32),
    )
    return data, "PyTorch Geometric Data object created. Labels remain event/log-level and are kept separate."


def _prepare_edge_features(edge_features: pd.DataFrame) -> pd.DataFrame:
    edge_features = edge_features.copy()
    if "window_id" not in edge_features.columns:
        edge_features["window_id"] = ""
    edge_features["window_id"] = edge_features["window_id"].fillna("").astype(str)
    non_empty_windows = sorted(value for value in edge_features["window_id"].unique() if value.strip())
    window_mapping = {value: index + 1 for index, value in enumerate(non_empty_windows)}
    edge_features["window_encoded"] = edge_features["window_id"].map(window_mapping).fillna(0).astype(int)

    for column in EDGE_SAFE_COLUMNS:
        if column not in edge_features.columns:
            edge_features[column] = 0
    return edge_features
