# Lab vs Hard-Negative Benchmark Comparison

## Sprint-24C Pseudo-CICIDS

- Static embedding was best.
- Temporal gain was negative.

## Sprint-25 Chronological Lab Benchmark

- Static embedding was best.
- Temporal memory exceeded MLP but did not beat static embedding.

## Sprint-26 Hard-Negative Benchmark

- shared_entity_chronological: best=temporal_memory, temporal_gain_f1=0.037922222704831476, interpretation=temporal_memory_partial_gain
- unseen_entity_test: best=static_embedding, temporal_gain_f1=-0.3406999586435071, interpretation=static_embedding_still_dominates
- hard_negative_focus: best=temporal_memory, temporal_gain_f1=0.037922222704831476, interpretation=temporal_memory_partial_gain

## Caution

Hard-negative benchmark results use synthetic controlled telemetry. They are useful for prototype stress testing and artifact diagnosis, but they do not establish production detection performance.