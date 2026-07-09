# Cyber TGNN AI Reviewer Summary

Cyber TGNN AI is a defensive cybersecurity research MVP that converts exported security telemetry into graph-temporal evidence for analyst review.

## What It Does

- Adapts cybersecurity exports into a standard event schema.
- Builds event-centered and entity-expanded graph tables.
- Creates temporal edges, event-to-event continuity links, and TGNN-style memory features.
- Produces cautious SOC-style triage, anomaly, MITRE-mapping, recommendation, and dashboard outputs.
- Supports analyst feedback capture and readiness review before any threshold tuning discussion.

## Why It Matters

Most basic log dashboards show isolated events. Cyber TGNN AI focuses on relationship and time context: which events are connected, which entities reappear, which paths are rare, and whether temporal memory or graph context changes analyst triage.

## Current State

- Research/demo MVP.
- Private GitHub reviewer package prepared.
- Validation result: `python -m pytest` -> `334 passed`.
- Web demo: `web_demo/index.html`.
- Live mode: local shadow-mode only.

## Boundaries

The project does not confirm attacks, confirm compromise, attribute actors, claim APT detection, replace SIEM/SOAR platforms, execute automated response, or claim production readiness.

## Best Reviewer Path

1. Read `README.md`.
2. Open `web_demo/index.html`.
3. Review `docs/github_release_readiness.md`.
4. Run `python -m pytest`.
5. Read `PROJECT_STATUS.md` for sprint-by-sprint status.
