from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, write_anomaly_outputs
from anomaly.windows_firewall_context_calibration import (
    calibrate_windows_firewall_packets,
    write_windows_packet_calibration,
)
from anomaly.temporal_ablation import write_temporal_ablation
from dataset_adapters.windows_firewall_adapter import (
    WindowsFirewallManagementAdapter,
    WindowsFirewallPacketLogAdapter,
    standard_first,
)
from graph_builder import build_graph_tables
from gnn.tgnn_dataset import build_tgnn_event_dataset
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRIVATE_RAW_DIR = PROJECT_ROOT / "data" / "pilot" / "raw" / "private"
PROCESSED_DIR = PROJECT_ROOT / "data" / "pilot" / "processed" / "windows_firewall_local"
GRAPH_ROOT = PROJECT_ROOT / "data" / "graph" / "windows_firewall_local"
REPORT_ROOT = PROJECT_ROOT / "reports" / "windows_firewall_local"


def _run_stream(name: str, adapter, input_path: Path) -> dict[str, object]:
    raw = adapter.load(input_path)
    if raw.empty:
        return {"stream": name, "status": "waiting_for_events", "raw_rows": 0}

    adapted = standard_first(adapter.transform(raw))
    adapted_path = PROCESSED_DIR / f"{name}_adapted.csv"
    clean_path = PROCESSED_DIR / f"{name}_clean.csv"
    graph_dir = GRAPH_ROOT / name
    report_dir = REPORT_ROOT / name
    tgnn_path = report_dir / "tgnn_memory_features.csv"
    adapted_path.parent.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    adapted.to_csv(adapted_path, index=False)
    clean = preprocess_logs(adapted_path, clean_path)
    nodes, edges = build_graph_tables(clean_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)
    tgnn = build_tgnn_event_dataset(clean_path, graph_dir / "temporal_edges.csv", tgnn_path)

    anomaly_dataset = build_anomaly_dataset(
        clean_logs_path=clean_path,
        edge_table_path=graph_dir / "edge_table.csv",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
        tgnn_features_path=tgnn_path,
        source_name=f"windows_firewall_{name}",
    )
    scored = compute_anomaly_scores(anomaly_dataset)
    anomaly_result = write_anomaly_outputs(scored, report_dir / "anomaly", f"windows_firewall_{name}")
    packet_context_summary = None
    temporal_ablation = None
    if name == "packet":
        calibrated = calibrate_windows_firewall_packets(scored)
        packet_context_summary = write_windows_packet_calibration(calibrated, report_dir / "context_calibration")
        temporal_ablation = write_temporal_ablation(
            scored,
            report_dir / "temporal_ablation_summary.json",
            "Temporal features provide limited incremental discrimination on this initial short, single-pattern sample. "
            "Longer multi-window collection and mixed connection patterns are required for a meaningful TGNN ablation.",
        )

    event_id_distribution = clean["event_id"].astype(str).value_counts().to_dict() if "event_id" in clean else {}
    summary = {
        "stream": name,
        "status": "completed",
        "raw_rows": int(len(raw)),
        "adapted_rows": int(len(adapted)),
        "clean_rows": int(len(clean)),
        "nodes": int(len(nodes)),
        "edges": int(len(edges)),
        "temporal_edges": int(len(temporal)),
        "tgnn_memory_rows": int(len(tgnn)),
        "action_distribution": clean["action"].value_counts().to_dict(),
        "event_type_distribution": clean["event_type"].value_counts().to_dict(),
        "event_id_distribution": event_id_distribution,
        "average_anomaly_score": anomaly_result["average_anomaly_score"],
        "high_or_critical_count": anomaly_result["high_or_critical_count"],
        "packet_context_calibration": packet_context_summary,
        "temporal_ablation": temporal_ablation,
        "caution": (
            "Windows Firewall events are analyst triage telemetry. Rule changes, packet drops, and anomaly scores "
            "do not by themselves confirm attacks, compromise, or malicious intent."
        ),
    }
    (report_dir / "stream_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if name == "management":
        safe_columns = [
            "source_log_id",
            "timestamp",
            "event_id",
            "event_type",
            "action",
            "user",
            "host",
            "rule_id",
            "application_name",
            "modifying_application_name",
            "direction_code",
            "protocol_code",
            "local_ports",
            "remote_ports",
            "error_code",
        ]
        clean[[column for column in safe_columns if column in clean.columns]].to_csv(
            report_dir / "management_event_inventory.csv", index=False
        )
    return summary


def run(management_input: Path, packet_input: Path) -> dict[str, object]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    streams = []
    if management_input.exists():
        streams.append(_run_stream("management", WindowsFirewallManagementAdapter(), management_input))
    else:
        streams.append({"stream": "management", "status": "missing_input", "raw_rows": 0})
    if packet_input.exists():
        streams.append(_run_stream("packet", WindowsFirewallPacketLogAdapter(), packet_input))
    else:
        streams.append({"stream": "packet", "status": "waiting_for_events", "raw_rows": 0})

    summary = {
        "generated_at": pd.Timestamp.now(tz="Europe/Istanbul").isoformat(),
        "read_only_analysis": True,
        "blocked_logging_only": True,
        "allowed_logging_enabled": False,
        "streams": streams,
        "cautions": [
            "The source export is stored under a git-ignored private raw directory.",
            "Public outputs replace host, user SID, interface, and rule identifiers with deterministic aliases.",
            "Firewall telemetry is not confirmed attack attribution and no automated response action is executed.",
        ],
    }
    (REPORT_ROOT / "pipeline_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run local Windows Firewall exports through the Cyber TGNN AI pipeline.")
    parser.add_argument(
        "--management-input",
        type=Path,
        default=PRIVATE_RAW_DIR / "windows_firewall_management_events.json",
    )
    parser.add_argument(
        "--packet-input",
        type=Path,
        default=PRIVATE_RAW_DIR / "windows_firewall_packet.log",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.management_input, args.packet_input)
