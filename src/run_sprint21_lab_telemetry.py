from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from dataset_adapters import LinuxAuthLogAdapter, NginxAccessLogAdapter, WindowsSecurityEventAdapter
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "lab"
NGINX_INPUT = RAW_DIR / "nginx_access_sample.log"
LINUX_AUTH_INPUT = RAW_DIR / "linux_auth_sample.log"
WINDOWS_INPUT = RAW_DIR / "windows_security_sample.csv"
ADAPTED_OUTPUT = PROJECT_ROOT / "data" / "raw" / "adapted_lab_logs.csv"
CLEAN_OUTPUT = PROJECT_ROOT / "data" / "processed" / "lab_clean_logs.csv"
GRAPH_DIR = PROJECT_ROOT / "data" / "graph" / "lab"
TEMPORAL_OUTPUT = GRAPH_DIR / "temporal_edges.csv"
REPORT_DIR = PROJECT_ROOT / "reports" / "lab_telemetry"
SUMMARY_OUTPUT = REPORT_DIR / "lab_pipeline_summary.json"


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def _adapt_source(name: str, adapter, input_path: Path) -> pd.DataFrame:
    raw = adapter.load(input_path)
    adapted = adapter.transform(raw)
    adapted["source_dataset"] = name
    return adapted


def run_lab_telemetry_pipeline(window_minutes: int = 5) -> dict[str, object]:
    sources = [
        ("nginx_access", NginxAccessLogAdapter(), NGINX_INPUT),
        ("linux_auth", LinuxAuthLogAdapter(), LINUX_AUTH_INPUT),
        ("windows_security", WindowsSecurityEventAdapter(), WINDOWS_INPUT),
    ]
    adapted_frames = [_adapt_source(name, adapter, input_path) for name, adapter, input_path in sources]
    adapted = pd.concat(adapted_frames, ignore_index=True)

    ADAPTED_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    adapted.drop(columns=["source_dataset"]).to_csv(ADAPTED_OUTPUT, index=False)

    clean = preprocess_logs(ADAPTED_OUTPUT, CLEAN_OUTPUT)
    nodes, edges = build_graph_tables(CLEAN_OUTPUT, GRAPH_DIR)
    temporal_edges = build_temporal_edges(GRAPH_DIR / "edge_table.csv", TEMPORAL_OUTPUT, window_minutes=window_minutes)

    source_counts = pd.concat(adapted_frames, ignore_index=True)["source_dataset"].value_counts().to_dict()
    summary = {
        "sources": [name for name, _, _ in sources],
        "raw_rows_by_source": source_counts,
        "adapted_rows": len(adapted),
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal_edges),
        "label_distribution": clean["label"].value_counts().to_dict(),
        "action_distribution": clean["action"].value_counts().to_dict(),
        "attack_type_distribution": clean["attack_type"].value_counts().to_dict(),
        "graph_output": _display_path(GRAPH_DIR),
        "caution": "Sprint-21 lab telemetry is a controlled defensive sample flow for pipeline validation, not confirmed attack attribution or production detection.",
    }
    _write_json(SUMMARY_OUTPUT, summary)

    for key in [
        "raw_rows_by_source",
        "adapted_rows",
        "clean_rows",
        "nodes",
        "edges",
        "temporal_edges",
        "label_distribution",
        "attack_type_distribution",
        "graph_output",
    ]:
        print(f"{key}={summary[key]}")
    return summary


if __name__ == "__main__":
    run_lab_telemetry_pipeline()
