# Sprint-44 Analyst Feedback and Evidence Review

Sprint-44 adds a local analyst feedback and evidence-review layer on top of the live graph-temporal pipeline.

The feature is designed for defensive decision support:

- Review a processed live event through a sanitized evidence package.
- Inspect temporal-link count, memory intensity, triage level, explanation, and recent temporal continuity.
- Record a local analyst label such as `useful_signal`, `false_positive`, `benign_expected`, `needs_more_evidence`, or `unknown`.
- Export feedback audit files under `reports/analyst_feedback/`.

Feedback records do not modify model outputs, retrain models, execute blocking, confirm attacks, attribute actors, or replace SIEM/SOAR workflows.

## Local API endpoints

When the local live API is running:

```text
GET  http://127.0.0.1:8765/review?event_id=<event_id>
GET  http://127.0.0.1:8765/feedback/summary
POST http://127.0.0.1:8765/feedback
```

The `POST /feedback` endpoint accepts local analyst annotations only. Other POST routes remain blocked.

## Generated outputs

```text
reports/analyst_feedback/feedback_events.jsonl
reports/analyst_feedback/feedback_events.csv
reports/analyst_feedback/feedback_summary.json
web_demo/demo_data/analyst_feedback_summary.json
```

The event review payload intentionally avoids exposing raw IP, user, and entity values through the web demo.
