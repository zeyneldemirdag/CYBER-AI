from __future__ import annotations


def experiment_summary_table(facts: dict[str, object]) -> str:
    validation = facts.get("validation_count", "unknown")
    router = facts.get("decision_router_metrics", {})
    pilot = facts.get("pilot_intake_outputs", {})
    release = facts.get("release_packaging_outputs", {})
    router_f1 = router.get("router_f1", "unknown") if isinstance(router, dict) else "unknown"
    best_f1 = router.get("best_single_model_f1", "unknown") if isinstance(router, dict) else "unknown"
    high_precision = router.get("high_confidence_precision", "unknown") if isinstance(router, dict) else "unknown"
    pilot_status = pilot.get("pilot_sample_e2e_status", "unknown") if isinstance(pilot, dict) else "unknown"
    release_status = release.get("release_bundle_created", "unknown") if isinstance(release, dict) else "unknown"
    return f"""| Area | Result |
| --- | --- |
| Validation | {validation} passed |
| Decision router F1 | {router_f1} |
| Best single model F1 | {best_f1} |
| High-confidence precision | {high_precision} |
| Pilot sample E2E | {pilot_status} |
| Release bundle created | {release_status} |
"""

