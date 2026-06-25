from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from urllib.parse import parse_qs

import pandas as pd

from anomaly.cloudflare_context_calibration import calibrate_cloudflare_anomalies, write_cloudflare_calibration_outputs
from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, write_anomaly_outputs
from correlation.temporal_event_linker import (
    build_candidate_event_chains,
    build_event_event_graph_edges,
    build_temporal_event_links,
)
from dataset_adapters.cloudflare_adapter import CloudflareFirewallAdapter
from gnn.tgnn_dataset import build_tgnn_event_dataset
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _column(df: pd.DataFrame, name: str, default: str = "unknown") -> pd.Series:
    if name not in df.columns:
        return pd.Series(default, index=df.index)
    return df[name].fillna(default).astype(str)


def _adapt_with_context(adapter: CloudflareFirewallAdapter, raw: pd.DataFrame) -> pd.DataFrame:
    adapted = adapter.transform(raw)
    adapted.insert(0, "raw_event_index", range(1, len(adapted) + 1))
    adapted["request_path"] = _column(raw, "clientRequestPath", "unknown_path")
    adapted["http_method"] = _column(raw, "clientRequestHTTPMethodName", "unknown_method")
    adapted["verified_bot_category"] = _column(raw, "verifiedBotCategory")
    adapted["country"] = _column(raw, "clientCountryName")
    adapted["asn"] = _column(raw, "clientAsn")
    adapted["user_agent"] = _column(raw, "userAgent")
    adapted["rule_description"] = _column(raw, "description")
    queries = _column(raw, "clientRequestQuery", "")
    parsed_queries = queries.map(lambda value: parse_qs(str(value).lstrip("?"), keep_blank_values=False))
    click_tokens = parsed_queries.map(
        lambda values: next((values[key][0] for key in ("gclid", "gbraid", "wbraid") if values.get(key)), "")
    )
    adapted["request_query_present"] = queries.str.strip().ne("")
    adapted["ad_click_marker_present"] = click_tokens.ne("")
    adapted["ad_click_id_hash"] = click_tokens.map(
        lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()[:20] if value else "unknown"
    )
    adapted["ad_campaign_id"] = parsed_queries.map(
        lambda values: next((values[key][0] for key in ("gad_campaignid", "utm_campaign") if values.get(key)), "unknown")
    )
    adapted["referrer_host"] = _column(raw, "clientRefererHost", "unknown")
    adapted["ray_id"] = _column(raw, "rayName", "unknown")
    return adapted


def _add_path_graph_context(
    clean: pd.DataFrame,
    nodes: pd.DataFrame,
    edges: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    node_rows = nodes.to_dict("records")
    edge_rows = edges.to_dict("records")
    seen_nodes = set(nodes["node_id"].astype(str))
    for row in clean.itertuples(index=False):
        path = str(getattr(row, "request_path", "unknown_path") or "unknown_path")
        if path.lower() in {"", "unknown", "unknown_path", "nan", "none"}:
            continue
        digest = hashlib.sha256(path.lower().encode("utf-8")).hexdigest()[:20]
        path_node = f"path:{digest}"
        if path_node not in seen_nodes:
            node_rows.append({"node_id": path_node, "node_type": "Path", "raw_value": path})
            seen_nodes.add(path_node)
        edge_rows.append(
            {
                "source": f"event:{row.source_log_id}",
                "target": path_node,
                "edge_type": "EVENT_REQUESTED_PATH",
                "timestamp": row.timestamp,
                "label": row.label,
                "attack_type": row.attack_type,
                "source_log_id": row.source_log_id,
            }
        )
    return pd.DataFrame(node_rows), pd.DataFrame(edge_rows)


def _distribution(df: pd.DataFrame, column: str) -> dict[str, int]:
    return {str(key): int(value) for key, value in df[column].value_counts(dropna=False).items()}


def _write_analyst_report(
    output: Path,
    summary: dict[str, object],
    calibrated: pd.DataFrame,
    links: pd.DataFrame,
    chains: pd.DataFrame,
) -> None:
    top_context = calibrated["context_type"].value_counts().head(8).to_dict()
    top_priority = calibrated["review_priority"].value_counts().to_dict()
    transitions = links["behavior_transition"].value_counts().head(8).to_dict() if not links.empty else {}
    lines = [
        "# Cloudflare Taxi Site Graph-Temporal Shadow Analysis",
        "",
        "This report analyzes a Cloudflare firewall export in read-only shadow mode.",
        "It does not confirm attacks, compromise, exploitation, or actor attribution.",
        "",
        "## Pipeline Summary",
        "",
        f"- Unique raw records: {summary['raw_rows']}",
        f"- Clean events: {summary['clean_rows']}",
        f"- Graph nodes: {summary['nodes']}",
        f"- Graph edges: {summary['edges']}",
        f"- Temporal edges: {summary['temporal_edges']}",
        f"- TGNN-style memory rows: {summary['tgnn_memory_rows']}",
        f"- Explicit event links: {summary['temporal_event_links']}",
        f"- Candidate chains: {summary['candidate_chain_count']}",
        "",
        "## Triage Summary",
        "",
        f"- Raw anomaly high/critical: {summary['raw_high_or_critical_count']}",
        f"- Context-calibrated high/critical: {summary['calibrated_high_or_critical_count']}",
        f"- Review priorities: {top_priority}",
        f"- Context types: {top_context}",
        f"- Temporal behavior transitions: {transitions}",
        f"- Hashed advertising click markers: {summary.get('ad_click_marker_event_count', 0)}",
        f"- Google referrer rows: {summary.get('google_referrer_event_count', 0)}",
        "",
        "## Interpretation",
        "",
        "- Repeated source/path activity is connected only when entity and time evidence support a candidate relationship.",
        "- Cloudflare action and page-load/probe context calibrate the raw anomaly score without deleting it.",
        "- Candidate chains are triage groupings, not confirmed intrusion chains.",
        "- Referrer values can be spoofed; advertising intent requires click, session, and conversion context.",
        "- Cloudflare exports may be sampled or incomplete and are not a balanced detection benchmark.",
        "- No response action, blocking change, or model training was performed.",
    ]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(
    input_path: str | Path,
    run_id: str,
    project_root: str | Path = PROJECT_ROOT,
    duplicate_export_count: int = 1,
) -> dict[str, object]:
    root = Path(project_root)
    input_path = Path(input_path)
    raw_dir = root / "data" / "raw"
    processed_dir = root / "data" / "processed"
    graph_dir = root / "data" / "graph" / run_id
    report_dir = root / "reports" / run_id
    chain_graph_dir = graph_dir / "event_chains"
    for directory in (raw_dir, processed_dir, graph_dir, report_dir, chain_graph_dir):
        directory.mkdir(parents=True, exist_ok=True)

    source_copy = raw_dir / f"{run_id}_events.json"
    shutil.copy2(input_path, source_copy)
    source_hash = _sha256(source_copy)
    adapter = CloudflareFirewallAdapter()
    raw = adapter.load(source_copy)
    adapted = _adapt_with_context(adapter, raw)
    adapted_path = raw_dir / f"adapted_{run_id}_logs.csv"
    clean_path = processed_dir / f"{run_id}_clean_logs.csv"
    adapted.to_csv(adapted_path, index=False)
    clean = preprocess_logs(adapted_path, clean_path)

    nodes, edges = build_graph_tables(clean_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)
    memory_path = report_dir / "tgnn_memory_features.csv"
    memory = build_tgnn_event_dataset(clean_path, graph_dir / "temporal_edges.csv", memory_path)
    anomaly_dataset = build_anomaly_dataset(
        clean_logs_path=clean_path,
        edge_table_path=graph_dir / "edge_table.csv",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
        tgnn_features_path=memory_path,
        source_name=run_id,
    )
    scored = compute_anomaly_scores(anomaly_dataset)
    anomaly_summary = write_anomaly_outputs(scored, report_dir / "anomaly", run_id)
    calibrated = calibrate_cloudflare_anomalies(scored)
    calibration_summary = write_cloudflare_calibration_outputs(calibrated, report_dir / "context_calibration")

    chain_nodes, chain_edges = _add_path_graph_context(clean, nodes, edges)
    chain_nodes.to_csv(chain_graph_dir / "node_table.csv", index=False)
    chain_edges.to_csv(chain_graph_dir / "edge_table.csv", index=False)
    links = build_temporal_event_links(
        clean,
        chain_nodes,
        chain_edges,
        max_window_minutes=30,
        minimum_link_score=35,
    )
    membership, chains = build_candidate_event_chains(clean, links, minimum_chain_link_score=45)
    event_edges = build_event_event_graph_edges(links)
    links.to_csv(report_dir / "temporal_event_links.csv", index=False)
    membership.to_csv(report_dir / "candidate_chain_events.csv", index=False)
    chains.to_csv(report_dir / "candidate_chain_summary.csv", index=False)
    event_edges.to_csv(chain_graph_dir / "event_event_edge_table.csv", index=False)

    summary = {
        "run_id": run_id,
        "source_sha256": source_hash,
        "downloaded_files_seen": int(duplicate_export_count),
        "unique_exports_processed": 1,
        "duplicate_exports_ignored": max(0, int(duplicate_export_count) - 1),
        "raw_rows": int(len(raw)),
        "adapted_rows": int(len(adapted)),
        "clean_rows": int(len(clean)),
        "nodes": int(len(nodes)),
        "edges": int(len(edges)),
        "temporal_edges": int(len(temporal)),
        "tgnn_memory_rows": int(len(memory)),
        "temporal_event_links": int(len(links)),
        "linked_event_count": int(len(set(links.get("source_event_id", [])) | set(links.get("target_event_id", [])))),
        "candidate_chain_count": int(len(chains)),
        "largest_candidate_chain_events": int(chains["event_count"].max()) if not chains.empty else 0,
        "action_distribution": _distribution(clean, "action"),
        "label_distribution": _distribution(clean, "label"),
        "attack_type_distribution": _distribution(clean, "attack_type"),
        "ad_click_marker_event_count": int(clean.get("ad_click_marker_present", pd.Series(False, index=clean.index)).astype(str).str.lower().eq("true").sum()),
        "google_referrer_event_count": int(clean.get("referrer_host", pd.Series("", index=clean.index)).astype(str).str.lower().str.contains("google").sum()),
        "average_anomaly_score": anomaly_summary["average_anomaly_score"],
        "raw_high_or_critical_count": anomaly_summary["high_or_critical_count"],
        "calibrated_high_or_critical_count": calibration_summary["calibrated_high_or_critical_count"],
        "context_distribution": calibration_summary["context_distribution"],
        "review_priority_distribution": calibration_summary["review_priority_distribution"],
        "event_level_ground_truth_available": False,
        "model_training_performed": False,
        "cautions": [
            "Cloudflare export records are defensive telemetry and may be sampled or incomplete.",
            "Advertising click identifiers are stored only as truncated SHA-256 hashes in processed outputs.",
            "Labels derive from Cloudflare actions and heuristic path context, not confirmed compromise.",
            "Candidate event chains are analyst triage context, not confirmed intrusion chains.",
            "No model training or automated response action was performed.",
        ],
    }
    (report_dir / "analysis_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (report_dir / "source_manifest.json").write_text(
        json.dumps(
            {
                "source_file_name": input_path.name,
                "source_sha256": source_hash,
                "downloaded_files_seen": int(duplicate_export_count),
                "unique_exports_processed": 1,
                "duplicate_exports_ignored": max(0, int(duplicate_export_count) - 1),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    _write_analyst_report(report_dir / "analyst_report.md", summary, calibrated, links, chains)
    print(json.dumps(summary, indent=2))
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a namespaced Cloudflare firewall JSON shadow analysis.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--duplicate-export-count", type=int, default=1)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.input, args.run_id, duplicate_export_count=args.duplicate_export_count)
