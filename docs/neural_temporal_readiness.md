# Neural Temporal Graph Readiness

## Purpose

Sprint-24A prepares temporal graph data and dependency reports for future neural TGN/TGAT experiments.

## What This Sprint Does

- dependency check
- dataset selection
- chronological train/validation/test split
- leakage audit
- temporal feature export
- tensor readiness
- optional smoke test

## What This Sprint Does Not Do

- no full TGN training
- no TGAT training
- no production model
- no APT detection
- no confirmed attack attribution

## Chronological Split

Random splits are unsafe for temporal security data because future events can leak into earlier training examples. Sprint-24A uses chronological splitting so train contains earliest events, validation contains middle events, and test contains latest events.

## Leakage Risks

The audit checks source event overlap, duplicate temporal edges, node overlap, label leakage, future aggregation risk, post-event memory risk, and pseudo metadata limitations. Node overlap is reported separately because it may be acceptable for transductive graph learning but not inductive evaluation.

## Transductive vs Inductive

If the same node appears across train, validation, and test, that is transductive overlap. It is not automatically fatal, but future benchmark claims must clearly state whether the task is transductive or inductive.

## CICIDS2017 Pseudo Metadata Caveat

The available CICIDS2017 archive is flow-feature-only. Pseudo timestamps and pseudo entities support deterministic benchmark plumbing, but they do not represent real network topology or real chronology.

## Class Imbalance

Accuracy is insufficient for imbalanced security datasets. Future neural experiments should report precision, recall, F1, PR-AUC, confusion matrix, per-class metrics, and macro/weighted metrics.

## Dependency Modes

- full PyTorch/PyG available
- torch-only
- no neural dependencies

Missing neural dependencies cause safe skip behavior, not failure.

## Sprint-24B Entry Criteria

- leakage audit pass or pass_with_warnings
- train/validation/test export exists
- label excluded from features
- historical-only features verified
- dependency status known
- smoke test completed or safely skipped
- limitations documented
