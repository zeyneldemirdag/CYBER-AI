import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from lab_benchmark.lab_benchmark_exporter import export_lab_benchmark
from lab_benchmark.lab_scenario_generator import generate_lab_scenarios
from lab_benchmark.scenario_schema import Scenario, validate_scenario


def test_scenario_schema_validates_required_fields():
    scenario = Scenario(
        scenario_id="scenario_001",
        scenario_type="normal_admin",
        start_time="2026-06-13T09:00:00",
        duration_minutes=5,
        entities={"src_ip": "10.0.0.1"},
        expected_event_count=2,
        label="normal",
    )
    result = validate_scenario(scenario)

    assert result["valid"] is True
    assert "scenario_id" in result["evaluation_only_fields"]


def test_lab_generator_creates_multiple_chronological_scenario_types():
    scenarios, events = generate_lab_scenarios(seed=42)

    assert len({scenario.scenario_type for scenario in scenarios}) >= 8
    assert events["timestamp"].is_monotonic_increasing
    assert "scenario_id" in events.columns
    assert "stage_hint_for_evaluation_only" in events.columns
    assert set(events["label"]).issuperset({"normal", "attack"})
    assert events["evaluation_only_note"].str.contains("must not be model features").all()


def test_lab_benchmark_exporter_creates_pipeline_outputs(tmp_path):
    summary = export_lab_benchmark(tmp_path, seed=42)

    assert summary["event_count"] > 0
    assert (tmp_path / "data" / "raw" / "lab_benchmark" / "lab_benchmark_events.csv").exists()
    assert (tmp_path / "data" / "processed" / "lab_benchmark_clean_logs.csv").exists()
    assert (tmp_path / "data" / "graph" / "lab_benchmark" / "node_table.csv").exists()
    assert (tmp_path / "data" / "graph" / "lab_benchmark" / "edge_table.csv").exists()
    assert (tmp_path / "data" / "graph" / "lab_benchmark" / "temporal_edges.csv").exists()
    label_distribution = pd.read_csv(tmp_path / "reports" / "lab_benchmark" / "label_distribution.csv")
    assert set(label_distribution["label"]).issuperset({"normal", "attack"})
    assert (tmp_path / "reports" / "lab_benchmark" / "stage_hint_distribution.csv").exists()
