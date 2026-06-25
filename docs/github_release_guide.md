# GitHub / Repository Release Guide

## Repository Positioning

Cyber TGNN AI is a defensive analyst-support MVP for graph-temporal security telemetry review.

## What To Include

- `src/`
- `tests/`
- `docs/`
- `web_demo/`
- `demo_package/`
- `handoff_package/`
- `data/pilot/raw/sample_pack/`
- `requirements.txt`
- `scripts/`

## What Not To Include

- Real pilot data
- Secrets
- Credentials
- Private anonymization mappings
- Private keys
- Tokens
- Large unnecessary generated files

## Suggested Repository Description

Defensive graph-temporal cybersecurity AI MVP for log adaptation, graph/temporal analysis, analyst-support routing, and read-only SOC-style demo review.

## Suggested README Header

Cyber TGNN AI is a defensive MVP/demo that converts exported security telemetry into graph-temporal analyst-support outputs with cautious SOC-style review artifacts.

## Demo Commands

```bash
scripts/setup_dev.ps1
scripts/run_demo.ps1
scripts/run_tests.ps1
```

Unix:

```bash
sh scripts/setup_dev.sh
sh scripts/run_demo.sh
sh scripts/run_tests.sh
```

## Required Caution

Do not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, or automated response.
