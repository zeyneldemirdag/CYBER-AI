from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .analyst_feedback import DEFAULT_FEEDBACK_DIR, _load_feedback_rows
from .store import LiveEventStore, utc_now


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "feedback_evaluation"
REVIEW_VERDICTS = {"useful_signal", "false_positive", "benign_expected", "needs_more_evidence", "unknown"}
FALSE_POSITIVE_VERDICTS = {"false_positive", "benign_expected"}
USEFUL_VERDICTS = {"useful_signal"}


def _event_lookup(store: LiveEventStore, event_ids: list[str]) -> dict[str, dict[str, Any]]:
    if not event_ids:
        return {}
    placeholders = ",".join("?" for _ in event_ids)
    with store.connect() as connection:
        rows = connection.execute(
            f"""
            SELECT e.event_id, e.environment_id, e.source_name, e.event_type, e.action, e.label, e.attack_type,
                   s.temporal_link_count, s.max_memory_intensity,
                   s.temporal_intensity_score, s.triage_level, s.explanation
            FROM events e LEFT JOIN event_scores s ON s.event_id = e.event_id
            WHERE e.event_id IN ({placeholders})
            """,
            event_ids,
        ).fetchall()
    return {row["event_id"]: dict(row) for row in rows}


def _float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _recommendations(summary: dict[str, Any]) -> list[dict[str, str]]:
    feedback_count = int(summary["feedback_count"])
    false_positive_rate = float(summary["false_positive_rate"])
    useful_signal_rate = float(summary["useful_signal_rate"])
    needs_more_evidence_rate = float(summary["needs_more_evidence_rate"])
    recommendations: list[dict[str, str]] = []
    if feedback_count == 0:
        return [
            {
                "priority": "high",
                "recommendation": "Collect analyst feedback before changing thresholds.",
                "reason": "No feedback records are available yet, so usefulness and false-positive behavior cannot be measured.",
            }
        ]
    if false_positive_rate >= 0.4:
        recommendations.append(
            {
                "priority": "high",
                "recommendation": "Review high-context threshold bands and common benign patterns before increasing alert volume.",
                "reason": "False-positive or benign-expected feedback is high among reviewed events.",
            }
        )
    if useful_signal_rate >= 0.5:
        recommendations.append(
            {
                "priority": "medium",
                "recommendation": "Preserve current evidence features and expand review volume before tuning.",
                "reason": "A majority of reviewed events are marked useful by analysts.",
            }
        )
    if needs_more_evidence_rate >= 0.3:
        recommendations.append(
            {
                "priority": "medium",
                "recommendation": "Improve evidence cards with clearer temporal-link reasons and surrounding context.",
                "reason": "Analysts often need more evidence before judging events.",
            }
        )
    if not recommendations:
        recommendations.append(
            {
                "priority": "medium",
                "recommendation": "Continue collecting feedback until every environment has enough reviewed events.",
                "reason": "Current feedback does not yet show a dominant tuning direction.",
            }
        )
    return recommendations


def evaluate_feedback(
    store: LiveEventStore,
    feedback_dir: str | Path | None = DEFAULT_FEEDBACK_DIR,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> dict[str, Any]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    feedback_rows = _load_feedback_rows(feedback_dir)
    event_ids = sorted({str(row.get("event_id", "")) for row in feedback_rows if row.get("event_id")})
    event_rows = _event_lookup(store, event_ids)

    enriched_rows: list[dict[str, Any]] = []
    verdict_counts = Counter()
    environment_counts = Counter()
    triage_counts = Counter()
    false_positive_by_triage = Counter()
    useful_by_triage = Counter()
    score_values_by_verdict: dict[str, list[float]] = defaultdict(list)

    for row in feedback_rows:
        verdict = str(row.get("analyst_verdict") or "unknown")
        if verdict not in REVIEW_VERDICTS:
            verdict = "unknown"
        event = event_rows.get(str(row.get("event_id")), {})
        triage_level = str(event.get("triage_level") or "unknown")
        environment_id = str(row.get("environment_id") or event.get("environment_id") or "unknown")
        score = _float(event.get("temporal_intensity_score"))
        verdict_counts[verdict] += 1
        environment_counts[environment_id] += 1
        triage_counts[triage_level] += 1
        score_values_by_verdict[verdict].append(score)
        if verdict in FALSE_POSITIVE_VERDICTS:
            false_positive_by_triage[triage_level] += 1
        if verdict in USEFUL_VERDICTS:
            useful_by_triage[triage_level] += 1
        enriched_rows.append(
            {
                "feedback_id": row.get("feedback_id", ""),
                "event_id": row.get("event_id", ""),
                "environment_id": environment_id,
                "source_name": row.get("source_name") or event.get("source_name", "unknown"),
                "analyst_verdict": verdict,
                "confidence": row.get("confidence", "unknown"),
                "triage_level": triage_level,
                "temporal_intensity_score": score,
                "temporal_link_count": event.get("temporal_link_count", 0),
                "max_memory_intensity": event.get("max_memory_intensity", 0),
                "event_type": event.get("event_type", "unknown"),
                "attack_type": event.get("attack_type", "unknown"),
                "notes": row.get("notes", ""),
            }
        )

    feedback_count = len(enriched_rows)
    false_positive_count = sum(verdict_counts[verdict] for verdict in FALSE_POSITIVE_VERDICTS)
    useful_signal_count = sum(verdict_counts[verdict] for verdict in USEFUL_VERDICTS)
    needs_more_evidence_count = verdict_counts["needs_more_evidence"]
    summary: dict[str, Any] = {
        "feedback_count": feedback_count,
        "events_matched_to_live_store": len(event_rows),
        "verdict_counts": dict(sorted(verdict_counts.items())),
        "environment_counts": dict(sorted(environment_counts.items())),
        "triage_counts": dict(sorted(triage_counts.items())),
        "false_positive_or_benign_count": false_positive_count,
        "useful_signal_count": useful_signal_count,
        "needs_more_evidence_count": needs_more_evidence_count,
        "false_positive_rate": round(false_positive_count / feedback_count, 4) if feedback_count else 0.0,
        "useful_signal_rate": round(useful_signal_count / feedback_count, 4) if feedback_count else 0.0,
        "needs_more_evidence_rate": round(needs_more_evidence_count / feedback_count, 4) if feedback_count else 0.0,
        "false_positive_by_triage": dict(sorted(false_positive_by_triage.items())),
        "useful_signal_by_triage": dict(sorted(useful_by_triage.items())),
        "score_average_by_verdict": {
            verdict: round(sum(values) / len(values), 3) for verdict, values in sorted(score_values_by_verdict.items()) if values
        },
        "recommendations": [],
        "model_training_performed": False,
        "response_action_performed": False,
        "confirmed_attack_claim": False,
        "scope": "Feedback-driven evaluation for analyst decision-support review only.",
        "generated_at": utc_now(),
    }
    summary["recommendations"] = _recommendations(summary)

    (output / "feedback_evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (output / "reviewed_event_feedback.csv").open("w", encoding="utf-8", newline="") as csv_file:
        fieldnames = [
            "feedback_id",
            "event_id",
            "environment_id",
            "source_name",
            "analyst_verdict",
            "confidence",
            "triage_level",
            "temporal_intensity_score",
            "temporal_link_count",
            "max_memory_intensity",
            "event_type",
            "attack_type",
            "notes",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(enriched_rows)
    with (output / "feedback_tuning_recommendations.csv").open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["priority", "recommendation", "reason"])
        writer.writeheader()
        writer.writerows(summary["recommendations"])
    return summary
