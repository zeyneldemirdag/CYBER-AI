from __future__ import annotations

import json

from live_pipeline.feedback_readiness import export_feedback_readiness


def run() -> dict[str, object]:
    readiness = export_feedback_readiness()
    runner_summary = {
        "feedback_count": readiness["feedback_count"],
        "readiness_status": readiness["readiness_status"],
        "tuning_allowed_automatically": readiness["tuning_allowed_automatically"],
        "model_training_performed": readiness["model_training_performed"],
        "response_action_performed": readiness["response_action_performed"],
        "confirmed_attack_claim": readiness["confirmed_attack_claim"],
    }
    print(json.dumps(runner_summary, indent=2))
    return runner_summary


if __name__ == "__main__":
    run()
