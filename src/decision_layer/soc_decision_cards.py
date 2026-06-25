from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROHIBITED_CLAIMS = "This decision card does not confirm attack, compromise, actor identity, campaign, or APT activity. This is analyst decision support only."


def generate_soc_decision_cards(routed_predictions: pd.DataFrame, output_dir: str | Path, limit: int = 25) -> list[dict[str, object]]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    frame = routed_predictions.sort_values(["analyst_review_required", "routed_probability"], ascending=[False, False]).head(limit)
    cards = [_card(row) for _, row in frame.iterrows()]
    (output_dir / "soc_decision_cards.json").write_text(json.dumps(cards, indent=2, default=str), encoding="utf-8")
    (output_dir / "soc_decision_cards.md").write_text(_markdown(cards), encoding="utf-8")
    return cards


def _card(row: pd.Series) -> dict[str, object]:
    return {
        "event_id": row.get("event_index"),
        "source_log_id": row.get("source_log_id"),
        "timestamp": row.get("timestamp"),
        "routed_risk_probability": float(row.get("routed_probability", 0.0)),
        "routed_label": int(row.get("routed_label", 0)),
        "confidence_level": row.get("confidence_level"),
        "selected_signal": row.get("selected_signal"),
        "model_agreement_summary": row.get("disagreement_reason"),
        "why_selected": row.get("route_reason"),
        "uncertainty_reasons": row.get("uncertainty_reasons"),
        "cold_start_status": _truthy(row.get("cold_start_event", False)),
        "identity_memorization_caution": "Review static-only confidence for possible identity artifact risk.",
        "recommended_analyst_checks": [
            "validate entity context",
            "inspect surrounding events",
            "check whether entity is new or known",
            "compare static and temporal model disagreement",
            "review raw logs",
            "do not treat as confirmed compromise without evidence",
        ],
        "prohibited_claims": PROHIBITED_CLAIMS,
    }


def _markdown(cards: list[dict[str, object]]) -> str:
    lines = ["# SOC Decision Cards", "", PROHIBITED_CLAIMS, ""]
    for card in cards:
        lines.extend(
            [
                f"## Event {card['event_id']}",
                "",
                f"- routed_probability: {card['routed_risk_probability']:.3f}",
                f"- routed_label: {card['routed_label']}",
                f"- confidence_level: {card['confidence_level']}",
                f"- selected_signal: {card['selected_signal']}",
                f"- model_agreement_summary: {card['model_agreement_summary']}",
                f"- why_selected: {card['why_selected']}",
                f"- uncertainty_reasons: {card['uncertainty_reasons']}",
                f"- prohibited_claims: {card['prohibited_claims']}",
                "",
            ]
        )
    return "\n".join(lines)


def _truthy(value) -> bool:
    if pd.isna(value):
        return False
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes"}
    return bool(value)
