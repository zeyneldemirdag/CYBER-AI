from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, write_anomaly_outputs
from anomaly.cloudflare_context_calibration import calibrate_cloudflare_anomalies, write_cloudflare_calibration_outputs
from graph_builder import build_graph_tables
from gnn.tgnn_dataset import build_tgnn_event_dataset
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TIMESTAMP_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

BLOCK_ACTIONS = {
    "block by custom rules": "block",
    "blocked": "block",
    "block": "block",
}
CHALLENGE_ACTIONS = {
    "challenge": "challenge",
    "managed challenge": "managed_challenge",
    "js challenge": "js_challenge",
    "interactive challenge": "interactive_challenge",
}


def _next_value(block: list[str], label: str) -> str:
    try:
        index = block.index(label)
    except ValueError:
        return "unknown"
    return block[index + 1] if index + 1 < len(block) else "unknown"


def _normalize_action(value: str) -> str:
    normalized = value.strip().lower()
    if normalized == "not mitigated":
        return "allowed"
    if normalized in BLOCK_ACTIONS:
        return BLOCK_ACTIONS[normalized]
    if normalized in CHALLENGE_ACTIONS:
        return CHALLENGE_ACTIONS[normalized]
    if "block" in normalized:
        return "block"
    if "challenge" in normalized:
        return "challenge"
    return "unknown"


def _infer_attack_type(path: str, action: str) -> str:
    if action == "allowed":
        return "none"
    if action == "unknown":
        return "unknown"

    value = path.lower()
    if any(token in value for token in ("wp-admin", "wp-content", "wp-includes", "wordpress", "xmlrpc", "wlwmanifest")):
        return "wordpress_scan"
    if any(token in value for token in ("/.env", "config", "backup", ".php")):
        return "sensitive_file_probe"
    if any(token in value for token in ("/mcp", "/sse")):
        return "endpoint_probe"
    return "cloudflare_mitigated_request"


def parse_security_analytics_text(text: str) -> list[dict[str, str]]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    starts = [index for index, line in enumerate(lines) if TIMESTAMP_PATTERN.fullmatch(line)]
    records: list[dict[str, str]] = []

    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        block = lines[start:end]
        if len(block) < 5:
            continue

        timezone = block[1] if block[1].startswith("GMT") else "GMT+3"
        src_ip = block[2]
        host = block[3]
        path = block[4]
        mitigation = _next_value(block, "Mitigation")
        action = _normalize_action(mitigation)
        label = "attack" if action in {"block", "challenge", "managed_challenge", "js_challenge", "interactive_challenge"} else (
            "normal" if action == "allowed" else "unknown"
        )

        offset_match = re.fullmatch(r"GMT([+-])(\d{1,2})(?::(\d{2}))?", timezone)
        if offset_match:
            sign, hours, minutes = offset_match.groups()
            iso_offset = f"{sign}{int(hours):02d}:{int(minutes or 0):02d}"
        else:
            iso_offset = "+03:00"
        timestamp = pd.Timestamp(f"{block[0]}{iso_offset}")
        records.append(
            {
                "datetime": timestamp.isoformat(),
                "clientIP": src_ip,
                "clientRequestHTTPHost": host.lower(),
                "clientRequestPath": path,
                "clientRequestHTTPMethodName": _next_value(block, "Method"),
                "action": action,
                "mitigation_display": mitigation,
                "country": _next_value(block, "Country"),
                "asn": _next_value(block, "ASN"),
                "userAgent": _next_value(block, "User agent"),
                "verifiedBotCategory": _next_value(block, "Verified Bot Category"),
                "cacheStatus": _next_value(block, "Cache status"),
                "label": label,
                "attack_type": _infer_attack_type(path, action),
                "source": "cloudflare_security_analytics_sampled_logs",
            }
        )

    return records


def _standard_events(records: list[dict[str, str]]) -> pd.DataFrame:
    events = pd.DataFrame(
        {
            "timestamp": [record["datetime"] for record in records],
            "src_ip": [record["clientIP"] for record in records],
            "dst_ip": [record["clientRequestHTTPHost"] for record in records],
            "user": "unknown_user",
            "host": [record["clientRequestHTTPHost"] for record in records],
            "event_type": "connect",
            "action": [record["action"] for record in records],
            "label": [record["label"] for record in records],
            "attack_type": [record["attack_type"] for record in records],
            "request_path": [record["clientRequestPath"] for record in records],
            "http_method": [record["clientRequestHTTPMethodName"] for record in records],
            "verified_bot_category": [record["verifiedBotCategory"] for record in records],
            "cache_status": [record["cacheStatus"] for record in records],
            "country": [record["country"] for record in records],
            "asn": [record["asn"] for record in records],
            "user_agent": [record["userAgent"] for record in records],
            "mitigation_display": [record["mitigation_display"] for record in records],
        }
    )
    events.insert(0, "raw_event_index", range(1, len(events) + 1))
    return events


def _markdown_table(df: pd.DataFrame) -> str:
    columns = [str(column) for column in df.columns]
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    rows = [
        "| " + " | ".join(str(value).replace("|", "\\|") for value in row) + " |"
        for row in df.itertuples(index=False, name=None)
    ]
    return "\n".join([header, separator, *rows])


def _write_analyst_report(
    calibrated: pd.DataFrame,
    report_dir: Path,
    summary: dict[str, object],
    calibration_summary: dict[str, object],
) -> None:
    level_counts = calibrated["anomaly_level"].value_counts().to_dict()
    calibrated_counts = calibrated["calibrated_level"].value_counts().to_dict()
    action_levels = pd.crosstab(calibrated["action"], calibrated["calibrated_level"]).to_dict(orient="index")
    blocked = calibrated[calibrated["context_type"].eq("mitigated_probe_cluster")].sort_values("calibrated_score", ascending=False)
    unresolved = calibrated[calibrated["context_type"].eq("unresolved_probe_cluster")].sort_values("calibrated_score", ascending=False)
    page_load_like = calibrated[
        calibrated["context_type"].isin(
            ["allowed_asset_burst", "allowed_page_load_burst", "unresolved_page_load_like_session"]
        )
    ]
    allowed_high = calibrated[
        calibrated["action"].eq("allowed") & calibrated["anomaly_level"].isin(["high", "critical"])
    ].sort_values("raw_anomaly_score", ascending=False)

    blocked_sources = (
        blocked.groupby("src_ip")
        .agg(events=("source_log_id", "count"), max_score=("calibrated_score", "max"))
        .reset_index()
        .sort_values(["events", "max_score"], ascending=False)
        .head(10)
    )
    allowed_sources = (
        allowed_high.groupby("src_ip")
        .agg(events=("source_log_id", "count"), max_raw_score=("raw_anomaly_score", "max"), max_calibrated_score=("calibrated_score", "max"))
        .reset_index()
        .sort_values(["events", "max_raw_score"], ascending=False)
        .head(10)
    )
    unresolved_sources = (
        unresolved.groupby("src_ip")
        .agg(events=("source_log_id", "count"), max_score=("calibrated_score", "max"))
        .reset_index()
        .sort_values(["events", "max_score"], ascending=False)
        .head(10)
    )
    page_load_sources = (
        page_load_like.groupby("src_ip")
        .agg(events=("source_log_id", "count"), max_raw_score=("raw_anomaly_score", "max"), max_calibrated_score=("calibrated_score", "max"))
        .reset_index()
        .sort_values(["events", "max_raw_score"], ascending=False)
        .head(10)
    )

    lines = [
        "# Cloudflare Live Shadow-Mode Analyst Report",
        "",
        "This report analyzes copied Cloudflare Security Analytics sampled logs in read-only shadow mode.",
        "It does not confirm attacks, compromise, actor attribution, or production detection performance.",
        "",
        "## Run Summary",
        "",
        f"- Parsed sampled events: {summary['records_parsed']}",
        f"- Clean events: {summary['clean_rows']}",
        f"- Graph edges: {summary['edges']}",
        f"- Temporal edges: {summary['temporal_edges']}",
        f"- Average anomaly score: {summary['average_anomaly_score']}",
        f"- High or critical triage signals: {summary['high_or_critical_count']}",
        f"- Raw anomaly levels: {level_counts}",
        f"- Context-calibrated levels: {calibrated_counts}",
        f"- Allowed high/critical before calibration: {calibration_summary['allowed_high_or_critical_before']}",
        f"- Allowed high/critical after calibration: {calibration_summary['allowed_high_or_critical_after']}",
        f"- Context-calibrated action/level matrix: {action_levels}",
        "",
        "## Noteworthy Cloudflare-Mitigated Clusters",
        "",
        "These are Cloudflare-blocked requests that also received elevated graph-temporal scores. "
        "They are probe-like observations for analyst review, not confirmed exploitation.",
        "",
        _markdown_table(blocked_sources) if not blocked_sources.empty else "No explicitly mitigated probe events were parsed.",
        "",
        "## Probe-Like Clusters With Missing Mitigation Detail",
        "",
        "These path sequences look probe-like, but the copied panel rows do not include mitigation details. "
        "They require raw Cloudflare event review; no blocked/allowed action is inferred.",
        "",
        _markdown_table(unresolved_sources) if not unresolved_sources.empty else "No unresolved probe-like clusters were observed.",
        "",
        "## False-Positive / Context Review",
        "",
        "Some sessions fetched many normal image, CSS, and page assets in the same second. "
        "The raw anomaly layer detects their burst and sequence intensity. The context calibration reduces "
        "static-asset-heavy page-load-like sessions while preserving missing-action context and the raw score for auditability.",
        "",
        _markdown_table(page_load_sources) if not page_load_sources.empty else (
            _markdown_table(allowed_sources) if not allowed_sources.empty else "No page-load-like burst context was observed."
        ),
        "",
        "## Interpretation",
        "",
        "- The strongest review candidates are repeated PHP/WordPress path probes from the same source in short windows.",
        "- Allowed static-asset bursts are contextually deprioritized unless corroborated by other telemetry.",
        "- The calibrated score does not overwrite the raw anomaly score; both remain available for audit.",
        "- Unknown mitigation values were preserved; no action was inferred for abbreviated panel rows.",
        "- Cloudflare sampling means absence of an event is not evidence that it did not occur.",
        "- No automated response action was performed or recommended by the pipeline.",
    ]
    (report_dir / "analyst_shadow_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(input_path: str | Path, run_id: str) -> dict[str, object]:
    input_path = Path(input_path)
    raw_dir = PROJECT_ROOT / "data" / "raw"
    processed_dir = PROJECT_ROOT / "data" / "processed"
    graph_dir = PROJECT_ROOT / "data" / "graph" / run_id
    report_dir = PROJECT_ROOT / "reports" / run_id
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    records = parse_security_analytics_text(input_path.read_text(encoding="utf-8", errors="replace"))
    if not records:
        raise ValueError("No Cloudflare sampled log records were found in the text export")

    raw_json_path = raw_dir / f"{run_id}_events.json"
    adapted_path = raw_dir / f"adapted_{run_id}_logs.csv"
    clean_path = processed_dir / f"{run_id}_clean_logs.csv"
    metadata_path = report_dir / "request_metadata.csv"
    tgnn_path = report_dir / "tgnn_memory_features.csv"

    raw_json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    _standard_events(records).to_csv(adapted_path, index=False)
    clean = preprocess_logs(adapted_path, clean_path)
    nodes, edges = build_graph_tables(clean_path, graph_dir)
    temporal = build_temporal_edges(graph_dir / "edge_table.csv", graph_dir / "temporal_edges.csv", window_minutes=5)
    tgnn = build_tgnn_event_dataset(clean_path, graph_dir / "temporal_edges.csv", tgnn_path)

    clean[["source_log_id", "request_path", "http_method"]].rename(
        columns={"http_method": "method"}
    ).to_csv(metadata_path, index=False)

    anomaly_dataset = build_anomaly_dataset(
        clean_logs_path=clean_path,
        edge_table_path=graph_dir / "edge_table.csv",
        temporal_edges_path=graph_dir / "temporal_edges.csv",
        tgnn_features_path=tgnn_path,
        source_name=run_id,
        triage_output_path=metadata_path,
    )
    scored = compute_anomaly_scores(anomaly_dataset)
    anomaly_result = write_anomaly_outputs(scored, report_dir / "anomaly", run_id)
    calibrated = calibrate_cloudflare_anomalies(scored)
    calibration_summary = write_cloudflare_calibration_outputs(calibrated, report_dir / "context_calibration")

    action_distribution = clean["action"].value_counts(dropna=False).to_dict()
    label_distribution = clean["label"].value_counts(dropna=False).to_dict()
    attack_type_distribution = clean["attack_type"].value_counts(dropna=False).to_dict()
    summary = {
        "run_id": run_id,
        "source_file": str(input_path),
        "sampled_telemetry": True,
        "records_parsed": len(records),
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal),
        "tgnn_memory_rows": len(tgnn),
        "action_distribution": action_distribution,
        "label_distribution": label_distribution,
        "attack_type_distribution": attack_type_distribution,
        "average_anomaly_score": anomaly_result["average_anomaly_score"],
        "high_or_critical_count": anomaly_result["high_or_critical_count"],
        "context_calibration": calibration_summary,
        "cautions": [
            "Cloudflare Security Analytics sampled logs are not a complete request ledger.",
            "Unknown mitigation values were preserved and were not inferred.",
            "Blocked or anomalous-looking events are triage signals, not confirmed attacks or compromise.",
            "This is a read-only shadow-mode analysis and performs no response action.",
        ],
    }
    (report_dir / "live_run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_analyst_report(calibrated, report_dir, summary, calibration_summary)

    print(json.dumps(summary, indent=2))
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze copied Cloudflare Security Analytics sampled logs in shadow mode.")
    parser.add_argument("--input", required=True, help="Path to the copied Cloudflare Security Analytics text.")
    parser.add_argument("--run-id", default="cloudflare_live_20260619", help="Namespaced output identifier.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.input, args.run_id)
