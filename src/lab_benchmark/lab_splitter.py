from __future__ import annotations

import pandas as pd


def create_lab_chronological_split(
    events_df: pd.DataFrame,
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15,
    group_by_scenario: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, object]]:
    if round(train_ratio + validation_ratio + test_ratio, 6) != 1.0:
        raise ValueError("split ratios must sum to 1")
    events = events_df.copy()
    events["timestamp"] = pd.to_datetime(events["timestamp"])
    events = events.sort_values(["timestamp", "scenario_id"]).reset_index(drop=True)
    if not group_by_scenario:
        train_end = int(len(events) * train_ratio)
        val_end = train_end + int(len(events) * validation_ratio)
        train, validation, test = events.iloc[:train_end].copy(), events.iloc[train_end:val_end].copy(), events.iloc[val_end:].copy()
    else:
        scenario_order = events.groupby("scenario_id")["timestamp"].min().sort_values().index.tolist()
        train_target = len(events) * train_ratio
        validation_target = len(events) * validation_ratio
        buckets = {"train": [], "validation": [], "test": []}
        counts = {"train": 0, "validation": 0, "test": 0}
        current = "train"
        for scenario_id in scenario_order:
            scenario_count = int((events["scenario_id"] == scenario_id).sum())
            if current == "train" and counts["train"] >= train_target:
                current = "validation"
            if current == "validation" and counts["validation"] >= validation_target:
                current = "test"
            buckets[current].append(scenario_id)
            counts[current] += scenario_count
        train = events[events["scenario_id"].isin(buckets["train"])].copy()
        validation = events[events["scenario_id"].isin(buckets["validation"])].copy()
        test = events[events["scenario_id"].isin(buckets["test"])].copy()
    for name, frame in [("train", train), ("validation", validation), ("test", test)]:
        frame.loc[:, "split"] = name
    summary = {
        "group_by_scenario": group_by_scenario,
        "rows_by_split": {"train": len(train), "validation": len(validation), "test": len(test)},
        "scenario_distribution_by_split": _distribution([train, validation, test], "scenario_type"),
        "label_distribution_by_split": _distribution([train, validation, test], "label"),
        "stage_hint_distribution_by_split": _distribution([train, validation, test], "stage_hint_for_evaluation_only"),
        "entity_overlap": _entity_overlap(train, validation, test),
        "scenario_id_overlap_count": _scenario_overlap(train, validation, test),
        "ratio_deviation": {
            "train": len(train) / max(1, len(events)) - train_ratio,
            "validation": len(validation) / max(1, len(events)) - validation_ratio,
            "test": len(test) / max(1, len(events)) - test_ratio,
        },
    }
    return train.reset_index(drop=True), validation.reset_index(drop=True), test.reset_index(drop=True), summary


def _distribution(frames: list[pd.DataFrame], column: str) -> dict[str, dict[str, int]]:
    names = ["train", "validation", "test"]
    return {name: frame[column].astype(str).value_counts().to_dict() if column in frame else {} for name, frame in zip(names, frames)}


def _scenario_overlap(train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame) -> int:
    sets = [set(frame["scenario_id"].astype(str)) for frame in [train, validation, test]]
    return len((sets[0] & sets[1]) | (sets[0] & sets[2]) | (sets[1] & sets[2]))


def _entity_overlap(train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame) -> dict[str, object]:
    result = {}
    for column in ["user", "host", "src_ip", "dst_ip", "process"]:
        sets = [set(frame[column].dropna().astype(str)) if column in frame else set() for frame in [train, validation, test]]
        result[column] = {
            "train_validation": len(sets[0] & sets[1]),
            "train_test": len(sets[0] & sets[2]),
            "validation_test": len(sets[1] & sets[2]),
            "interpretation": "Entity overlap may represent transductive temporal deployment and is not automatically fatal.",
        }
    return result
