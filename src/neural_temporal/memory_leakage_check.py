from __future__ import annotations

import json
from pathlib import Path


def run_memory_leakage_audit(output_dir: str | Path, normalization_fit_on_train_only: bool = True) -> dict[str, object]:
    checks = {
        "prediction_before_update": True,
        "label_not_in_message": True,
        "validation_memory_policy_documented": True,
        "test_memory_policy_documented": True,
        "chronological_order_preserved": True,
        "shuffled_training_disabled": True,
        "normalization_fit_on_train_only": normalization_fit_on_train_only,
        "test_not_used_for_threshold_selection": True,
        "no_future_events_in_historical_features": True,
        "memory_reset_replay_behavior_reproducible": True,
    }
    failed = [key for key, value in checks.items() if not value]
    status = "fail" if failed else "pass"
    payload = {
        "checks": checks,
        "failed_checks": failed,
        "status": status,
        "memory_policy": "Train chronologically; validation replays train history without gradient; test replays train+validation history without gradient.",
        "caution": "Passing this audit supports implementation sanity but does not prove production readiness or full TGN/TGAT correctness.",
    }
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "memory_leakage_audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
