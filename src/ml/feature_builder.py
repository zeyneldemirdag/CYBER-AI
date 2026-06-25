from pathlib import Path

import pandas as pd


SAFE_LABELS = {"normal"}
ATTACK_LABELS = {"attack", "malicious", "suspicious"}
NON_FEATURE_COLUMNS = {
    "source_log_id",
    "timestamp",
    "label",
    "true_label",
    "attack_type",
    "attack_type_encoded",
    "binary_target",
    "true_binary_target",
}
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
GRAPH_FEATURE_COLUMNS = [
    "edge_count",
    "unique_edge_types",
    "entity_edge_count",
    "event_edge_count",
]
ADVANCED_FEATURE_COLUMNS = GRAPH_FEATURE_COLUMNS + [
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
]


def build_log_features(clean_logs_path: str | Path, output_path: str | Path | None = None) -> pd.DataFrame:
    logs = pd.read_csv(clean_logs_path)
    logs["timestamp"] = pd.to_datetime(logs["timestamp"], errors="coerce")
    if logs["timestamp"].isna().any():
        invalid_count = int(logs["timestamp"].isna().sum())
        raise ValueError(f"Found {invalid_count} rows with invalid timestamps")

    for column in ["src_ip", "dst_ip", "user", "host", "event_type", "action", "label", "attack_type"]:
        logs[column] = logs[column].fillna("unknown").astype(str).str.strip().str.lower()

    features = pd.DataFrame(
        {
            "source_log_id": logs["source_log_id"],
            "timestamp": logs["timestamp"],
            "label": logs["label"],
            "attack_type": logs["attack_type"],
            "binary_target": logs["label"].apply(_binary_target),
            "event_type_encoded": _encode_sorted(logs["event_type"]),
            "action_encoded": _encode_sorted(logs["action"]),
            "attack_type_encoded": _encode_sorted(logs["attack_type"]),
            "src_ip_frequency": logs["src_ip"].map(logs["src_ip"].value_counts()).astype(int),
            "dst_ip_frequency": logs["dst_ip"].map(logs["dst_ip"].value_counts()).astype(int),
            "user_frequency": logs["user"].map(logs["user"].value_counts()).astype(int),
            "host_frequency": logs["host"].map(logs["host"].value_counts()).astype(int),
            "minute_of_day": logs["timestamp"].dt.hour * 60 + logs["timestamp"].dt.minute,
            "hour": logs["timestamp"].dt.hour,
            "day_of_week": logs["timestamp"].dt.dayofweek,
        }
    )

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        features.to_csv(output_path, index=False)

    return features


def add_edge_aggregation_features(
    features_df: pd.DataFrame,
    edge_table_path: str | Path | None,
) -> pd.DataFrame:
    features = features_df.copy()
    for column in GRAPH_FEATURE_COLUMNS:
        features[column] = 0

    if edge_table_path is None or not Path(edge_table_path).exists():
        return features

    edges = pd.read_csv(edge_table_path)
    if edges.empty:
        return features

    edges["is_entity_edge"] = edges["edge_type"].isin(ENTITY_EDGE_TYPES).astype(int)
    edges["is_event_edge"] = edges["edge_type"].isin(EVENT_EDGE_TYPES).astype(int)
    aggregations = edges.groupby("source_log_id").agg(
        edge_count=("edge_type", "size"),
        unique_edge_types=("edge_type", "nunique"),
        entity_edge_count=("is_entity_edge", "sum"),
        event_edge_count=("is_event_edge", "sum"),
    )

    features = features.drop(columns=GRAPH_FEATURE_COLUMNS).merge(
        aggregations,
        how="left",
        left_on="source_log_id",
        right_index=True,
    )
    features[GRAPH_FEATURE_COLUMNS] = features[GRAPH_FEATURE_COLUMNS].fillna(0).astype(int)
    return features


def add_advanced_graph_features(
    features_df: pd.DataFrame,
    clean_logs_path: str | Path,
    edge_table_path: str | Path | None = None,
    temporal_edges_path: str | Path | None = None,
) -> pd.DataFrame:
    features = add_edge_aggregation_features(features_df, edge_table_path)
    for column in ADVANCED_FEATURE_COLUMNS:
        if column not in features.columns:
            features[column] = 0

    logs = _load_normalized_logs(clean_logs_path)
    if logs.empty:
        return features

    derived = logs[["source_log_id"]].copy()
    derived = _add_interaction_counts(logs, derived)
    derived = _add_node_role_counts(logs, derived)
    derived = _add_sequence_features(logs, derived)
    derived = _add_temporal_window_features(logs, derived, temporal_edges_path)

    features = features.drop(
        columns=[column for column in derived.columns if column != "source_log_id" and column in features.columns]
    ).merge(derived, how="left", on="source_log_id")
    for column in ADVANCED_FEATURE_COLUMNS:
        features[column] = features[column].fillna(0).astype(int)
    return features


def get_feature_columns(df: pd.DataFrame) -> list[str]:
    return [
        column
        for column in df.columns
        if column not in NON_FEATURE_COLUMNS
        and "prediction" not in column
        and "probability" not in column
        and pd.api.types.is_numeric_dtype(df[column])
    ]


def _binary_target(label: str) -> int:
    normalized = str(label).strip().lower()
    if normalized in SAFE_LABELS:
        return 0
    if normalized in ATTACK_LABELS:
        return 1
    return 1 if normalized not in SAFE_LABELS else 0


def _encode_sorted(series: pd.Series) -> pd.Series:
    values = series.fillna("unknown").astype(str).str.strip().str.lower()
    mapping = {value: index for index, value in enumerate(sorted(values.unique()))}
    return values.map(mapping).astype(int)


def _load_normalized_logs(clean_logs_path: str | Path) -> pd.DataFrame:
    logs = pd.read_csv(clean_logs_path)
    required = ["source_log_id", "timestamp"]
    if any(column not in logs.columns for column in required):
        return pd.DataFrame(columns=required)

    logs["timestamp"] = pd.to_datetime(logs["timestamp"], errors="coerce")
    logs = logs.dropna(subset=["timestamp"]).copy()
    for column in ["src_ip", "dst_ip", "user", "host", "event_type", "action"]:
        if column not in logs.columns:
            logs[column] = "unknown"
        logs[column] = logs[column].fillna("unknown").astype(str).str.strip().str.lower()
    return logs.sort_values("timestamp").reset_index(drop=True)


def _cumulative_pair_count(logs: pd.DataFrame, columns: list[str]) -> pd.Series:
    return logs.groupby(columns, dropna=False).cumcount() + 1


def _add_interaction_counts(logs: pd.DataFrame, derived: pd.DataFrame) -> pd.DataFrame:
    derived["user_host_interaction_count"] = _cumulative_pair_count(logs, ["user", "host"])
    derived["src_dst_interaction_count"] = _cumulative_pair_count(logs, ["src_ip", "dst_ip"])
    derived["user_dst_interaction_count"] = _cumulative_pair_count(logs, ["user", "dst_ip"])
    derived["host_dst_interaction_count"] = _cumulative_pair_count(logs, ["host", "dst_ip"])
    return derived


def _add_node_role_counts(logs: pd.DataFrame, derived: pd.DataFrame) -> pd.DataFrame:
    derived["src_ip_out_degree"] = logs.groupby("src_ip", dropna=False).cumcount() + 1
    derived["dst_ip_in_degree"] = logs.groupby("dst_ip", dropna=False).cumcount() + 1
    derived["user_out_degree"] = logs.groupby("user", dropna=False).cumcount() + 1
    derived["host_out_degree"] = logs.groupby("host", dropna=False).cumcount() + 1
    return derived


def _add_sequence_features(logs: pd.DataFrame, derived: pd.DataFrame) -> pd.DataFrame:
    failed_by_user: dict[str, list[pd.Timestamp]] = {}
    failed_by_src_ip: dict[str, list[pd.Timestamp]] = {}
    login_by_user: dict[str, list[pd.Timestamp]] = {}
    sequence_rows = []

    for _, row in logs.iterrows():
        timestamp = row["timestamp"]
        user = row["user"]
        src_ip = row["src_ip"]
        event_type = row["event_type"]

        user_failures = _count_prior_events(failed_by_user.get(user, []), timestamp, minutes=5)
        src_failures = _count_prior_events(failed_by_src_ip.get(src_ip, []), timestamp, minutes=5)
        prior_logins = _count_prior_events(login_by_user.get(user, []), timestamp, minutes=10)

        sequence_rows.append(
            {
                "prior_failed_logins_same_user_5m": user_failures,
                "prior_failed_logins_same_src_ip_5m": src_failures,
                "successful_login_after_failures_5m": int(event_type in {"login", "successful_login"} and user_failures > 0),
                "lateral_after_login_10m": int(event_type == "lateral_connection" and prior_logins > 0),
            }
        )

        if event_type == "failed_login":
            failed_by_user.setdefault(user, []).append(timestamp)
            failed_by_src_ip.setdefault(src_ip, []).append(timestamp)
        if event_type in {"login", "successful_login"}:
            login_by_user.setdefault(user, []).append(timestamp)

    sequence_df = pd.DataFrame(sequence_rows)
    return pd.concat([derived.reset_index(drop=True), sequence_df], axis=1)


def _count_prior_events(timestamps: list[pd.Timestamp], current_timestamp: pd.Timestamp, minutes: int) -> int:
    window_start = current_timestamp - pd.Timedelta(minutes=minutes)
    return sum(window_start <= timestamp < current_timestamp for timestamp in timestamps)


def _add_temporal_window_features(
    logs: pd.DataFrame,
    derived: pd.DataFrame,
    temporal_edges_path: str | Path | None,
) -> pd.DataFrame:
    if temporal_edges_path is None or not Path(temporal_edges_path).exists():
        for column in ["window_edge_count", "window_unique_sources", "window_unique_targets", "window_unique_edge_types"]:
            derived[column] = 0
        return derived

    temporal_edges = pd.read_csv(temporal_edges_path)
    required = {"source_log_id", "timestamp", "window_id", "source", "target", "edge_type"}
    if temporal_edges.empty or not required.issubset(temporal_edges.columns):
        for column in ["window_edge_count", "window_unique_sources", "window_unique_targets", "window_unique_edge_types"]:
            derived[column] = 0
        return derived

    temporal_edges["timestamp"] = pd.to_datetime(temporal_edges["timestamp"], errors="coerce")
    temporal_edges = temporal_edges.dropna(subset=["timestamp"]).copy()
    event_windows = temporal_edges.groupby("source_log_id")["window_id"].first().to_dict()

    window_rows = []
    for _, row in logs.iterrows():
        window_id = event_windows.get(row["source_log_id"])
        if window_id is None:
            window_rows.append(_empty_window_features())
            continue

        current_window = temporal_edges[
            (temporal_edges["window_id"] == window_id)
            & (temporal_edges["timestamp"] <= row["timestamp"])
        ]
        window_rows.append(
            {
                "window_edge_count": int(len(current_window)),
                "window_unique_sources": int(current_window["source"].nunique()),
                "window_unique_targets": int(current_window["target"].nunique()),
                "window_unique_edge_types": int(current_window["edge_type"].nunique()),
            }
        )

    window_df = pd.DataFrame(window_rows)
    return pd.concat([derived.reset_index(drop=True), window_df], axis=1)


def _empty_window_features() -> dict[str, int]:
    return {
        "window_edge_count": 0,
        "window_unique_sources": 0,
        "window_unique_targets": 0,
        "window_unique_edge_types": 0,
    }
