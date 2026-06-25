# Sprint-25 Readiness Report

## Answers

1. Temporal memory runtime is still constrained on CPU; runtime-limited mode was `True`.
2. Conflict-aware batching chronology status: `pass`.
3. Pseudo-node identity dependence detected: `False`.
4. Timestamp/file-order artifact risk: `low`.
5. CICIDS pseudo-temporal results are insufficient because timestamps and entity identities are deterministic benchmark plumbing, not real chronology/topology.
6. A synthetic chronological lab benchmark is generated or planned under `data/raw/lab_benchmark/` and `reports/lab_benchmark/`.
7. Sprint-25 should evaluate MLP/static/temporal memory models on the lab benchmark and compare correlation/anomaly/chain outputs.
8. Prohibited claims remain: full TGN/TGAT, production readiness, APT detection, confirmed attacks, SIEM/SOAR replacement, and real-world performance from pseudo CICIDS data.

## Recommended Sprint-25

Real Chronological Lab Benchmark Evaluation.

## Caution

Optimization and mitigation results are based on pseudo-temporal CICIDS2017 representation and do not establish real chronological network detection performance.
