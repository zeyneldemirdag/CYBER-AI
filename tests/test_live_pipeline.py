from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.api import create_server
from live_pipeline.engine import LiveGraphEngine
from live_pipeline.file_ingest import ingest_appended_jsonl
from live_pipeline.store import LiveEventStore
from run_sprint41_live_pipeline import build_lab_events, run_once


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def test_append_ingestion_checkpoint_and_deduplication(tmp_path: Path) -> None:
    source = tmp_path / "events.jsonl"
    rows = build_lab_events()[:2]
    _write_jsonl(source, rows)
    store = LiveEventStore(tmp_path / "live.db")

    first = ingest_appended_jsonl(source, store, "test")
    second = ingest_appended_jsonl(source, store, "test")
    with source.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(build_lab_events()[2]) + "\n")
    third = ingest_appended_jsonl(source, store, "test")

    assert first["events_enqueued"] == 2
    assert second["events_enqueued"] == 0
    assert third["events_enqueued"] == 1
    assert store.count("events") == 3


def test_partial_jsonl_line_waits_for_completion(tmp_path: Path) -> None:
    source = tmp_path / "partial.jsonl"
    source.write_text(json.dumps(build_lab_events()[0]), encoding="utf-8")
    store = LiveEventStore(tmp_path / "live.db")

    incomplete = ingest_appended_jsonl(source, store, "partial")
    with source.open("a", encoding="utf-8") as stream:
        stream.write("\n")
    complete = ingest_appended_jsonl(source, store, "partial")

    assert incomplete["events_enqueued"] == 0
    assert complete["events_enqueued"] == 1
    assert store.count("ingestion_errors") == 0


def test_incremental_engine_builds_graph_links_and_memory(tmp_path: Path) -> None:
    source = tmp_path / "events.jsonl"
    _write_jsonl(source, build_lab_events())
    store = LiveEventStore(tmp_path / "live.db")
    ingest_appended_jsonl(source, store, "test")

    result = LiveGraphEngine(store).process_pending()
    summary = store.summary()

    assert result["events_processed"] == 18
    assert summary["event_status"] == {"processed": 18}
    assert summary["nodes"] > 18
    assert summary["graph_edges"] > 18
    assert summary["temporal_links"] > 0
    assert summary["entity_memories"] > 0
    assert summary["automatic_response"] is False
    assert summary["confirmed_attack_detection"] is False


def test_read_only_api_exposes_safe_summary_and_rejects_post(tmp_path: Path) -> None:
    source = tmp_path / "events.jsonl"
    _write_jsonl(source, build_lab_events()[:3])
    db_path = tmp_path / "live.db"
    run_once(source, db_path, tmp_path / "reports", "test")
    server = create_server(db_path, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        summary = json.loads(urllib.request.urlopen(f"http://{host}:{port}/summary", timeout=5).read())
        events = json.loads(urllib.request.urlopen(f"http://{host}:{port}/events", timeout=5).read())
        request = urllib.request.Request(f"http://{host}:{port}/summary", data=b"{}", method="POST")
        try:
            urllib.request.urlopen(request, timeout=5)
            raise AssertionError("POST should not be accepted")
        except urllib.error.HTTPError as exc:
            assert exc.code == 405
    finally:
        server.shutdown()
        server.server_close()

    assert summary["read_only_api"] is True
    assert events
    assert "src_ip" not in events[0]


def test_sprint41_runner_exports_reproducible_snapshot(tmp_path: Path) -> None:
    source = tmp_path / "events.jsonl"
    _write_jsonl(source, build_lab_events())
    report_dir = tmp_path / "reports"

    first = run_once(source, tmp_path / "live.db", report_dir, "test")
    second = run_once(source, tmp_path / "live.db", report_dir, "test")

    assert first["processing"]["events_processed"] == 18
    assert second["processing"]["events_processed"] == 0
    assert second["live_state"]["events"] == 18
    assert (report_dir / "live_summary.json").exists()
    assert (report_dir / "recent_events.json").exists()
    assert (report_dir / "recent_temporal_links.json").exists()
    assert (report_dir / "pipeline_run_summary.json").exists()


@pytest.mark.parametrize(
    "path, body, expected_error",
    [
        ("/events?limit=invalid", None, "invalid_limit"),
        ("/feedback", b"[]", "payload_must_be_object"),
        ("/feedback", b"null", "payload_must_be_object"),
        ("/feedback", b'"text"', "payload_must_be_object"),
    ],
)
def test_api_rejects_invalid_input_and_remains_available(
    tmp_path: Path, path: str, body: bytes | None, expected_error: str
) -> None:
    feedback_dir = tmp_path / "feedback"
    server = create_server(tmp_path / "live.db", port=0, feedback_dir=feedback_dir)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    base_url = f"http://{host}:{port}"
    try:
        request = urllib.request.Request(base_url + path, data=body)
        with pytest.raises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=5)
        assert caught.value.code == 400
        assert json.loads(caught.value.read())["error"] == expected_error
        with urllib.request.urlopen(base_url + "/health", timeout=5) as response:
            assert json.loads(response.read())["status"] == "ok"
        assert not feedback_dir.exists()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
