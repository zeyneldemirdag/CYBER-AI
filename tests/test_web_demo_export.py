import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_web_demo_export import export_demo_data


def test_web_demo_export_creates_required_files():
    export_demo_data()

    assert (PROJECT_ROOT / "web_demo").exists()
    assert (PROJECT_ROOT / "web_demo" / "README_WEB_DEMO.md").exists()
    assert (PROJECT_ROOT / "web_demo" / "index.html").exists()
    assert (PROJECT_ROOT / "web_demo" / "styles.css").exists()
    assert (PROJECT_ROOT / "web_demo" / "app.js").exists()
    assert (PROJECT_ROOT / "web_demo" / "demo_data" / "project_summary.json").exists()
    assert (PROJECT_ROOT / "web_demo" / "demo_data" / "demo_manifest.json").exists()


def test_web_demo_project_summary_matches_current_status():
    export_demo_data()
    summary = json.loads((PROJECT_ROOT / "web_demo" / "demo_data" / "project_summary.json").read_text(encoding="utf-8"))

    assert summary["tests_passed"] == 334
    assert summary["completed_sprints"] == 49
    assert summary["dashboard_sources"] == 4
    assert summary["total_alerts"] == 36
    assert summary["high_risk_alerts"] == 12
    assert summary["status"] == "Graph-temporal analyst-support MVP with explicit evidence boundaries"
    assert summary["production_detector_claim"] is False


def test_web_demo_alert_and_graph_exports_exist():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"
    manifest = json.loads((demo_data_dir / "demo_manifest.json").read_text(encoding="utf-8"))
    top_alerts = json.loads((demo_data_dir / "top_alerts.json").read_text(encoding="utf-8"))
    graph_images = json.loads((demo_data_dir / "graph_images.json").read_text(encoding="utf-8"))

    assert top_alerts
    assert "top_alerts.json" in manifest["demo_data_files"]
    assert graph_images["available"] or graph_images["missing"]


def test_web_demo_scope_is_read_only_and_defensive():
    export_demo_data()
    manifest = json.loads((PROJECT_ROOT / "web_demo" / "demo_data" / "demo_manifest.json").read_text(encoding="utf-8"))
    readme = (PROJECT_ROOT / "web_demo" / "README_WEB_DEMO.md").read_text(encoding="utf-8").lower()

    assert manifest["read_only"] is True
    assert "defensive" in manifest["safety_note"].lower()
    assert "read-only" in readme
    assert "does not confirm attacks" in readme


def test_web_demo_export_creates_cloudflare_tgnn_files():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"

    required_files = [
        "cloudflare_tgnn_summary.json",
        "cloudflare_top_risky_sources.json",
        "cloudflare_top_risky_paths.json",
        "cloudflare_temporal_bursts.json",
        "cloudflare_tgnn_triage_output.json",
    ]

    for file_name in required_files:
        assert (demo_data_dir / file_name).exists()


def test_web_demo_cloudflare_summary_has_data_or_placeholder_warning():
    export_demo_data()
    summary = json.loads(
        (PROJECT_ROOT / "web_demo" / "demo_data" / "cloudflare_tgnn_summary.json").read_text(encoding="utf-8")
    )

    assert "total_events" in summary or "warning" in summary


def test_web_demo_contains_cloudflare_section_and_cautious_copy():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8")
    app_js = (PROJECT_ROOT / "web_demo" / "app.js").read_text(encoding="utf-8")
    combined = f"{index_html}\n{app_js}".lower()

    assert "real cloudflare firewall telemetry" in combined
    assert "tgnn-style temporal triage" in combined
    assert "not confirmed attack" in combined


def test_web_demo_styles_keep_dark_neon_theme_tokens():
    styles = (PROJECT_ROOT / "web_demo" / "styles.css").read_text(encoding="utf-8")

    assert "--bg-main: #030712" in styles
    assert "--primary-neon: #38bdf8" in styles
    assert "--secondary-neon: #2563eb" in styles
    assert "--warning-neon: #f59e0b" in styles


def test_web_demo_export_creates_anomaly_demo_files():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"

    required_files = [
        "anomaly_cloudflare_summary.json",
        "anomaly_cloudflare_events.json",
        "anomaly_cloudflare_top_entities.json",
        "anomaly_cloudflare_temporal_windows.json",
        "anomaly_sample_summary.json",
        "anomaly_cicids_summary.json",
    ]

    for file_name in required_files:
        assert (demo_data_dir / file_name).exists()


def test_web_demo_contains_anomaly_section_and_cautious_copy():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8")
    app_js = (PROJECT_ROOT / "web_demo" / "app.js").read_text(encoding="utf-8")
    combined = f"{index_html}\n{app_js}".lower()

    assert "graph-temporal anomaly intelligence" in combined
    assert "siem/soar" in combined
    assert "not confirmed" in combined


def test_web_demo_exports_explicit_temporal_chain_reports():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"
    summary = json.loads((demo_data_dir / "splunk_temporal_chain_summary.json").read_text(encoding="utf-8"))
    links = json.loads((demo_data_dir / "splunk_temporal_top_links.json").read_text(encoding="utf-8"))

    assert summary.get("total_temporal_event_links") == 52592
    assert summary.get("total_candidate_chains") == 577
    assert links
    assert all(row["behavior_transition"] not in {"none", "repeated_behavior"} for row in links)


def test_web_demo_contains_temporal_chain_section_and_cautious_copy():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8").lower()

    assert "explicit temporal event chains" in index_html
    assert "possibly_precedes" in index_html
    assert "not confirmed attack chains" in index_html


def test_web_demo_navigation_uses_focused_page_views_and_keeps_legacy_hash_support():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8")
    app_js = (PROJECT_ROOT / "web_demo" / "app.js").read_text(encoding="utf-8")

    for view in ["telemetry", "anomaly", "chains", "ad-quality", "live", "alerts", "research", "scope"]:
        assert f"index.html?view={view}" in index_html
        assert f'{view}:' in app_js or f'"{view}":' in app_js
    assert 'chains: "chains"' in app_js
    assert "section.hidden" in app_js


def test_web_demo_exports_ad_traffic_quality_reports():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"

    for file_name in [
        "ad_traffic_quality_summary.json",
        "ad_traffic_cloudflare_readiness.json",
        "ad_traffic_quality_events.json",
        "ad_traffic_candidate_chains.json",
    ]:
        assert (demo_data_dir / file_name).exists()

    summary = json.loads((demo_data_dir / "ad_traffic_quality_summary.json").read_text(encoding="utf-8"))
    assert summary["automatic_blocking_performed"] is False
    assert summary["confirmed_click_fraud"] is False


def test_web_demo_ad_quality_copy_preserves_product_boundaries():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8").lower()

    assert "advertising traffic quality" in index_html
    assert "cannot prevent a click before" in index_html
    assert "do not confirm click fraud" in index_html
    assert "no automatic blocking" in index_html


def test_web_demo_exports_live_pipeline_snapshots():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"
    for file_name in [
        "live_pipeline_summary.json",
        "live_pipeline_recent_events.json",
        "live_pipeline_recent_links.json",
        "environment_isolation_summary.json",
        "analyst_feedback_summary.json",
    ]:
        assert (demo_data_dir / file_name).exists()
    summary = json.loads((demo_data_dir / "live_pipeline_summary.json").read_text(encoding="utf-8"))
    assert summary["read_only_api"] is True
    assert summary["automatic_response"] is False
    assert summary["collectors"]
    isolation = json.loads((demo_data_dir / "environment_isolation_summary.json").read_text(encoding="utf-8"))
    assert isolation["valid"] is True
    assert isolation["cross_environment_links"] == 0


def test_web_demo_exports_feedback_readiness_snapshots():
    export_demo_data()
    demo_data_dir = PROJECT_ROOT / "web_demo" / "demo_data"

    for file_name in [
        "feedback_evaluation_summary.json",
        "feedback_readiness_summary.json",
    ]:
        assert (demo_data_dir / file_name).exists()

    readiness = json.loads((demo_data_dir / "feedback_readiness_summary.json").read_text(encoding="utf-8"))
    assert readiness["tuning_allowed_automatically"] is False
    assert readiness["model_training_performed"] is False
    assert readiness["response_action_performed"] is False


def test_web_demo_live_view_is_cautious_and_does_not_expose_raw_entities():
    index_html = (PROJECT_ROOT / "web_demo" / "index.html").read_text(encoding="utf-8").lower()
    app_js = (PROJECT_ROOT / "web_demo" / "app.js").read_text(encoding="utf-8")

    assert "live graph-temporal pipeline" in index_html
    assert "does not confirm attacks" in index_html
    assert "read-only localhost" in index_html
    assert "analyst feedback loop" in index_html
    assert "feedback-driven tuning readiness" in index_html
    assert "human review gate" in index_html
    assert "127.0.0.1:8765" in app_js
    assert "/feedback" in app_js


def test_web_demo_manifest_tracks_feedback_readiness_exports():
    export_demo_data()
    manifest = json.loads((PROJECT_ROOT / "web_demo" / "demo_data" / "demo_manifest.json").read_text(encoding="utf-8"))

    assert "feedback_evaluation_summary.json" in manifest["demo_data_files"]
    assert "feedback_readiness_summary.json" in manifest["demo_data_files"]
    assert manifest["feedback_evaluation_export"]["tuning_allowed_automatically"] is False
