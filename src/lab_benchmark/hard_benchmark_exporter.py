from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges

from .entity_reuse_protocol import apply_entity_reuse_protocol, build_entity_reuse_report
from .hard_negative_generator import generate_hard_negative_events
from .lab_neural_exporter import export_lab_neural_temporal_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def export_hard_negative_benchmark(protocol: str, scale: str, project_root: str | Path = PROJECT_ROOT, generate: bool = True) -> dict[str, object]:
    project_root = Path(project_root)
    raw_dir = project_root / "data" / "raw" / "hard_negative_benchmark" / protocol / scale
    processed_dir = project_root / "data" / "processed" / "hard_negative_benchmark" / protocol / scale
    graph_dir = project_root / "data" / "graph" / "hard_negative_benchmark" / protocol / scale
    report_dir = project_root / "reports" / "hard_negative_benchmark" / protocol / scale
    for directory in [raw_dir, processed_dir, graph_dir, report_dir]:
        directory.mkdir(parents=True, exist_ok=True)
    raw_path = raw_dir / "events.csv"
    if generate or not raw_path.exists():
        events = generate_hard_negative_events(scale)
        events, entity_report = apply_entity_reuse_protocol(events, protocol)
        events.to_csv(raw_path, index=False)
    else:
        events = pd.read_csv(raw_path)
        entity_report = build_entity_reuse_report(events, protocol)
    metadata = {
        "protocol": protocol,
        "scale": scale,
        "event_count": len(events),
        "scenario_count": int(events["scenario_id"].nunique()),
        "evaluation_only_fields": [
            "scenario_id",
            "scenario_type",
            "difficulty_level",
            "hard_negative_family",
            "entity_reuse_group",
            "stage_hint_for_evaluation_only",
            "explanation_for_evaluation_only",
        ],
        "caution": "Synthetic hard-negative benchmark; not production detection evidence.",
    }
    (raw_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    standard = events[["timestamp", "src_ip", "dst_ip", "user", "host", "event_type", "action", "label", "attack_type"]].copy()
    standard_path = raw_dir / "standard_events.csv"
    standard.to_csv(standard_path, index=False)
    clean_path = processed_dir / "clean_logs.csv"
    clean = preprocess_logs(standard_path, clean_path)
    nodes, edges = build_graph_tables(clean_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv")
    neural = export_lab_neural_temporal_dataset(events, f"hard_negative_{protocol}_{scale}", project_root, dataset_name=f"hard_negative_{protocol}_{scale}")
    report = {
        **metadata,
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal),
        "neural_dataset_dir": str(neural["dataset_dir"]),
        "leakage_status": neural["leakage_audit"]["status"],
    }
    (report_dir / "benchmark_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    events["label"].value_counts().rename_axis("label").reset_index(name="count").to_csv(report_dir / "label_distribution.csv", index=False)
    events["hard_negative_family"].value_counts().rename_axis("hard_negative_family").reset_index(name="count").to_csv(report_dir / "scenario_family_distribution.csv", index=False)
    events["difficulty_level"].value_counts().rename_axis("difficulty_level").reset_index(name="count").to_csv(report_dir / "difficulty_distribution.csv", index=False)
    build_entity_reuse_report(events, protocol, report_dir / "entity_reuse_report.json")
    (report_dir / "leakage_audit.json").write_text(json.dumps(neural["leakage_audit"], indent=2), encoding="utf-8")
    return {"events": events, "report": report, "report_dir": report_dir, "dataset_dir": neural["dataset_dir"], "entity_report": entity_report}
