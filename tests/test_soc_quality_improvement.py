import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint10_soc_quality import run_sprint10_soc_quality
from soc.explanation_engine import generate_human_explanation, generate_reason_features
from soc.mitre_mapping import map_alert_to_mitre
from soc.prediction_standardizer import standardize_predictions
from soc.quality_report import generate_soc_quality_report


STATIC_CICIDS_REPORT = PROJECT_ROOT / "reports" / "static_graph_cicids"
CICIDS_CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "cicids_clean_logs.csv"
CICIDS_EDGE_TABLE = PROJECT_ROOT / "data" / "graph" / "cicids_entity_expanded" / "edge_table.csv"


def test_standardize_predictions_enriches_alerts_with_clean_logs_and_edges(tmp_path):
    output_dir = tmp_path / "soc_output"

    standardize_predictions(
        STATIC_CICIDS_REPORT / "predictions.csv",
        output_dir,
        "static_graph_cicids",
        STATIC_CICIDS_REPORT / "static_graph_dataset.csv",
        STATIC_CICIDS_REPORT / "metrics.json",
        clean_logs_path=CICIDS_CLEAN_LOGS,
        edge_table_path=CICIDS_EDGE_TABLE,
    )

    records = json.loads((output_dir / "prediction_output.json").read_text(encoding="utf-8"))
    assert records
    assert "signal_keywords" in records[0]
    assert "event_type" in records[0]
    assert "edge_types_joined" in records[0]
    assert any(record["signal_keywords"] for record in records)


def test_explanation_generation_uses_enriched_fields():
    row = {
        "source_log_id": "log:000001",
        "predicted_label": "attack",
        "risk_level": "high",
        "event_type": "failed_login",
        "signal_keywords": ["failed_login", "high_risk"],
    }

    reasons = generate_reason_features(row)
    explanation = generate_human_explanation({**row, "top_reason_features": reasons})

    assert any(reason["feature"] == "event_type" for reason in reasons)
    assert "flagged as" in explanation
    assert "analyst review" in explanation


def test_mitre_mapping_uses_signal_keywords():
    mapping = map_alert_to_mitre(
        {
            "predicted_binary": 1,
            "predicted_label": "attack",
            "attack_type": "unknown",
            "signal_keywords": ["portscan"],
        }
    )

    assert mapping["mitre_technique_id"] == "T1046"


def test_mitre_mapping_uses_event_type_and_edge_types():
    mapping = map_alert_to_mitre(
        {
            "predicted_binary": 1,
            "predicted_label": "attack",
            "attack_type": "unknown",
            "event_type": "connect",
            "edge_types_joined": "connect|lateral_connection|host_to_dst_ip",
        }
    )

    assert mapping["mitre_technique_id"] == "T1021"


def test_quality_report_creates_quality_score(tmp_path):
    soc_dir = tmp_path / "soc_output"
    mitre_dir = tmp_path / "mitre_output"
    quality_path = tmp_path / "quality.json"
    standardize_predictions(
        STATIC_CICIDS_REPORT / "predictions.csv",
        soc_dir,
        "static_graph_cicids",
        STATIC_CICIDS_REPORT / "static_graph_dataset.csv",
        STATIC_CICIDS_REPORT / "metrics.json",
        clean_logs_path=CICIDS_CLEAN_LOGS,
        edge_table_path=CICIDS_EDGE_TABLE,
    )
    from soc.soc_enrichment import enrich_soc_predictions

    enrich_soc_predictions(soc_dir / "prediction_output.json", mitre_dir, "static_graph_cicids")
    report = generate_soc_quality_report(soc_dir, mitre_dir, quality_path)

    assert quality_path.exists()
    assert "quality_score_0_100" in report
    assert 0 <= report["quality_score_0_100"] <= 100


def test_sprint10_runner_executes_when_expected_inputs_exist():
    reports = run_sprint10_soc_quality()

    assert reports
    assert any(report["model_source"] == "static_graph_cicids" for report in reports)
