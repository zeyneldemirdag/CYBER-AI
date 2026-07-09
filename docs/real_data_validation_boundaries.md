# Real Data Validation Boundaries

This document explains how current data sources should be interpreted when presenting Cyber TGNN AI.

## Evidence Levels

| Data source | Current role | What it can support | What it cannot support |
| --- | --- | --- | --- |
| Splunk Attack Data scenarios | Controlled scenario evidence | Event-chain construction, temporal continuity, explainable transitions | Real incident attribution or production SOC performance |
| Cloudflare firewall exports | Real blocked-edge telemetry | Anomaly triage, risky-source/path review, temporal bursts | Balanced ML benchmark, confirmed attacks, successful compromise |
| Windows Firewall/local live logs | Local real telemetry | Live ingestion, environment isolation, read-only analyst workflow | Ground-truth detection claims or enterprise pilot validation |
| CICIDS2017 flow-feature-only archive | Benchmark plumbing | Large adapter/graph/temporal pipeline validation | Real topology, real chronology, actor attribution, real-world temporal advantage |
| Synthetic sample/pilot packs | Regression and demo fixtures | Reproducible testing and cautious demos | Real-world detection performance |
| Advertising traffic-quality lab data | Optional side-case | Shadow-mode post-click triage concepts | Core cybersecurity detection claims or billing prevention |

## Current Main Claim

Allowed wording:

> Cyber TGNN AI is a tested graph-temporal analyst-support MVP for defensive cybersecurity telemetry.

Not allowed wording:

> Cyber TGNN AI is production-ready attack detection, APT detection, actor attribution, confirmed compromise evidence, or a SIEM/SOAR replacement.

## Human Verification Still Required

Academic submission and serious external evaluation still require:

- verified references,
- real pilot telemetry with privacy review,
- stable anonymized entities,
- preserved real timestamps,
- analyst feedback,
- false-positive analysis,
- comparison against operational baselines.

