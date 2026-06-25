# Cyber TGNN AI

## One-Sentence Summary

Defensive AI MVP for graph-temporal security intelligence, analyst-support decision routing, and read-only SOC decision cards.

## Problem

Security telemetry is fragmented across firewall, SIEM, endpoint, web, and authentication exports. Analysts need context, relationships, timing, and cautious prioritization.

## Solution

Cyber TGNN AI standardizes exported logs, anonymizes sensitive values, builds event/entity graphs, adds temporal views, compares model signals, and presents candidate triage outputs through a dashboard and handoff package.

## Architecture

Adapters -> preprocessing -> graph construction -> temporal edges -> baseline/static/temporal features -> anomaly and decision layers -> dashboard and handoff package.

## Key Features

- Defensive AI MVP
- Graph-temporal security intelligence
- Analyst-support decision router
- SOC decision cards
- Pilot sample intake and anonymization
- Release and handoff packaging

## Technical Stack

Python, pandas, numpy, scikit-learn, networkx, pytest, static HTML/CSS/JavaScript.

## Key Metrics

- Current validation: 221+ tests after Sprint-33
- Pilot sample E2E: 6 generated sources, 6 schemas detected, 6 files anonymized
- Handoff quick check: dashboard ready, pilot sample ready, release candidate ready

## Demo Screenshot Placeholders

- Dashboard overview screenshot
- Decision router cards screenshot
- Pilot sample report screenshot
- Graph/temporal output screenshot

## What I Built

I built the adapters, graph pipeline, temporal outputs, baseline comparisons, TGNN-style memory MVP, anomaly triage, decision router, dashboard exports, pilot intake workflow, and release handoff tooling.

## Limitations

Not production-ready. Not APT detection. No confirmed compromise claim. No actor attribution. No SIEM/SOAR replacement. No automated response.

## Future Work

Real pilot exports, larger benchmark evaluation, stronger temporal neural modeling, controlled SOC feedback, and careful deployment-readiness analysis.
