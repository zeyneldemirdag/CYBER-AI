from __future__ import annotations

import json
from pathlib import Path

from .store import LiveEventStore


def ingest_appended_jsonl(
    input_path: str | Path,
    store: LiveEventStore,
    source_name: str = "local_jsonl",
) -> dict[str, int | bool]:
    path = Path(input_path).resolve()
    if not path.exists():
        return {"source_available": False, "lines_seen": 0, "events_enqueued": 0, "duplicates": 0, "errors": 0}

    source_key = str(path)
    size = path.stat().st_size
    offset = store.checkpoint(source_key)
    rotated_or_truncated = size < offset
    if rotated_or_truncated:
        offset = 0

    with path.open("rb") as stream:
        stream.seek(offset)
        payload = stream.read()

    complete_bytes = 0
    lines = payload.splitlines(keepends=True)
    if lines and not lines[-1].endswith((b"\n", b"\r")):
        lines = lines[:-1]

    enqueued = duplicates = errors = 0
    for raw_line in lines:
        line_offset = offset + complete_bytes
        complete_bytes += len(raw_line)
        text = raw_line.decode("utf-8", errors="replace").strip()
        if not text:
            continue
        try:
            event = json.loads(text)
            if not isinstance(event, dict):
                raise ValueError("JSONL line must contain an object")
            if store.enqueue(event, source_name):
                enqueued += 1
            else:
                duplicates += 1
        except (json.JSONDecodeError, ValueError) as exc:
            store.record_ingestion_error(source_key, line_offset, str(exc))
            errors += 1

    store.update_checkpoint(source_key, offset + complete_bytes, size)
    return {
        "source_available": True,
        "lines_seen": len(lines),
        "events_enqueued": enqueued,
        "duplicates": duplicates,
        "errors": errors,
        "rotated_or_truncated": rotated_or_truncated,
        "checkpoint": offset + complete_bytes,
    }
