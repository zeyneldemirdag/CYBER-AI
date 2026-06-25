from __future__ import annotations

import json
from pathlib import Path


CAUTION = "Cyber TGNN AI is a defensive analyst-support MVP. It does not confirm compromise, APT activity, actor identity, or production detection."


def export_executive_demo_package(project_root: str | Path = ".") -> dict[str, object]:
    root = Path(project_root)
    package = root / "demo_package"
    package.mkdir(parents=True, exist_ok=True)
    summary_path = root / "reports" / "decision_router" / "router_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    files = {
        "decision_router_demo_manifest.json": _manifest(summary),
        "executive_summary_decision_router.md": _executive_summary(summary),
        "analyst_workflow_story.md": _analyst_story(),
        "prohibited_claims.md": _prohibited_claims(),
        "demo_talking_points.md": _talking_points(summary),
    }
    written = []
    for filename, payload in files.items():
        path = package / filename
        if filename.endswith(".json"):
            path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        else:
            path.write_text(str(payload), encoding="utf-8")
        written.append(str(path))
    return {"executive_package_created": True, "files": written, "caution": CAUTION}


def _manifest(summary: dict) -> dict[str, object]:
    return {
        "package_name": "Cyber TGNN AI Decision Router Executive Demo",
        "sprint": "Sprint-29",
        "router_summary": summary,
        "included_files": [
            "executive_summary_decision_router.md",
            "analyst_workflow_story.md",
            "prohibited_claims.md",
            "demo_talking_points.md",
        ],
        "caution": CAUTION,
    }


def _executive_summary(summary: dict) -> str:
    return f"""# Executive Summary: Decision Router Demo

Cyber TGNN AI is a defensive analyst-support MVP. It combines graph-temporal analytics, anomaly scoring, correlation, APT-like candidate-chain analysis, neural temporal baselines, and evidence-aware model routing.

In the current synthetic benchmark reports, Sprint-28 routed model signals improved F1 over the best single model:

- router_f1={summary.get('router_f1', 'unavailable')}
- best_single_model_f1={summary.get('best_single_model_f1', 'unavailable')}
- router_gain_over_best_single_f1={summary.get('router_gain_over_best_single_f1', 'unavailable')}
- high_confidence_precision={summary.get('high_confidence_precision', 'unavailable')}
- abstention_rate={summary.get('abstention_rate', 'unavailable')}
- predictions_loaded={summary.get('predictions_loaded', 'unavailable')}

{CAUTION}
"""


def _analyst_story() -> str:
    return """# Analyst Workflow Story

1. Start with router summary metrics to understand model coverage and uncertainty.
2. Review high-confidence cards first, but treat them as triage signals.
3. Inspect uncertain and abstained cases to understand disagreement.
4. Compare MLP, static embedding, temporal memory, and routed probabilities.
5. Validate entity context and raw logs before making any incident decision.

The router supports prioritization; it does not replace analyst judgment.
"""


def _prohibited_claims() -> str:
    return """# Prohibited Claims

- Do not claim confirmed compromise.
- Do not claim APT detection.
- Do not claim actor attribution.
- Do not claim production SOC readiness.
- Do not claim SIEM/SOAR replacement.
- Do not claim automated response.

All outputs are analyst decision-support signals only.
"""


def _talking_points(summary: dict) -> str:
    return f"""# Demo Talking Points

- Cyber TGNN AI turns security telemetry into graph-temporal decision support.
- The decision router highlights model agreement, disagreement, confidence, and abstention.
- Current router F1: {summary.get('router_f1', 'unavailable')}.
- Current high-confidence precision: {summary.get('high_confidence_precision', 'unavailable')}.
- Current abstention rate: {summary.get('abstention_rate', 'unavailable')}.
- The demo is defensive, cautious, and not production-ready.
"""
