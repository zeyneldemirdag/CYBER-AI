from pathlib import Path

import pandas as pd


NON_FEATURE_COLUMNS = {
    "source_log_id",
    "label",
    "attack_type",
    "binary_target",
    "true_label",
    "true_binary_target",
}


def build_static_graph_event_dataset(
    gnn_dir: str | Path,
    output_path: str | Path | None = None,
) -> pd.DataFrame:
    gnn_dir = Path(gnn_dir)
    node_features = pd.read_csv(gnn_dir / "node_features.csv")
    edge_features = pd.read_csv(gnn_dir / "edge_features.csv")
    labels = pd.read_csv(gnn_dir / "labels.csv")

    edge_features = _prepare_edge_features(edge_features)
    source_node_features = _prefix_node_features(node_features, "source")
    target_node_features = _prefix_node_features(node_features, "target")

    edge_context = edge_features.merge(
        source_node_features,
        how="left",
        left_on="source_idx",
        right_on="source_node_idx",
    ).merge(
        target_node_features,
        how="left",
        left_on="target_idx",
        right_on="target_node_idx",
    )

    dataset = _aggregate_event_features(edge_context)
    dataset = labels[["source_log_id", "binary_target", "label", "attack_type"]].merge(
        dataset,
        how="left",
        on="source_log_id",
    )
    dataset = dataset.sort_values("source_log_id").reset_index(drop=True)
    feature_columns = get_static_graph_feature_columns(dataset)
    dataset[feature_columns] = dataset[feature_columns].fillna(0)

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        dataset.to_csv(output_path, index=False)

    return dataset


def get_static_graph_feature_columns(df: pd.DataFrame) -> list[str]:
    return [
        column
        for column in df.columns
        if column not in NON_FEATURE_COLUMNS
        and "prediction" not in column
        and "probability" not in column
        and pd.api.types.is_numeric_dtype(df[column])
    ]


def _prepare_edge_features(edge_features: pd.DataFrame) -> pd.DataFrame:
    edge_features = edge_features.copy()
    if "window_id" not in edge_features.columns:
        edge_features["window_id"] = ""
    edge_features["window_id"] = edge_features["window_id"].fillna("").astype(str)
    non_empty_windows = sorted(value for value in edge_features["window_id"].unique() if value.strip())
    window_mapping = {value: index + 1 for index, value in enumerate(non_empty_windows)}
    edge_features["window_encoded"] = edge_features["window_id"].map(window_mapping).fillna(0).astype(int)
    return edge_features


def _prefix_node_features(node_features: pd.DataFrame, prefix: str) -> pd.DataFrame:
    selected = node_features[
        [
            "node_idx",
            "node_type",
            "in_degree",
            "out_degree",
            "total_degree",
            "is_ip",
            "is_user",
            "is_host",
            "is_event",
        ]
    ].copy()
    return selected.rename(columns={column: f"{prefix}_{column}" for column in selected.columns})


def _aggregate_event_features(edge_context: pd.DataFrame) -> pd.DataFrame:
    grouped = edge_context.groupby("source_log_id", dropna=False)
    return grouped.agg(
        edge_count=("edge_type", "size"),
        entity_edge_count=("is_entity_edge", "sum"),
        event_edge_count=("is_event_edge", "sum"),
        unique_edge_types=("edge_type", "nunique"),
        mean_edge_type_encoded=("edge_type_encoded", "mean"),
        max_edge_type_encoded=("edge_type_encoded", "max"),
        unique_source_nodes=("source_idx", "nunique"),
        unique_target_nodes=("target_idx", "nunique"),
        mean_source_total_degree=("source_total_degree", "mean"),
        mean_target_total_degree=("target_total_degree", "mean"),
        max_source_total_degree=("source_total_degree", "max"),
        max_target_total_degree=("target_total_degree", "max"),
        mean_source_in_degree=("source_in_degree", "mean"),
        mean_source_out_degree=("source_out_degree", "mean"),
        mean_target_in_degree=("target_in_degree", "mean"),
        mean_target_out_degree=("target_out_degree", "mean"),
        source_ip_node_count=("source_is_ip", "sum"),
        source_user_node_count=("source_is_user", "sum"),
        source_host_node_count=("source_is_host", "sum"),
        source_event_node_count=("source_is_event", "sum"),
        target_ip_node_count=("target_is_ip", "sum"),
        target_user_node_count=("target_is_user", "sum"),
        target_host_node_count=("target_is_host", "sum"),
        target_event_node_count=("target_is_event", "sum"),
        unique_windows=("window_encoded", lambda values: int(values[values > 0].nunique())),
        first_window_encoded=("window_encoded", "min"),
        last_window_encoded=("window_encoded", "max"),
    ).reset_index()
