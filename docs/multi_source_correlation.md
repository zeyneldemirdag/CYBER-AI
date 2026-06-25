# Multi-Source Telemetry Correlation

## Purpose

Sprint-22 adds an explainable correlation layer for events across Nginx access logs, Linux authentication logs, and Windows Security telemetry. The layer groups related telemetry using conservative entity normalization, time-windowed pairwise scores, sequence rules, and graph-style correlation outputs.

## Positioning

- Not a SIEM replacement.
- Not a SOAR replacement.
- Not APT detection.
- Not identity attribution.
- Analyst decision-support only.
- No automated response actions.

## Entity Resolution

Entity resolution is intentionally conservative. IPs, users, hosts, paths, and processes are normalized for matching, but the system does not infer that different IPs or differently named users belong to the same actor. VPN, proxy, NAT, and identity-provider ambiguity are not reversed or guessed.

## Correlation Signals

Correlation scores use interpretable signals:

- shared IP context
- shared user context
- shared host context
- path or process family
- temporal proximity
- possible event sequence
- graph relation context
- cross-source evidence

Labels and attack types can support reporting, but correlation is not based only on whether two events are labeled attack.

## Incident-Like Clusters

Clusters are connected components of possibly related events. They are analyst triage constructs, not confirmed incidents. A cluster may indicate that events deserve review because they share telemetry context or match a possible sequence rule.

## Limitations

- Current inputs are controlled sample lab telemetry.
- Scoring is deterministic and heuristic.
- No production calibration has been performed.
- Correlation does not prove real attribution.
- No automated response is executed.
- Changing VPN or proxy IPs cannot be reversed to reveal real IPs.
- Behavioral correlation does not prove common identity.

## Future Work

- Validate with richer real lab telemetry.
- Add Splunk/Wazuh export validation.
- Integrate anomaly scores as an optional supporting signal.
- Enrich possible MITRE tactic chains.
- Build an APT-like correlation prototype with cautious wording.
- Run a full TGN/TGAT experiment when neural dependencies and data quality are ready.
