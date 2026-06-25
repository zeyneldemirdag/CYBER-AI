from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.analyst_feedback import build_review_context, record_feedback, summarize_feedback
from live_pipeline.api import create_server
from live_pipeline.engine import LiveGraphEngine
from live_pipeline.store import LiveEventStore
from run_sprint41_live_pipeline import build_lab_events
from run_web_demo_export import export_demo_data


def _processed_store(tmp_path: Path) -> tuple[LiveEventStore, str]:
    store = LiveEventStore(tmp_path / "live.db")
    for event in build_lab_events()[:4]:
        store.enqueue(event, "live_lab")
    LiveGraphEngine(store).process_pending()
    event_id = store.recent_events(1)[0]["event_id"]
    return store, event_id


def test_record_feedback_writes_local_audit_files_without_model_or_response_changes(tmp_path: Path) -> None:
    store, event_id = _processed_store(tmp_path)

    result = record_feedback(
        store,
        {"event_id": event_id, "analyst_verdict": "useful_signal", "confidence": "medium", "notes": "Needs follow-up."},
        tmp_path / "feedback",
    )

    assert result["saved"] is True
    assert result["feedback"]["model_changed"] is False
    assert result["feedback"]["response_action_performed"] is False
    assert result["feedback"]["confirmed_attack"] is False
    assert (tmp_path / "feedback" / "feedback_events.jsonl").exists()
    assert (tmp_path / "feedback" / "feedback_events.csv").exists()
    assert (tmp_path / "feedback" / "feedback_summary.json").exists()


def test_review_context_is_sanitized_and_contains_temporal_evidence(tmp_path: Path) -> None:
    store, event_id = _processed_store(tmp_path)

    context = build_review_context(store, event_id, tmp_path / "feedback")

    assert context["raw_entity_values_exposed"] is False
    assert "src_ip" not in context["event"]
    assert "dst_ip" not in context["event"]
    assert "user_name" not in context["event"]
    assert "feedback_options" in context
    assert "temporal_links" in context["evidence"]


def test_feedback_validation_rejects_unsupported_labels(tmp_path: Path) -> None:
    store, event_id = _processed_store(tmp_path)

    try:
        record_feedback(store, {"event_id": event_id, "analyst_verdict": "confirmed_attack"}, tmp_path / "feedback")
        raise AssertionError("unsupported labels should be rejected")
    except ValueError as exc:
        assert "unsupported analyst_verdict" in str(exc)


def test_feedback_summary_counts_labels(tmp_path: Path) -> None:
    store, event_id = _processed_store(tmp_path)
    record_feedback(store, {"event_id": event_id, "analyst_verdict": "false_positive", "confidence": "high"}, tmp_path / "feedback")

    summary = summarize_feedback(tmp_path / "feedback")

    assert summary["feedback_count"] == 1
    assert summary["verdict_counts"]["false_positive"] == 1
    assert summary["model_changed"] is False
    assert summary["response_action_performed"] is False


def test_live_api_accepts_feedback_only_on_feedback_endpoint(tmp_path: Path) -> None:
    store, event_id = _processed_store(tmp_path)
    server = create_server(tmp_path / "live.db", port=0, feedback_dir=tmp_path / "feedback")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        review = json.loads(urllib.request.urlopen(f"http://{host}:{port}/review?event_id={event_id}", timeout=5).read())
        request = urllib.request.Request(
            f"http://{host}:{port}/feedback",
            data=json.dumps({"event_id": event_id, "analyst_verdict": "needs_more_evidence"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        saved = json.loads(urllib.request.urlopen(request, timeout=5).read())
        blocked = urllib.request.Request(f"http://{host}:{port}/summary", data=b"{}", method="POST")
        try:
            urllib.request.urlopen(blocked, timeout=5)
            raise AssertionError("non-feedback POST should remain blocked")
        except urllib.error.HTTPError as exc:
            assert exc.code == 405
    finally:
        server.shutdown()
        server.server_close()

    assert review["raw_entity_values_exposed"] is False
    assert saved["saved"] is True


def test_web_demo_exports_analyst_feedback_summary() -> None:
    export_demo_data()

    summary_path = PROJECT_ROOT / "web_demo" / "demo_data" / "analyst_feedback_summary.json"
    manifest_path = PROJECT_ROOT / "web_demo" / "demo_data" / "demo_manifest.json"
    assert summary_path.exists()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert "analyst_feedback_summary.json" in manifest["demo_data_files"]
    assert summary["model_changed"] is False
    assert summary["response_action_performed"] is False
