from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class TemporalDatasetBundle:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame
    feature_names: list[str]
    target_name: str
    normalization_statistics: dict[str, dict[str, float]]
    node_count: int
    edge_type_count: int


def _load_split(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path).sort_values(["timestamp_numeric", "event_index"]).reset_index(drop=True)
    return frame.replace([np.inf, -np.inf], np.nan).fillna(0)


def _fit_normalization(train: pd.DataFrame, feature_names: list[str]) -> dict[str, dict[str, float]]:
    stats = {}
    for feature in feature_names:
        mean = float(train[feature].mean())
        std = float(train[feature].std(ddof=0))
        stats[feature] = {"mean": mean, "std": std if std > 1e-9 else 1.0}
    return stats


def _apply_normalization(frame: pd.DataFrame, feature_names: list[str], stats: dict[str, dict[str, float]]) -> pd.DataFrame:
    normalized = frame.copy()
    for feature in feature_names:
        normalized[feature] = (normalized[feature] - stats[feature]["mean"]) / stats[feature]["std"]
    return normalized


def load_experiment_dataset(dataset_dir: str | Path, save_stats: bool = True) -> TemporalDatasetBundle:
    dataset_dir = Path(dataset_dir)
    schema = json.loads((dataset_dir / "feature_schema.json").read_text(encoding="utf-8"))
    feature_names = list(schema["feature_names"])
    if not schema.get("label_excluded_from_features", False):
        raise ValueError("feature_schema must mark labels as excluded from features")
    if any(name in {"label", "attack_type", "label_binary"} for name in feature_names):
        raise ValueError("label-like columns cannot be used as input features")

    train_raw = _load_split(dataset_dir / "train_events.csv")
    validation_raw = _load_split(dataset_dir / "validation_events.csv")
    test_raw = _load_split(dataset_dir / "test_events.csv")
    stats = _fit_normalization(train_raw, feature_names)
    train = _apply_normalization(train_raw, feature_names, stats)
    validation = _apply_normalization(validation_raw, feature_names, stats)
    test = _apply_normalization(test_raw, feature_names, stats)
    if save_stats:
        (dataset_dir / "normalization_statistics.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    node_count = len(pd.read_csv(dataset_dir / "node_index.csv"))
    edge_type_count = len(pd.read_csv(dataset_dir / "edge_type_index.csv"))
    return TemporalDatasetBundle(
        train=train,
        validation=validation,
        test=test,
        feature_names=feature_names,
        target_name="label_binary",
        normalization_statistics=stats,
        node_count=node_count,
        edge_type_count=edge_type_count,
    )


def limit_frame(frame: pd.DataFrame, max_rows: int | None) -> pd.DataFrame:
    if max_rows is None or max_rows <= 0:
        return frame
    return frame.iloc[:max_rows].copy()
