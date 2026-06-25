from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.engine import LiveGraphEngine
from live_pipeline.environment_isolation import audit_environment_isolation
from live_pipeline.store import LiveEventStore
from run_sprint43_environment_isolation import run


def _event(event_id: str, timestamp: str, environment_id: str) -> dict[str, object]:
    return {
        "source_log_id": event_id,
        "environment_id": environment_id,
        "source_id": "fixture_source",
        "timestamp": timestamp,
        "src_ip": "203.0.113.77",
        "dst_ip": "192.0.2.20",
        "user": "shared-user",
        "host": "shared-host",
        "event_type": "connect",
        "action": "observed",
        "label": "unknown",
        "attack_type": "unknown",
        "session_id": "same-looking-session",
    }


def test_same_entities_in_different_environments_do_not_link(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")
    store.enqueue(_event("a-1", "2026-06-21T12:00:00Z", "environment_a"), "fixture")
    store.enqueue(_event("b-1", "2026-06-21T12:00:01Z", "environment_b"), "fixture")

    LiveGraphEngine(store).process_pending()

    assert store.count("temporal_links") == 0
    with store.connect() as connection:
        ip_nodes = connection.execute("SELECT node_id, environment_id FROM nodes WHERE node_type = 'IP'").fetchall()
    assert len({row["node_id"] for row in ip_nodes}) == 4
    assert {row["environment_id"] for row in ip_nodes} == {"environment_a", "environment_b"}


def test_links_remain_available_inside_the_same_environment(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")
    store.enqueue(_event("a-1", "2026-06-21T12:00:00Z", "environment_a"), "fixture")
    store.enqueue(_event("b-1", "2026-06-21T12:00:01Z", "environment_b"), "fixture")
    store.enqueue(_event("a-2", "2026-06-21T12:00:30Z", "environment_a"), "fixture")

    LiveGraphEngine(store).process_pending()
    links = store.recent_links()

    assert len(links) == 1
    assert links[0]["environment_id"] == "environment_a"
    assert audit_environment_isolation(store)["valid"] is True


def test_same_source_log_id_can_exist_in_separate_environments(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")

    assert store.enqueue(_event("same-id", "2026-06-21T12:00:00Z", "environment_a"), "fixture")
    assert store.enqueue(_event("same-id", "2026-06-21T12:00:00Z", "environment_b"), "fixture")
    assert store.count("events") == 2


def test_sprint43_runner_rebuilds_and_writes_valid_audit(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")
    store.enqueue(_event("a-1", "2026-06-21T12:00:00Z", "environment_a"), "fixture")
    store.enqueue(_event("a-2", "2026-06-21T12:00:10Z", "environment_a"), "fixture")
    LiveGraphEngine(store).process_pending()

    result = run(tmp_path / "live.db", tmp_path / "live-report", tmp_path / "isolation-report")

    assert result["migration"]["rebuild_performed"] is True
    assert result["isolation_audit"]["valid"] is True
    assert result["isolation_audit"]["cross_environment_links"] == 0
    assert (tmp_path / "isolation-report" / "environment_isolation_summary.json").exists()
    assert (tmp_path / "isolation-report" / "environment_inventory.csv").exists()
