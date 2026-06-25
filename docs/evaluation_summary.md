# Evaluation Summary

Metrics are MVP sanity-check results, not production claims.

## baseline_sample
- logistic_regression: accuracy=1.0, precision=1.0, recall=1.0, f1=1.0
- random_forest: accuracy=1.0, precision=1.0, recall=1.0, f1=1.0

## baseline_cicids
- logistic_regression: accuracy=0.7142857142857143, precision=0.7142857142857143, recall=1.0, f1=0.8333333333333334
- random_forest: accuracy=0.2857142857142857, precision=0.0, recall=0.0, f1=0.0

## baseline_sample_graph_enriched
- logistic_regression: accuracy=0.9090909090909091, precision=0.5, recall=1.0, f1=0.6666666666666666
- random_forest: accuracy=1.0, precision=1.0, recall=1.0, f1=1.0

## baseline_cicids_graph_enriched
- logistic_regression: accuracy=0.2857142857142857, precision=0.5, recall=0.2, f1=0.2857142857142857
- random_forest: accuracy=0.42857142857142855, precision=0.6, recall=0.6, f1=0.6

## static_graph_sample
- static_logistic_regression: accuracy=1.0, precision=1.0, recall=1.0, f1=1.0
- static_random_forest: accuracy=1.0, precision=1.0, recall=1.0, f1=1.0

## static_graph_cicids
- static_logistic_regression: accuracy=0.2857142857142857, precision=0.0, recall=0.0, f1=0.0
- static_random_forest: accuracy=0.7142857142857143, precision=0.7142857142857143, recall=1.0, f1=0.8333333333333334

## Dashboard Snapshot
- Total sources: 4
- Total alerts: 36
- Total predicted attacks: 14

## SOC Quality Scores
- baseline_sample_graph_enriched: 100
- baseline_cicids_graph_enriched: 100
- static_graph_sample: 100
- static_graph_cicids: 100

## Warnings
- Sample dataset is small and synthetic.
- CICIDS-style sample is small and not a full benchmark.
- Metrics are MVP sanity-check results, not production claims.
