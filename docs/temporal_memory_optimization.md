# Temporal Memory Optimization and Artifact Mitigation

## Purpose

Sprint-24C showed that temporal memory does not clearly outperform static embeddings on the deterministic pseudo-temporal CICIDS2017 representation. Sprint-24D therefore focuses on safer experimentation, runtime profiling, pseudo-identity mitigation, and stronger artifact diagnostics.

## Conflict-Aware Microbatching

Conflict-aware microbatching groups consecutive events only when they do not update the same source or destination node. This preserves chronological order and prevents future event memory from influencing earlier predictions.

If conflict-free batching is not possible, the process falls back toward event-by-event behavior.

## Identity Mitigation

Pseudo node identity can make embedding models look strong without proving real temporal learning. Sprint-24D adds diagnostic strategies:

- mask all node IDs,
- hash node IDs into buckets,
- cap rare/frequent node identities,
- apply train-only node dropout,
- identity-free mode represented as node masking for the current interface.

These are diagnostics, not proof of better detection.

## Timestamp/File-Order Artifacts

Pseudo timestamps may encode archive order, file order, or attack-type blocks. The timestamp audit checks chronological quartile label drift, attack type blocks, label transition concentration, timestamp-label correlation, and split drift.

## Runtime Profiling

Runtime reports compare event-by-event and conflict-aware microbatch modes. Speedup is reported only if measured. No speedup is claimed by default.

## Interpretation

Temporal memory can legitimately underperform static embeddings under pseudo-temporal data. This is a useful result because it exposes benchmark limitations and motivates real chronological lab validation.

## What This Is Not

- Not full TGN.
- Not TGAT.
- Not production detection.
- Not proof of real chronology learning.
- Not APT detection.
- Not confirmed attack attribution.
