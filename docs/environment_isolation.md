# Live Environment Isolation

Sprint-43 prevents unrelated telemetry environments from sharing graph nodes, temporal history, or entity memory.

## Current environments

- `taxi_site`: Cloudflare telemetry for the taxi website
- `local_windows`: authorized Windows Firewall telemetry from the local computer
- `lab_environment`: deterministic laboratory events

Every event stores both `environment_id` and `source_id`. Entity node identifiers hash the environment together with entity type and value. Temporal history queries require the same environment, and every graph edge, temporal link, memory row, and score carries its environment identity.

## Migration and audit

```bash
python src/run_sprint43_environment_isolation.py
```

The one-time migration preserves raw events, assigns known sources to environments, clears only derived graph/memory/link tables, and deterministically rebuilds them under the isolation policy.

Audit outputs:

- `reports/environment_isolation/environment_isolation_summary.json`
- `reports/environment_isolation/environment_inventory.csv`
- `reports/environment_isolation/pipeline_summary.json`

Validation fails conceptually if any cross-environment temporal link, graph-environment mismatch, unassigned event, or cross-environment node identity is found.

Co-location in one local SQLite database is a storage implementation detail. It does not imply common infrastructure, common actors, compromise, attribution, or permission to correlate unrelated environments.
