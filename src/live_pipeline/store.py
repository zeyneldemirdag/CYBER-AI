from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


STANDARD_FIELDS = (
    "timestamp",
    "src_ip",
    "dst_ip",
    "user",
    "host",
    "event_type",
    "action",
    "label",
    "attack_type",
)

SOURCE_ENVIRONMENTS = {
    "live_lab": ("lab_environment", "lab_jsonl"),
    "cloudflare_drop_folder": ("taxi_site", "cloudflare_firewall"),
    "windows_firewall_system": ("local_windows", "windows_firewall_system"),
    "windows_firewall_export": ("local_windows", "windows_firewall_export"),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class LiveEventStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def initialize(self) -> None:
        statements = [
            """
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                source_id TEXT NOT NULL DEFAULT 'unknown_source',
                source_name TEXT NOT NULL,
                source_log_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                src_ip TEXT NOT NULL,
                dst_ip TEXT NOT NULL,
                user_name TEXT NOT NULL,
                host TEXT NOT NULL,
                event_type TEXT NOT NULL,
                action TEXT NOT NULL,
                label TEXT NOT NULL,
                attack_type TEXT NOT NULL,
                raw_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                ingested_at TEXT NOT NULL,
                processed_at TEXT,
                UNIQUE(environment_id, source_name, source_log_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS checkpoints (
                source_path TEXT PRIMARY KEY,
                byte_offset INTEGER NOT NULL,
                file_size INTEGER NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS ingestion_errors (
                error_id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_path TEXT NOT NULL,
                byte_offset INTEGER NOT NULL,
                error_message TEXT NOT NULL,
                recorded_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS collector_status (
                collector_name TEXT PRIMARY KEY,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                source_id TEXT NOT NULL DEFAULT 'unknown_source',
                source_path TEXT NOT NULL,
                status TEXT NOT NULL,
                events_enqueued INTEGER NOT NULL,
                details_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nodes (
                node_id TEXT PRIMARY KEY,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                node_type TEXT NOT NULL,
                raw_value TEXT NOT NULL,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                event_count INTEGER NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS graph_edges (
                edge_id INTEGER PRIMARY KEY AUTOINCREMENT,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                source TEXT NOT NULL,
                target TEXT NOT NULL,
                edge_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                event_id TEXT NOT NULL,
                UNIQUE(source, target, edge_type, event_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS entity_events (
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                entity_id TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                event_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                PRIMARY KEY(entity_id, event_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS temporal_links (
                link_id INTEGER PRIMARY KEY AUTOINCREMENT,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                source_event_id TEXT NOT NULL,
                target_event_id TEXT NOT NULL,
                source_timestamp TEXT NOT NULL,
                target_timestamp TEXT NOT NULL,
                time_delta_seconds REAL NOT NULL,
                shared_entity_types TEXT NOT NULL,
                link_score REAL NOT NULL,
                caution_note TEXT NOT NULL,
                UNIQUE(source_event_id, target_event_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS entity_memory (
                entity_id TEXT PRIMARY KEY,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                entity_type TEXT NOT NULL,
                event_count INTEGER NOT NULL,
                last_seen TEXT NOT NULL,
                memory_intensity REAL NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS event_scores (
                event_id TEXT PRIMARY KEY,
                environment_id TEXT NOT NULL DEFAULT 'unassigned',
                temporal_link_count INTEGER NOT NULL,
                max_memory_intensity REAL NOT NULL,
                temporal_intensity_score REAL NOT NULL,
                triage_level TEXT NOT NULL,
                explanation TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS schema_metadata (
                metadata_key TEXT PRIMARY KEY,
                metadata_value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
        ]
        with self.connect() as connection:
            for statement in statements:
                connection.execute(statement)
            migrations = {
                "events": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'", "source_id": "TEXT NOT NULL DEFAULT 'unknown_source'"},
                "collector_status": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'", "source_id": "TEXT NOT NULL DEFAULT 'unknown_source'"},
                "nodes": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
                "graph_edges": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
                "entity_events": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
                "temporal_links": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
                "entity_memory": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
                "event_scores": {"environment_id": "TEXT NOT NULL DEFAULT 'unassigned'"},
            }
            for table, columns in migrations.items():
                existing = {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
                for column, definition in columns.items():
                    if column not in existing:
                        connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_events_status_time ON events(status, timestamp)")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_events_environment ON events(environment_id, timestamp)")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_entity_events_lookup ON entity_events(environment_id, entity_id, timestamp)")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_links_target ON temporal_links(target_event_id)")

    @staticmethod
    def source_context(source_name: str) -> tuple[str, str]:
        return SOURCE_ENVIRONMENTS.get(source_name, ("default_environment", source_name))

    def normalize_event(self, payload: dict[str, object], source_name: str) -> dict[str, object]:
        missing = [field for field in STANDARD_FIELDS if field not in payload]
        if missing:
            raise ValueError(f"event missing required fields: {', '.join(missing)}")
        timestamp = datetime.fromisoformat(str(payload["timestamp"]).replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        timestamp = timestamp.astimezone(timezone.utc)
        normalized = dict(payload)
        defaults = {
            "src_ip": "unknown_ip",
            "dst_ip": "unknown_ip",
            "user": "unknown_user",
            "host": "unknown_host",
            "event_type": "unknown_event",
            "action": "unknown",
            "label": "unknown",
            "attack_type": "unknown",
        }
        for field, default in defaults.items():
            value = payload.get(field)
            normalized[field] = str(value).strip().lower() if value is not None and str(value).strip() else default
        normalized["timestamp"] = timestamp.isoformat()
        default_environment, default_source = self.source_context(source_name)
        normalized["environment_id"] = str(payload.get("environment_id") or default_environment).strip().lower()
        normalized["source_id"] = str(payload.get("source_id") or default_source).strip().lower()
        canonical = json.dumps(normalized, sort_keys=True, separators=(",", ":"), default=str)
        source_log_id = str(payload.get("source_log_id") or f"stream:{hashlib.sha256(canonical.encode()).hexdigest()[:20]}")
        identity = f"{normalized['environment_id']}|{source_name}|{source_log_id}"
        event_id = f"live:{hashlib.sha256(identity.encode()).hexdigest()[:24]}"
        normalized.update(
            {
                "event_id": event_id,
                "environment_id": normalized["environment_id"],
                "source_id": normalized["source_id"],
                "source_name": source_name,
                "source_log_id": source_log_id,
                "raw_json": canonical,
            }
        )
        return normalized

    def enqueue(self, payload: dict[str, object], source_name: str) -> bool:
        event = self.normalize_event(payload, source_name)
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO events (
                    event_id, environment_id, source_id, source_name, source_log_id, timestamp, src_ip, dst_ip,
                    user_name, host, event_type, action, label, attack_type,
                    raw_json, status, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    event["event_id"],
                    event["environment_id"],
                    event["source_id"],
                    event["source_name"],
                    event["source_log_id"],
                    event["timestamp"],
                    event["src_ip"],
                    event["dst_ip"],
                    event["user"],
                    event["host"],
                    event["event_type"],
                    event["action"],
                    event["label"],
                    event["attack_type"],
                    event["raw_json"],
                    utc_now(),
                ),
            )
            return cursor.rowcount == 1

    def pending_events(self, limit: int = 1000) -> list[dict[str, object]]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM events WHERE status = 'pending' ORDER BY timestamp, event_id LIMIT ?",
                (int(limit),),
            ).fetchall()
        return [dict(row) for row in rows]

    def mark_processed(self, event_id: str) -> None:
        with self.connect() as connection:
            connection.execute(
                "UPDATE events SET status = 'processed', processed_at = ? WHERE event_id = ?",
                (utc_now(), event_id),
            )

    def checkpoint(self, source_path: str) -> int:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT byte_offset FROM checkpoints WHERE source_path = ?",
                (source_path,),
            ).fetchone()
        return int(row["byte_offset"]) if row else 0

    def update_checkpoint(self, source_path: str, byte_offset: int, file_size: int) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO checkpoints(source_path, byte_offset, file_size, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(source_path) DO UPDATE SET
                    byte_offset = excluded.byte_offset,
                    file_size = excluded.file_size,
                    updated_at = excluded.updated_at
                """,
                (source_path, int(byte_offset), int(file_size), utc_now()),
            )

    def record_ingestion_error(self, source_path: str, byte_offset: int, message: str) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO ingestion_errors(source_path, byte_offset, error_message, recorded_at) VALUES (?, ?, ?, ?)",
                (source_path, int(byte_offset), message[:1000], utc_now()),
            )

    def count(self, table: str) -> int:
        allowed = {"events", "nodes", "graph_edges", "temporal_links", "entity_memory", "event_scores", "ingestion_errors", "collector_status"}
        if table not in allowed:
            raise ValueError(f"unsupported count table: {table}")
        with self.connect() as connection:
            return int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])

    def summary(self) -> dict[str, object]:
        with self.connect() as connection:
            status_rows = connection.execute("SELECT status, COUNT(*) count FROM events GROUP BY status").fetchall()
            level_rows = connection.execute("SELECT triage_level, COUNT(*) count FROM event_scores GROUP BY triage_level").fetchall()
            source_rows = connection.execute("SELECT source_name, COUNT(*) count FROM events GROUP BY source_name").fetchall()
            environment_rows = connection.execute("SELECT environment_id, COUNT(*) count FROM events GROUP BY environment_id").fetchall()
            latest = connection.execute("SELECT MAX(timestamp) FROM events").fetchone()[0]
            collector_rows = connection.execute(
                "SELECT collector_name, environment_id, source_id, source_path, status, events_enqueued, updated_at FROM collector_status ORDER BY collector_name"
            ).fetchall()
        return {
            "events": self.count("events"),
            "event_status": {row["status"]: int(row["count"]) for row in status_rows},
            "nodes": self.count("nodes"),
            "graph_edges": self.count("graph_edges"),
            "temporal_links": self.count("temporal_links"),
            "entity_memories": self.count("entity_memory"),
            "triage_levels": {row["triage_level"]: int(row["count"]) for row in level_rows},
            "event_sources": {row["source_name"]: int(row["count"]) for row in source_rows},
            "environments": {row["environment_id"]: int(row["count"]) for row in environment_rows},
            "environment_isolation_enabled": True,
            "latest_event_timestamp": latest,
            "read_only_api": True,
            "automatic_response": False,
            "confirmed_attack_detection": False,
            "collectors": [dict(row) for row in collector_rows],
        }

    def update_collector_status(
        self,
        collector_name: str,
        source_path: str,
        status: str,
        events_enqueued: int,
        details: dict[str, object],
        environment_id: str | None = None,
        source_id: str | None = None,
    ) -> None:
        default_environment, default_source = self.source_context(collector_name)
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO collector_status(collector_name, environment_id, source_id, source_path, status, events_enqueued, details_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(collector_name) DO UPDATE SET
                    environment_id = excluded.environment_id,
                    source_id = excluded.source_id,
                    source_path = excluded.source_path,
                    status = excluded.status,
                    events_enqueued = excluded.events_enqueued,
                    details_json = excluded.details_json,
                    updated_at = excluded.updated_at
                """,
                (
                    collector_name,
                    environment_id or default_environment,
                    source_id or default_source,
                    source_path,
                    status,
                    int(events_enqueued),
                    json.dumps(details, default=str),
                    utc_now(),
                ),
            )

    def migrate_environment_isolation(self) -> dict[str, object]:
        with self.connect() as connection:
            current = connection.execute(
                "SELECT metadata_value FROM schema_metadata WHERE metadata_key = 'environment_isolation_version'"
            ).fetchone()
            if current and current["metadata_value"] == "1":
                return {"rebuild_performed": False, "version": 1}
            for source_name, (environment_id, source_id) in SOURCE_ENVIRONMENTS.items():
                connection.execute(
                    "UPDATE events SET environment_id = ?, source_id = ? WHERE source_name = ?",
                    (environment_id, source_id, source_name),
                )
                connection.execute(
                    "UPDATE collector_status SET environment_id = ?, source_id = ? WHERE collector_name = ?",
                    (environment_id, source_id, source_name),
                )
            connection.execute(
                "UPDATE events SET environment_id = 'default_environment' WHERE environment_id IN ('', 'unassigned')"
            )
            connection.execute(
                "UPDATE events SET source_id = source_name WHERE source_id IN ('', 'unknown_source')"
            )
            connection.execute("DROP TABLE IF EXISTS events_environment_v1")
            connection.execute(
                """
                CREATE TABLE events_environment_v1 (
                    event_id TEXT PRIMARY KEY,
                    environment_id TEXT NOT NULL,
                    source_id TEXT NOT NULL,
                    source_name TEXT NOT NULL,
                    source_log_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    src_ip TEXT NOT NULL,
                    dst_ip TEXT NOT NULL,
                    user_name TEXT NOT NULL,
                    host TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    action TEXT NOT NULL,
                    label TEXT NOT NULL,
                    attack_type TEXT NOT NULL,
                    raw_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    ingested_at TEXT NOT NULL,
                    processed_at TEXT,
                    UNIQUE(environment_id, source_name, source_log_id)
                )
                """
            )
            connection.execute(
                """
                INSERT INTO events_environment_v1
                SELECT event_id, environment_id, source_id, source_name, source_log_id,
                       timestamp, src_ip, dst_ip, user_name, host, event_type, action,
                       label, attack_type, raw_json, status, ingested_at, processed_at
                FROM events
                """
            )
            connection.execute("DROP TABLE events")
            connection.execute("ALTER TABLE events_environment_v1 RENAME TO events")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_events_status_time ON events(status, timestamp)")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_events_environment ON events(environment_id, timestamp)")
            for table in ("nodes", "graph_edges", "entity_events", "temporal_links", "entity_memory", "event_scores"):
                connection.execute(f"DELETE FROM {table}")
            connection.execute("UPDATE events SET status = 'pending', processed_at = NULL")
            connection.execute(
                """
                INSERT INTO schema_metadata(metadata_key, metadata_value, updated_at)
                VALUES ('environment_isolation_version', '1', ?)
                ON CONFLICT(metadata_key) DO UPDATE SET metadata_value = '1', updated_at = excluded.updated_at
                """,
                (utc_now(),),
            )
            event_count = int(connection.execute("SELECT COUNT(*) FROM events").fetchone()[0])
        return {"rebuild_performed": True, "version": 1, "events_marked_pending": event_count}

    def recent_events(self, limit: int = 50) -> list[dict[str, object]]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT e.event_id, e.environment_id, e.source_id, e.source_name, e.source_log_id, e.timestamp,
                       e.event_type, e.action, e.label, e.attack_type,
                       s.temporal_link_count, s.max_memory_intensity,
                       s.temporal_intensity_score, s.triage_level, s.explanation
                FROM events e LEFT JOIN event_scores s ON s.event_id = e.event_id
                ORDER BY e.timestamp DESC, e.event_id DESC LIMIT ?
                """,
                (max(1, min(int(limit), 500)),),
            ).fetchall()
        return [dict(row) for row in rows]

    def recent_links(self, limit: int = 50) -> list[dict[str, object]]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT environment_id, source_event_id, target_event_id, source_timestamp, target_timestamp,
                       time_delta_seconds, shared_entity_types, link_score, caution_note
                FROM temporal_links ORDER BY target_timestamp DESC, link_score DESC LIMIT ?
                """,
                (max(1, min(int(limit), 500)),),
            ).fetchall()
        return [dict(row) for row in rows]
