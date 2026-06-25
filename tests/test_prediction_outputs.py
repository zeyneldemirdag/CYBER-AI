import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint8b_prediction_outputs import run_sprint8b_prediction_outputs
from soc.prediction_standardizer import REQUIRED_OUTPUT_FIELDS, standardize_predictions
from soc.risk_scoring import compute_confidence_score, compute_risk_score, risk_level_from_score


STATIC_SAMPLE_REPORT = PROJECT_ROOT / "reports" / "static_graph_sample"


def test_confidence_score_is_bounded():
    for probability in [0.0, 0.2, 0.5, 0.8, 1.0]:
        confidence = compute_confidence_score(probability)
        assert 0 <= confidence <= 1


def test_risk_score_is_bounded():
    for probability in [0.0, 0.25, 0.5, 0.9, 1.0]:
        risk_score = compute_risk_score(probability, "attack", attack_type="ddos")
        assert 0 <= risk_score <= 100


def test_risk_level_from_score_returns_expected_levels():
    assert risk_level_from_score(0) == "low"
    assert risk_level_from_score(30) == "low"
    assert risk_level_from_score(31) == "medium"
    assert risk_level_from_score(60) == "medium"
    assert risk_level_from_score(61) == "high"
    assert risk_level_from_score(80) == "high"
    assert risk_level_from_score(81) == "critical"


def test_standardize_predictions_creates_outputs_and_schema(tmp_path):
    output_dir = tmp_path / "soc_output"

    standardize_predictions(
        STATIC_SAMPLE_REPORT / "predictions.csv",
        output_dir,
        "static_graph_sample",
        STATIC_SAMPLE_REPORT / "static_graph_dataset.csv",
        STATIC_SAMPLE_REPORT / "metrics.json",
    )

    json_path = output_dir / "prediction_output.json"
    csv_path = output_dir / "prediction_output.csv"
    summary_path = output_dir / "prediction_summary.json"

    assert json_path.exists()
    assert csv_path.exists()
    assert summary_path.exists()

    records = json.loads(json_path.read_text(encoding="utf-8"))
    output_df = pd.read_csv(csv_path)
    assert REQUIRED_OUTPUT_FIELDS == list(output_df.columns)
    assert set(REQUIRED_OUTPUT_FIELDS).issubset(records[0])
    assert output_df["alert_id"].tolist() == [f"alert:{index + 1:06d}" for index in range(len(output_df))]
    assert output_df["risk_score"].between(0, 100).all()
    assert output_df["explanation"].fillna("").str.len().gt(0).all()

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert "total_predictions" in summary
    assert "risk_level_counts" in summary


def test_sprint8b_runner_executes_when_reports_exist():
    summaries = run_sprint8b_prediction_outputs()

    assert summaries
    assert any(summary["model_source"] == "static_graph_sample" for summary in summaries)
