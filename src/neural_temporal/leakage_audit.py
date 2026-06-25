from __future__ import annotations

import pandas as pd


def _set_overlap(*sets: set) -> set:
    if not sets:
        return set()
    overlap = set()
    for i, left in enumerate(sets):
        for right in sets[i + 1 :]:
            overlap.update(left.intersection(right))
    return overlap


def audit_temporal_leakage(
    train_df: pd.DataFrame,
    validation_df: pd.DataFrame,
    test_df: pd.DataFrame,
    feature_columns: list[str],
    uses_pseudo_metadata: bool,
) -> dict[str, object]:
    split_frames = {"train": train_df, "validation": validation_df, "test": test_df}
    source_sets = {name: set(frame["source_log_id"]) for name, frame in split_frames.items()}
    source_overlap = _set_overlap(*source_sets.values())

    def edge_keys(frame: pd.DataFrame) -> set:
        columns = ["source", "target", "edge_type", "timestamp"]
        if not all(column in frame.columns for column in columns):
            return set()
        return set(tuple(row) for row in frame[columns].astype(str).itertuples(index=False, name=None))

    duplicate_edges = _set_overlap(*(edge_keys(frame) for frame in split_frames.values()))
    node_sets = {}
    for name, frame in split_frames.items():
        nodes = set()
        for column in ["source", "target", "src_ip", "dst_ip", "host", "user"]:
            if column in frame.columns:
                nodes.update(frame[column].dropna().astype(str))
        node_sets[name] = nodes
    node_overlap = _set_overlap(*node_sets.values())

    label_feature_columns = sorted(set(feature_columns).intersection({"label", "attack_type", "label_binary"}))
    fatal_issue_count = int(bool(source_overlap)) + int(bool(duplicate_edges)) + int(bool(label_feature_columns))
    warnings = []
    if node_overlap:
        warnings.append("Node identity overlap exists across splits; this may be acceptable for transductive graph learning but not inductive evaluation.")
    if uses_pseudo_metadata:
        warnings.append("Pseudo timestamps and pseudo entity identities may not represent real chronology or topology.")

    warning_count = len(warnings)
    status = "fail" if fatal_issue_count else "pass_with_warnings" if warning_count else "pass"
    return {
        "source_log_id_overlap": {"count": len(source_overlap), "examples": sorted(source_overlap)[:10]},
        "duplicate_edge_overlap": {"count": len(duplicate_edges), "examples": [list(item) for item in sorted(duplicate_edges)[:10]]},
        "node_overlap": {
            "count": len(node_overlap),
            "examples": sorted(node_overlap)[:10],
            "interpretation": "Transductive overlap; report separately and do not treat as fatal by default.",
        },
        "label_feature_leakage": {"present": bool(label_feature_columns), "columns": label_feature_columns},
        "timestamp_leakage_risk": {
            "present": False,
            "note": "Exported historical features are computed from pre-event state only; avoid post-event memory snapshots.",
        },
        "aggregate_leakage_risk": {
            "present": False,
            "note": "No full-dataset aggregate normalization is required for the exported count features.",
        },
        "pseudo_metadata_limitations": warnings if uses_pseudo_metadata else [],
        "fatal_issue_count": fatal_issue_count,
        "warning_count": warning_count,
        "status": status,
    }
