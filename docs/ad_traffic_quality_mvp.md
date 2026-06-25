# Advertising Traffic Quality MVP

This module extends Cyber TGNN AI with post-click graph-temporal advertising traffic quality analysis.

It correlates advertising click identifiers, campaign IDs, source IPs, sessions, privacy-preserving device identifiers, request paths, challenge outcomes, and observed conversions. It produces explainable traffic-quality scores, temporal click links, candidate click chains, and cautious analyst recommendations.

## Input schema

- `timestamp`
- `click_id`
- `campaign_id`
- `source_ip`
- `session_id`
- `device_id`
- `request_path`
- `conversion`
- `challenge_outcome`
- optional: `country`, `asn`, `user_agent`, `referrer`

## Run

```bash
python src/run_sprint40_ad_traffic_quality.py
```

When no input is supplied, the runner creates a deterministic synthetic laboratory sample. Real deployment requires privacy review, consent-aware collection, retention controls, pseudonymization, advertising click identifiers, and verified conversion instrumentation.

## Boundaries

- Post-click analysis cannot guarantee prevention of advertising billing.
- Scores do not confirm click fraud or malicious intent.
- No visitor, IP, campaign, or advertising account is changed automatically.
- Cloudflare firewall telemetry alone is insufficient for advertising attribution.
- Effectiveness must be measured through a real shadow-mode pilot, false-positive review, verified conversions, and advertising-platform adjustments.
