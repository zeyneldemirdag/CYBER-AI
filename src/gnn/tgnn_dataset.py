from pathlib import Path

import numpy as np
import pandas as pd


NON_FEATURE_COLUMNS = {
    "source_log_id",
    "timestamp",
    "label",
    "attack_type",
    "binary_target",
}


class TemporalGraphEventDatasetBuilder:
    """Build event-level features with lightweight temporal node memory updates."""

    def __init__(self, memory_dim: int = 8, decay_minutes: float = 60.0):
        if memory_dim <= 0:
            raise ValueError("memory_dim must be positive")
        if decay_minutes <= 0:
            raise ValueError("decay_minutes must be positive")
        self.memory_dim = memory_dim
        self.decay_minutes = decay_minutes

    def build(
        self,
        clean_logs_path: str | Path,
        temporal_edges_path: str | Path,
        output_path: str | Path | None = None,
    ) -> pd.DataFrame:
        clean_logs = pd.read_csv(clean_logs_path)
        temporal_edges = pd.read_csv(temporal_edges_path)
        dataset = self.build_from_frames(clean_logs, temporal_edges)

        if output_path is not None:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            dataset.to_csv(output_path, index=False)

        return dataset

    def build_from_frames(self, clean_logs: pd.DataFrame, temporal_edges: pd.DataFrame) -> pd.DataFrame:
        clean_logs = clean_logs.copy()
        temporal_edges = temporal_edges.copy()
        clean_logs["timestamp"] = pd.to_datetime(clean_logs["timestamp"], errors="coerce")
        temporal_edges["timestamp"] = pd.to_datetime(temporal_edges["timestamp"], errors="coerce")
        if clean_logs["timestamp"].isna().any() or temporal_edges["timestamp"].isna().any():
            raise ValueError("TGNN dataset inputs contain invalid timestamps")

        clean_logs = clean_logs.sort_values(["timestamp", "source_log_id"]).reset_index(drop=True)
        temporal_edges = temporal_edges.sort_values(["timestamp", "source_log_id"]).reset_index(drop=True)
        edge_groups = {key: group for key, group in temporal_edges.groupby("source_log_id", sort=False)}
        all_nodes = sorted(set(temporal_edges["source"].astype(str)) | set(temporal_edges["target"].astype(str)))
        memory = {node_id: np.zeros(self.memory_dim, dtype=float) for node_id in all_nodes}
        last_seen: dict[str, pd.Timestamp] = {}

        rows = []
        previous_timestamp = None
        for event_index, log_row in clean_logs.iterrows():
            source_log_id = log_row["source_log_id"]
            event_edges = edge_groups.get(source_log_id, pd.DataFrame(columns=temporal_edges.columns))
            timestamp = log_row["timestamp"]

            nodes = sorted(set(event_edges.get("source", pd.Series(dtype=str)).astype(str)) | set(event_edges.get("target", pd.Series(dtype=str)).astype(str)))
            source_nodes = event_edges.get("source", pd.Series(dtype=str)).astype(str).tolist()
            target_nodes = event_edges.get("target", pd.Series(dtype=str)).astype(str).tolist()
            edge_types = event_edges.get("edge_type", pd.Series(dtype=str)).astype(str).tolist()
            window_ids = event_edges.get("window_id", pd.Series(dtype=str)).astype(str).tolist()

            source_memory = self._mean_memory(memory, source_nodes)
            target_memory = self._mean_memory(memory, target_nodes)
            event_memory = self._mean_memory(memory, nodes)
            recencies = [self._minutes_since(last_seen.get(node), timestamp) for node in nodes]
            time_delta = 0.0 if previous_timestamp is None else max((timestamp - previous_timestamp).total_seconds() / 60.0, 0.0)

            row = {
                "source_log_id": source_log_id,
                "timestamp": timestamp.isoformat(),
                "label": log_row["label"],
                "attack_type": log_row["attack_type"],
                "binary_target": 1 if str(log_row["label"]).lower() == "attack" else 0,
                "event_index": int(event_index),
                "edge_count": int(len(event_edges)),
                "unique_nodes": int(len(nodes)),
                "unique_edge_types": int(len(set(edge_types))),
                "unique_windows": int(len(set(window_ids))),
                "time_delta_minutes": float(time_delta),
                "mean_node_recency_minutes": float(np.mean(recencies)) if recencies else 0.0,
                "max_node_recency_minutes": float(np.max(recencies)) if recencies else 0.0,
                "memory_norm": float(np.linalg.norm(event_memory)),
                "source_memory_norm": float(np.linalg.norm(source_memory)),
                "target_memory_norm": float(np.linalg.norm(target_memory)),
                "source_target_memory_dot": float(np.dot(source_memory, target_memory)),
            }
            for idx, value in enumerate(event_memory):
                row[f"event_memory_{idx}"] = float(value)
            for idx, value in enumerate(source_memory):
                row[f"source_memory_{idx}"] = float(value)
            for idx, value in enumerate(target_memory):
                row[f"target_memory_{idx}"] = float(value)

            rows.append(row)
            self._update_memory(memory, last_seen, event_edges, timestamp)
            previous_timestamp = timestamp

        dataset = pd.DataFrame(rows)
        feature_columns = get_tgnn_feature_columns(dataset)
        dataset[feature_columns] = dataset[feature_columns].replace([np.inf, -np.inf], 0).fillna(0)
        return dataset

    def _mean_memory(self, memory: dict[str, np.ndarray], node_ids: list[str]) -> np.ndarray:
        existing = [memory[node_id] for node_id in node_ids if node_id in memory]
        if not existing:
            return np.zeros(self.memory_dim, dtype=float)
        return np.mean(existing, axis=0)

    def _update_memory(
        self,
        memory: dict[str, np.ndarray],
        last_seen: dict[str, pd.Timestamp],
        event_edges: pd.DataFrame,
        timestamp: pd.Timestamp,
    ) -> None:
        for _, edge in event_edges.iterrows():
            source = str(edge["source"])
            target = str(edge["target"])
            edge_type = str(edge["edge_type"])
            for node_id, direction in ((source, 1.0), (target, -1.0)):
                if node_id not in memory:
                    memory[node_id] = np.zeros(self.memory_dim, dtype=float)
                decay = self._decay_factor(last_seen.get(node_id), timestamp)
                message = self._edge_type_vector(edge_type) * direction
                memory[node_id] = np.tanh((memory[node_id] * decay) + (0.35 * message))
                last_seen[node_id] = timestamp

    def _edge_type_vector(self, edge_type: str) -> np.ndarray:
        seed = sum((index + 1) * ord(char) for index, char in enumerate(edge_type))
        values = [
            np.sin((seed + 17 * idx) / 19.0) + np.cos((seed + 31 * idx) / 23.0)
            for idx in range(self.memory_dim)
        ]
        vector = np.asarray(values, dtype=float)
        norm = np.linalg.norm(vector)
        if norm == 0:
            return vector
        return vector / norm

    def _minutes_since(self, previous_timestamp: pd.Timestamp | None, timestamp: pd.Timestamp) -> float:
        if previous_timestamp is None:
            return 0.0
        return max((timestamp - previous_timestamp).total_seconds() / 60.0, 0.0)

    def _decay_factor(self, previous_timestamp: pd.Timestamp | None, timestamp: pd.Timestamp) -> float:
        elapsed = self._minutes_since(previous_timestamp, timestamp)
        return float(np.exp(-elapsed / self.decay_minutes))


def build_tgnn_event_dataset(
    clean_logs_path: str | Path,
    temporal_edges_path: str | Path,
    output_path: str | Path | None = None,
    memory_dim: int = 8,
    decay_minutes: float = 60.0,
) -> pd.DataFrame:
    builder = TemporalGraphEventDatasetBuilder(memory_dim=memory_dim, decay_minutes=decay_minutes)
    return builder.build(clean_logs_path, temporal_edges_path, output_path=output_path)


def get_tgnn_feature_columns(df: pd.DataFrame) -> list[str]:
    return [
        column
        for column in df.columns
        if column not in NON_FEATURE_COLUMNS
        and pd.api.types.is_numeric_dtype(df[column])
    ]
