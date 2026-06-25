from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .store import LiveEventStore, utc_now


CAUTION = "Candidate temporal continuity for analyst review; not confirmed attack, compromise, or actor attribution."
UNKNOWN_VALUES = {"", "unknown", "unknown_ip", "unknown_user", "unknown_host", "none", "nan", "null"}
ENTITY_CONFIG = {
    "src_ip": ("IP", 70.0, True),
    "dst_ip": ("IP", 20.0, False),
    "user": ("User", 75.0, True),
    "host": ("Host", 15.0, False),
    "session_id": ("Session", 90.0, True),
    "device_id": ("Device", 90.0, True),
    "click_id": ("Click", 85.0, True),
    "ad_click_id_hash": ("Click", 85.0, True),
    "process_id": ("Process", 100.0, True),
    "file_path": ("File", 80.0, True),
    "domain": ("Domain", 75.0, True),
    "request_path": ("Path", 35.0, False),
    "ray_id": ("Ray", 10.0, False),
}


def _timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _node_id(environment_id: str, node_type: str, value: str) -> str:
    digest = hashlib.sha256(f"{environment_id}|{node_type}|{value}".encode("utf-8")).hexdigest()[:24]
    return f"{node_type.lower()}:{digest}"


def _known(value: object) -> bool:
    return str(value).strip().lower() not in UNKNOWN_VALUES


class LiveGraphEngine:
    def __init__(self, store: LiveEventStore, window_minutes: int = 30, memory_half_life_seconds: int = 300) -> None:
        if window_minutes <= 0 or memory_half_life_seconds <= 0:
            raise ValueError("window and memory half-life must be positive")
        self.store = store
        self.window_seconds = float(window_minutes * 60)
        self.memory_half_life_seconds = float(memory_half_life_seconds)

    def _entities(self, event: dict[str, object]) -> list[dict[str, object]]:
        environment_id = str(event["environment_id"])
        raw = json.loads(str(event["raw_json"]))
        raw.update(
            {
                "src_ip": event["src_ip"],
                "dst_ip": event["dst_ip"],
                "user": event["user_name"],
                "host": event["host"],
            }
        )
        entities = []
        seen = set()
        for field, (node_type, weight, high_signal) in ENTITY_CONFIG.items():
            value = str(raw.get(field, "unknown")).strip().lower()
            if not _known(value):
                continue
            entity_id = _node_id(environment_id, node_type, value)
            if entity_id in seen:
                continue
            seen.add(entity_id)
            entities.append(
                {
                    "entity_id": entity_id,
                    "entity_type": node_type,
                    "raw_value": value,
                    "weight": weight,
                    "high_signal": high_signal,
                    "field": field,
                }
            )
        return entities

    def process_pending(self, limit: int = 1000) -> dict[str, int]:
        processed = links_created = 0
        for event in self.store.pending_events(limit):
            links_created += self._process_event(event)
            processed += 1
        return {"events_processed": processed, "temporal_links_created": links_created}

    def _process_event(self, event: dict[str, object]) -> int:
        event_id = str(event["event_id"])
        environment_id = str(event["environment_id"])
        event_time = _timestamp(str(event["timestamp"]))
        entities = self._entities(event)
        candidates: dict[str, dict[str, object]] = defaultdict(lambda: {"types": set(), "weights": [], "high_signal": False})

        with self.store.connect() as connection:
            connection.execute(
                """
                INSERT INTO nodes(node_id, environment_id, node_type, raw_value, first_seen, last_seen, event_count)
                VALUES (?, ?, 'Event', ?, ?, ?, 1)
                ON CONFLICT(node_id) DO UPDATE SET last_seen = excluded.last_seen
                """,
                (event_id, environment_id, str(event["source_log_id"]), event["timestamp"], event["timestamp"]),
            )

            for entity in entities:
                connection.execute(
                    """
                    INSERT INTO nodes(node_id, environment_id, node_type, raw_value, first_seen, last_seen, event_count)
                    VALUES (?, ?, ?, ?, ?, ?, 1)
                    ON CONFLICT(node_id) DO UPDATE SET
                        last_seen = excluded.last_seen,
                        event_count = nodes.event_count + 1
                    """,
                    (
                        entity["entity_id"],
                        environment_id,
                        entity["entity_type"],
                        entity["raw_value"],
                        event["timestamp"],
                        event["timestamp"],
                    ),
                )
                incoming = entity["field"] in {"src_ip", "user", "session_id", "device_id", "click_id", "ad_click_id_hash", "process_id"}
                source, target = (entity["entity_id"], event_id) if incoming else (event_id, entity["entity_id"])
                connection.execute(
                    "INSERT OR IGNORE INTO graph_edges(environment_id, source, target, edge_type, timestamp, event_id) VALUES (?, ?, ?, ?, ?, ?)",
                    (environment_id, source, target, f"LIVE_{str(entity['field']).upper()}", event["timestamp"], event_id),
                )

                rows = connection.execute(
                    """
                    SELECT event_id, timestamp FROM entity_events
                    WHERE environment_id = ? AND entity_id = ? AND timestamp <= ?
                    ORDER BY timestamp DESC LIMIT 5
                    """,
                    (environment_id, entity["entity_id"], event["timestamp"]),
                ).fetchall()
                for previous in rows:
                    if previous["event_id"] == event_id:
                        continue
                    delta = (event_time - _timestamp(previous["timestamp"])).total_seconds()
                    if delta < 0 or delta > self.window_seconds:
                        continue
                    candidate = candidates[str(previous["event_id"])]
                    candidate["types"].add(str(entity["entity_type"]))
                    candidate["weights"].append(float(entity["weight"]))
                    candidate["high_signal"] = bool(candidate["high_signal"] or entity["high_signal"])
                    candidate["timestamp"] = str(previous["timestamp"])

            link_count = 0
            for previous_id, evidence in candidates.items():
                if not evidence["high_signal"]:
                    continue
                source_time = _timestamp(str(evidence["timestamp"]))
                delta = max(0.0, (event_time - source_time).total_seconds())
                entity_score = min(100.0, sum(evidence["weights"]))
                temporal_score = max(0.0, 100.0 * (1.0 - delta / self.window_seconds))
                score = round(0.6 * entity_score + 0.4 * temporal_score, 3)
                if score < 40.0:
                    continue
                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO temporal_links(
                        environment_id, source_event_id, target_event_id, source_timestamp, target_timestamp,
                        time_delta_seconds, shared_entity_types, link_score, caution_note
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        environment_id,
                        previous_id,
                        event_id,
                        source_time.isoformat(),
                        event_time.isoformat(),
                        round(delta, 3),
                        "|".join(sorted(evidence["types"])),
                        score,
                        CAUTION,
                    ),
                )
                link_count += int(cursor.rowcount == 1)

            memory_values = []
            for entity in entities:
                previous = connection.execute(
                    "SELECT event_count, last_seen, memory_intensity FROM entity_memory WHERE environment_id = ? AND entity_id = ?",
                    (environment_id, entity["entity_id"]),
                ).fetchone()
                if previous:
                    delta = max(0.0, (event_time - _timestamp(previous["last_seen"])).total_seconds())
                    decayed = float(previous["memory_intensity"]) * math.exp(-math.log(2.0) * delta / self.memory_half_life_seconds)
                    intensity = decayed + 1.0
                    count = int(previous["event_count"]) + 1
                else:
                    intensity = 1.0
                    count = 1
                connection.execute(
                    """
                    INSERT INTO entity_memory(entity_id, environment_id, entity_type, event_count, last_seen, memory_intensity)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(entity_id) DO UPDATE SET
                        event_count = excluded.event_count,
                        last_seen = excluded.last_seen,
                        memory_intensity = excluded.memory_intensity
                    """,
                    (entity["entity_id"], environment_id, entity["entity_type"], count, event["timestamp"], intensity),
                )
                connection.execute(
                    "INSERT OR IGNORE INTO entity_events(environment_id, entity_id, entity_type, event_id, timestamp) VALUES (?, ?, ?, ?, ?)",
                    (environment_id, entity["entity_id"], entity["entity_type"], event_id, event["timestamp"]),
                )
                memory_values.append(intensity)

            max_memory = max(memory_values, default=1.0)
            temporal_intensity_score = round(min(100.0, max(0.0, (max_memory - 1.0) * 18.0 + link_count * 8.0)), 3)
            triage_level = "high_context" if temporal_intensity_score >= 70 else ("elevated_context" if temporal_intensity_score >= 40 else "contextual")
            explanation = f"{link_count} recent entity-continuous links; max decayed entity memory {max_memory:.3f}."
            connection.execute(
                """
                INSERT OR REPLACE INTO event_scores(
                    event_id, environment_id, temporal_link_count, max_memory_intensity,
                    temporal_intensity_score, triage_level, explanation
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (event_id, environment_id, link_count, round(max_memory, 6), temporal_intensity_score, triage_level, explanation),
            )
            connection.execute(
                "UPDATE events SET status = 'processed', processed_at = ? WHERE event_id = ?",
                (utc_now(), event_id),
            )
        return link_count

    def export_snapshot(self, output_dir: str | Path) -> dict[str, object]:
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)
        summary = self.store.summary()
        (output / "live_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        (output / "recent_events.json").write_text(json.dumps(self.store.recent_events(100), indent=2), encoding="utf-8")
        (output / "recent_temporal_links.json").write_text(json.dumps(self.store.recent_links(100), indent=2), encoding="utf-8")
        return summary
