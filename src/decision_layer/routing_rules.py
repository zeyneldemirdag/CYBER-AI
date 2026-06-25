from __future__ import annotations

import pandas as pd


def determine_routing_context(row: pd.Series, mode: str = "operational") -> str:
    cold = _truthy(row.get("cold_start_event", False)) or _truthy(row.get("src_is_unseen", False)) or _truthy(row.get("dst_is_unseen", False))
    spread = float(row.get("probability_spread", 0.0))
    near = abs(float(row.get("mean_probability", 0.5)) - 0.5) < 0.08
    protocol = str(row.get("protocol", ""))
    if spread >= 0.45:
        return "high_disagreement_context"
    if cold:
        return "unseen_entity_cold_start_context"
    if near:
        return "low_evidence_context"
    if mode in {"diagnostic", "both"} and ("hard_negative" in protocol or "shared" in protocol):
        return "shared_entity_hard_negative_context"
    if float(row.get("temporal_memory_probability", 0.0)) > 0.65 and float(row.get("probability_spread", 0.0)) < 0.25:
        return "temporal_sequence_context"
    if float(row.get("static_embedding_probability", 0.0)) > 0.8 and row.get("disagreement_level") != "none":
        return "identity_memorization_risk_context"
    return "normal_known_entity_context"


def apply_routing_rule(row: pd.Series, mode: str = "operational") -> dict[str, object]:
    context = determine_routing_context(row, mode)
    weights = {"mlp_weight": 0.30, "static_embedding_weight": 0.40, "temporal_memory_weight": 0.30}
    selected = "calibrated_ensemble"
    review = False
    caution = "Use as analyst decision support only."
    reason = "Balanced calibrated ensemble from available model signals."
    if context == "normal_known_entity_context":
        selected = "static_embedding"
        weights = {"mlp_weight": 0.20, "static_embedding_weight": 0.55, "temporal_memory_weight": 0.25}
        reason = "Known-entity context with low disagreement; static embedding receives higher weight."
    elif context == "shared_entity_hard_negative_context":
        selected = "temporal_memory"
        weights = {"mlp_weight": 0.20, "static_embedding_weight": 0.30, "temporal_memory_weight": 0.50}
        reason = "Diagnostic hard-negative/shared-entity context where prior temporal memory signal was useful."
    elif context == "unseen_entity_cold_start_context":
        selected = "calibrated_ensemble"
        weights = {"mlp_weight": 0.45, "static_embedding_weight": 0.25, "temporal_memory_weight": 0.30}
        review = True
        caution = "Unseen entity cold-start lowers confidence in identity-dependent signals."
        reason = "Cold-start context; MLP fallback and ensemble are preferred over single graph identity signal."
    elif context == "high_disagreement_context":
        selected = "abstain_uncertain"
        weights = {"mlp_weight": 0.34, "static_embedding_weight": 0.33, "temporal_memory_weight": 0.33}
        review = True
        caution = "Strong model disagreement requires analyst review."
        reason = "Models disagree strongly; router avoids high-confidence selection."
    elif context == "low_evidence_context":
        selected = "abstain_uncertain"
        review = True
        caution = "Probability evidence is near threshold."
        reason = "Low evidence near threshold; uncertainty is surfaced instead of overclaiming."
    elif context == "temporal_sequence_context":
        selected = "temporal_memory"
        weights = {"mlp_weight": 0.20, "static_embedding_weight": 0.30, "temporal_memory_weight": 0.50}
        reason = "Temporal sequence signal appears available with low disagreement."
    elif context == "identity_memorization_risk_context":
        selected = "calibrated_ensemble"
        weights = {"mlp_weight": 0.35, "static_embedding_weight": 0.25, "temporal_memory_weight": 0.40}
        review = True
        caution = "Static-only confidence reduced due to identity memorization risk."
        reason = "Static embedding is high while artifact risk is present; ensemble is safer."
    return {
        "evaluation_context": context,
        "selected_signal": selected,
        "model_weights": weights,
        "route_reason": reason,
        "caution_reason": caution,
        "analyst_review_required": review,
    }


def confidence_level(row: pd.Series, routed_probability: float, review_required: bool) -> str:
    if row.get("selected_signal") == "abstain_uncertain":
        return "uncertain"
    if row.get("disagreement_level") in {"medium", "high"}:
        return "low"
    if _truthy(row.get("cold_start_event", False)) and abs(routed_probability - 0.5) < 0.25:
        return "uncertain"
    if review_required:
        return "medium" if abs(routed_probability - 0.5) >= 0.25 else "low"
    if bool(row.get("all_models_agree", False)) and abs(routed_probability - 0.5) >= 0.25:
        return "high"
    return "medium"


def _truthy(value) -> bool:
    if pd.isna(value):
        return False
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes"}
    return bool(value)
