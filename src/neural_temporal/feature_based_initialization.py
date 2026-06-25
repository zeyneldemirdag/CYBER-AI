from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import torch
    from torch import nn
except ImportError:  # pragma: no cover
    torch = None
    nn = object


FORBIDDEN_FEATURE_COLUMNS = {
    "label",
    "attack_type",
    "label_binary",
    "scenario_id",
    "scenario_type",
    "difficulty_level",
    "hard_negative_family",
    "stage_hint",
    "stage_hint_for_evaluation_only",
    "explanation",
    "explanation_for_evaluation_only",
}


def build_initialization_features(
    events_df: pd.DataFrame,
    node_type_table: pd.DataFrame,
    feature_schema: dict | None = None,
) -> tuple[pd.DataFrame, list[str]]:
    frame = events_df.copy()
    for column in FORBIDDEN_FEATURE_COLUMNS:
        if column in frame.columns:
            frame = frame.drop(columns=[column])
    features = pd.DataFrame(index=frame.index)
    for column in ["telemetry_source", "event_type", "edge_type"]:
        if column in frame.columns:
            dummies = pd.get_dummies(frame[column].fillna("unknown").astype(str), prefix=column)
            features = pd.concat([features, dummies], axis=1)
    node_type_lookup = {}
    if {"node_index", "node_type"}.issubset(node_type_table.columns):
        node_type_lookup = dict(zip(node_type_table["node_index"], node_type_table["node_type"]))
    src_type = frame.get("src_node_index", pd.Series(["unknown"] * len(frame))).map(node_type_lookup).fillna("Unknown")
    dst_type = frame.get("dst_node_index", pd.Series(["unknown"] * len(frame))).map(node_type_lookup).fillna("Unknown")
    features = pd.concat([features, pd.get_dummies(src_type, prefix="src_node_type")], axis=1)
    features = pd.concat([features, pd.get_dummies(dst_type, prefix="dst_node_type")], axis=1)
    if "timestamp" in frame.columns:
        timestamp = pd.to_datetime(frame["timestamp"], errors="coerce")
    elif "timestamp_numeric" in frame.columns:
        timestamp = pd.to_datetime(frame["timestamp_numeric"], unit="s", errors="coerce")
    else:
        timestamp = pd.Series(pd.NaT, index=frame.index)
    hour = timestamp.dt.hour.fillna(0).astype(float)
    features["first_seen_hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    features["first_seen_hour_cos"] = np.cos(2 * np.pi * hour / 24.0)
    features["appears_as_source"] = 1.0
    features["appears_as_destination"] = 1.0
    features = features.replace([np.inf, -np.inf], 0).fillna(0).astype(float)
    if feature_schema and "feature_names" in feature_schema:
        for name in feature_schema["feature_names"]:
            if name not in features.columns:
                features[name] = 0.0
        features = features[feature_schema["feature_names"]]
    feature_names = list(features.columns)
    _assert_no_forbidden_features(feature_names)
    return features, feature_names


def save_initialization_feature_schema(path: str | Path, feature_names: list[str]) -> dict[str, object]:
    schema = {
        "feature_names": feature_names,
        "forbidden_columns_excluded": sorted(FORBIDDEN_FEATURE_COLUMNS),
        "label_excluded_from_features": True,
        "future_events_excluded": True,
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema, indent=2), encoding="utf-8")
    return schema


class FeatureBasedMemoryInitializer(nn.Module if torch is not None else object):
    def __init__(self, input_dim: int, memory_dim: int, seed: int = 42) -> None:
        if torch is None:
            self.input_dim = input_dim
            self.memory_dim = memory_dim
            self.seed = seed
            return
        super().__init__()
        torch.manual_seed(seed)
        self.projection = nn.Linear(input_dim, memory_dim)

    def forward(self, features):  # type: ignore[override]
        if torch is None:
            rng = np.random.default_rng(self.seed)
            weights = rng.normal(0.0, 0.05, size=(self.input_dim, self.memory_dim))
            return np.asarray(features, dtype=np.float32) @ weights
        return torch.tanh(self.projection(features.float()))


def _assert_no_forbidden_features(feature_names: list[str]) -> None:
    lowered = {name.lower() for name in feature_names}
    for forbidden in FORBIDDEN_FEATURE_COLUMNS:
        if forbidden.lower() in lowered or any(forbidden.lower() in name for name in lowered):
            raise ValueError(f"Forbidden feature leaked into initialization schema: {forbidden}")
