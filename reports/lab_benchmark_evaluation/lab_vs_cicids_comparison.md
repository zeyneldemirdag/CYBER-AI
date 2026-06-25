# Lab Benchmark vs Pseudo-CICIDS Comparison

## Sprint-24C Pseudo-CICIDS Summary

- Static embedding was best in completed runtime-limited pseudo-temporal runs.
- temporal_gain_f1 was negative.
- temporal_gain_pr_auc was negative.

## Sprint-25 Lab Benchmark Summary

- best_model: static_embedding
- temporal_gain_f1: -0.002920092076117542
- temporal_gain_pr_auc: -0.019784582383242988
- leakage_status: pass_with_warnings
- interpretation: temporal memory shows no clear gain

## Interpretation

Lab benchmark results are synthetic and controlled. They are more temporally meaningful than pseudo-CICIDS plumbing, but they still do not establish production detection performance.
