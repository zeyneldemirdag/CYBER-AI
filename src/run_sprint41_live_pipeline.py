from __future__ import annotations

import argparse
import json
import threading
import time
from pathlib import Path

from live_pipeline.api import create_server
from live_pipeline.engine import LiveGraphEngine
from live_pipeline.file_ingest import ingest_appended_jsonl
from live_pipeline.store import LiveEventStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def build_lab_events() -> list[dict[str, object]]:
    events = []
    for index in range(18):
        repeated = 5 <= index <= 13
        source = "203.0.113.70" if repeated else f"198.51.100.{index + 1}"
        event_type = ["connect", "dns_query", "file_create"][index % 3] if repeated else "connect"
        events.append(
            {
                "source_log_id": f"live-lab-{index + 1:04d}",
                "timestamp": f"2026-06-21T12:{index:02d}:00Z",
                "src_ip": source,
                "dst_ip": "192.0.2.10",
                "user": "analyst" if repeated else "unknown_user",
                "host": "lab-host",
                "event_type": event_type,
                "action": "observed",
                "label": "unknown",
                "attack_type": "unknown",
                "session_id": "session-repeated" if repeated else f"session-{index:02d}",
                "request_path": f"/lab/path-{index % 4}" if repeated else "/",
            }
        )
    return events


def ensure_lab_jsonl(path: Path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(event, separators=(",", ":")) for event in build_lab_events()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_once(
    input_path: str | Path,
    db_path: str | Path,
    output_dir: str | Path,
    source_name: str = "live_lab",
) -> dict[str, object]:
    store = LiveEventStore(db_path)
    ingestion = ingest_appended_jsonl(input_path, store, source_name)
    engine = LiveGraphEngine(store)
    processing = engine.process_pending()
    summary = engine.export_snapshot(output_dir)
    run_summary = {
        "input_path": str(Path(input_path)),
        "database_path": str(Path(db_path)),
        "ingestion": ingestion,
        "processing": processing,
        "live_state": summary,
        "mode": "read_only_shadow",
        "model_training_performed": False,
        "automatic_response_performed": False,
        "production_ready": False,
    }
    output = Path(output_dir)
    (output / "pipeline_run_summary.json").write_text(json.dumps(run_summary, indent=2), encoding="utf-8")
    return run_summary


def watch(
    input_path: Path,
    db_path: Path,
    output_dir: Path,
    source_name: str,
    poll_seconds: float,
    api_host: str,
    api_port: int,
) -> None:
    server = create_server(db_path, api_host, api_port)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"live_api=http://{api_host}:{api_port}")
    print(f"watching={input_path}")
    try:
        while True:
            summary = run_once(input_path, db_path, output_dir, source_name)
            if summary["ingestion"].get("events_enqueued") or summary["processing"].get("events_processed"):
                print(json.dumps(summary, indent=2), flush=True)
            time.sleep(max(0.25, poll_seconds))
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local incremental graph-temporal live pipeline.")
    parser.add_argument("--input")
    parser.add_argument("--db", default=str(PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db"))
    parser.add_argument("--output-dir", default=str(PROJECT_ROOT / "reports" / "live_pipeline"))
    parser.add_argument("--source-name", default="live_lab")
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    parser.add_argument("--api-host", default="127.0.0.1")
    parser.add_argument("--api-port", type=int, default=8765)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    default_input = PROJECT_ROOT / "data" / "live" / "live_lab_events.jsonl"
    input_path = Path(args.input) if args.input else default_input
    if not args.input:
        ensure_lab_jsonl(input_path)
    if args.watch:
        watch(
            input_path,
            Path(args.db),
            Path(args.output_dir),
            args.source_name,
            args.poll_seconds,
            args.api_host,
            args.api_port,
        )
    else:
        print(json.dumps(run_once(input_path, args.db, args.output_dir, args.source_name), indent=2))


if __name__ == "__main__":
    main()
