from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from decision_layer.calibration import apply_calibration, fit_calibrators
from decision_layer.decision_router import route_predictions
from decision_layer.model_agreement import compute_model_agreement
from decision_layer.prediction_loader import load_model_predictions
from decision_layer.router_evaluation import evaluate_router
from decision_layer.routing_rules import apply_routing_rule
from decision_layer.soc_decision_cards import generate_soc_decision_cards
from run_sprint28_decision_router import run_sprint28


def test_prediction_loader_standardizes_schema(tmp_path: Path) -> None:
    pred_dir = tmp_path / "lab_benchmark_evaluation" / "tiny" / "predictions"
    pred_dir.mkdir(parents=True)
    pd.DataFrame({"event_index": [1], "true_label": [1], "predicted_probability": [0.8], "predicted_label": [1], "model_name": ["mlp"], "seed": [42]}).to_csv(pred_dir / "mlp_seed_42_test.csv", index=False)

    loaded = load_model_predictions([tmp_path / "lab_benchmark_evaluation"], ["mlp"])

    assert {"experiment_source", "sprint_id", "model_name", "predicted_probability"}.issubset(loaded.columns)
    assert loaded.iloc[0]["split"] == "test"


def test_calibration_fits_on_validation_only(tmp_path: Path) -> None:
    frame = _standard_predictions()
    frame.loc[:5, "split"] = "validation"
    frame.loc[6:, "split"] = "test"

    calibrators = fit_calibrators(frame, "sigmoid", tmp_path)
    calibrated = apply_calibration(frame, calibrators)

    assert calibrators["mlp"].fitted_on_validation_only
    assert "calibrated_probability" in calibrated.columns
    assert (tmp_path / "calibration_summary.csv").exists()


def test_calibration_never_fits_on_test_when_validation_missing(tmp_path: Path) -> None:
    frame = _standard_predictions()
    frame["split"] = "test"

    calibrators = fit_calibrators(frame, "sigmoid", tmp_path)

    assert calibrators["mlp"].method == "none"
    assert calibrators["mlp"].skipped_reason


def test_model_agreement_detects_high_disagreement() -> None:
    wide = pd.DataFrame({"mlp_probability": [0.1], "static_embedding_probability": [0.95], "temporal_memory_probability": [0.2]})

    agreement = compute_model_agreement(wide)

    assert agreement.iloc[0]["disagreement_level"] == "high"


def test_routing_rules_return_signal_and_weights() -> None:
    row = pd.Series({"probability_spread": 0.5, "mean_probability": 0.5, "cold_start_event": False})

    result = apply_routing_rule(row)

    assert "selected_signal" in result
    assert "mlp_weight" in result["model_weights"]


def test_high_disagreement_prevents_high_confidence(tmp_path: Path) -> None:
    frame = _standard_predictions()
    frame.loc[frame["base_model"].eq("mlp"), "predicted_probability"] = 0.05
    frame.loc[frame["base_model"].eq("static_embedding"), "predicted_probability"] = 0.95
    frame.loc[frame["base_model"].eq("temporal_memory"), "predicted_probability"] = 0.10

    routed = route_predictions(frame, {"method": "none", "output_dir": tmp_path / "calibration"}, {"routing_mode": "operational", "threshold": 0.5})

    assert routed.iloc[0]["confidence_level"] != "high"


def test_unseen_cold_start_context_lowers_confidence(tmp_path: Path) -> None:
    frame = _standard_predictions()
    frame["cold_start_event"] = True

    routed = route_predictions(frame, {"method": "none", "output_dir": tmp_path / "calibration"}, {"routing_mode": "operational", "threshold": 0.5})

    assert routed["analyst_review_required"].any()


def test_soc_decision_cards_include_prohibited_claims(tmp_path: Path) -> None:
    routed = route_predictions(_standard_predictions(), {"method": "none", "output_dir": tmp_path / "calibration"}, {"routing_mode": "operational", "threshold": 0.5})

    cards = generate_soc_decision_cards(routed, tmp_path)

    assert cards
    assert "does not confirm attack" in cards[0]["prohibited_claims"]


def test_router_evaluation_computes_gain(tmp_path: Path) -> None:
    routed = route_predictions(_standard_predictions(), {"method": "none", "output_dir": tmp_path / "calibration"}, {"routing_mode": "operational", "threshold": 0.5})

    result = evaluate_router(routed, tmp_path)

    assert "router_gain_over_best_single_f1" in result["summary"]


def test_quick_runner_creates_router_summary(tmp_path: Path) -> None:
    args = argparse.Namespace(
        report_roots="reports/inductive_cold_start",
        models="mlp,static_embedding,temporal_memory",
        calibration="none",
        routing_mode="both",
        threshold=0.5,
        quick=True,
        output_dir=str(tmp_path),
    )

    run_sprint28(args)

    assert (tmp_path / "router_summary.json").exists()


def test_missing_predictions_safe_skip(tmp_path: Path) -> None:
    missing = tmp_path / "missing_reports"
    args = argparse.Namespace(
        report_roots=str(missing),
        models="mlp,static_embedding,temporal_memory",
        calibration="none",
        routing_mode="operational",
        threshold=0.5,
        quick=False,
        output_dir=str(tmp_path / "out"),
    )

    result = run_sprint28(args)

    assert result["status"] == "skipped"
    assert (tmp_path / "out" / "skipped_missing_predictions.json").exists()


def _standard_predictions() -> pd.DataFrame:
    rows = []
    for event_index, label in enumerate([0, 1, 0, 1, 1, 0, 0, 1, 0]):
        for model_name, probability in [("mlp", 0.35 + 0.35 * label), ("static_embedding", 0.25 + 0.55 * label), ("temporal_memory", 0.30 + 0.50 * label)]:
            rows.append(
                {
                    "experiment_source": "unit",
                    "sprint_id": "test",
                    "protocol": "unit",
                    "scale": "tiny",
                    "seed": 42,
                    "model_name": model_name,
                    "base_model": model_name,
                    "event_index": event_index,
                    "source_log_id": f"event:{event_index}",
                    "timestamp": "",
                    "true_label": label,
                    "predicted_probability": probability,
                    "predicted_label": int(probability >= 0.5),
                    "split": "test",
                    "cold_start_strategy": "none",
                    "cold_start_event": False,
                }
            )
    return pd.DataFrame(rows)
