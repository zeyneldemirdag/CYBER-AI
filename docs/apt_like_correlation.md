# APT-Like Multi-Stage Behavior Correlation Prototype

## Purpose

Sprint-23 evaluates Sprint-22 correlated telemetry clusters for possible multi-stage behavior. It maps events to cautious `_like` stages, builds candidate chains, reports missing evidence and alternative explanations, and creates analyst-oriented investigation timelines.

## Positioning

- Not APT detection.
- Not campaign attribution.
- Not common actor attribution.
- Not confirmed compromise.
- Not production detection.
- Analyst decision-support only.
- No automated response actions.

## Candidate Stages

The taxonomy uses `_like` stage names such as `reconnaissance_like`, `credential_access_like`, `valid_account_or_access_like`, `privilege_escalation_like`, and `lateral_movement_like`. These are possible behavior categories, not confirmed ATT&CK activity.

## Chain Scoring

Candidate chain scores are deterministic and interpretable. Components include stage coverage, sequence coherence, cross-source evidence, correlation support, anomaly support, temporal consistency, entity continuity, and evidence quality. Same IP, cluster size, or stage count alone cannot create a critical chain.

## Missing Evidence

Every candidate chain reports absent evidence such as no endpoint execution evidence, no persistence evidence, no second host activity, no outbound C2-like behavior, no data access evidence, no exfiltration evidence, and no real attribution evidence.

## Alternative Explanations

Outputs include benign alternatives such as unrelated administrative activity, user typo followed by valid login, automated health checks, benign vulnerability scanning, synthetic lab event coincidence, shared NAT/VPN/proxy IP, and normal IT maintenance.

## Analyst Timeline

The timeline summarizes what occurred, why the events may be related, strongest and weakest evidence, missing evidence, alternative explanations, and recommended defensive analyst checks.

## Limitations

- Controlled lab telemetry.
- Heuristic stage mapping.
- Heuristic scoring.
- No model calibration.
- No EDR/DNS/proxy/real endpoint depth.
- No real attribution.
- No automated response.

## Future Work

- Real lab telemetry.
- Splunk/Wazuh export validation.
- DNS/proxy/EDR integration.
- Anomaly-score enrichment.
- Full neural TGN/TGAT.
- Benchmark and ablation study.
