# Cyber TGNN AI - Final Technical Report

## Executive Summary

Cyber TGNN AI is a defensive graph-temporal analyst-support MVP for enriching security telemetry with graph construction, temporal analysis, anomaly scoring, candidate-chain analysis, neural temporal baselines, and evidence-aware model routing.

## Scope and Non-Claims

- not production-ready
- not SIEM replacement
- not SOAR replacement
- not APT detection
- not confirmed compromise detection
- not actor attribution
- no automated response

## System Architecture

- dataset adapters convert source-specific exports into a standard event schema.
- preprocessing cleans logs and creates stable event IDs.
- graph construction builds event-centered and entity-expanded graph tables.
- temporal processing creates windowed temporal edge streams.
- baseline ML and graph-enriched ML evaluate cautious detection prototypes.
- GNN-ready exports and static graph prototypes prepare neural graph experiments.
- TGNN-style temporal memory MVP explores temporal node memory without claiming full TGN/TGAT.
- anomaly, correlation, candidate-chain, SOC, MITRE, quality, dashboard, and decision-router layers package analyst-support outputs.

## Decision Router Snapshot

- predictions_loaded: 8910
- router_f1: 0.915702479338843
- best_single_model_f1: 0.896904288554388
- router_gain_over_best_single_f1: 0.018798190784454993
- high_confidence_precision: 0.9382716049382716
- abstention_rate: 0.17542087542087542

## Validation Snapshot

Validation result should be checked in PROJECT_STATUS.md.

## Limitations

The project uses controlled and synthetic benchmarks in several stages. It is a reviewable MVP/demo package, not production SOC detection evidence.

## Caution

Cyber TGNN AI is a defensive analyst-support MVP. It is not production-ready, not SIEM/SOAR replacement, not APT detection, not confirmed compromise detection, not actor attribution, and does not execute automated response.
