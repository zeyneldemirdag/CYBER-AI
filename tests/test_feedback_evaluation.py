from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from live_pipeline.analyst_feedback import record_feedback
from live_pipeline.engine import LiveGraphEngine
from live_pipeline.feedback_evaluation import evaluate_feedback
from live_pipeline.store import LiveEventStore
from run_sprint41_live_pipeline import build_lab_events
from run_sprint46_feedback_evaluation import run
from run_web_demo_export import export_demo_data


def _store_with_feedback(tmp_path: Path) -> tuple[LiveEventStore, Path]:
    store = LiveEventStore(tmp_path / "live.db")
    for event in build_lab_events()[:5]:
        store.enqueue(event, "live_lab")
    LiveGraphEngine(store).process_pending()
    events = store.recent_events(3)
    feedback_dir = tmp_path / "feedback"
    record_feedback(store, {"event_id": events[0]["event_id"], "analyst_verdict": "useful_signal", "confidence": "high"}, feedback_dir)
    record_feedback(store, {"event_id": events[1]["event_id"], "analyst_verdict": "false_positive", "confidence": "medium"}, feedback_dir)
    record_feedback(store, {"event_id": events[2]["event_id"], "analyst_verdict": "needs_more_evidence", "confidence": "low"}, feedback_dir)
    return store, feedback_dir


def test_feedback_evaluation_summarizes_verdicts_and_rates(tmp_path: Path) -> None:
    store, feedback_dir = _store_with_feedback(tmp_path)

    summary = evaluate_feedback(store, feedback_dir, tmp_path / "evaluation")

    assert summary["feedback_count"] == 3
    assert summary["verdict_counts"]["useful_signal"] == 1
    assert summary["verdict_counts"]["false_positive"] == 1
    assert summary["false_positive_rate"] == 0.3333
    assert summary["useful_signal_rate"] == 0.3333
    assert summary["model_training_performed"] is False
    assert summary["response_action_performed"] is False


def test_feedback_evaluation_exports_csv_and_json_reports(tmp_path: Path) -> None:
    store, feedback_dir = _store_with_feedback(tmp_path)
    output_dir = tmp_path / "evaluation"

    evaluate_feedback(store, feedback_dir, output_dir)

    assert (output_dir / "feedback_evaluation_summary.json").exists()
    assert (output_dir / "reviewed_event_feedback.csv").exists()
    assert (output_dir / "feedback_tuning_recommendations.csv").exists()


def test_feedback_evaluation_handles_empty_feedback_without_threshold_claims(tmp_path: Path) -> None:
    store = LiveEventStore(tmp_path / "live.db")

    summary = evaluate_feedback(store, tmp_path / "empty_feedback", tmp_path / "evaluation")

    assert summary["feedback_count"] == 0
    assert summary["false_positive_rate"] == 0.0
    assert summary["recommendations"][0]["recommendation"] == "Collect analyst feedback before changing thresholds."
    assert summary["confirmed_attack_claim"] is False


def test_sprint46_runner_writes_summary(tmp_path: Path) -> None:
    store, feedback_dir = _store_with_feedback(tmp_path)

    result = run(tmp_path / "live.db", feedback_dir, tmp_path / "evaluation")

    assert result["status"] == "completed"
    assert result["feedback_count"] == 3
    assert result["model_training_performed"] is False
    assert (tmp_path / "evaluation" / "sprint46_runner_summary.json").exists()


def test_web_demo_summary_includes_latest_feedback_readiness_sprint() -> None:
    export_demo_data()

    summary = json.loads((PROJECT_ROOT / "web_demo" / "demo_data" / "project_summary.json").read_text(encoding="utf-8"))
    assert summary["completed_sprints"] == 49
    assert summary["tests_passed"] == 334
