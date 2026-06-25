# Real Chronological Lab Benchmark Plan

## Purpose

Sprint-24D prepares a real chronological multi-source lab benchmark foundation for Sprint-25. The goal is to evaluate whether temporal memory helps when timestamps, entity continuity, and scenario structure are intentionally controlled.

## Scenario Types

The benchmark includes normal and suspicious/attack-like scenarios:

- normal_admin
- normal_web
- normal_backup
- web_probe_to_auth_attempt
- brute_force_then_success
- web_probe_auth_process
- lateral_movement_like
- data_collection_like
- benign_scanner
- maintenance_activity

## Telemetry Sources

Generated telemetry sources include Nginx, Linux auth, Windows Security, DNS, process, and firewall-style events.

## Entity Continuity

Persistent IP, user, host, process, domain, and path identities matter because temporal memory should be evaluated on continuity, not random isolated rows.

## Evaluation Metadata

`scenario_id`, `scenario_type`, and `stage_hint_for_evaluation_only` are evaluation metadata only. They must not be used as model features.

## Limitations

The generated lab benchmark is synthetic and controlled. It is not real enterprise telemetry, does not confirm attacks, and does not establish production readiness.

## Sprint-25 Plan

Sprint-25 should evaluate MLP, static embedding, and temporal memory models on the real chronological lab benchmark, then compare model outputs with correlation, anomaly, and candidate-chain layers.
