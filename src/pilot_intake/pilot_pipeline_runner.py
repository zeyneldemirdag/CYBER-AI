from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from dataset_adapters.cloudflare_adapter import CloudflareFirewallAdapter
from dataset_adapters.linux_auth_adapter import LinuxAuthLogAdapter
from dataset_adapters.nginx_adapter import NginxAccessLogAdapter
from dataset_adapters.splunk_adapter import SplunkExportAdapter
from dataset_adapters.wazuh_adapter import WazuhAlertAdapter
from dataset_adapters.windows_event_adapter import WindowsSecurityEventAdapter
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


ADAPTER_CLASSES = {
    "cloudflare_firewall": CloudflareFirewallAdapter,
    "splunk_export": SplunkExportAdapter,
    "wazuh_alerts": WazuhAlertAdapter,
    "nginx_access": NginxAccessLogAdapter,
    "linux_auth": LinuxAuthLogAdapter,
    "windows_security": WindowsSecurityEventAdapter,
}


def run_shadow_pipeline(
    anonymized_files: list[str | Path],
    schema_results: list[dict[str, object]],
    processed_dir: str | Path,
    graph_dir: str | Path,
    report_dir: str | Path,
) -> dict[str, object]:
    processed = Path(processed_dir)
    graph = Path(graph_dir)
    report = Path(report_dir) / "shadow_mode"
    processed.mkdir(parents=True, exist_ok=True)
    graph.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    adapted_frames = []
    unsupported = []
    schema_by_name = {Path(item["file_path"]).stem: item for item in schema_results}
    for path in anonymized_files:
        path = Path(path)
        schema = schema_by_name.get(path.stem.replace("_anonymized", ""), {})
        source_type = str(schema.get("detected_source_type", "unknown"))
        try:
            adapted = _adapt_file(path, source_type)
            if not adapted.empty:
                adapted_frames.append(adapted)
        except Exception as exc:  # noqa: BLE001
            unsupported.append({"file": str(path), "source_type": source_type, "reason": str(exc)})
    if not adapted_frames:
        payload = {"status": "skipped", "reason": "no_supported_anonymized_files", "unsupported": unsupported}
        (report / "unsupported_schema_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload
    combined = pd.concat(adapted_frames, ignore_index=True)
    adapted_path = processed / "adapted_pilot_logs.csv"
    clean_path = processed / "pilot_clean_logs.csv"
    combined.to_csv(adapted_path, index=False)
    clean = preprocess_logs(adapted_path, clean_path)
    nodes, edges = build_graph_tables(clean_path, graph)
    temporal = build_temporal_edges(graph / "edge_table.csv", graph / "temporal_edges.csv")
    summary = {
        "status": "completed",
        "shadow_mode": True,
        "adapted_rows": len(combined),
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal),
        "unsupported": unsupported,
        "caution": "Shadow-mode pipeline does not block traffic or confirm incidents.",
    }
    (report / "pilot_pipeline_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _adapt_file(path: Path, source_type: str) -> pd.DataFrame:
    adapter_cls = ADAPTER_CLASSES.get(source_type)
    if adapter_cls is None:
        return _generic_minimal_adapter(path)
    adapter = adapter_cls()
    raw = pd.read_csv(path) if path.suffix.lower() == ".csv" else adapter.load(path)
    return adapter.transform(raw)


def _generic_minimal_adapter(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    lower = {column.lower(): column for column in df.columns}
    ts = lower.get("timestamp") or lower.get("time") or lower.get("_time")
    src = lower.get("src_ip") or lower.get("src") or lower.get("client_ip") or lower.get("clientip")
    dst = lower.get("dst_ip") or lower.get("dest") or lower.get("host") or lower.get("hostname")
    action = lower.get("action")
    event = lower.get("event_type") or lower.get("event")
    if not ts or not src:
        return pd.DataFrame()
    return pd.DataFrame(
        {
            "timestamp": df[ts],
            "src_ip": df[src].fillna("unknown_ip").astype(str),
            "dst_ip": df[dst].fillna("unknown_host").astype(str) if dst else "unknown_host",
            "user": df[lower["user"]].fillna("unknown_user").astype(str) if "user" in lower else "unknown_user",
            "host": df[dst].fillna("unknown_host").astype(str) if dst else "unknown_host",
            "event_type": df[event].fillna("generic_event").astype(str) if event else "generic_event",
            "action": df[action].fillna("observed").astype(str) if action else "observed",
            "label": "normal",
            "attack_type": "none",
        }
    )
