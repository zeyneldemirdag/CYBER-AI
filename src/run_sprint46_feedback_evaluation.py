from __future__ import annotations

import argparse
import json
from pathlib import Path

from live_pipeline.feedback_evaluation import DEFAULT_OUTPUT_DIR, evaluate_feedback
from live_pipeline.store import LiveEventStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LIVE_DB = PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db"
FEEDBACK_DIR = PROJECT_ROOT / "reports" / "analyst_feedback"


def run(
    db_path: str | Path = LIVE_DB,
    feedback_dir: str | Path = FEEDBACK_DIR,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> dict[str, object]:
    store = LiveEventStore(db_path)
    summary = evaluate_feedback(store, feedback_dir, output_dir)
    runner_summary = {
        "status": "completed",
        "feedback_count": summary["feedback_count"],
        "false_positive_rate": summary["false_positive_rate"],
        "useful_signal_rate": summary["useful_signal_rate"],
        "needs_more_evidence_rate": summary["needs_more_evidence_rate"],
        "model_training_performed": False,
        "response_action_performed": False,
        "confirmed_attack_claim": False,
        "output_dir": str(Path(output_dir)),
    }
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    (Path(output_dir) / "sprint46_runner_summary.json").write_text(json.dumps(runner_summary, indent=2), encoding="utf-8")
    return runner_summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Sprint-46 analyst feedback evaluation.")
    parser.add_argument("--db", default=str(LIVE_DB))
    parser.add_argument("--feedback-dir", default=str(FEEDBACK_DIR))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()
    result = run(args.db, args.feedback_dir, args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
