from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .store import LiveEventStore, utc_now


ALLOWED_VERDICTS = {
    "useful_signal",
    "false_positive",
    "benign_expected",
    "needs_more_evidence",
    "unknown",
}
ALLOWED_CONFIDENCE = {"low", "medium", "high"}
FEEDBACK_COLUMNS = [
    "feedback_id",
    "event_id",
    "environment_id",
    "source_name",
    "analyst_verdict",
    "confidence",
    "notes",
    "created_at",
    "model_changed",
    "response_action_performed",
    "confirmed_attack",
]
DEFAULT_FEEDBACK_DIR = Path(__file__).resolve().parents[2] / "reports" / "analyst_feedback"


def _safe_text(value: object, max_length: int = 800) -> str:
    text = str(value or "").replace("\r", " ").replace("\n", " ").strip()
    return re.sub(r"\s+", " ", text)[:max_length]


def _feedback_id(event_id: str, created_at: str, verdict: str) -> str:
    import hashlib

    return "fb:" + hashlib.sha256(f"{event_id}|{created_at}|{verdict}".encode("utf-8")).hexdigest()[:20]


def _feedback_paths(output_dir: str | Path | None = DEFAULT_FEEDBACK_DIR) -> dict[str, Path]:
    directory = Path(output_dir) if output_dir is not None else DEFAULT_FEEDBACK_DIR
    return {
        "directory": directory,
        "jsonl": directory / "feedback_events.jsonl",
        "csv": directory / "feedback_events.csv",
        "summary": directory / "feedback_summary.json",
    }


def _load_feedback_rows(output_dir: str | Path | None = DEFAULT_FEEDBACK_DIR) -> list[dict[str, Any]]:
    path = _feedback_paths(output_dir)["jsonl"]
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            rows.append({"feedback_id": "unreadable", "analyst_verdict": "unknown", "parse_warning": True})
    return rows


def summarize_feedback(output_dir: str | Path | None = DEFAULT_FEEDBACK_DIR) -> dict[str, Any]:
    paths = _feedback_paths(output_dir)
    rows = _load_feedback_rows(output_dir)
    verdict_counts = Counter(str(row.get("analyst_verdict", "unknown")) for row in rows)
    confidence_counts = Counter(str(row.get("confidence", "unknown")) for row in rows)
    environment_counts = Counter(str(row.get("environment_id", "unknown")) for row in rows)
    summary = {
        "feedback_count": len(rows),
        "verdict_counts": dict(sorted(verdict_counts.items())),
        "confidence_counts": dict(sorted(confidence_counts.items())),
        "environment_counts": dict(sorted(environment_counts.items())),
        "model_changed": False,
        "response_action_performed": False,
        "confirmed_attack": False,
        "scope": "Local analyst feedback for decision-support review only.",
        "updated_at": utc_now(),
    }
    paths["directory"].mkdir(parents=True, exist_ok=True)
    paths["jsonl"].touch(exist_ok=True)
    paths["summary"].write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with paths["csv"].open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FEEDBACK_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in FEEDBACK_COLUMNS})
    return summary


def record_feedback(
    store: LiveEventStore,
    payload: dict[str, Any],
    output_dir: str | Path | None = DEFAULT_FEEDBACK_DIR,
) -> dict[str, Any]:
    event_id = _safe_text(payload.get("event_id"), 160)
    verdict = _safe_text(payload.get("analyst_verdict"), 80) or "unknown"
    confidence = _safe_text(payload.get("confidence"), 20) or "medium"
    if verdict not in ALLOWED_VERDICTS:
        raise ValueError(f"unsupported analyst_verdict: {verdict}")
    if confidence not in ALLOWED_CONFIDENCE:
        raise ValueError(f"unsupported confidence: {confidence}")

    with store.connect() as connection:
        row = connection.execute(
            "SELECT event_id, environment_id, source_name FROM events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    if row is None:
        raise KeyError("event not found")

    created_at = utc_now()
    record = {
        "feedback_id": _feedback_id(event_id, created_at, verdict),
        "event_id": event_id,
        "environment_id": row["environment_id"],
        "source_name": row["source_name"],
        "analyst_verdict": verdict,
        "confidence": confidence,
        "notes": _safe_text(payload.get("notes"), 1000),
        "created_at": created_at,
        "model_changed": False,
        "response_action_performed": False,
        "confirmed_attack": False,
    }
    paths = _feedback_paths(output_dir)
    paths["directory"].mkdir(parents=True, exist_ok=True)
    with paths["jsonl"].open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")
    summary = summarize_feedback(output_dir)
    return {"saved": True, "feedback": record, "summary": summary}


def build_review_context(
    store: LiveEventStore,
    event_id: str,
    output_dir: str | Path | None = DEFAULT_FEEDBACK_DIR,
) -> dict[str, Any]:
    safe_event_id = _safe_text(event_id, 160)
    with store.connect() as connection:
        event = connection.execute(
            """
            SELECT e.event_id, e.environment_id, e.source_id, e.source_name, e.source_log_id,
                   e.timestamp, e.event_type, e.action, e.label, e.attack_type,
                   s.temporal_link_count, s.max_memory_intensity,
                   s.temporal_intensity_score, s.triage_level, s.explanation
            FROM events e LEFT JOIN event_scores s ON s.event_id = e.event_id
            WHERE e.event_id = ?
            """,
            (safe_event_id,),
        ).fetchone()
        if event is None:
            raise KeyError("event not found")
        links = connection.execute(
            """
            SELECT environment_id, source_event_id, target_event_id, source_timestamp, target_timestamp,
                   time_delta_seconds, shared_entity_types, link_score, caution_note
            FROM temporal_links
            WHERE source_event_id = ? OR target_event_id = ?
            ORDER BY link_score DESC, target_timestamp DESC LIMIT 20
            """,
            (safe_event_id, safe_event_id),
        ).fetchall()
    feedback_rows = [
        row
        for row in _load_feedback_rows(output_dir)
        if row.get("event_id") == safe_event_id
    ]
    return {
        "event": dict(event),
        "evidence": {
            "temporal_links": [dict(row) for row in links],
            "link_count": len(links),
            "has_prior_feedback": bool(feedback_rows),
            "prior_feedback_count": len(feedback_rows),
        },
        "feedback_options": sorted(ALLOWED_VERDICTS),
        "confidence_options": sorted(ALLOWED_CONFIDENCE),
        "caution_note": (
            "Analyst feedback is a local review label. It does not confirm attacks, "
            "change model outputs, execute response actions, or attribute actors."
        ),
        "raw_entity_values_exposed": False,
    }
