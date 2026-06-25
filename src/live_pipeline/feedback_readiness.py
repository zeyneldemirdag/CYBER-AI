from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EVALUATION_SUMMARY = PROJECT_ROOT / "reports" / "feedback_evaluation" / "feedback_evaluation_summary.json"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "reports" / "feedback_evaluation" / "feedback_readiness_summary.json"
MIN_REVIEWED_EVENTS = 20


def _rate(summary: dict[str, Any], key: str) -> float:
    try:
        return float(summary.get(key, 0.0))
    except (TypeError, ValueError):
        return 0.0


def build_feedback_readiness(summary: dict[str, Any], min_reviewed_events: int = MIN_REVIEWED_EVENTS) -> dict[str, Any]:
    feedback_count = int(summary.get("feedback_count", 0) or 0)
    false_positive_rate = _rate(summary, "false_positive_rate")
    useful_signal_rate = _rate(summary, "useful_signal_rate")
    needs_more_evidence_rate = _rate(summary, "needs_more_evidence_rate")

    if feedback_count == 0:
        readiness_status = "needs_feedback"
        readiness_level = "collect_feedback"
        decision = "Collect analyst feedback before changing thresholds."
        rationale = "No reviewed events are available, so false-positive and usefulness behavior cannot be measured."
    elif feedback_count < min_reviewed_events:
        readiness_status = "insufficient_feedback_volume"
        readiness_level = "continue_review"
        decision = "Continue collecting feedback before tuning thresholds."
        rationale = f"{feedback_count} reviewed events are available; at least {min_reviewed_events} are recommended before tuning."
    elif needs_more_evidence_rate >= 0.3:
        readiness_status = "evidence_gap_before_tuning"
        readiness_level = "improve_evidence"
        decision = "Improve evidence cards before threshold tuning."
        rationale = "A high share of reviewed events still needs more evidence."
    else:
        readiness_status = "candidate_for_cautious_tuning_review"
        readiness_level = "review_tuning_candidates"
        decision = "Review cautious threshold tuning candidates with an analyst."
        rationale = "Feedback volume is sufficient for a human-reviewed tuning discussion, not automatic model changes."

    return {
        "feedback_count": feedback_count,
        "minimum_recommended_feedback_count": int(min_reviewed_events),
        "readiness_status": readiness_status,
        "readiness_level": readiness_level,
        "decision": decision,
        "rationale": rationale,
        "false_positive_rate": round(false_positive_rate, 4),
        "useful_signal_rate": round(useful_signal_rate, 4),
        "needs_more_evidence_rate": round(needs_more_evidence_rate, 4),
        "tuning_allowed_automatically": False,
        "model_training_performed": False,
        "response_action_performed": False,
        "confirmed_attack_claim": False,
        "safe_next_step": decision,
        "caution_note": (
            "Feedback readiness is a human-in-the-loop evaluation signal only. It does not retrain models, "
            "change outputs, confirm attacks, attribute actors, execute response actions, or prove production readiness."
        ),
    }


def export_feedback_readiness(
    evaluation_summary_path: str | Path = DEFAULT_EVALUATION_SUMMARY,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    min_reviewed_events: int = MIN_REVIEWED_EVENTS,
) -> dict[str, Any]:
    source = Path(evaluation_summary_path)
    if source.exists():
        summary = json.loads(source.read_text(encoding="utf-8"))
    else:
        summary = {"feedback_count": 0}

    readiness = build_feedback_readiness(summary, min_reviewed_events=min_reviewed_events)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(readiness, indent=2), encoding="utf-8")
    return readiness
