# Inductive Cold-Start Temporal Generalization

## Purpose

Sprint-27 investigates the Sprint-26 unseen-entity failure mode. Sprint-26 showed that temporal memory can help in shared-entity and hard-negative settings, but it can fail badly when IP, user, host, or process identities are unseen during training.

## Cold-Start Problem

Temporal memory models can over-rely on previously observed node identities. When a new IP, user, host, or process appears at test time, the model may have no useful memory state for that entity. Sprint-27 treats this as an inductive cold-start problem rather than forcing temporal memory to win.

## Strategies

- zero memory: unseen node memory starts at zero.
- learned unknown: unseen nodes share a deterministic unknown-node initialization.
- type-aware memory: initial memory depends on node type such as IP, User, Host, Process, Path, Domain, Port, or Unknown.
- feature-based initialization: initial memory uses allowed pre-event context such as node type, telemetry source, event type, edge type, time of day, and first-seen direction.
- hybrid initialization: combines type-aware and feature-based initialization.
- rare-node fallback: maps rare or unseen nodes to a controlled rare-node bucket.

## Evaluation Protocols

Sprint-27 defines unseen IP, unseen user, unseen host, unseen process, mixed unseen entity, and shared-plus-unseen hard-negative protocols. These protocols preserve chronological ordering and treat scenario/stage/explanation fields as evaluation metadata only.

## First-K Event Evaluation

The first events after a new entity appears are the hardest cold-start point. Sprint-27 reports first-K metrics for K values of 1, 3, 5, and 10 to show whether a model stabilizes after observing a few events.

## Leakage Controls

Cold-start initialization must not use labels, attack types, scenario IDs, stage hints, explanation metadata, future event counts, or test tuning. Thresholds are selected from validation behavior only.

## Interpretation Rules

Temporal memory superiority is not assumed. Valid outcomes include improvement, no improvement, mixed results, or inconclusive results due to scale/runtime.

## Limitations

This benchmark uses synthetic controlled telemetry. It is useful for prototype stress testing and generalization analysis, but it does not establish production detection performance, APT detection, confirmed attack attribution, SIEM/SOAR replacement, or full TGN/TGAT capability.

## Sprint-28 Options

- canonical TGN-like architecture
- larger hard benchmark
- real Wazuh/Splunk telemetry
- DNS/proxy/endpoint expansion
- deployable SOC demo integration
