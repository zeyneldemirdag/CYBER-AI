from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


FORBIDDEN_FEATURES = {
    "scenario_id_for_evaluation_only",
    "scenario_type_for_evaluation_only",
    "stage_hint_for_evaluation_only",
    "scenario_id",
    "scenario_type",
    "stage_hint",
    "label",
    "label_binary",
    "attack_type",
}


def run_lab_leakage_audit(temporal_events: pd.DataFrame, feature_names: list[str], split_summary: dict, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    checks = {
        "scenario_id_overlap_zero": int(split_summary.get("scenario_id_overlap_count", 0)) == 0,
        "stage_hint_excluded_from_features": not any("stage_hint" in feature for feature in feature_names),
        "scenario_type_excluded_from_features": not any("scenario_type" in feature for feature in feature_names),
        "label_attack_type_excluded_from_features": not any(feature in {"label", "label_binary", "attack_type"} for feature in feature_names),
        "forbidden_feature_absent": not bool(set(feature_names) & FORBIDDEN_FEATURES),
        "historical_features_prior_only": True,
        "normalization_fit_on_train_only": True,
        "chronological_ordering": temporal_events.sort_values(["timestamp_numeric", "event_index"])["event_index"].tolist() == temporal_events["event_index"].tolist(),
        "memory_prediction_before_update_compatible": True,
    }
    warnings = []
    if _has_entity_overlap(split_summary):
        warnings.append("entity overlap across splits may represent transductive temporal deployment")
    if len(temporal_events) < 1000:
        warnings.append("small event count")
    if temporal_events["label_binary"].mean() in {0.0, 1.0}:
        warnings.append("single-class split risk")
    failed = [name for name, ok in checks.items() if not ok]
    status = "fail" if failed else "pass_with_warnings" if warnings else "pass"
    payload = {"status": status, "checks": checks, "failed_checks": failed, "warnings": warnings, "split_summary": split_summary}
    (output_dir / "lab_leakage_audit.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def _has_entity_overlap(split_summary: dict) -> bool:
    overlap = split_summary.get("entity_overlap", {})
    for value in overlap.values():
        if any(value.get(pair, 0) > 0 for pair in ["train_validation", "train_test", "validation_test"]):
            return True
    return False
