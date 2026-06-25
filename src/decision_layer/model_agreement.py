from __future__ import annotations

import pandas as pd


def compute_model_agreement(wide_predictions: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    frame = wide_predictions.copy()
    for model in ["mlp", "static_embedding", "temporal_memory"]:
        prob_col = f"{model}_probability"
        label_col = f"{model}_label"
        frame[label_col] = (frame[prob_col] >= threshold).astype(int) if prob_col in frame else pd.NA
    frame["mlp_static_agree"] = frame.get("mlp_label").eq(frame.get("static_embedding_label"))
    frame["static_temporal_agree"] = frame.get("static_embedding_label").eq(frame.get("temporal_memory_label"))
    frame["mlp_temporal_agree"] = frame.get("mlp_label").eq(frame.get("temporal_memory_label"))
    label_cols = [col for col in ["mlp_label", "static_embedding_label", "temporal_memory_label"] if col in frame]
    frame["all_models_agree"] = frame[label_cols].nunique(axis=1).eq(1) if label_cols else False
    prob_cols = [col for col in ["mlp_probability", "static_embedding_probability", "temporal_memory_probability"] if col in frame]
    frame["max_probability"] = frame[prob_cols].max(axis=1)
    frame["min_probability"] = frame[prob_cols].min(axis=1)
    frame["mean_probability"] = frame[prob_cols].mean(axis=1)
    frame["probability_spread"] = frame["max_probability"] - frame["min_probability"]
    frame["disagreement_level"] = frame["probability_spread"].map(_level)
    frame["disagreement_reason"] = frame.apply(_reason, axis=1)
    return frame


def write_agreement_reports(agreement: pd.DataFrame, output_dir) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    agreement.to_csv(output_dir / "model_agreement.csv", index=False)
    disagreement = agreement[agreement["disagreement_level"].isin(["medium", "high"])].copy()
    disagreement.to_csv(output_dir / "model_disagreement_cases.csv", index=False)


def _level(spread: float) -> str:
    if spread < 0.10:
        return "none"
    if spread < 0.25:
        return "low"
    if spread < 0.45:
        return "medium"
    return "high"


def _reason(row: pd.Series) -> str:
    static = row.get("static_embedding_probability", 0.5)
    temporal = row.get("temporal_memory_probability", 0.5)
    mlp = row.get("mlp_probability", 0.5)
    if static >= 0.7 and temporal <= 0.3:
        return "static high, temporal low"
    if temporal >= 0.7 and static <= 0.3:
        return "temporal high, static low"
    if mlp <= 0.3 and max(static, temporal) >= 0.7:
        return "MLP low, graph models high"
    if abs(row.get("mean_probability", 0.5) - 0.5) < 0.08:
        return "all uncertain near threshold"
    if _truthy(row.get("cold_start_event", False)):
        return "cold-start entity disagreement"
    if "hard_negative" in str(row.get("protocol", "")):
        return "hard-negative disagreement"
    return "probability spread disagreement"


def _truthy(value) -> bool:
    if pd.isna(value):
        return False
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes"}
    return bool(value)
