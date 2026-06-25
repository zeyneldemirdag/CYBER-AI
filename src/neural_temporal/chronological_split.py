from __future__ import annotations

from pathlib import Path

import pandas as pd


def prepare_temporal_event_table(clean_logs_path: str | Path, temporal_edges_path: str | Path) -> pd.DataFrame:
    clean = pd.read_csv(clean_logs_path)
    temporal_edges = pd.read_csv(temporal_edges_path)
    clean["timestamp"] = pd.to_datetime(clean["timestamp"], errors="raise")
    temporal_edges["timestamp"] = pd.to_datetime(temporal_edges["timestamp"], errors="raise")

    edge_group = (
        temporal_edges.sort_values(["timestamp", "source_log_id", "source", "target"])
        .groupby("source_log_id", as_index=False)
        .first()[["source_log_id", "source", "target", "edge_type", "window_id"]]
    )
    events = clean.merge(edge_group, on="source_log_id", how="left")
    events["edge_id"] = [f"edge_event:{idx + 1:08d}" for idx in range(len(events))]
    events = events.sort_values(["timestamp", "source_log_id", "edge_id"]).reset_index(drop=True)
    events["event_index"] = range(len(events))
    return events


def _dist(df: pd.DataFrame, column: str) -> dict[str, int]:
    return df[column].value_counts().to_dict() if column in df.columns else {}


def create_chronological_split(
    events_df: pd.DataFrame,
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    if round(train_ratio + validation_ratio + test_ratio, 6) != 1.0:
        raise ValueError("train_ratio, validation_ratio, and test_ratio must sum to 1.0")

    events = events_df.copy().sort_values(["timestamp", "source_log_id", "edge_id"]).reset_index(drop=True)
    total = len(events)
    train_end = int(total * train_ratio)
    validation_end = train_end + int(total * validation_ratio)

    train = events.iloc[:train_end].copy()
    validation = events.iloc[train_end:validation_end].copy()
    test = events.iloc[validation_end:].copy()
    train["split"] = "train"
    validation["split"] = "validation"
    test["split"] = "test"

    split_map = {"train": train, "validation": validation, "test": test}
    overlaps = 0
    seen: dict[str, str] = {}
    for split_name, frame in split_map.items():
        for source_log_id in frame["source_log_id"].unique():
            if source_log_id in seen and seen[source_log_id] != split_name:
                overlaps += 1
            seen[source_log_id] = split_name

    chronological_order_valid = True
    if not train.empty and not validation.empty:
        chronological_order_valid &= train["timestamp"].max() <= validation["timestamp"].min()
    if not validation.empty and not test.empty:
        chronological_order_valid &= validation["timestamp"].max() <= test["timestamp"].min()

    def bounds(frame: pd.DataFrame) -> tuple[str | None, str | None]:
        if frame.empty:
            return None, None
        return str(frame["timestamp"].min()), str(frame["timestamp"].max())

    train_start, train_end_ts = bounds(train)
    validation_start, validation_end_ts = bounds(validation)
    test_start, test_end_ts = bounds(test)
    summary = {
        "total_events": total,
        "train_count": len(train),
        "validation_count": len(validation),
        "test_count": len(test),
        "train_start": train_start,
        "train_end": train_end_ts,
        "validation_start": validation_start,
        "validation_end": validation_end_ts,
        "test_start": test_start,
        "test_end": test_end_ts,
        "label_distribution_by_split": {name: _dist(frame, "label") for name, frame in split_map.items()},
        "attack_type_distribution_by_split": {name: _dist(frame, "attack_type") for name, frame in split_map.items()},
        "unique_source_log_ids_by_split": {name: int(frame["source_log_id"].nunique()) for name, frame in split_map.items()},
        "chronological_order_valid": bool(chronological_order_valid),
        "source_log_id_overlap_count": overlaps,
        "warnings": [] if chronological_order_valid and overlaps == 0 else ["Review split boundary ordering or source_log_id overlap."],
    }
    return train, validation, test, summary
