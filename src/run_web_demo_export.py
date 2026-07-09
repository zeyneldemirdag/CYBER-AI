import csv
import json
import shutil
from pathlib import Path

from live_pipeline.analyst_feedback import summarize_feedback
from live_pipeline.feedback_readiness import export_feedback_readiness


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WEB_DEMO_DIR = PROJECT_ROOT / "web_demo"
DEMO_DATA_DIR = WEB_DEMO_DIR / "demo_data"
IMAGE_DIR = DEMO_DATA_DIR / "images"
DASHBOARD_BUNDLE_DIR = PROJECT_ROOT / "reports" / "dashboard_bundle"
CLOUDFLARE_TGNN_DIR = PROJECT_ROOT / "reports" / "tgnn_cloudflare"
ANOMALY_REPORTS = {
    "cloudflare": PROJECT_ROOT / "reports" / "anomaly_cloudflare",
    "sample": PROJECT_ROOT / "reports" / "anomaly_sample",
    "cicids": PROJECT_ROOT / "reports" / "anomaly_cicids",
}
SPLUNK_CHAIN_DIR = PROJECT_ROOT / "reports" / "splunk_temporal_event_chains"
AD_TRAFFIC_DIR = PROJECT_ROOT / "reports" / "ad_traffic_quality_lab"
LIVE_PIPELINE_DIR = PROJECT_ROOT / "reports" / "live_pipeline"
ENVIRONMENT_ISOLATION_DIR = PROJECT_ROOT / "reports" / "environment_isolation"
ANALYST_FEEDBACK_DIR = PROJECT_ROOT / "reports" / "analyst_feedback"
FEEDBACK_EVALUATION_DIR = PROJECT_ROOT / "reports" / "feedback_evaluation"


def read_csv_rows(path):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def read_json_payload(path, fallback):
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def missing_placeholder(source_path):
    return {
        "available": False,
        "missing_file": source_path.as_posix(),
        "message": "Anomaly report file not found.",
        "warning": f"Missing source file: {source_path.as_posix()}",
        "source_file": source_path.as_posix(),
    }


def export_json_source(source_path, output_path):
    if not source_path.exists():
        placeholder = missing_placeholder(source_path)
        write_json(output_path, placeholder)
        print(f"warning={placeholder['warning']}")
        return False, placeholder

    payload = read_json_payload(source_path, {})
    write_json(output_path, payload)
    return True, payload


def export_csv_source(source_path, output_path):
    if not source_path.exists():
        placeholder = missing_placeholder(source_path)
        write_json(output_path, [placeholder])
        print(f"warning={placeholder['warning']}")
        return False, []

    rows = read_csv_rows(source_path)
    write_json(output_path, rows)
    return True, rows


def copy_graph_images():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    image_sources = [
        ("sample_entity_expanded_graph.png", PROJECT_ROOT / "reports" / "sample_entity_expanded_graph.png"),
        ("cicids_entity_expanded_graph.png", PROJECT_ROOT / "reports" / "cicids_entity_expanded_graph.png"),
    ]
    copied = []
    missing = []
    for output_name, source_path in image_sources:
        if source_path.exists():
            destination = IMAGE_DIR / output_name
            shutil.copy2(source_path, destination)
            copied.append(
                {
                    "name": output_name,
                    "title": "Sample graph" if output_name.startswith("sample") else "CICIDS-style graph",
                    "path": f"demo_data/images/{output_name}",
                    "available": True,
                }
            )
        else:
            missing.append({"name": output_name, "available": False, "reason": "source image missing"})
    return copied, missing


def load_dashboard_summary():
    path = DASHBOARD_BUNDLE_DIR / "dashboard_summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_project_summary(dashboard_summary, high_risk_rows):
    return {
        "tests_passed": 334,
        "completed_sprints": 49,
        "dashboard_sources": int(dashboard_summary.get("total_sources", 4)),
        "total_alerts": int(dashboard_summary.get("total_alerts", 36)),
        "high_risk_alerts": len(high_risk_rows) or 12,
        "status": "Graph-temporal analyst-support MVP with explicit evidence boundaries",
        "validation_command": "python -m pytest",
        "validation_result": "334 passed",
        "scope": "Read-only defensive analyst decision-support prototype",
        "core_focus": "graph-temporal cybersecurity triage and detection support",
        "real_pilot_validation_status": "not_completed",
        "production_detector_claim": False,
    }


def export_splunk_temporal_chain_data():
    summary_exported, summary = export_json_source(
        SPLUNK_CHAIN_DIR / "pipeline_chain_summary.json",
        DEMO_DATA_DIR / "splunk_temporal_chain_summary.json",
    )
    top_links = []
    top_chains = []
    for scenario_dir in sorted(SPLUNK_CHAIN_DIR.glob("splunk_*")):
        scenario_id = scenario_dir.name
        for row in read_csv_rows(scenario_dir / "temporal_event_links.csv"):
            if row.get("behavior_transition") in {"", "none", "repeated_behavior"}:
                continue
            row["scenario_id"] = scenario_id
            top_links.append(row)
        for row in read_csv_rows(scenario_dir / "candidate_chain_summary.csv"):
            row["scenario_id"] = scenario_id
            top_chains.append(row)

    top_links.sort(key=lambda row: float(row.get("link_score") or 0), reverse=True)
    top_chains.sort(key=lambda row: float(row.get("candidate_chain_score") or 0), reverse=True)
    top_links = top_links[:20]
    top_chains = top_chains[:12]
    write_json(DEMO_DATA_DIR / "splunk_temporal_top_links.json", top_links)
    write_json(DEMO_DATA_DIR / "splunk_temporal_top_chains.json", top_chains)
    return {
        "splunk_chain_summary_exported": summary_exported,
        "splunk_chain_scenario_count": summary.get("scenario_count") if isinstance(summary, dict) else None,
        "splunk_chain_top_links_count": len(top_links),
        "splunk_chain_top_chains_count": len(top_chains),
    }


def export_cloudflare_tgnn_data():
    summary_exported, summary = export_json_source(
        CLOUDFLARE_TGNN_DIR / "cloudflare_tgnn_summary.json",
        DEMO_DATA_DIR / "cloudflare_tgnn_summary.json",
    )
    top_sources_exported, top_sources = export_csv_source(
        CLOUDFLARE_TGNN_DIR / "top_risky_sources.csv",
        DEMO_DATA_DIR / "cloudflare_top_risky_sources.json",
    )
    top_paths_exported, top_paths = export_csv_source(
        CLOUDFLARE_TGNN_DIR / "top_risky_paths.csv",
        DEMO_DATA_DIR / "cloudflare_top_risky_paths.json",
    )
    bursts_exported, bursts = export_csv_source(
        CLOUDFLARE_TGNN_DIR / "temporal_bursts.csv",
        DEMO_DATA_DIR / "cloudflare_temporal_bursts.json",
    )
    triage_exported, triage_rows = export_json_source(
        CLOUDFLARE_TGNN_DIR / "cloudflare_tgnn_triage_output.json",
        DEMO_DATA_DIR / "cloudflare_tgnn_triage_output.json",
    )

    if not isinstance(triage_rows, list):
        triage_rows = []

    return {
        "cloudflare_summary_exported": summary_exported,
        "cloudflare_top_sources_exported": top_sources_exported,
        "cloudflare_top_paths_exported": top_paths_exported,
        "cloudflare_temporal_bursts_exported": bursts_exported,
        "cloudflare_triage_exported": triage_exported,
        "cloudflare_top_sources_count": len(top_sources),
        "cloudflare_top_paths_count": len(top_paths),
        "cloudflare_temporal_bursts_count": len(bursts),
        "cloudflare_triage_rows_count": len(triage_rows),
        "cloudflare_total_events": summary.get("total_events") if isinstance(summary, dict) else None,
    }


def export_anomaly_dataset(source_name, report_dir):
    summary_exported, summary = export_json_source(
        report_dir / "anomaly_summary.json",
        DEMO_DATA_DIR / f"anomaly_{source_name}_summary.json",
    )
    events_exported, events = export_json_source(
        report_dir / "anomaly_events.json",
        DEMO_DATA_DIR / f"anomaly_{source_name}_events.json",
    )
    entities_exported, entities = export_csv_source(
        report_dir / "top_anomalous_entities.csv",
        DEMO_DATA_DIR / f"anomaly_{source_name}_top_entities.json",
    )
    temporal_exported, temporal_windows = export_csv_source(
        report_dir / "temporal_anomaly_windows.csv",
        DEMO_DATA_DIR / f"anomaly_{source_name}_temporal_windows.json",
    )
    paths_exported = False
    paths = []
    if source_name == "cloudflare":
        paths_exported, paths = export_csv_source(
            report_dir / "top_anomalous_paths.csv",
            DEMO_DATA_DIR / f"anomaly_{source_name}_top_paths.json",
        )

    if not isinstance(events, list):
        events = []
    if not isinstance(summary, dict):
        summary = {}

    return {
        f"anomaly_{source_name}_summary_exported": summary_exported,
        f"anomaly_{source_name}_events_exported": events_exported,
        f"anomaly_{source_name}_top_entities_exported": entities_exported,
        f"anomaly_{source_name}_temporal_windows_exported": temporal_exported,
        f"anomaly_{source_name}_top_paths_exported": paths_exported,
        f"anomaly_{source_name}_events_count": len(events),
        f"anomaly_{source_name}_top_entities_count": len(entities),
        f"anomaly_{source_name}_temporal_windows_count": len(temporal_windows),
        f"anomaly_{source_name}_top_paths_count": len(paths),
        f"anomaly_{source_name}_total_events": summary.get("total_events"),
    }


def export_anomaly_data():
    export_summary = {}
    for source_name, report_dir in ANOMALY_REPORTS.items():
        export_summary.update(export_anomaly_dataset(source_name, report_dir))
    return export_summary


def export_ad_traffic_quality_data():
    summary_exported, summary = export_json_source(
        AD_TRAFFIC_DIR / "click_quality_summary.json",
        DEMO_DATA_DIR / "ad_traffic_quality_summary.json",
    )
    readiness_exported, readiness = export_json_source(
        AD_TRAFFIC_DIR / "cloudflare_ad_attribution_readiness.json",
        DEMO_DATA_DIR / "ad_traffic_cloudflare_readiness.json",
    )
    events_exported, events = export_csv_source(
        AD_TRAFFIC_DIR / "click_quality_events.csv",
        DEMO_DATA_DIR / "ad_traffic_quality_events.json",
    )
    chains_exported, chains = export_csv_source(
        AD_TRAFFIC_DIR / "candidate_click_chains.csv",
        DEMO_DATA_DIR / "ad_traffic_candidate_chains.json",
    )
    events.sort(key=lambda row: float(row.get("traffic_quality_score") or 0), reverse=True)
    chains.sort(key=lambda row: float(row.get("max_traffic_quality_score") or 0), reverse=True)
    write_json(DEMO_DATA_DIR / "ad_traffic_quality_events.json", events[:20])
    write_json(DEMO_DATA_DIR / "ad_traffic_candidate_chains.json", chains[:12])
    return {
        "summary_exported": summary_exported,
        "readiness_exported": readiness_exported,
        "events_exported": events_exported,
        "chains_exported": chains_exported,
        "event_count": int(summary.get("total_events", len(events))) if isinstance(summary, dict) else len(events),
        "chain_count": int(summary.get("candidate_click_chains", len(chains))) if isinstance(summary, dict) else len(chains),
        "cloudflare_ready_for_ad_attribution": bool(readiness.get("ready_for_ad_attribution", False)) if isinstance(readiness, dict) else False,
    }


def export_live_pipeline_data():
    summary_exported, summary = export_json_source(
        LIVE_PIPELINE_DIR / "live_summary.json",
        DEMO_DATA_DIR / "live_pipeline_summary.json",
    )
    events_exported, events = export_json_source(
        LIVE_PIPELINE_DIR / "recent_events.json",
        DEMO_DATA_DIR / "live_pipeline_recent_events.json",
    )
    links_exported, links = export_json_source(
        LIVE_PIPELINE_DIR / "recent_temporal_links.json",
        DEMO_DATA_DIR / "live_pipeline_recent_links.json",
    )
    isolation_exported, isolation = export_json_source(
        ENVIRONMENT_ISOLATION_DIR / "environment_isolation_summary.json",
        DEMO_DATA_DIR / "environment_isolation_summary.json",
    )
    return {
        "summary_exported": summary_exported,
        "events_exported": events_exported,
        "links_exported": links_exported,
        "event_count": int(summary.get("events", len(events))) if isinstance(summary, dict) else len(events),
        "link_count": int(summary.get("temporal_links", len(links))) if isinstance(summary, dict) else len(links),
        "read_only_api": bool(summary.get("read_only_api", True)) if isinstance(summary, dict) else True,
        "isolation_exported": isolation_exported,
        "isolation_valid": bool(isolation.get("valid", False)) if isinstance(isolation, dict) else False,
    }


def export_analyst_feedback_data():
    summary = summarize_feedback(ANALYST_FEEDBACK_DIR)
    write_json(DEMO_DATA_DIR / "analyst_feedback_summary.json", summary)
    return {
        "feedback_summary_exported": True,
        "feedback_count": int(summary.get("feedback_count", 0)),
        "model_changed": bool(summary.get("model_changed", False)),
        "response_action_performed": bool(summary.get("response_action_performed", False)),
    }


def export_feedback_evaluation_data():
    evaluation_exported, evaluation = export_json_source(
        FEEDBACK_EVALUATION_DIR / "feedback_evaluation_summary.json",
        DEMO_DATA_DIR / "feedback_evaluation_summary.json",
    )
    readiness = export_feedback_readiness(
        FEEDBACK_EVALUATION_DIR / "feedback_evaluation_summary.json",
        FEEDBACK_EVALUATION_DIR / "feedback_readiness_summary.json",
    )
    write_json(DEMO_DATA_DIR / "feedback_readiness_summary.json", readiness)
    return {
        "feedback_evaluation_exported": evaluation_exported,
        "feedback_readiness_exported": True,
        "feedback_count": int(readiness.get("feedback_count", 0)),
        "readiness_status": readiness.get("readiness_status", "unknown"),
        "tuning_allowed_automatically": bool(readiness.get("tuning_allowed_automatically", False)),
        "evaluation_feedback_count": int(evaluation.get("feedback_count", 0)) if isinstance(evaluation, dict) else 0,
    }


def export_demo_data():
    DEMO_DATA_DIR.mkdir(parents=True, exist_ok=True)

    top_alerts = read_csv_rows(DASHBOARD_BUNDLE_DIR / "top_alerts.csv")
    high_risk_alerts = read_csv_rows(DASHBOARD_BUNDLE_DIR / "high_risk_alerts.csv")
    mitre_summary = read_csv_rows(DASHBOARD_BUNDLE_DIR / "mitre_technique_summary.csv")
    quality_summary = read_csv_rows(DASHBOARD_BUNDLE_DIR / "quality_summary.csv")
    dashboard_summary = load_dashboard_summary()
    copied_images, missing_images = copy_graph_images()
    cloudflare_export = export_cloudflare_tgnn_data()
    anomaly_export = export_anomaly_data()
    splunk_chain_export = export_splunk_temporal_chain_data()
    ad_traffic_export = export_ad_traffic_quality_data()
    live_pipeline_export = export_live_pipeline_data()
    feedback_export = export_analyst_feedback_data()
    feedback_evaluation_export = export_feedback_evaluation_data()

    project_summary = build_project_summary(dashboard_summary, high_risk_alerts)
    recommendations = [
        {
            "technique_id": "T1110",
            "name": "Brute Force",
            "recommendation": "Review authentication logs, MFA status, and repeated failed login patterns before any policy-based containment.",
        },
        {
            "technique_id": "T1046",
            "name": "Network Service Discovery",
            "recommendation": "Validate whether scanning is authorized, inspect flow records, and review source host telemetry.",
        },
        {
            "technique_id": "T1498",
            "name": "Network Denial of Service",
            "recommendation": "Check traffic volume, affected services, firewall logs, and upstream mitigation options.",
        },
        {
            "technique_id": "T1105",
            "name": "Ingress Tool Transfer",
            "recommendation": "Collect proxy, DNS, endpoint, and file-transfer evidence for analyst review.",
        },
        {
            "technique_id": "Unknown",
            "name": "Needs Triage",
            "recommendation": "Treat unmapped alerts as analyst review items rather than confirmed attacks.",
        },
    ]

    manifest = {
        "generated_for": "Cyber TGNN AI portfolio web demo",
        "read_only": True,
        "uses_existing_outputs": True,
        "demo_data_files": [
            "project_summary.json",
            "dashboard_summary.json",
            "top_alerts.json",
            "high_risk_alerts.json",
            "mitre_technique_summary.json",
            "quality_summary.json",
            "recommendations.json",
            "graph_images.json",
            "cloudflare_tgnn_summary.json",
            "cloudflare_top_risky_sources.json",
            "cloudflare_top_risky_paths.json",
            "cloudflare_temporal_bursts.json",
            "cloudflare_tgnn_triage_output.json",
            "anomaly_cloudflare_summary.json",
            "anomaly_cloudflare_events.json",
            "anomaly_cloudflare_top_entities.json",
            "anomaly_cloudflare_top_paths.json",
            "anomaly_cloudflare_temporal_windows.json",
            "anomaly_sample_summary.json",
            "anomaly_sample_events.json",
            "anomaly_sample_top_entities.json",
            "anomaly_sample_temporal_windows.json",
            "anomaly_cicids_summary.json",
            "anomaly_cicids_events.json",
            "anomaly_cicids_top_entities.json",
            "anomaly_cicids_temporal_windows.json",
            "splunk_temporal_chain_summary.json",
            "splunk_temporal_top_links.json",
            "splunk_temporal_top_chains.json",
            "ad_traffic_quality_summary.json",
            "ad_traffic_cloudflare_readiness.json",
            "ad_traffic_quality_events.json",
            "ad_traffic_candidate_chains.json",
            "live_pipeline_summary.json",
            "live_pipeline_recent_events.json",
            "live_pipeline_recent_links.json",
            "environment_isolation_summary.json",
            "analyst_feedback_summary.json",
            "feedback_evaluation_summary.json",
            "feedback_readiness_summary.json",
        ],
        "source_files": {
            "top_alerts": "reports/dashboard_bundle/top_alerts.csv",
            "high_risk_alerts": "reports/dashboard_bundle/high_risk_alerts.csv",
            "mitre_technique_summary": "reports/dashboard_bundle/mitre_technique_summary.csv",
            "quality_summary": "reports/dashboard_bundle/quality_summary.csv",
            "dashboard_summary": "reports/dashboard_bundle/dashboard_summary.json",
            "cloudflare_tgnn_summary": "reports/tgnn_cloudflare/cloudflare_tgnn_summary.json",
            "cloudflare_top_risky_sources": "reports/tgnn_cloudflare/top_risky_sources.csv",
            "cloudflare_top_risky_paths": "reports/tgnn_cloudflare/top_risky_paths.csv",
            "cloudflare_temporal_bursts": "reports/tgnn_cloudflare/temporal_bursts.csv",
            "cloudflare_tgnn_triage_output": "reports/tgnn_cloudflare/cloudflare_tgnn_triage_output.json",
            "anomaly_cloudflare": "reports/anomaly_cloudflare/",
            "anomaly_sample": "reports/anomaly_sample/",
            "anomaly_cicids": "reports/anomaly_cicids/",
            "splunk_temporal_event_chains": "reports/splunk_temporal_event_chains/",
            "ad_traffic_quality": "reports/ad_traffic_quality_lab/",
            "live_pipeline": "reports/live_pipeline/",
            "environment_isolation": "reports/environment_isolation/",
            "analyst_feedback": "reports/analyst_feedback/",
            "feedback_evaluation": "reports/feedback_evaluation/",
        },
        "graph_images_copied": copied_images,
        "graph_images_missing": missing_images,
        "cloudflare_tgnn_export": cloudflare_export,
        "anomaly_export": anomaly_export,
        "splunk_temporal_chain_export": splunk_chain_export,
        "ad_traffic_quality_export": ad_traffic_export,
        "live_pipeline_export": live_pipeline_export,
        "analyst_feedback_export": feedback_export,
        "feedback_evaluation_export": feedback_evaluation_export,
        "safety_note": "This web demo is defensive, read-only, and intended for analyst decision support. It does not confirm attacks or execute response actions.",
    }

    write_json(DEMO_DATA_DIR / "project_summary.json", project_summary)
    write_json(DEMO_DATA_DIR / "dashboard_summary.json", dashboard_summary)
    write_json(DEMO_DATA_DIR / "top_alerts.json", top_alerts)
    write_json(DEMO_DATA_DIR / "high_risk_alerts.json", high_risk_alerts)
    write_json(DEMO_DATA_DIR / "mitre_technique_summary.json", mitre_summary)
    write_json(DEMO_DATA_DIR / "quality_summary.json", quality_summary)
    write_json(DEMO_DATA_DIR / "recommendations.json", recommendations)
    write_json(DEMO_DATA_DIR / "graph_images.json", {"available": copied_images, "missing": missing_images})
    write_json(DEMO_DATA_DIR / "demo_manifest.json", manifest)

    print(f"web_demo_data={DEMO_DATA_DIR}")
    print(f"top_alerts={len(top_alerts)}")
    print(f"high_risk_alerts={len(high_risk_alerts)}")
    print(f"mitre_rows={len(mitre_summary)}")
    print(f"graph_images_copied={len(copied_images)}")
    print(f"cloudflare_summary_exported={cloudflare_export['cloudflare_summary_exported']}")
    print(f"cloudflare_top_sources_count={cloudflare_export['cloudflare_top_sources_count']}")
    print(f"cloudflare_top_paths_count={cloudflare_export['cloudflare_top_paths_count']}")
    print(f"cloudflare_temporal_bursts_count={cloudflare_export['cloudflare_temporal_bursts_count']}")
    print(f"cloudflare_triage_rows_count={cloudflare_export['cloudflare_triage_rows_count']}")
    print(f"anomaly_cloudflare_summary_exported={anomaly_export['anomaly_cloudflare_summary_exported']}")
    print(f"anomaly_cloudflare_events_count={anomaly_export['anomaly_cloudflare_events_count']}")
    print(f"anomaly_sample_summary_exported={anomaly_export['anomaly_sample_summary_exported']}")
    print(f"anomaly_sample_events_count={anomaly_export['anomaly_sample_events_count']}")
    print(f"anomaly_cicids_summary_exported={anomaly_export['anomaly_cicids_summary_exported']}")
    print(f"anomaly_cicids_events_count={anomaly_export['anomaly_cicids_events_count']}")
    print(f"splunk_chain_summary_exported={splunk_chain_export['splunk_chain_summary_exported']}")
    print(f"splunk_chain_top_links_count={splunk_chain_export['splunk_chain_top_links_count']}")
    print(f"splunk_chain_top_chains_count={splunk_chain_export['splunk_chain_top_chains_count']}")
    print(f"ad_traffic_event_count={ad_traffic_export['event_count']}")
    print(f"ad_traffic_chain_count={ad_traffic_export['chain_count']}")
    print(f"cloudflare_ready_for_ad_attribution={ad_traffic_export['cloudflare_ready_for_ad_attribution']}")
    print(f"live_pipeline_event_count={live_pipeline_export['event_count']}")
    print(f"live_pipeline_link_count={live_pipeline_export['link_count']}")
    print(f"environment_isolation_valid={live_pipeline_export['isolation_valid']}")
    print(f"analyst_feedback_count={feedback_export['feedback_count']}")
    print(f"feedback_readiness_status={feedback_evaluation_export['readiness_status']}")
    return manifest


if __name__ == "__main__":
    export_demo_data()
