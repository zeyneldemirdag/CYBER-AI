from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dashboard_exports.decision_router_export import export_decision_router_dashboard_data
from dashboard_exports.executive_demo_export import export_executive_demo_package
from run_sprint29_dashboard_integration import run_sprint29


def test_decision_router_export_creates_dashboard_json_files(tmp_path: Path) -> None:
    _seed_router_outputs(tmp_path)

    result = export_decision_router_dashboard_data(tmp_path)

    assert result["router_data_exported"] is True
    assert (tmp_path / "web_demo" / "demo_data" / "decision_router" / "router_summary.json").exists()
    assert (tmp_path / "web_demo" / "demo_data" / "decision_router" / "model_comparison.json").exists()


def test_missing_router_outputs_safe_skip(tmp_path: Path) -> None:
    result = export_decision_router_dashboard_data(tmp_path)

    assert result["skipped"] is True
    assert (tmp_path / "web_demo" / "demo_data" / "decision_router" / "skipped_missing_router_outputs.json").exists()


def test_executive_demo_manifest_is_created(tmp_path: Path) -> None:
    _seed_router_outputs(tmp_path)

    result = export_executive_demo_package(tmp_path)

    assert result["executive_package_created"] is True
    assert (tmp_path / "demo_package" / "decision_router_demo_manifest.json").exists()


def test_prohibited_claims_file_contains_cautions(tmp_path: Path) -> None:
    _seed_router_outputs(tmp_path)
    export_executive_demo_package(tmp_path)

    text = (tmp_path / "demo_package" / "prohibited_claims.md").read_text(encoding="utf-8")

    assert "Do not claim confirmed compromise" in text
    assert "Do not claim APT detection" in text


def test_web_demo_files_exist() -> None:
    assert (PROJECT_ROOT / "web_demo" / "decision_router.html").exists()
    assert (PROJECT_ROOT / "web_demo" / "assets" / "decision_router.js").exists()
    assert (PROJECT_ROOT / "web_demo" / "assets" / "decision_router.css").exists()


def test_runner_creates_validation_and_card_sample(tmp_path: Path) -> None:
    _seed_router_outputs(tmp_path)
    _seed_web_files(tmp_path)

    result = run_sprint29(tmp_path)

    assert result["router_data_exported"] is True
    assert (PROJECT_ROOT / "reports" / "sprint29_dashboard_integration" / "dashboard_validation.json").exists()
    assert (tmp_path / "reports" / "dashboard_bundle" / "decision_router_cards_sample.json").exists()


def test_limitations_include_required_cautions(tmp_path: Path) -> None:
    _seed_router_outputs(tmp_path)
    _seed_web_files(tmp_path)
    run_sprint29(tmp_path)

    limitations = json.loads((PROJECT_ROOT / "reports" / "sprint29_dashboard_integration" / "limitations.json").read_text(encoding="utf-8"))

    assert limitations["not_production"] is True
    assert limitations["not_apt_detection"] is True
    assert limitations["not_confirmed_compromise"] is True


def _seed_router_outputs(root: Path) -> None:
    report = root / "reports" / "decision_router"
    report.mkdir(parents=True, exist_ok=True)
    (report / "router_summary.json").write_text(
        json.dumps(
            {
                "predictions_loaded": 3,
                "experiments_loaded": ["unit"],
                "router_f1": 0.9,
                "best_single_model_f1": 0.8,
                "router_gain_over_best_single_f1": 0.1,
                "high_confidence_precision": 0.95,
                "abstention_rate": 0.1,
            }
        ),
        encoding="utf-8",
    )
    frame = pd.DataFrame(
        {
            "event_index": [1, 2],
            "model_name": ["decision_router", "mlp"],
            "f1": [0.9, 0.8],
            "precision": [1.0, 0.8],
            "recall": [0.9, 0.8],
            "pr_auc": [0.9, 0.8],
            "brier_score": [0.1, 0.2],
            "ece": [0.1, 0.2],
            "selected_signal": ["calibrated_ensemble", "mlp"],
            "confidence_level": ["high", "uncertain"],
            "routed_probability": [0.9, 0.4],
            "analyst_review_required": [False, True],
        }
    )
    frame.to_csv(report / "router_evaluation.csv", index=False)
    frame.to_csv(report / "routed_predictions.csv", index=False)
    frame.to_csv(report / "model_agreement.csv", index=False)
    frame.to_csv(report / "model_disagreement_cases.csv", index=False)
    frame.head(1).to_csv(report / "high_confidence_cases.csv", index=False)
    frame.tail(1).to_csv(report / "uncertain_cases.csv", index=False)
    (report / "soc_decision_cards.json").write_text(json.dumps([{"event_id": 1, "prohibited_claims": "This decision card does not confirm attack, compromise, actor identity, campaign, or APT activity."}]), encoding="utf-8")
    (report / "limitations.json").write_text(json.dumps({"not_production_ready": True}), encoding="utf-8")


def _seed_web_files(root: Path) -> None:
    (root / "web_demo" / "assets").mkdir(parents=True, exist_ok=True)
    (root / "web_demo" / "decision_router.html").write_text("<html></html>", encoding="utf-8")
    (root / "web_demo" / "assets" / "decision_router.js").write_text("", encoding="utf-8")
    (root / "web_demo" / "assets" / "decision_router.css").write_text("", encoding="utf-8")
