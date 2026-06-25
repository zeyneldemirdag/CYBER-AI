from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

try:
    import torch
except ImportError:  # pragma: no cover
    torch = None

from .feature_based_initialization import build_initialization_features
from .type_aware_memory import create_type_aware_initial_memory, infer_node_type


COLD_START_COLUMNS = [
    "src_is_unseen",
    "dst_is_unseen",
    "src_cold_start_type",
    "dst_cold_start_type",
    "src_node_type",
    "dst_node_type",
    "cold_start_event",
    "cold_start_strategy",
]


@dataclass(frozen=True)
class ColdStartConfig:
    memory_dim: int = 16
    seed: int = 42
    rare_threshold: int = 1


def identify_unseen_entities(train_df: pd.DataFrame, validation_df: pd.DataFrame, test_df: pd.DataFrame) -> dict[str, object]:
    train_entities = _entities(train_df)
    validation_entities = _entities(validation_df)
    test_entities = _entities(test_df)
    unseen_validation = validation_entities - train_entities
    unseen_test = test_entities - train_entities
    return {
        "train_entities": train_entities,
        "validation_unseen_entities": unseen_validation,
        "test_unseen_entities": unseen_test,
        "validation_unseen_count": len(unseen_validation),
        "test_unseen_count": len(unseen_test),
    }


def assign_cold_start_status(events_df: pd.DataFrame, train_entities: set[str]) -> pd.DataFrame:
    frame = events_df.copy()
    src_values = _node_series(frame, "src")
    dst_values = _node_series(frame, "dst")
    frame["src_is_unseen"] = ~src_values.isin(train_entities)
    frame["dst_is_unseen"] = ~dst_values.isin(train_entities)
    frame["src_node_type"] = src_values.map(infer_node_type)
    frame["dst_node_type"] = dst_values.map(infer_node_type)
    frame["src_cold_start_type"] = np.where(frame["src_is_unseen"], "unseen", "seen")
    frame["dst_cold_start_type"] = np.where(frame["dst_is_unseen"], "unseen", "seen")
    frame["cold_start_event"] = frame["src_is_unseen"] | frame["dst_is_unseen"]
    frame["cold_start_strategy"] = "unassigned"
    return frame


def initialize_node_memory(strategy: str, node_metadata: pd.DataFrame | dict, config: ColdStartConfig | dict | None = None):
    cfg = _config(config)
    strategy = _normalize_strategy(strategy)
    metadata = pd.DataFrame(node_metadata) if isinstance(node_metadata, dict) else node_metadata.copy()
    num_nodes = int(len(metadata)) if len(metadata) else int(getattr(cfg, "num_nodes", 1))
    rng = np.random.default_rng(cfg.seed)
    if strategy == "zero_memory":
        memory = np.zeros((num_nodes, cfg.memory_dim), dtype=np.float32)
    elif strategy == "learned_unknown_memory":
        vector = rng.normal(0.0, 0.05, size=cfg.memory_dim).astype(np.float32)
        memory = np.tile(vector, (num_nodes, 1))
    elif strategy == "type_aware_memory":
        if "node_index" not in metadata.columns:
            metadata["node_index"] = range(len(metadata))
        if "node_type" not in metadata.columns:
            metadata["node_type"] = metadata.get("node_id", pd.Series(["unknown"] * num_nodes)).map(infer_node_type)
        return create_type_aware_initial_memory(num_nodes, metadata, cfg.memory_dim, cfg.seed)
    elif strategy == "feature_based_memory":
        base = rng.normal(0.0, 0.03, size=(num_nodes, cfg.memory_dim)).astype(np.float32)
        memory = base
    elif strategy == "hybrid_type_feature_memory":
        typed = initialize_node_memory("type_aware_memory", metadata, cfg)
        typed_np = typed.detach().cpu().numpy() if torch is not None and hasattr(typed, "detach") else np.asarray(typed)
        feature = initialize_node_memory("feature_based_memory", metadata, cfg)
        memory = (typed_np + np.asarray(feature)) / 2.0
    elif strategy == "rare_node_bucket":
        vector = rng.normal(0.0, 0.02, size=cfg.memory_dim).astype(np.float32)
        memory = np.tile(vector, (num_nodes, 1))
    else:
        raise ValueError(f"Unsupported cold-start strategy: {strategy}")
    if torch is not None:
        return torch.tensor(memory, dtype=torch.float32)
    return memory


def apply_cold_start_strategy(events_df: pd.DataFrame, strategy: str, config: ColdStartConfig | dict | None = None) -> tuple[pd.DataFrame, dict]:
    cfg = _config(config)
    normalized_strategy = _normalize_strategy(strategy)
    frame = events_df.copy()
    if "split" in frame.columns:
        train = frame[frame["split"] == "train"]
    else:
        train = frame.iloc[: max(1, int(len(frame) * 0.7))]
    entities = _entities(train)
    frame = assign_cold_start_status(frame, entities)
    frame["cold_start_strategy"] = strategy
    node_values = sorted(_entities(frame))
    metadata = pd.DataFrame({"node_id": node_values, "node_index": range(len(node_values))})
    metadata["node_type"] = metadata["node_id"].map(infer_node_type)
    memory = initialize_node_memory(normalized_strategy, metadata, cfg)
    summary = {
        "strategy": strategy,
        "normalized_strategy": normalized_strategy,
        "train_entity_count": len(entities),
        "unseen_event_count": int(frame["cold_start_event"].sum()),
        "node_count": len(metadata),
        "memory_shape": list(memory.shape),
        "labels_used_for_initialization": False,
        "future_events_used_for_initialization": False,
    }
    return frame, summary


def _entities(frame: pd.DataFrame) -> set[str]:
    if frame.empty:
        return set()
    return set(_node_series(frame, "src").astype(str)) | set(_node_series(frame, "dst").astype(str))


def _node_series(frame: pd.DataFrame, role: str) -> pd.Series:
    index_col = f"{role}_node_index"
    ip_col = "src_ip" if role == "src" else "dst_ip"
    if index_col in frame.columns:
        return frame[index_col].map(lambda value: f"node:{int(value)}" if pd.notna(value) else "node:unknown").astype(str)
    if ip_col in frame.columns:
        return frame[ip_col].fillna("unknown").astype(str)
    return pd.Series(["unknown"] * len(frame), index=frame.index)


def _config(config: ColdStartConfig | dict | None) -> ColdStartConfig:
    if config is None:
        return ColdStartConfig()
    if isinstance(config, ColdStartConfig):
        return config
    return ColdStartConfig(**{key: value for key, value in config.items() if key in ColdStartConfig.__dataclass_fields__})


def _normalize_strategy(strategy: str) -> str:
    aliases = {
        "learned_unknown": "learned_unknown_memory",
        "type_aware": "type_aware_memory",
        "feature_init": "feature_based_memory",
        "hybrid": "hybrid_type_feature_memory",
    }
    return aliases.get(strategy, strategy)
