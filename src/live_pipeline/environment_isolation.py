from __future__ import annotations

import csv
import json
from pathlib import Path

from .store import LiveEventStore


def audit_environment_isolation(store: LiveEventStore) -> dict[str, object]:
    with store.connect() as connection:
        environments = [
            dict(row)
            for row in connection.execute(
                """
                SELECT environment_id, COUNT(*) event_count,
                       COUNT(DISTINCT source_id) source_count,
                       MIN(timestamp) first_seen, MAX(timestamp) last_seen
                FROM events GROUP BY environment_id ORDER BY environment_id
                """
            ).fetchall()
        ]
        link_environments = [
            dict(row)
            for row in connection.execute(
                "SELECT environment_id, COUNT(*) link_count FROM temporal_links GROUP BY environment_id ORDER BY environment_id"
            ).fetchall()
        ]
        cross_environment_links = int(
            connection.execute(
                """
                SELECT COUNT(*) FROM temporal_links l
                JOIN events source ON source.event_id = l.source_event_id
                JOIN events target ON target.event_id = l.target_event_id
                WHERE source.environment_id <> target.environment_id
                   OR l.environment_id <> source.environment_id
                   OR l.environment_id <> target.environment_id
                """
            ).fetchone()[0]
        )
        graph_environment_mismatches = int(
            connection.execute(
                """
                SELECT COUNT(*) FROM graph_edges edge
                JOIN events event ON event.event_id = edge.event_id
                WHERE edge.environment_id <> event.environment_id
                """
            ).fetchone()[0]
        )
        unassigned_events = int(
            connection.execute(
                "SELECT COUNT(*) FROM events WHERE environment_id IN ('', 'unassigned')"
            ).fetchone()[0]
        )
        cross_environment_node_ids = int(
            connection.execute(
                """
                SELECT COUNT(*) FROM (
                    SELECT node_id FROM nodes GROUP BY node_id HAVING COUNT(DISTINCT environment_id) > 1
                )
                """
            ).fetchone()[0]
        )
    valid = all(
        value == 0
        for value in (
            cross_environment_links,
            graph_environment_mismatches,
            unassigned_events,
            cross_environment_node_ids,
        )
    )
    return {
        "valid": valid,
        "environment_count": len(environments),
        "environments": environments,
        "temporal_links_by_environment": link_environments,
        "cross_environment_links": cross_environment_links,
        "graph_environment_mismatches": graph_environment_mismatches,
        "unassigned_events": unassigned_events,
        "cross_environment_node_ids": cross_environment_node_ids,
        "policy": "Graph nodes, entity memory, and temporal links are isolated by environment_id.",
        "caution": "Environment co-location in one database does not imply operational relationship or common attribution.",
    }


def write_environment_audit(store: LiveEventStore, output_dir: str | Path) -> dict[str, object]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    audit = audit_environment_isolation(store)
    (output / "environment_isolation_summary.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    with (output / "environment_inventory.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["environment_id", "event_count", "source_count", "first_seen", "last_seen"],
        )
        writer.writeheader()
        writer.writerows(audit["environments"])
    return audit
