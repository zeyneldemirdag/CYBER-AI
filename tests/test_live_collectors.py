from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.collectors import collect_cloudflare_drop_folder, collect_windows_firewall_packets
from live_pipeline.store import LiveEventStore
from run_sprint42_live_collectors import run_once


def _windows_log(path: Path) -> None:
    path.write_text(
        "\n".join(
            [
                "#Version: 1.5",
                "#Time Format: Local",
                "#Fields: date time action protocol src-ip dst-ip src-port dst-port size tcpflags tcpsyn tcpack tcpwin icmptype icmpcode info path pid",
                "2026-06-21 12:00:00 DROP TCP 203.0.113.4 192.0.2.5 50000 443 60 S 1 0 1000 - - - RECEIVE 42",
                "2026-06-21 12:00:00 DROP TCP 203.0.113.4 192.0.2.5 50000 443 60 S 1 0 1000 - - - RECEIVE 42",
                "2026-06-21 12:00:03 DROP UDP 203.0.113.4 192.0.2.5 53000 53 80 - - - - - - - RECEIVE 42",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def _cloudflare_export(path: Path) -> None:
    path.write_text(
        json.dumps(
            [
                {
                    "datetime": "2026-06-21T12:01:00Z",
                    "clientIP": "203.0.113.8",
                    "clientRequestHTTPHost": "taxi.example",
                    "clientRequestPath": "/",
                    "clientRequestQuery": "?gad_campaignid=campaign-1&gclid=private-token",
                    "clientRefererHost": "www.google.com",
                    "rayName": "ray-live-1",
                    "action": "managed_challenge",
                },
                {
                    "datetime": "2026-06-21T12:01:05Z",
                    "clientIP": "203.0.113.8",
                    "clientRequestHTTPHost": "taxi.example",
                    "clientRequestPath": "/.env",
                    "clientRequestQuery": "",
                    "rayName": "ray-live-2",
                    "action": "block",
                },
            ]
        ),
        encoding="utf-8",
    )


def test_windows_collector_tails_and_preserves_identical_records(tmp_path: Path) -> None:
    source = tmp_path / "pfirewall.log"
    _windows_log(source)
    store = LiveEventStore(tmp_path / "live.db")

    first = collect_windows_firewall_packets(source, store)
    second = collect_windows_firewall_packets(source, store)

    assert first["events_enqueued"] == 3
    assert second["events_enqueued"] == 0
    assert store.count("events") == 3


def test_cloudflare_drop_collector_deduplicates_file_hash_and_hashes_click_id(tmp_path: Path) -> None:
    inbox = tmp_path / "cloudflare"
    inbox.mkdir()
    _cloudflare_export(inbox / "events.json")
    store = LiveEventStore(tmp_path / "live.db")

    first = collect_cloudflare_drop_folder(inbox, store)
    second = collect_cloudflare_drop_folder(inbox, store)

    assert first["events_enqueued"] == 2
    assert second["duplicate_files"] == 1
    with sqlite3.connect(store.path) as connection:
        raw_payloads = "\n".join(row[0] for row in connection.execute("SELECT raw_json FROM events"))
    assert "private-token" not in raw_payloads
    assert "ad_click_id_hash" in raw_payloads


def test_collector_runner_safe_falls_back_and_updates_live_graph(tmp_path: Path) -> None:
    fallback = tmp_path / "private" / "windows_firewall_packet.log"
    fallback.parent.mkdir()
    _windows_log(fallback)
    inbox = tmp_path / "cloudflare"
    inbox.mkdir()
    _cloudflare_export(inbox / "events.json")

    report = run_once(
        db_path=tmp_path / "live.db",
        windows_path=tmp_path / "missing-system.log",
        windows_fallback_path=fallback,
        cloudflare_inbox=inbox,
        live_report_dir=tmp_path / "live-report",
        collector_report_dir=tmp_path / "collector-report",
    )

    assert report["collectors"]["windows_firewall_system"]["status"] == "missing_source"
    assert report["collectors"]["windows_firewall_export"]["events_enqueued"] == 3
    assert report["collectors"]["cloudflare_drop_folder"]["events_enqueued"] == 2
    assert report["processing"]["events_processed"] == 5
    assert report["live_state"]["temporal_links"] > 0
    assert report["live_state"]["event_sources"]["windows_firewall_export"] == 3
    assert report["live_state"]["event_sources"]["cloudflare_drop_folder"] == 2
    assert report["automatic_response_performed"] is False


def test_live_summary_exposes_collector_health_without_credentials(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")
    result = collect_windows_firewall_packets(tmp_path / "missing.log", store)
    summary = store.summary()

    assert result["status"] == "missing_source"
    assert summary["collectors"][0]["collector_name"] == "windows_firewall_packets"
    assert summary["collectors"][0]["status"] == "missing_source"
