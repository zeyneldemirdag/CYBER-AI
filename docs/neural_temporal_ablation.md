# Neural Temporal Robustness and Ablation Study

## Purpose

Sprint-24C evaluates the existing PyTorch neural temporal baseline more carefully. The goal is to understand whether temporal memory helps, when it helps, what it costs, and whether apparent performance is caused by pseudo-temporal or pseudo-identity artifacts.

Temporal memory is compared against simpler baselines because a more complex model should not be assumed better without controlled evidence.

## Scaling Study

The study defines deterministic event-count scales:

- tiny: 2,048 train, 512 validation, 512 test events
- small: 5,000 train, 1,000 validation, 1,000 test events
- medium: 10,000 train, 2,000 validation, 2,000 test events
- large: 25,000 train, 5,000 validation, 5,000 test events if feasible

Runs that exceed runtime limits are marked as skipped instead of failing the sprint.

## Ablations

Temporal memory ablations include:

- full temporal memory
- no time encoding
- no edge type embedding
- no structural features
- reset memory per split
- frozen memory
- no node memory
- reduced memory dimension
- increased memory dimension when feasible

Each ablation changes one main component where possible.

## Seed Robustness

The matrix supports multiple seeds and reports mean, standard deviation, minimum, maximum, and seed count. A temporal gain is not treated as meaningful unless it is positive, observed across at least three seeds, and not dominated by a single outlier.

## Runtime and Efficiency

Reports include training time, validation time, test inference time, parameter count, and events processed per second. Temporal memory is expected to cost more than MLP or static embedding baselines.

## Pseudo-Temporal Artifact Diagnostics

The diagnostics check split label drift, attack type drift, node-index concentration, timestamp monotonicity artifacts, file-order risks, feature shift, and node identity reliance.

The node identity diagnostic compares static embedding behavior with normal node IDs versus masked node IDs. A sharp drop after masking suggests dependence on pseudo identity structure.

## Test Discipline

Early stopping and threshold selection use validation only. Test metrics are produced after the configuration is fixed. Test results are not used for model selection or hyperparameter tuning.

## Interpretation Rules

Allowed interpretations include:

- temporal memory shows consistent gain,
- temporal memory shows no clear gain,
- static embeddings dominate due to pseudo identity artifacts,
- results are inconclusive under pseudo chronology,
- larger real chronological telemetry is required.

The report must not force a positive temporal-memory conclusion.

## What This Is Not

- Not full TGN.
- Not TGAT.
- Not a production benchmark.
- Not real chronological telemetry validation.
- Not APT detection.
- Not confirmed incident attribution.

## Sprint-24D Entry Decision

Sprint-24D should proceed only if:

- implementation is stable,
- leakage audit remains pass,
- robustness reports are complete,
- temporal model behavior is understood,
- limitations remain explicit.

This study evaluates robustness on a deterministic pseudo-temporal CICIDS2017 representation. Positive or negative temporal gains do not establish real-world temporal detection performance.
