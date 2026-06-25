from __future__ import annotations

import pandas as pd


def build_conflict_aware_microbatches(
    events_df: pd.DataFrame,
    max_batch_size: int = 256,
    node_columns: tuple[str, str] = ("src_node_index", "dst_node_index"),
) -> list[pd.DataFrame]:
    if max_batch_size <= 0:
        raise ValueError("max_batch_size must be positive")
    if events_df.empty:
        return []

    ordered = events_df.sort_values(["timestamp_numeric", "event_index"]).reset_index(drop=True)
    microbatches: list[pd.DataFrame] = []
    current_rows: list[pd.Series] = []
    current_nodes: set[int] = set()
    src_col, dst_col = node_columns

    for _, row in ordered.iterrows():
        row_nodes = {int(row[src_col]), int(row[dst_col])}
        has_conflict = bool(current_nodes.intersection(row_nodes))
        is_full = len(current_rows) >= max_batch_size
        if current_rows and (has_conflict or is_full):
            microbatches.append(pd.DataFrame(current_rows).reset_index(drop=True))
            current_rows = []
            current_nodes = set()
        current_rows.append(row)
        current_nodes.update(row_nodes)

    if current_rows:
        microbatches.append(pd.DataFrame(current_rows).reset_index(drop=True))
    return microbatches


def validate_microbatch_chronology(
    original_events_df: pd.DataFrame,
    microbatches: list[pd.DataFrame],
    node_columns: tuple[str, str] = ("src_node_index", "dst_node_index"),
) -> dict[str, object]:
    if original_events_df.empty and not microbatches:
        return {
            "total_events": 0,
            "total_microbatches": 0,
            "max_batch_size_observed": 0,
            "conflict_violation_count": 0,
            "chronological_order_preserved": True,
            "status": "pass",
        }

    original_order = original_events_df.sort_values(["timestamp_numeric", "event_index"])["event_index"].tolist()
    flattened = pd.concat(microbatches, ignore_index=True) if microbatches else pd.DataFrame()
    flattened_order = flattened["event_index"].tolist() if not flattened.empty else []
    src_col, dst_col = node_columns
    violations = 0
    for batch in microbatches:
        seen_nodes: set[int] = set()
        for _, row in batch.iterrows():
            nodes = {int(row[src_col]), int(row[dst_col])}
            if seen_nodes.intersection(nodes):
                violations += 1
            seen_nodes.update(nodes)

    chronological = original_order == flattened_order
    status = "pass" if chronological and violations == 0 else "fail"
    return {
        "total_events": int(len(original_events_df)),
        "total_microbatches": int(len(microbatches)),
        "max_batch_size_observed": int(max((len(batch) for batch in microbatches), default=0)),
        "conflict_violation_count": int(violations),
        "chronological_order_preserved": bool(chronological),
        "status": status,
    }
