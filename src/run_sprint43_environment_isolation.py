from __future__ import annotations

import argparse
import json
from pathlib import Path

from live_pipeline.engine import LiveGraphEngine
from live_pipeline.environment_isolation import write_environment_audit
from live_pipeline.store import LiveEventStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(
    db_path: str | Path = PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db",
    live_report_dir: str | Path = PROJECT_ROOT / "reports" / "live_pipeline",
    isolation_report_dir: str | Path = PROJECT_ROOT / "reports" / "environment_isolation",
) -> dict[str, object]:
    store = LiveEventStore(db_path)
    migration = store.migrate_environment_isolation()
    engine = LiveGraphEngine(store)
    processed = 0
    links = 0
    while True:
        batch = engine.process_pending(limit=5000)
        processed += batch["events_processed"]
        links += batch["temporal_links_created"]
        if batch["events_processed"] == 0:
            break
    live_state = engine.export_snapshot(live_report_dir)
    audit = write_environment_audit(store, isolation_report_dir)
    result = {
        "migration": migration,
        "events_reprocessed": processed,
        "temporal_links_rebuilt": links,
        "live_state": live_state,
        "isolation_audit": audit,
        "automatic_response_performed": False,
        "production_ready": False,
    }
    output = Path(isolation_report_dir)
    (output / "pipeline_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrate and audit live graph environment isolation.")
    parser.add_argument("--db", default=str(PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db"))
    parser.add_argument("--live-report-dir", default=str(PROJECT_ROOT / "reports" / "live_pipeline"))
    parser.add_argument("--isolation-report-dir", default=str(PROJECT_ROOT / "reports" / "environment_isolation"))
    args = parser.parse_args()
    run(args.db, args.live_report_dir, args.isolation_report_dir)


if __name__ == "__main__":
    main()
