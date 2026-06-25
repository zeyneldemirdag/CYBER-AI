# Hard-Negative Benchmark and Entity Generalization

## Purpose

Sprint-26 makes the chronological lab benchmark harder. The goal is to test whether static embeddings rely on entity identity memorization and whether temporal memory adds value under shared-entity, unseen-entity, and hard-negative lookalike conditions.

## Why Static Embedding May Win

Static embeddings can learn user, host, IP, or process identities that correlate with labels. This can look strong even when sequence learning is limited.

## Hard Negative Families

- benign_scanner_vs_web_probe
- admin_maintenance_vs_suspicious_execution
- backup_activity_vs_data_collection
- normal_auth_noise_vs_bruteforce
- health_check_vs_beacon_like
- shared_identity_normal_and_suspicious

## Entity Reuse Protocols

- separated_entities: easier mode with mostly separate normal/suspicious entities.
- shared_entities: same entities appear in normal and suspicious scenarios.
- unseen_test_entities: test contains entities not observed during training.
- mixed: shared and unseen entities together.

## Evaluation Protocols

- standard_chronological
- shared_entity_chronological
- unseen_entity_test
- hard_negative_focus
- scenario_family_holdout

## Leakage Controls

Evaluation metadata such as scenario ID, scenario type, difficulty level, hard-negative family, entity reuse group, stage hints, explanations, labels, and attack types are not model features.

## Metrics

Sprint-26 reports temporal gain over static embedding and MLP, hard-negative false positive reports, suspicious-lookalike recall reports, unseen-entity diagnostics, shared-entity diagnostics, and protocol-level comparisons.

## Interpretation Rules

Temporal memory superiority must not be forced. Static embedding may still dominate, MLP may be sufficient, or results may remain inconclusive due to scale/runtime.

## Limitations

The benchmark uses synthetic controlled telemetry and scenario templates. It is useful for prototype stress testing and artifact diagnosis, not production performance claims, APT detection, confirmed compromise, or full TGN/TGAT claims.

## Sprint-27 Options

Sprint-27 may expand the hard benchmark, validate on real Wazuh/Splunk exports, add DNS/proxy/endpoint data, implement a more canonical TGN-like architecture, or prepare a final technical report.
