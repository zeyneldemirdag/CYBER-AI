# Real Chronological Lab Benchmark Evaluation

## Purpose

Sprint-25 moves beyond pseudo-temporal CICIDS plumbing by evaluating neural baselines on synthetic but chronological multi-source lab telemetry.

## Lab Benchmark

The benchmark includes Nginx, Linux auth, Windows Security, DNS, process, and firewall-style events. Scenarios preserve entity continuity across IPs, users, hosts, processes, domains, and request paths.

Labels are defensive research labels only. They do not confirm attacks or incidents.

## Scenario-Aware Splitting

The split is chronological and scenario-aware. A scenario should not cross train, validation, and test boundaries. Train contains earlier scenarios, validation contains middle scenarios, and test contains later scenarios.

## Leakage Controls

`scenario_id`, `scenario_type`, `stage_hint_for_evaluation_only`, labels, and attack types are excluded from input features. Stage hints and scenario IDs are evaluation metadata only.

## Model Comparison

Sprint-25 compares:

- MLP event baseline
- Static embedding baseline
- Neural temporal memory baseline

The temporal memory baseline is not a full TGN/TGAT implementation.

## Temporal Benefit

Temporal gain is computed as:

- temporal_gain_f1 = temporal_memory_mean_f1 - static_embedding_mean_f1
- temporal_gain_pr_auc = temporal_memory_mean_pr_auc - static_embedding_mean_pr_auc

Negative or inconclusive temporal gain is a valid outcome.

## Benign Lookalikes

The benchmark includes benign scanner, admin, maintenance, backup, software-update-like, and health-check-like behavior. False positives on benign lookalikes are reported because analyst decision support should avoid treating every superficially suspicious pattern as an attack.

## Lab vs CICIDS

Pseudo-CICIDS uses deterministic pseudo timestamps and pseudo entity identities. The lab benchmark is more temporally meaningful because timestamps and entity continuity are intentionally generated, but it is still synthetic and controlled.

## Limitations

- Synthetic lab telemetry.
- Limited scale.
- Generated scenarios may be learnable.
- Not production detection.
- Not APT detection.
- Not full TGN/TGAT.
- Not confirmed attack attribution.

## Sprint-26 Options

Depending on results, Sprint-26 may expand the lab benchmark, add real Wazuh/Splunk exports, add DNS/proxy/endpoint logs, implement a more canonical TGN-like architecture, or improve scenario diversity.
