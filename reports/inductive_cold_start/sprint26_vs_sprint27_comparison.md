# Sprint-26 vs Sprint-27 Comparison

## Sprint-26 Unseen Entity Result

- Temporal memory dropped by -0.3407 F1 against static embedding under unseen-entity testing.

## Sprint-27 Result

- temporal_cold_start_gain_over_static_f1: 0.0
- feature_init_gain_over_zero_memory: -0.0022222222222221255
- type_aware_gain_over_zero_memory: -0.004385964912280604
- hybrid_gain_over_zero_memory: -0.004385964912280604
- final_interpretation: mixed_or_marginal_change

## Interpretation

Sprint-27 reports cold-start improvements, regressions, or inconclusive behavior without forcing temporal memory superiority.
