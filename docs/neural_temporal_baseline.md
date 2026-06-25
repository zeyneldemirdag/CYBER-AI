# PyTorch Neural Temporal Memory Baseline

## Purpose

Sprint-24B implements a small learnable temporal memory baseline in PyTorch. The goal is to test neural temporal-model plumbing on the Sprint-24A chronological exports before any full TGN/TGAT implementation is attempted.

This is a defensive research baseline for event-level normal/attack classification. It is not production detection and it is not confirmed attack attribution.

## Model Comparison

The experiment compares three neural baselines under the same chronological split:

- MLP event baseline: uses event-level numeric features only.
- Static embedding baseline: combines source node, destination node, edge type embeddings, time encoding, and event features.
- Neural temporal memory baseline: maintains node memory and updates memory after each event prediction.

## Neural Memory Mechanics

The neural temporal memory baseline reads source and destination node memory before the current event. It combines pre-event memory, edge type embedding, event features, and time encoding to produce a binary event logit.

After prediction, a message function produces an event message. A GRUCell-based updater then updates source and destination memory. The current event label is not used inside the message function.

Validation uses train-history replay without gradient before scoring validation events. Test uses train plus validation history replay without gradient before scoring test events. This keeps the memory policy chronological and reproducible.

## Chronological Training

Random shuffled event batching is not used because temporal graph experiments must preserve event order. Training uses consecutive event chunks and truncated memory flow so the runtime remains bounded.

## Leakage Controls

Sprint-24B includes a memory leakage audit covering prediction-before-update behavior, label exclusion from messages, chronological ordering, train-only normalization, validation-only threshold selection, and documented memory replay policy.

Normalization statistics are fit on the train split only and then applied to validation and test. The test split is not used for threshold selection.

## Metrics

The reports include accuracy, precision, recall, F1, PR-AUC, ROC-AUC, confusion matrices, positive prediction rate, support counts, and per-seed summaries.

F1 and PR-AUC matter more than raw accuracy because the benchmark is class-imbalanced. ROC-AUC is reported with caution.

## What This Is Not

- Not a full TGN implementation.
- Not TGAT.
- Not production detection.
- Not APT detection.
- Not confirmed attack attribution.
- Not a real topology benchmark.
- Not externally validated deployment performance.

## CICIDS2017 Caveat

The available CICIDS2017 archive is flow-feature-only. Deterministic pseudo timestamps and pseudo entity identities are used to exercise the graph and temporal pipeline. These pseudo fields do not represent real network chronology or real network topology.

This experiment evaluates a PyTorch neural temporal memory baseline on a deterministic pseudo-temporal CICIDS2017 representation. It does not establish performance on real chronological network telemetry and should not be presented as a full TGN/TGAT benchmark.

## Sprint-24C Entry Criteria

Future Sprint-24C work may be attempted only if:

- memory leakage audit passes,
- temporal memory model trains stably,
- model comparison reports exist,
- results are not dominated by obvious split artifacts,
- limitations remain explicit.
