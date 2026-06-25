from __future__ import annotations

import json

import pandas as pd

from .calibration import apply_calibration, fit_calibrators
from .model_agreement import compute_model_agreement
from .routing_rules import apply_routing_rule, confidence_level


KEY_COLUMNS = ["experiment_source", "sprint_id", "protocol", "scale", "seed", "event_index", "cold_start_strategy"]


def route_predictions(
    standardized_predictions_df: pd.DataFrame,
    calibration_config: dict,
    routing_config: dict,
) -> pd.DataFrame:
    if standardized_predictions_df.empty:
        return pd.DataFrame()
    calibration_dir = calibration_config.get("output_dir", "reports/decision_router/calibration")
    method = calibration_config.get("method", "none")
    calibrators = fit_calibrators(standardized_predictions_df, method, calibration_dir)
    calibrated = apply_calibration(standardized_predictions_df, calibrators)
    wide = _wide_predictions(calibrated)
    agreement = compute_model_agreement(wide, routing_config.get("threshold", 0.5))
    routed_rows = []
    for _, row in agreement.iterrows():
        rule = apply_routing_rule(row, routing_config.get("routing_mode", "operational"))
        weights = rule["model_weights"]
        routed_probability = _weighted_probability(row, weights)
        selected = rule["selected_signal"]
        if selected == "mlp":
            routed_probability = row.get("calibrated_mlp_probability", routed_probability)
        elif selected == "static_embedding":
            routed_probability = row.get("calibrated_static_probability", routed_probability)
        elif selected == "temporal_memory":
            routed_probability = row.get("calibrated_temporal_probability", routed_probability)
        if selected == "abstain_uncertain":
            routed_probability = row.get("mean_probability", routed_probability)
        routed_label = int(routed_probability >= routing_config.get("threshold", 0.5))
        level = confidence_level(pd.Series({**row.to_dict(), **rule}), routed_probability, bool(rule["analyst_review_required"]))
        uncertainty = _uncertainty_reasons(row, rule, level)
        routed_rows.append(
            {
                **row.to_dict(),
                "routed_probability": float(routed_probability),
                "routed_label": routed_label,
                "selected_signal": selected,
                "model_weights": json.dumps(weights),
                "confidence_level": level,
                "uncertainty_reasons": "; ".join(uncertainty),
                "route_reason": rule["route_reason"],
                "analyst_review_required": bool(rule["analyst_review_required"]) or level in {"low", "uncertain"},
                "evaluation_context": rule["evaluation_context"],
                "caution_note": rule["caution_reason"],
            }
        )
    return pd.DataFrame(routed_rows)


def _wide_predictions(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame["cold_start_strategy"] = frame["cold_start_strategy"].fillna("none")
    records = []
    for key, group in frame.groupby(KEY_COLUMNS, dropna=False):
        record = dict(zip(KEY_COLUMNS, key))
        first = group.iloc[0]
        for column in ["source_log_id", "timestamp", "true_label", "split", "scenario_type_for_evaluation_only", "telemetry_source", "event_type", "cold_start_event", "src_is_unseen", "dst_is_unseen"]:
            record[column] = first.get(column, pd.NA)
        for base_model, subset in group.groupby("base_model"):
            prob = float(subset["predicted_probability"].mean())
            calibrated = float(subset["calibrated_probability"].mean())
            if base_model == "mlp":
                record["mlp_probability"] = prob
                record["calibrated_mlp_probability"] = calibrated
            elif base_model == "static_embedding":
                record["static_embedding_probability"] = prob
                record["calibrated_static_probability"] = calibrated
            elif base_model == "temporal_memory":
                record["temporal_memory_probability"] = prob
                record["calibrated_temporal_probability"] = calibrated
        records.append(record)
    wide = pd.DataFrame(records)
    for column in ["mlp_probability", "static_embedding_probability", "temporal_memory_probability", "calibrated_mlp_probability", "calibrated_static_probability", "calibrated_temporal_probability"]:
        if column not in wide:
            wide[column] = 0.5
        wide[column] = wide[column].fillna(0.5).astype(float)
    return wide


def _weighted_probability(row: pd.Series, weights: dict[str, float]) -> float:
    return float(
        row.get("calibrated_mlp_probability", 0.5) * weights["mlp_weight"]
        + row.get("calibrated_static_probability", 0.5) * weights["static_embedding_weight"]
        + row.get("calibrated_temporal_probability", 0.5) * weights["temporal_memory_weight"]
    )


def _uncertainty_reasons(row: pd.Series, rule: dict[str, object], level: str) -> list[str]:
    reasons = []
    if row.get("disagreement_level") in {"medium", "high"}:
        reasons.append(f"model_disagreement={row.get('disagreement_level')}")
    if _truthy(row.get("cold_start_event", False)):
        reasons.append("cold_start_entity")
    if rule["selected_signal"] == "abstain_uncertain":
        reasons.append("router_abstained")
    if level in {"low", "uncertain"}:
        reasons.append("limited_confidence")
    if not reasons:
        reasons.append("no_major_uncertainty_flag")
    return reasons


def _truthy(value) -> bool:
    if pd.isna(value):
        return False
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes"}
    return bool(value)
