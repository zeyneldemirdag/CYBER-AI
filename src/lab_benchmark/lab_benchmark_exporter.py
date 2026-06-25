from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges

from .lab_scenario_generator import generate_lab_scenarios


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def export_lab_benchmark(project_root: str | Path = PROJECT_ROOT, seed: int = 42) -> dict[str, object]:
    project_root = Path(project_root)
    raw_dir = project_root / "data" / "raw" / "lab_benchmark"
    processed_path = project_root / "data" / "processed" / "lab_benchmark_clean_logs.csv"
    graph_dir = project_root / "data" / "graph" / "lab_benchmark"
    reports_dir = project_root / "reports" / "lab_benchmark"
    raw_dir.mkdir(parents=True, exist_ok=True)
    graph_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    scenarios, events = generate_lab_scenarios(seed=seed)
    raw_events_path = raw_dir / "lab_benchmark_events.csv"
    events.to_csv(raw_events_path, index=False)
    metadata = {
        "scenario_count": len(scenarios),
        "event_count": len(events),
        "evaluation_only_fields": ["scenario_id", "scenario_type", "stage_hint_for_evaluation_only"],
        "caution": "Synthetic lab benchmark is not real enterprise telemetry and does not confirm attacks.",
    }
    (raw_dir / "lab_benchmark_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    standard = events[["timestamp", "src_ip", "dst_ip", "user", "host", "event_type", "action", "label", "attack_type"]].copy()
    standard_path = raw_dir / "lab_benchmark_standard_events.csv"
    standard.to_csv(standard_path, index=False)
    clean = preprocess_logs(standard_path, processed_path)
    nodes, edges = build_graph_tables(processed_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)

    summary = {
        **metadata,
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal),
        "raw_events_path": str(raw_events_path),
        "processed_path": str(processed_path),
        "graph_dir": str(graph_dir),
    }
    (reports_dir / "lab_benchmark_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    events["scenario_type"].value_counts().rename_axis("scenario_type").reset_index(name="count").to_csv(reports_dir / "scenario_distribution.csv", index=False)
    events["label"].value_counts().rename_axis("label").reset_index(name="count").to_csv(reports_dir / "label_distribution.csv", index=False)
    events["stage_hint_for_evaluation_only"].value_counts().rename_axis("stage_hint_for_evaluation_only").reset_index(name="count").to_csv(reports_dir / "stage_hint_distribution.csv", index=False)
    return summary
