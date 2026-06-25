import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(DASHBOARD_DIR))
sys.path.insert(0, str(SRC_DIR))

from dashboard_data import build_dashboard_summary, discover_soc_sources, load_soc_source
from run_sprint11_dashboard_export import run_dashboard_export


def test_discover_soc_sources_finds_sources_when_reports_exist():
    sources = discover_soc_sources(PROJECT_ROOT / "reports" / "soc_outputs")

    assert sources
    assert any(source["source_name"] == "static_graph_cicids" for source in sources)


def test_load_soc_source_returns_expected_keys():
    loaded = load_soc_source("static_graph_cicids", PROJECT_ROOT / "reports" / "soc_outputs")

    expected_keys = {
        "source_name",
        "prediction_output",
        "prediction_summary",
        "mitre_enriched_alerts",
        "recommendation_output",
        "mitre_summary",
        "quality_report",
        "available_files",
    }
    assert expected_keys.issubset(loaded)


def test_build_dashboard_summary_returns_totals():
    summary = build_dashboard_summary(PROJECT_ROOT / "reports" / "soc_outputs")

    assert summary["total_sources"] >= 1
    assert summary["total_alerts"] >= 1


def test_dashboard_export_creates_bundle_files(tmp_path):
    output_dir = tmp_path / "dashboard_bundle"

    summary = run_dashboard_export(output_dir)

    assert summary["total_sources"] >= 1
    assert (output_dir / "dashboard_summary.json").exists()
    assert (output_dir / "top_alerts.csv").exists()
    assert (output_dir / "quality_summary.csv").exists()


def test_missing_files_are_handled_safely(tmp_path):
    sources = discover_soc_sources(tmp_path)
    loaded = load_soc_source("missing_source", tmp_path)
    summary = build_dashboard_summary(tmp_path)

    assert sources == []
    assert loaded["prediction_output"] == []
    assert summary["total_sources"] == 0
