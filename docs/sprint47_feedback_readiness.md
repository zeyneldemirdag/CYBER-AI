# Sprint-47 Feedback Readiness Dashboard

Sprint-47 adds a small human-in-the-loop readiness layer on top of Sprint-46 feedback evaluation.

The goal is to answer one operational question safely:

> Do we have enough analyst feedback to discuss threshold tuning?

The readiness layer reads `reports/feedback_evaluation/feedback_evaluation_summary.json` and exports:

- `reports/feedback_evaluation/feedback_readiness_summary.json`
- `web_demo/demo_data/feedback_readiness_summary.json`

## Readiness States

- `needs_feedback`: no reviewed events exist yet.
- `insufficient_feedback_volume`: some reviewed events exist, but not enough for tuning discussion.
- `evidence_gap_before_tuning`: reviewed events often need more evidence, so evidence cards should be improved first.
- `candidate_for_cautious_tuning_review`: enough reviewed events exist for a human-reviewed tuning discussion.

## Safety Boundary

Sprint-47 does not retrain models, change thresholds automatically, modify model outputs, execute response actions, confirm attacks, attribute actors, or claim production readiness.

The current real project state has zero analyst feedback records, so the correct readiness result is to collect analyst feedback before threshold tuning.
