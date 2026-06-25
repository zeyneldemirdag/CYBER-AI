import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint9_mitre_recommendations import run_sprint9_mitre_recommendations
from soc.mitre_mapping import map_alert_to_mitre
from soc.recommendation_engine import generate_recommendations
from soc.soc_enrichment import enrich_soc_predictions


STATIC_CICIDS_SOC = PROJECT_ROOT / "reports" / "soc_outputs" / "static_graph_cicids" / "prediction_output.json"


def test_map_alert_to_mitre_maps_brute_force_to_t1110():
    mapping = map_alert_to_mitre(
        {
            "predicted_binary": 1,
            "predicted_label": "attack",
            "attack_type": "brute_force",
            "top_reason_features": [{"feature": "failed_login", "reason": "same user had recent failed logins"}],
        }
    )

    assert mapping["mitre_technique_id"] == "T1110"


def test_map_alert_to_mitre_maps_portscan_to_t1046():
    mapping = map_alert_to_mitre({"predicted_binary": 1, "predicted_label": "attack", "attack_type": "portscan"})

    assert mapping["mitre_technique_id"] == "T1046"


def test_map_alert_to_mitre_maps_dos_to_t1498():
    mapping = map_alert_to_mitre({"predicted_binary": 1, "predicted_label": "attack", "attack_type": "ddos"})

    assert mapping["mitre_technique_id"] == "T1498"


def test_normal_predicted_alerts_are_not_mapped_to_attack_techniques():
    mapping = map_alert_to_mitre({"predicted_binary": 0, "predicted_label": "normal", "attack_type": "portscan"})

    assert mapping["mitre_technique_id"] == "none"
    assert mapping["mitre_mapping_confidence"] == 0.0


def test_generate_recommendations_returns_required_sections():
    mapping = map_alert_to_mitre({"predicted_binary": 1, "predicted_label": "attack", "attack_type": "failed_login"})
    recommendations = generate_recommendations({"risk_level": "high"}, mapping)

    for key in [
        "priority",
        "recommended_actions",
        "investigation_steps",
        "containment_suggestions",
        "evidence_to_collect",
        "analyst_note",
    ]:
        assert key in recommendations
    assert recommendations["priority"] == "high"


def test_enrich_soc_predictions_creates_outputs(tmp_path):
    output_dir = tmp_path / "static_graph_cicids_mitre"

    summary = enrich_soc_predictions(STATIC_CICIDS_SOC, output_dir, "static_graph_cicids")

    assert (output_dir / "mitre_enriched_alerts.json").exists()
    assert (output_dir / "recommendation_output.json").exists()
    assert (output_dir / "mitre_summary.json").exists()
    assert "total_alerts" in summary
    assert "mapped_alerts" in summary
    assert "technique_counts" in summary
    assert "priority_counts" in summary

    enriched_alerts = json.loads((output_dir / "mitre_enriched_alerts.json").read_text(encoding="utf-8"))
    assert "mitre_technique_id" in enriched_alerts[0]
    assert "recommended_actions" in enriched_alerts[0]


def test_sprint9_runner_executes_when_soc_outputs_exist():
    summaries = run_sprint9_mitre_recommendations()

    assert summaries
    assert any(summary["model_source"] == "static_graph_cicids" for summary in summaries)
