from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


INDUCTIVE_PROTOCOLS = {
    "unseen_ip_test": {
        "entity_column": "src_ip",
        "description": "Test split contains source IP identities not present in training.",
        "expected_difficulty": "hard",
        "evaluation_focus": "IP cold-start temporal generalization",
    },
    "unseen_user_test": {
        "entity_column": "user",
        "description": "Test split contains user identities not present in training.",
        "expected_difficulty": "hard",
        "evaluation_focus": "user cold-start temporal generalization",
    },
    "unseen_host_test": {
        "entity_column": "host",
        "description": "Test split contains host identities not present in training.",
        "expected_difficulty": "hard",
        "evaluation_focus": "host cold-start temporal generalization",
    },
    "unseen_process_test": {
        "entity_column": "process",
        "description": "Test split contains process names not present in training.",
        "expected_difficulty": "hard",
        "evaluation_focus": "process cold-start temporal generalization",
    },
    "mixed_unseen_entity_test": {
        "entity_column": "mixed",
        "description": "Test split contains a mixture of unseen IP, user, host, and process identities.",
        "expected_difficulty": "hardest",
        "evaluation_focus": "mixed cold-start behavior",
    },
    "shared_plus_unseen_hard_negative": {
        "entity_column": "mixed",
        "description": "Shared train/test entities are preserved while a subset of test events receives unseen identities.",
        "expected_difficulty": "hardest",
        "evaluation_focus": "hard-negative discrimination with partial cold-start pressure",
    },
    "cold_start_first_k_events": {
        "entity_column": "mixed",
        "description": "Evaluates first K events after unseen entity appearance.",
        "expected_difficulty": "diagnostic",
        "evaluation_focus": "first-k recovery curve",
    },
}


@dataclass(frozen=True)
class InductiveSplit:
    events: pd.DataFrame
    protocol: dict[str, str]
    train_entities: set[str]
    test_unseen_entities: set[str]


def get_inductive_protocol(name: str) -> dict[str, str]:
    if name not in INDUCTIVE_PROTOCOLS:
        raise ValueError(f"Unsupported inductive protocol: {name}")
    return {"name": name, **INDUCTIVE_PROTOCOLS[name]}


def list_inductive_protocols() -> list[str]:
    return list(INDUCTIVE_PROTOCOLS)


def apply_inductive_protocol(events_df: pd.DataFrame, protocol_name: str) -> InductiveSplit:
    protocol = get_inductive_protocol(protocol_name)
    frame = events_df.copy().sort_values("timestamp").reset_index(drop=True)
    if "process" not in frame.columns:
        frame["process"] = frame.get("event_type", "unknown_process").astype(str).map(lambda value: f"process_{value}")
    train_cut = int(len(frame) * 0.70)
    validation_cut = int(len(frame) * 0.85)
    frame["split"] = "train"
    frame.loc[train_cut:validation_cut - 1, "split"] = "validation"
    frame.loc[validation_cut:, "split"] = "test"
    test_mask = frame["split"] == "test"
    if protocol_name == "shared_plus_unseen_hard_negative":
        test_indices = frame[test_mask].index[::2]
    else:
        test_indices = frame[test_mask].index
    for column in _columns_for_protocol(protocol["entity_column"]):
        if column in frame.columns:
            frame.loc[test_indices, column] = frame.loc[test_indices, column].astype(str).map(lambda value: f"unseen_{column}_{value}")
    train_entities = collect_entities(frame[frame["split"] == "train"])
    test_entities = collect_entities(frame[frame["split"] == "test"])
    return InductiveSplit(
        events=frame,
        protocol=protocol,
        train_entities=train_entities,
        test_unseen_entities=test_entities - train_entities,
    )


def collect_entities(frame: pd.DataFrame) -> set[str]:
    columns = [column for column in ["src_ip", "dst_ip", "user", "host", "process"] if column in frame.columns]
    entities: set[str] = set()
    for column in columns:
        entities.update(frame[column].dropna().astype(str).tolist())
    return entities


def first_k_event_positions(events_df: pd.DataFrame, entity_columns: list[str] | None = None) -> pd.Series:
    entity_columns = entity_columns or [column for column in ["src_ip", "dst_ip", "user", "host", "process"] if column in events_df.columns]
    seen: dict[str, int] = {}
    positions = []
    for _, row in events_df.sort_values("timestamp").iterrows():
        candidates = [str(row[column]) for column in entity_columns if pd.notna(row.get(column))]
        current = min([seen.get(candidate, 0) + 1 for candidate in candidates] or [1])
        positions.append(current)
        for candidate in candidates:
            seen[candidate] = seen.get(candidate, 0) + 1
    return pd.Series(positions, index=events_df.sort_values("timestamp").index).reindex(events_df.index).fillna(1).astype(int)


def _columns_for_protocol(entity_column: str) -> list[str]:
    if entity_column == "mixed":
        return ["src_ip", "user", "host", "process"]
    return [entity_column]
