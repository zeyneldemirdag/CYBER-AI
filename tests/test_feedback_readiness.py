import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.feedback_readiness import build_feedback_readiness, export_feedback_readiness
from run_sprint47_feedback_readiness import run


def test_feedback_readiness_requires_feedback_when_none_exists() -> None:
    readiness = build_feedback_readiness({"feedback_count": 0})

    assert readiness["readiness_status"] == "needs_feedback"
    assert readiness["tuning_allowed_automatically"] is False
    assert readiness["model_training_performed"] is False
    assert "Collect analyst feedback" in readiness["decision"]


def test_feedback_readiness_flags_insufficient_review_volume() -> None:
    readiness = build_feedback_readiness({"feedback_count": 5}, min_reviewed_events=20)

    assert readiness["readiness_status"] == "insufficient_feedback_volume"
    assert readiness["minimum_recommended_feedback_count"] == 20
    assert readiness["response_action_performed"] is False


def test_feedback_readiness_prioritizes_evidence_gap_before_tuning() -> None:
    readiness = build_feedback_readiness(
        {"feedback_count": 30, "needs_more_evidence_rate": 0.4, "false_positive_rate": 0.1},
        min_reviewed_events=20,
    )

    assert readiness["readiness_status"] == "evidence_gap_before_tuning"
    assert "Improve evidence cards" in readiness["decision"]


def test_feedback_readiness_allows_only_human_reviewed_tuning_discussion() -> None:
    readiness = build_feedback_readiness(
        {"feedback_count": 30, "needs_more_evidence_rate": 0.1, "useful_signal_rate": 0.6},
        min_reviewed_events=20,
    )

    assert readiness["readiness_status"] == "candidate_for_cautious_tuning_review"
    assert readiness["tuning_allowed_automatically"] is False
    assert readiness["confirmed_attack_claim"] is False


def test_feedback_readiness_export_and_runner_write_safe_summary(tmp_path: Path) -> None:
    source = tmp_path / "feedback_evaluation_summary.json"
    destination = tmp_path / "feedback_readiness_summary.json"
    source.write_text(json.dumps({"feedback_count": 0}), encoding="utf-8")

    readiness = export_feedback_readiness(source, destination)

    assert destination.exists()
    assert readiness["readiness_status"] == "needs_feedback"
    runner_summary = run()
    assert runner_summary["tuning_allowed_automatically"] is False
