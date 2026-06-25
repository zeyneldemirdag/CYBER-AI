# Local Live Graph-Temporal Pipeline MVP

Sprint-41 adds a dependency-light local streaming foundation without changing the existing batch pipelines.

## Components

- Append-only JSONL watcher with byte checkpoints
- Deterministic event IDs and duplicate suppression
- SQLite-backed pending/processed event queue
- Incremental event/entity graph updates
- Bounded entity-aware temporal links
- Decayed entity memory and contextual temporal scores
- Read-only localhost API
- Static snapshot exports for the web demo

## One-shot laboratory run

```bash
python src/run_sprint41_live_pipeline.py
```

## Continuous local watch mode

```bash
python src/run_sprint41_live_pipeline.py --watch
```

The watcher monitors `data/live/live_lab_events.jsonl` by default. New complete JSON lines are ingested without reprocessing earlier lines. The read-only API is available on `http://127.0.0.1:8765` while watch mode is running.

API endpoints:

- `GET /health`
- `GET /summary`
- `GET /events?limit=50`
- `GET /links?limit=50`

The API binds to localhost, omits raw IP/user/entity values from event responses, rejects POST requests, and performs no response action.

## Input

Each JSONL object must include the standard Cyber TGNN AI event fields:

`timestamp`, `src_ip`, `dst_ip`, `user`, `host`, `event_type`, `action`, `label`, `attack_type`.

Optional context such as `session_id`, `device_id`, `click_id`, `process_id`, `file_path`, `domain`, `request_path`, and `ray_id` improves correlation.

## Boundaries

This is a local shadow-mode streaming foundation, not a production SIEM/SOAR replacement. Temporal links and memory scores are contextual analyst signals, not confirmed attacks, compromise, APT detection, actor attribution, or automated containment decisions.
