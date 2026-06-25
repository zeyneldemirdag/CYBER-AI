from __future__ import annotations

import hashlib
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from ..store import LiveEventStore


DEFAULT_FIELDS = [
    "date", "time", "action", "protocol", "src-ip", "dst-ip", "src-port", "dst-port",
    "size", "tcpflags", "tcpsyn", "tcpack", "tcpwin", "icmptype", "icmpcode", "info", "path", "pid",
]


def _field_names(path: Path) -> list[str]:
    with path.open("rb") as stream:
        header = stream.read(32768).decode("utf-8-sig", errors="replace")
    for line in header.splitlines():
        if line.strip().startswith("#Fields:"):
            return line.split(":", 1)[1].strip().split()
    return DEFAULT_FIELDS


def _event_from_line(
    line: str,
    fields: list[str],
    sequence: int,
    environment_id: str,
    source_id: str,
) -> dict[str, object]:
    parts = re.split(r"\s+", line.strip())
    parts = parts[: len(fields)] + ["-"] * max(0, len(fields) - len(parts))
    row = dict(zip(fields, parts))
    local_time = datetime.strptime(f"{row['date']} {row['time']}", "%Y-%m-%d %H:%M:%S")
    timestamp = local_time.replace(tzinfo=ZoneInfo("Europe/Istanbul")).isoformat()
    action = {"drop": "block", "allow": "allowed"}.get(row.get("action", "").lower(), "unknown")
    line_hash = hashlib.sha256(line.strip().encode("utf-8")).hexdigest()[:24]
    return {
        "source_log_id": f"windows-packet:{line_hash}:{sequence}",
        "environment_id": environment_id,
        "source_id": source_id,
        "timestamp": timestamp,
        "src_ip": row.get("src-ip", "unknown_ip").replace("-", "unknown_ip"),
        "dst_ip": row.get("dst-ip", "unknown_ip").replace("-", "unknown_ip"),
        "user": "unknown_user",
        "host": "windows_host_local",
        "event_type": "network_connection",
        "action": action,
        "label": "normal" if action == "allowed" else "unknown",
        "attack_type": "firewall_drop" if action == "block" else "none",
        "protocol": row.get("protocol", "unknown"),
        "src_port": row.get("src-port", "unknown"),
        "dst_port": row.get("dst-port", "unknown"),
        "process_id": row.get("pid", "unknown"),
        "application_path": row.get("path", "unknown"),
        "packet_info": row.get("info", "unknown"),
    }


def collect_windows_firewall_packets(
    path: str | Path,
    store: LiveEventStore,
    bootstrap_lines: int = 500,
    collector_name: str = "windows_firewall_packets",
    environment_id: str = "local_windows",
    source_id: str = "windows_firewall",
) -> dict[str, object]:
    source = Path(path).resolve()
    base = {"collector": collector_name, "source_path": str(source), "events_enqueued": 0, "duplicates": 0, "errors": 0}
    if not source.exists():
        result = {**base, "status": "missing_source"}
        store.update_collector_status(collector_name, str(source), result["status"], 0, result, environment_id, source_id)
        return result
    try:
        fields = _field_names(source)
        size = source.stat().st_size
        offset = store.checkpoint(str(source))
        rotated = size < offset
        if rotated:
            offset = 0
        if offset == 0:
            payload = source.read_bytes()
            complete_lines = payload.decode("utf-8-sig", errors="replace").splitlines()
            data_lines = [line.strip() for line in complete_lines if line.strip() and not line.lstrip().startswith("#")]
            selected = data_lines[-max(1, int(bootstrap_lines)) :]
            checkpoint = size
        else:
            with source.open("rb") as stream:
                stream.seek(offset)
                payload = stream.read()
            chunks = payload.splitlines(keepends=True)
            if chunks and not chunks[-1].endswith((b"\n", b"\r")):
                chunks = chunks[:-1]
            selected = [chunk.decode("utf-8", errors="replace").strip() for chunk in chunks]
            selected = [line for line in selected if line and not line.startswith("#")]
            checkpoint = offset + sum(len(chunk) for chunk in chunks)

        enqueued = duplicates = errors = 0
        sequence_base = max(0, checkpoint - len(selected))
        for sequence, line in enumerate(selected, start=sequence_base + 1):
            try:
                if store.enqueue(_event_from_line(line, fields, sequence, environment_id, source_id), collector_name):
                    enqueued += 1
                else:
                    duplicates += 1
            except (KeyError, ValueError) as exc:
                errors += 1
                store.record_ingestion_error(str(source), offset, str(exc))
        store.update_checkpoint(str(source), checkpoint, size)
        status = "collected" if selected else "waiting_for_new_events"
        result = {
            **base,
            "status": status,
            "events_enqueued": enqueued,
            "duplicates": duplicates,
            "errors": errors,
            "lines_considered": len(selected),
            "checkpoint": checkpoint,
            "rotated_or_truncated": rotated,
        }
    except PermissionError as exc:
        result = {**base, "status": "permission_denied", "error": str(exc)}
    store.update_collector_status(
        collector_name,
        str(source),
        str(result["status"]),
        int(result["events_enqueued"]),
        result,
        environment_id,
        source_id,
    )
    return result
