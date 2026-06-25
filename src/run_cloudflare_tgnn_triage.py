import json
from pathlib import Path

import pandas as pd

from gnn.tgnn_dataset import build_tgnn_event_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_JSON_PATH = PROJECT_ROOT / "data" / "raw" / "cloudflare_firewall_events.json"
CLEAN_LOGS_PATH = PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv"
EDGE_TABLE_PATH = PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv"
TEMPORAL_EDGES_PATH = PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "tgnn_cloudflare"

SINGLE_CLASS_NOTE = "single-class blocked-event telemetry; not a balanced ML benchmark."


def run_cloudflare_tgnn_triage() -> dict[str, object]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    clean_logs = pd.read_csv(CLEAN_LOGS_PATH)
    temporal_edges = pd.read_csv(TEMPORAL_EDGES_PATH)
    raw_metadata = _build_raw_metadata()

    memory_features = build_tgnn_event_dataset(
        CLEAN_LOGS_PATH,
        TEMPORAL_EDGES_PATH,
        OUTPUT_DIR / "tgnn_memory_features.csv",
    )
    triage = _build_triage_output(clean_logs, temporal_edges, memory_features, raw_metadata)

    triage.to_csv(OUTPUT_DIR / "cloudflare_tgnn_triage_output.csv", index=False)
    _write_json(OUTPUT_DIR / "cloudflare_tgnn_triage_output.json", triage.to_dict(orient="records"))

    top_sources = _top_risky_sources(triage)
    top_paths = _top_risky_paths(triage)
    bursts = _temporal_bursts(triage)
    top_sources.to_csv(OUTPUT_DIR / "top_risky_sources.csv", index=False)
    top_paths.to_csv(OUTPUT_DIR / "top_risky_paths.csv", index=False)
    bursts.to_csv(OUTPUT_DIR / "temporal_bursts.csv", index=False)

    summary = _build_summary(triage, temporal_edges, top_sources, top_paths)
    _write_json(OUTPUT_DIR / "cloudflare_tgnn_summary.json", summary)

    print(f"total_events={summary['total_events']}")
    print(f"total_temporal_edges={summary['total_temporal_edges']}")
    print(f"unique_src_ips={summary['unique_src_ips']}")
    print(f"unique_paths={summary['unique_paths']}")
    print(f"average_risk_score={summary['average_risk_score']:.3f}")
    print(f"risk_level_distribution={summary['risk_level_distribution']}")
    print(f"output_dir={OUTPUT_DIR.relative_to(PROJECT_ROOT)}")
    return summary


def _build_raw_metadata() -> pd.DataFrame:
    with RAW_JSON_PATH.open("r", encoding="utf-8") as raw_file:
        records = json.load(raw_file)
    raw = pd.json_normalize(records)
    raw["timestamp"] = pd.to_datetime(raw["datetime"], errors="coerce")
    raw = raw.dropna(subset=["timestamp"])
    dedupe_columns = [
        "action",
        "clientIP",
        "clientRequestHTTPHost",
        "clientRequestHTTPMethodName",
        "clientRequestPath",
        "clientRequestQuery",
        "datetime",
        "description",
        "source",
    ]
    raw = raw.drop_duplicates(subset=[column for column in dedupe_columns if column in raw.columns])
    raw = raw.sort_values("timestamp").reset_index(drop=True)
    raw.insert(0, "source_log_id", [f"log:{idx + 1:06d}" for idx in range(len(raw))])
    return raw[
        [
            "source_log_id",
            "clientRequestPath",
            "clientRequestHTTPMethodName",
            "clientRequestHTTPHost",
            "clientIP",
            "action",
        ]
    ].rename(
        columns={
            "clientRequestPath": "request_path",
            "clientRequestHTTPMethodName": "method",
            "clientRequestHTTPHost": "raw_host",
            "clientIP": "raw_src_ip",
            "action": "raw_action",
        }
    )


def _build_triage_output(
    clean_logs: pd.DataFrame,
    temporal_edges: pd.DataFrame,
    memory_features: pd.DataFrame,
    raw_metadata: pd.DataFrame,
) -> pd.DataFrame:
    clean_logs = clean_logs.copy()
    clean_logs["timestamp"] = pd.to_datetime(clean_logs["timestamp"], errors="coerce")
    temporal_edges = temporal_edges.copy()
    temporal_edges["timestamp"] = pd.to_datetime(temporal_edges["timestamp"], errors="coerce")

    event_edge_counts = temporal_edges.groupby("source_log_id").size().rename("edge_count").reset_index()
    window_counts = temporal_edges.groupby("window_id")["source_log_id"].nunique().rename("window_event_count").reset_index()
    event_windows = temporal_edges.groupby("source_log_id")["window_id"].first().rename("window_id").reset_index()

    triage = clean_logs.merge(raw_metadata, how="left", on="source_log_id")
    triage = triage.merge(event_edge_counts, how="left", on="source_log_id")
    triage = triage.merge(event_windows, how="left", on="source_log_id").merge(window_counts, how="left", on="window_id")
    memory_columns = ["source_log_id", "memory_norm", "source_memory_norm", "target_memory_norm", "source_target_memory_dot"]
    triage = triage.merge(memory_features[memory_columns], how="left", on="source_log_id")

    triage["request_path"] = triage["request_path"].fillna("unknown_path")
    triage["method"] = triage["method"].fillna("unknown_method")
    triage["edge_count"] = triage["edge_count"].fillna(0).astype(int)
    triage["window_event_count"] = triage["window_event_count"].fillna(0).astype(int)
    for column in ["memory_norm", "source_memory_norm", "target_memory_norm", "source_target_memory_dot"]:
        triage[column] = triage[column].fillna(0.0)

    src_counts = triage["src_ip"].value_counts()
    path_counts = triage["request_path"].value_counts()
    max_src_count = max(int(src_counts.max()), 1)
    max_path_count = max(int(path_counts.max()), 1)
    max_window_count = max(int(triage["window_event_count"].max()), 1)
    max_memory = max(float(triage["memory_norm"].max()), 1.0)

    scored_rows = []
    for _, row in triage.iterrows():
        repeated_src_score = min(20.0, (src_counts[row["src_ip"]] / max_src_count) * 20.0)
        path_probe_score = min(15.0, (path_counts[row["request_path"]] / max_path_count) * 15.0)
        attack_type_score = _attack_type_score(row["attack_type"])
        temporal_burst_score = min(20.0, (row["window_event_count"] / max_window_count) * 20.0)
        memory_intensity_score = min(15.0, (row["memory_norm"] / max_memory) * 15.0)
        sensitive_path_score = _sensitive_path_score(row["request_path"], row["method"])
        risk_score = min(
            100.0,
            repeated_src_score
            + path_probe_score
            + attack_type_score
            + temporal_burst_score
            + memory_intensity_score
            + sensitive_path_score,
        )
        risk_level = _risk_level(risk_score)
        reason_features = _reason_features(
            row,
            repeated_src_score,
            path_probe_score,
            attack_type_score,
            temporal_burst_score,
            memory_intensity_score,
            sensitive_path_score,
        )
        scored_rows.append(
            {
                "source_log_id": row["source_log_id"],
                "timestamp": row["timestamp"].isoformat(),
                "src_ip": row["src_ip"],
                "dst_ip": row["dst_ip"],
                "host": row["host"],
                "request_path": row["request_path"],
                "method": row["method"],
                "action": row["action"],
                "attack_type": row["attack_type"],
                "repeated_src_score": round(repeated_src_score, 3),
                "path_probe_score": round(path_probe_score, 3),
                "attack_type_score": round(attack_type_score, 3),
                "temporal_burst_score": round(temporal_burst_score, 3),
                "memory_intensity_score": round(memory_intensity_score, 3),
                "sensitive_path_score": round(sensitive_path_score, 3),
                "tgnn_memory_score": round(memory_intensity_score, 3),
                "risk_score": round(risk_score, 3),
                "risk_level": risk_level,
                "reason_features": "; ".join(reason_features),
                "explanation": _explanation(risk_level, reason_features),
            }
        )

    return pd.DataFrame(scored_rows).sort_values(["risk_score", "timestamp"], ascending=[False, True]).reset_index(drop=True)


def _attack_type_score(attack_type: str) -> float:
    weights = {
        "sensitive_file_probe": 22.0,
        "wordpress_scan": 18.0,
        "web_scan": 14.0,
        "cloudflare_firewall_event": 10.0,
    }
    return weights.get(str(attack_type), 8.0)


def _sensitive_path_score(path: str, method: str) -> float:
    normalized_path = str(path).lower()
    normalized_method = str(method).lower()
    score = 0.0
    if any(token in normalized_path for token in [".env", "config", "backup", "wp-config", "phpinfo"]):
        score += 18.0
    if any(token in normalized_path for token in ["wp-login", "wp-admin", "xmlrpc", "wp-"]):
        score += 12.0
    if normalized_method == "post" and any(token in normalized_path for token in ["login", "admin", "xmlrpc"]):
        score += 8.0
    return min(score, 20.0)


def _risk_level(score: float) -> str:
    if score <= 30:
        return "low"
    if score <= 60:
        return "medium"
    if score <= 80:
        return "high"
    return "critical"


def _reason_features(
    row: pd.Series,
    repeated_src_score: float,
    path_probe_score: float,
    attack_type_score: float,
    temporal_burst_score: float,
    memory_intensity_score: float,
    sensitive_path_score: float,
) -> list[str]:
    reasons = []
    if repeated_src_score >= 10:
        reasons.append("repeated source IP activity")
    if path_probe_score >= 8:
        reasons.append("repeated path probing")
    if attack_type_score >= 14:
        reasons.append(f"attack_type signal: {row['attack_type']}")
    if temporal_burst_score >= 10:
        reasons.append("clustered temporal window activity")
    if memory_intensity_score >= 8:
        reasons.append("TGNN-style temporal memory intensity")
    if sensitive_path_score >= 10:
        reasons.append("sensitive or WordPress-related path indicator")
    return reasons or ["Cloudflare blocked this request"]


def _explanation(risk_level: str, reasons: list[str]) -> str:
    return (
        f"Cloudflare blocked this request. This event may indicate scanning/probing behavior. "
        f"TGNN-style temporal memory suggests repeated or clustered behavior with {risk_level} triage risk. "
        f"Reason features: {', '.join(reasons)}. This is a triage signal only and requires analyst review."
    )


def _top_risky_sources(triage: pd.DataFrame) -> pd.DataFrame:
    grouped = triage.groupby("src_ip", dropna=False)
    return grouped.agg(
        event_count=("source_log_id", "count"),
        average_risk_score=("risk_score", "mean"),
        max_risk_score=("risk_score", "max"),
        attack_types=("attack_type", lambda values: "|".join(sorted(set(map(str, values))))),
    ).reset_index().sort_values(["max_risk_score", "event_count"], ascending=[False, False])


def _top_risky_paths(triage: pd.DataFrame) -> pd.DataFrame:
    grouped = triage.groupby("request_path", dropna=False)
    return grouped.agg(
        event_count=("source_log_id", "count"),
        average_risk_score=("risk_score", "mean"),
        max_risk_score=("risk_score", "max"),
        attack_types=("attack_type", lambda values: "|".join(sorted(set(map(str, values))))),
    ).reset_index().sort_values(["max_risk_score", "event_count"], ascending=[False, False])


def _temporal_bursts(triage: pd.DataFrame) -> pd.DataFrame:
    triage = triage.copy()
    triage["time_window"] = pd.to_datetime(triage["timestamp"]).dt.floor("5min").astype(str)
    grouped = triage.groupby("time_window", dropna=False)
    return grouped.agg(
        event_count=("source_log_id", "count"),
        unique_src_ips=("src_ip", "nunique"),
        dominant_attack_type=("attack_type", lambda values: values.value_counts().idxmax()),
        max_risk_score=("risk_score", "max"),
    ).reset_index().sort_values(["event_count", "max_risk_score"], ascending=[False, False])


def _build_summary(
    triage: pd.DataFrame,
    temporal_edges: pd.DataFrame,
    top_sources: pd.DataFrame,
    top_paths: pd.DataFrame,
) -> dict[str, object]:
    return {
        "total_events": int(len(triage)),
        "total_temporal_edges": int(len(temporal_edges)),
        "unique_src_ips": int(triage["src_ip"].nunique()),
        "unique_paths": int(triage["request_path"].nunique()),
        "attack_type_distribution": triage["attack_type"].value_counts().to_dict(),
        "risk_level_distribution": triage["risk_level"].value_counts().to_dict(),
        "top_src_ips": top_sources.head(10).to_dict(orient="records"),
        "top_paths": top_paths.head(10).to_dict(orient="records"),
        "average_risk_score": float(round(triage["risk_score"].mean(), 3)),
        "note": SINGLE_CLASS_NOTE,
    }


def _write_json(output_path: Path, payload: object) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


if __name__ == "__main__":
    run_cloudflare_tgnn_triage()
