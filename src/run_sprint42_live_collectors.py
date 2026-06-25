from __future__ import annotations

import argparse
import json
import threading
import time
from pathlib import Path

from live_pipeline.api import create_server
from live_pipeline.collectors import collect_cloudflare_drop_folder, collect_windows_firewall_packets
from live_pipeline.engine import LiveGraphEngine
from live_pipeline.store import LiveEventStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SYSTEM_WINDOWS_LOG = Path(r"C:\Windows\System32\LogFiles\Firewall\pfirewall.log")
FALLBACK_WINDOWS_LOG = PROJECT_ROOT / "data" / "pilot" / "raw" / "private" / "windows_firewall_packet.log"
CLOUDFLARE_INBOX = PROJECT_ROOT / "data" / "live" / "inbox" / "cloudflare"
LIVE_DB = PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db"
LIVE_REPORT = PROJECT_ROOT / "reports" / "live_pipeline"
COLLECTOR_REPORT = PROJECT_ROOT / "reports" / "live_collectors"


def run_once(
    db_path: str | Path = LIVE_DB,
    windows_path: str | Path = SYSTEM_WINDOWS_LOG,
    windows_fallback_path: str | Path | None = FALLBACK_WINDOWS_LOG,
    cloudflare_inbox: str | Path = CLOUDFLARE_INBOX,
    live_report_dir: str | Path = LIVE_REPORT,
    collector_report_dir: str | Path = COLLECTOR_REPORT,
    bootstrap_lines: int = 500,
) -> dict[str, object]:
    store = LiveEventStore(db_path)
    migration = store.migrate_environment_isolation()
    system_windows = collect_windows_firewall_packets(
        windows_path,
        store,
        bootstrap_lines=bootstrap_lines,
        collector_name="windows_firewall_system",
    )
    fallback_windows = None
    if system_windows["status"] in {"permission_denied", "missing_source"} and windows_fallback_path:
        fallback_windows = collect_windows_firewall_packets(
            windows_fallback_path,
            store,
            bootstrap_lines=bootstrap_lines,
            collector_name="windows_firewall_export",
        )
    cloudflare = collect_cloudflare_drop_folder(cloudflare_inbox, store)
    processing = LiveGraphEngine(store).process_pending(limit=5000)
    live_state = LiveGraphEngine(store).export_snapshot(live_report_dir)
    report = {
        "mode": "read_only_shadow",
        "environment_migration": migration,
        "collectors": {
            "windows_firewall_system": system_windows,
            "windows_firewall_export": fallback_windows,
            "cloudflare_drop_folder": cloudflare,
        },
        "processing": processing,
        "live_state": live_state,
        "credentials_used": False,
        "automatic_response_performed": False,
        "confirmed_attack_detection": False,
        "production_ready": False,
    }
    output = Path(collector_report_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "collector_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def watch(args: argparse.Namespace) -> None:
    server = create_server(args.db, args.api_host, args.api_port)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"live_api=http://{args.api_host}:{args.api_port}")
    print(f"cloudflare_inbox={args.cloudflare_inbox}")
    try:
        while True:
            result = run_once(
                args.db,
                args.windows_path,
                args.windows_fallback_path,
                args.cloudflare_inbox,
                args.live_report_dir,
                args.collector_report_dir,
                args.bootstrap_lines,
            )
            new_events = sum(
                int(item.get("events_enqueued", 0))
                for item in result["collectors"].values()
                if isinstance(item, dict)
            )
            if new_events or result["processing"]["events_processed"]:
                print(json.dumps(result, indent=2), flush=True)
            time.sleep(max(0.5, args.poll_seconds))
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run authorized local live collectors for Cyber TGNN AI.")
    parser.add_argument("--db", default=str(LIVE_DB))
    parser.add_argument("--windows-path", default=str(SYSTEM_WINDOWS_LOG))
    parser.add_argument("--windows-fallback-path", default=str(FALLBACK_WINDOWS_LOG))
    parser.add_argument("--cloudflare-inbox", default=str(CLOUDFLARE_INBOX))
    parser.add_argument("--live-report-dir", default=str(LIVE_REPORT))
    parser.add_argument("--collector-report-dir", default=str(COLLECTOR_REPORT))
    parser.add_argument("--bootstrap-lines", type=int, default=500)
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--poll-seconds", type=float, default=5.0)
    parser.add_argument("--api-host", default="127.0.0.1")
    parser.add_argument("--api-port", type=int, default=8765)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.watch:
        watch(args)
    else:
        print(
            json.dumps(
                run_once(
                    args.db,
                    args.windows_path,
                    args.windows_fallback_path,
                    args.cloudflare_inbox,
                    args.live_report_dir,
                    args.collector_report_dir,
                    args.bootstrap_lines,
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
