# Live Source Collectors

Sprint-42 connects authorized local telemetry sources to the Sprint-41 persistent live queue.

## Windows Firewall packet collector

The collector tails Microsoft Windows Firewall text logs, preserves byte checkpoints, converts packet rows to the standard Cyber TGNN AI event schema, and updates collector health.

The protected system log normally requires an elevated export process. The collector does not bypass Windows ACLs. When direct access is denied, the runner can consume the existing private export at `data/pilot/raw/private/windows_firewall_packet.log`.

## Cloudflare drop-folder collector

Place authorized Cloudflare Firewall Events JSON exports under:

```text
data/live/inbox/cloudflare/
```

The folder is git-ignored. Files are deduplicated by SHA-256, normalized with the existing Cloudflare adapter, and sent to the same live queue. Advertising click tokens are never copied into live storage; only truncated SHA-256 identifiers are retained.

## Run

One collection pass:

```bash
python src/run_sprint42_live_collectors.py
```

Continuous collection and read-only API:

```bash
python src/run_sprint42_live_collectors.py --watch
```

No credentials are required for drop-folder operation. This implementation does not perform live Cloudflare API or Logpush access and does not execute firewall or response changes.

## Boundaries

Collector health, graph links, and temporal memory values are observability signals. They do not confirm attacks, compromise, actor attribution, APT activity, or production readiness, and they do not replace SIEM/SOAR platforms.
