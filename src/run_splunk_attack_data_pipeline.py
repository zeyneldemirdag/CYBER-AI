from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, write_anomaly_outputs
from anomaly.temporal_ablation import write_temporal_ablation
from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA
from dataset_adapters.splunk_xml_event_adapter import SplunkXmlEventAdapter
from gnn.tgnn_dataset import build_tgnn_event_dataset
from gnn.windows_process_graph import expand_windows_process_graph
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "splunk_attack_data"
MANIFEST_PATH = RAW_DIR / "dataset_manifest.json"
PROCESSED_ROOT = PROJECT_ROOT / "data" / "processed" / "splunk_attack_data"
GRAPH_ROOT = PROJECT_ROOT / "data" / "graph" / "splunk_attack_data"
REPORT_ROOT = PROJECT_ROOT / "reports" / "splunk_attack_data"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_analysis_report(summary: dict[str, object]) -> Path:
    lines = [
        "# Splunk Attack Data Graph-Temporal Analysis",
        "",
        "This package contains realistic Attack Range laboratory telemetry. It is not natural production traffic, "
        "and MITRE labels apply to scenario context rather than every individual event.",
        "",
        "## Inventory",
        "",
        f"- Scenarios: {summary['scenario_count']}",
        f"- Clean XML events: {summary['total_clean_rows']}",
        f"- Nodes across scenario graphs: {summary['total_nodes_across_scenarios']}",
        f"- Edges across scenario graphs: {summary['total_edges_across_scenarios']}",
        f"- Parse warnings: {summary['total_parse_warnings']}",
        f"- All official SHA-256 values verified: {summary['all_hashes_verified']}",
        "",
        "## Scenario Results",
        "",
        "| Scenario | Events | Nodes | Edges | Temporal avg points | Full high/critical | Static-only high/critical | Rank correlation |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for item in summary["scenarios"]:
        ablation = item["temporal_ablation"]
        lines.append(
            f"| {item['scenario_id']} | {item['clean_rows']} | {item['nodes']} | {item['edges']} | "
            f"{ablation['temporal_contribution_average_points']} | {ablation['full_high_or_critical_count']} | "
            f"{ablation['static_only_high_or_critical_count']} | {ablation['full_vs_static_rank_correlation']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The process-aware graph adds process instances, binaries, parent-child links, process access, files, DNS names, and network destinations. "
            "Temporal memory changes scores and event ordering in the larger scenarios, unlike the initial single-pattern Windows Firewall sample.",
            "",
            "These ablations do not demonstrate improved detection accuracy because individual event ground truth is unavailable. "
            "A scenario may include background and supporting events that should not all inherit the scenario MITRE label. "
            "A defensible next benchmark needs benign background telemetry, event-level annotations or bounded attack windows, and held-out temporal evaluation.",
            "",
            "No model training, confirmed compromise claim, actor attribution, or automated response action is included in this pipeline.",
        ]
    )
    output = REPORT_ROOT / "analysis_summary.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output


def _run_file(config: dict[str, str]) -> dict[str, object]:
    input_path = RAW_DIR / config["name"]
    actual_hash = _sha256(input_path)
    if actual_hash.lower() != config["sha256"].lower():
        raise ValueError(f"SHA-256 mismatch for {input_path.name}")

    scenario_id = config["scenario_id"]
    processed_dir = PROCESSED_ROOT / scenario_id
    graph_dir = GRAPH_ROOT / scenario_id
    report_dir = REPORT_ROOT / scenario_id
    processed_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    adapter = SplunkXmlEventAdapter(
        scenario_id=scenario_id,
        mitre_technique=config["mitre_technique"],
        source_type=config["source_type"],
    )
    raw = adapter.load(input_path)
    adapted = adapter.transform(raw)
    extras = [column for column in adapted.columns if column not in STANDARD_EVENT_SCHEMA]
    adapted = adapted[STANDARD_EVENT_SCHEMA + extras]
    adapted_path = processed_dir / "adapted_events.csv"
    clean_path = processed_dir / "clean_events.csv"
    adapted.to_csv(adapted_path, index=False)
    clean = preprocess_logs(adapted_path, clean_path)

    build_graph_tables(clean_path, graph_dir)
    nodes, edges = expand_windows_process_graph(clean_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)
    tgnn = build_tgnn_event_dataset(clean_path, graph_dir / "temporal_edges.csv", report_dir / "tgnn_memory_features.csv")
    anomaly_dataset = build_anomaly_dataset(
        clean_logs_path=clean_path,
        edge_table_path=graph_dir / "edge_table.csv",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
        tgnn_features_path=report_dir / "tgnn_memory_features.csv",
        source_name=scenario_id,
    )
    scored = compute_anomaly_scores(anomaly_dataset)
    anomaly_result = write_anomaly_outputs(scored, report_dir / "anomaly", scenario_id)
    ablation = write_temporal_ablation(
        scored,
        report_dir / "temporal_ablation_summary.json",
        "Scenario-level Splunk Attack Data telemetry is used for pipeline and temporal ablation research. "
        "Individual event labels remain unknown, so these values do not establish event-level detection performance.",
    )

    timestamps = pd.to_datetime(clean["timestamp"], errors="coerce")
    summary = {
        "scenario_id": scenario_id,
        "mitre_technique_context": config["mitre_technique"],
        "source_type": config["source_type"],
        "sha256_verified": True,
        "raw_rows": int(len(raw)),
        "parse_warning_count": int(adapter.parse_warning_count),
        "adapted_rows": int(len(adapted)),
        "clean_rows": int(len(clean)),
        "nodes": int(len(nodes)),
        "edges": int(len(edges)),
        "temporal_edges": int(len(temporal)),
        "tgnn_memory_rows": int(len(tgnn)),
        "start_timestamp": timestamps.min().isoformat() if timestamps.notna().any() else None,
        "end_timestamp": timestamps.max().isoformat() if timestamps.notna().any() else None,
        "event_id_distribution": clean["event_id"].astype(str).value_counts().to_dict(),
        "node_type_distribution": nodes["node_type"].value_counts().to_dict(),
        "edge_type_distribution": edges["edge_type"].value_counts().to_dict(),
        "average_anomaly_score": anomaly_result["average_anomaly_score"],
        "high_or_critical_count": anomaly_result["high_or_critical_count"],
        "temporal_ablation": ablation,
        "event_label_policy": "unknown_event_labels; MITRE technique retained as scenario-level context only",
        "caution": (
            "The scenario was generated in Splunk Attack Range. It is realistic lab telemetry, not natural production traffic, "
            "and does not support confirmed compromise or production-readiness claims."
        ),
    }
    (report_dir / "scenario_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"scenario={scenario_id}; rows={summary['clean_rows']}; nodes={summary['nodes']}; "
        f"edges={summary['edges']}; temporal_edges={summary['temporal_edges']}; warnings={summary['parse_warning_count']}"
    )
    return summary


def _load_completed_scenario(config: dict[str, str]) -> dict[str, object] | None:
    scenario_id = config["scenario_id"]
    summary_path = REPORT_ROOT / scenario_id / "scenario_summary.json"
    required_outputs = [
        summary_path,
        GRAPH_ROOT / scenario_id / "node_table.csv",
        GRAPH_ROOT / scenario_id / "edge_table.csv",
        GRAPH_ROOT / scenario_id / "temporal_edges.csv",
        REPORT_ROOT / scenario_id / "tgnn_memory_features.csv",
    ]
    input_path = RAW_DIR / config["name"]
    if not input_path.exists() or not all(path.exists() for path in required_outputs):
        return None
    if _sha256(input_path).lower() != config["sha256"].lower():
        return None
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if not summary.get("sha256_verified"):
        return None
    print(f"scenario={scenario_id}; status=resumed; rows={summary['clean_rows']}")
    return summary


def run(manifest_path: Path = MANIFEST_PATH, resume: bool = False) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    summaries = []
    for config in manifest["files"]:
        completed = _load_completed_scenario(config) if resume else None
        summaries.append(completed if completed is not None else _run_file(config))
    total = {
        "source_repository": manifest["source_repository"],
        "license": manifest["license"],
        "scenario_count": len(summaries),
        "total_clean_rows": sum(item["clean_rows"] for item in summaries),
        "total_nodes_across_scenarios": sum(item["nodes"] for item in summaries),
        "total_edges_across_scenarios": sum(item["edges"] for item in summaries),
        "all_hashes_verified": all(item["sha256_verified"] for item in summaries),
        "total_parse_warnings": sum(item["parse_warning_count"] for item in summaries),
        "event_level_ground_truth_available": False,
        "scenarios": summaries,
        "cautions": [
            "MITRE labels describe scenario context and are not automatically assigned to every event.",
            "The data is attack-range laboratory telemetry, not natural production traffic.",
            "No model training or automated response action is performed by this runner.",
        ],
    }
    (REPORT_ROOT / "pipeline_summary.json").write_text(json.dumps(total, indent=2), encoding="utf-8")
    write_analysis_report(total)
    print(json.dumps({key: value for key, value in total.items() if key != "scenarios"}, indent=2))
    return total


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run selected Splunk Attack Data XML logs through the graph-temporal pipeline.")
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--resume", action="store_true", help="Reuse hash-verified scenario outputs that are already complete.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.manifest, resume=args.resume)
