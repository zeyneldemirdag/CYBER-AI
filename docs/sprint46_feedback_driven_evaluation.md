# Sprint-46 Feedback-Driven Evaluation

Sprint-46 evaluates local analyst feedback collected by the Sprint-44 evidence-review layer.

The sprint reads feedback records from `reports/analyst_feedback/`, joins them with sanitized live event scores, and exports review-oriented summaries:

- feedback volume
- verdict distribution
- false-positive or benign-expected rate
- useful-signal rate
- needs-more-evidence rate
- triage-level breakdown
- score averages by verdict
- threshold and evidence-card recommendations

This sprint does not retrain models, change model outputs, confirm attacks, execute response actions, or attribute actors. The recommendations are analyst workflow suggestions only.

## Run

```bash
python src/run_sprint46_feedback_evaluation.py
```

## Outputs

```text
reports/feedback_evaluation/feedback_evaluation_summary.json
reports/feedback_evaluation/reviewed_event_feedback.csv
reports/feedback_evaluation/feedback_tuning_recommendations.csv
reports/feedback_evaluation/sprint46_runner_summary.json
```

If no analyst feedback exists yet, the system still writes reports and recommends collecting feedback before changing thresholds.
