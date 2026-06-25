# Cyber TGNN AI Portfolio Case Study

## Project Title

Cyber TGNN AI: Defensive Graph-Temporal Security Intelligence MVP

## Short Summary

Cyber TGNN AI is a defensive MVP/demo that transforms exported security telemetry into graph-temporal analyst-support outputs.

## My Role

I designed and implemented the end-to-end MVP pipeline, adapters, graph/temporal outputs, benchmark workflows, decision router, dashboard exports, pilot intake, release package, and writing package.

## Problem

Security telemetry is fragmented across sources and difficult to review as connected behavior.

## Technical Architecture

Adapters -> schema normalization -> preprocessing -> graph/temporal outputs -> baseline/temporal signals -> decision router -> dashboard/handoff.

## Key Modules

Dataset adapters, preprocessing, graph builders, temporal builders, GNN-ready exports, TGNN-style memory MVP, anomaly scoring, candidate chain analysis, decision router, dashboard, pilot intake, release audit.

## Experiments

Controlled baseline comparisons, graph-enriched features, static graph prototype, neural temporal baselines, hard-negative benchmark, cold-start evaluation, pilot sample E2E.

## Results

| Area | Result |
| --- | --- |
| Validation | 227 passed |
| Decision router F1 | 0.915702479338843 |
| Best single model F1 | 0.896904288554388 |
| High-confidence precision | 0.9382716049382716 |
| Pilot sample E2E | completed |
| Release bundle created | True |


## Dashboard

Read-only dashboard and decision router page show analyst-support outputs and caution language.

## What I Learned

The project shows the importance of evaluation protocols, identity memorization checks, uncertainty handling, claim control, and reviewer-friendly packaging.

## Limitations

The system is not production-ready and does not claim APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated blocking. Current results are limited to controlled/synthetic examples, limited pilot packs, and local benchmark outputs; real-world validation is still required.

## Future Work

Future work includes real pilot-export validation, larger benchmarks, analyst feedback, Docker validation, and canonical TGN/TGAT experiments only if justified.
