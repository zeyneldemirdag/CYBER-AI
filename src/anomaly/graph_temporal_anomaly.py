from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from anomaly.anomaly_summary import generate_anomaly_summary
except ImportError:  # pragma: no cover - supports direct script execution
    from .anomaly_summary import generate_anomaly_summary


SENSITIVE_PATH_INDICATORS = [
    "wp-login",
    "wp-admin",
    "upload.php",
    ".env",
    "config",
    "backup",
    "xmlrpc",
    "/.well-known",
]

OUTPUT_COLUMNS = [
    "source_name",
    "source_log_id",
    "timestamp",
    "src_ip",
    "dst_ip",
    "host",
    "user",
    "request_path",
    "event_type",
    "action",
    "label",
    "attack_type",
    "anomaly_score",
    "anomaly_level",
    "entity_frequency_anomaly_score",
    "path_rarity_score",
    "temporal_burst_score",
    "graph_novelty_score",
    "sequence_anomaly_score",
    "tgnn_memory_anomaly_score",
    "anomaly_reasons",
    "analyst_note",
]


def load_optional_csv(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def normalize_score(series_or_value: Any) -> pd.Series | float:
    """Normalize a scalar or Series to the 0-100 range with deterministic handling."""
    if isinstance(series_or_value, pd.Series):
        values = pd.to_numeric(series_or_value, errors="coerce").fillna(0)
        minimum = float(values.min()) if not values.empty else 0.0
        maximum = float(values.max()) if not values.empty else 0.0
        if maximum == minimum:
            # A constant feature cannot distinguish anomalous rows from the local baseline.
            return pd.Series(0.0, index=values.index)
        return ((values - minimum) / (maximum - minimum) * 100).clip(0, 100)

    value = pd.to_numeric(pd.Series([series_or_value]), errors="coerce").fillna(0).iloc[0]
    return float(max(0, min(100, value)))


def _safe_column(df: pd.DataFrame, column: str, default: str = "") -> None:
    if column not in df.columns:
        df[column] = default


def _mode_or_first(series: pd.Series) -> Any:
    non_empty = series.dropna()
    if non_empty.empty:
        return ""
    mode = non_empty.mode()
    return mode.iloc[0] if not mode.empty else non_empty.iloc[0]


def _contains_sensitive_path(path: Any) -> bool:
    value = str(path).lower()
    if not value or value == "nan":
        return False
    if value.split("?", 1)[0].rstrip("/") == "/.well-known/traffic-advice":
        return False
    if "php" in value and ("wp-content" in value or "/uploads" in value or "/.well-known" in value):
        return True
    return any(indicator in value for indicator in SENSITIVE_PATH_INDICATORS)


def _read_json_or_csv(path: str | Path | None) -> pd.DataFrame:
    if path is None:
        return pd.DataFrame()
    path = Path(path)
    if not path.exists():
        return pd.DataFrame()
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, list):
            return pd.DataFrame(payload)
        return pd.DataFrame([payload])
    return pd.read_csv(path)


def _merge_edge_features(base_df: pd.DataFrame, edge_df: pd.DataFrame) -> pd.DataFrame:
    if edge_df.empty or "source_log_id" not in edge_df.columns:
        base_df["edge_count"] = 0
        base_df["unique_edge_types"] = 0
        base_df["unique_graph_nodes"] = 0
        return base_df

    edge_df = edge_df.copy()
    edge_df["relationship"] = edge_df.get("source", "").astype(str) + "->" + edge_df.get("target", "").astype(str)
    edge_features = (
        edge_df.groupby("source_log_id")
        .agg(
            edge_count=("edge_type", "size"),
            unique_edge_types=("edge_type", "nunique"),
            unique_graph_nodes=("relationship", "nunique"),
        )
        .reset_index()
    )
    return base_df.merge(edge_features, on="source_log_id", how="left")


def _merge_temporal_features(base_df: pd.DataFrame, temporal_df: pd.DataFrame) -> pd.DataFrame:
    if temporal_df.empty or "source_log_id" not in temporal_df.columns:
        base_df["window_id"] = ""
        base_df["window_event_count"] = 1
        return base_df

    temporal_df = temporal_df.copy()
    if "window_id" not in temporal_df.columns:
        temporal_df["window_id"] = ""
    event_windows = (
        temporal_df.groupby("source_log_id")
        .agg(window_id=("window_id", _mode_or_first))
        .reset_index()
    )
    base_df = base_df.merge(event_windows, on="source_log_id", how="left")
    window_counts = base_df.groupby("window_id")["source_log_id"].transform("count")
    base_df["window_event_count"] = window_counts.fillna(1)
    return base_df


def _merge_tgnn_features(base_df: pd.DataFrame, tgnn_df: pd.DataFrame) -> pd.DataFrame:
    if tgnn_df.empty or "source_log_id" not in tgnn_df.columns:
        base_df["memory_norm"] = 0.0
        base_df["source_memory_norm"] = 0.0
        base_df["target_memory_norm"] = 0.0
        return base_df

    candidate_columns = [
        "source_log_id",
        "memory_norm",
        "source_memory_norm",
        "target_memory_norm",
        "source_target_memory_dot",
        "tgnn_memory_score",
    ]
    selected = [column for column in candidate_columns if column in tgnn_df.columns]
    return base_df.merge(tgnn_df[selected], on="source_log_id", how="left")


def _merge_triage_features(base_df: pd.DataFrame, triage_df: pd.DataFrame) -> pd.DataFrame:
    if triage_df.empty or "source_log_id" not in triage_df.columns:
        return base_df

    selected = [
        column
        for column in ["source_log_id", "request_path", "method", "risk_score", "risk_level", "reason_features", "tgnn_memory_score"]
        if column in triage_df.columns
    ]
    triage_selected = triage_df[selected].drop_duplicates(subset=["source_log_id"])
    return base_df.merge(triage_selected, on="source_log_id", how="left", suffixes=("", "_triage"))


def build_anomaly_dataset(
    clean_logs_path: str | Path,
    edge_table_path: str | Path,
    temporal_edges_path: str | Path,
    tgnn_features_path: str | Path | None = None,
    source_name: str = "unknown",
    triage_output_path: str | Path | None = None,
) -> pd.DataFrame:
    clean_df = load_optional_csv(clean_logs_path)
    if clean_df.empty:
        return pd.DataFrame()

    df = clean_df.copy()
    _safe_column(df, "source_log_id")
    _safe_column(df, "timestamp")
    _safe_column(df, "src_ip")
    _safe_column(df, "dst_ip")
    _safe_column(df, "host")
    _safe_column(df, "user")
    _safe_column(df, "event_type")
    _safe_column(df, "action")
    _safe_column(df, "label")
    _safe_column(df, "attack_type")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["source_name"] = source_name

    edge_df = load_optional_csv(edge_table_path)
    temporal_df = load_optional_csv(temporal_edges_path)
    tgnn_df = load_optional_csv(tgnn_features_path) if tgnn_features_path else pd.DataFrame()
    triage_df = _read_json_or_csv(triage_output_path)

    df = _merge_edge_features(df, edge_df)
    df = _merge_temporal_features(df, temporal_df)
    df = _merge_tgnn_features(df, tgnn_df)
    df = _merge_triage_features(df, triage_df)

    for column in ["request_path", "method", "risk_score", "risk_level", "reason_features"]:
        if column not in df.columns:
            df[column] = ""
    for column in ["edge_count", "unique_edge_types", "unique_graph_nodes", "window_event_count", "memory_norm", "source_memory_norm", "target_memory_norm", "tgnn_memory_score"]:
        if column not in df.columns:
            df[column] = 0.0
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    return df.sort_values(["timestamp", "source_log_id"], na_position="last").reset_index(drop=True)


def _build_reasons(row: pd.Series) -> str:
    reasons: list[str] = []
    if row.get("entity_frequency_anomaly_score", 0) >= 55:
        reasons.append("source entity appears repeatedly in the selected telemetry")
    if row.get("path_rarity_score", 0) >= 55:
        if bool(row.get("sensitive_path_indicator", False)):
            reasons.append("request path matches sensitive or suspicious path indicators")
        else:
            reasons.append("request path is uncommon in the selected telemetry")
    if row.get("temporal_burst_score", 0) >= 55:
        reasons.append("events cluster within a short temporal window")
    if row.get("graph_novelty_score", 0) >= 60:
        reasons.append("graph relationship pattern is uncommon or edge-heavy")
    if row.get("sequence_anomaly_score", 0) >= 55:
        reasons.append("source touched many different paths over time")
    if row.get("tgnn_memory_anomaly_score", 0) >= 55:
        reasons.append("TGNN-style memory feature indicates elevated temporal intensity")
    if not reasons:
        reasons.append("low-intensity graph-temporal triage signal")
    return "; ".join(reasons)


def _anomaly_level(score: float) -> str:
    if score >= 81:
        return "critical"
    if score >= 61:
        return "high"
    if score >= 31:
        return "medium"
    return "low"


def compute_anomaly_scores(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    scored = df.copy()
    entity_key = scored["src_ip"].replace("", pd.NA).fillna(scored["user"]).replace("", pd.NA).fillna(scored["host"])
    entity_counts = entity_key.map(entity_key.value_counts()).fillna(0)
    scored["entity_frequency_anomaly_score"] = normalize_score(entity_counts)

    path_counts = scored["request_path"].fillna("").astype(str).map(scored["request_path"].fillna("").astype(str).value_counts()).fillna(0)
    rarity = 100 - normalize_score(path_counts)
    rarity = rarity if isinstance(rarity, pd.Series) else pd.Series(rarity, index=scored.index)
    sensitive_bonus = scored["request_path"].apply(lambda path: 45 if _contains_sensitive_path(path) else 0)
    scored["sensitive_path_indicator"] = sensitive_bonus.gt(0)
    scored["path_rarity_score"] = (rarity * 0.55 + sensitive_bonus).clip(0, 100)

    scored["temporal_burst_score"] = normalize_score(scored.get("window_event_count", pd.Series(0, index=scored.index)))

    graph_base = (
        pd.to_numeric(scored.get("edge_count", 0), errors="coerce").fillna(0)
        + pd.to_numeric(scored.get("unique_edge_types", 0), errors="coerce").fillna(0) * 2
        + pd.to_numeric(scored.get("unique_graph_nodes", 0), errors="coerce").fillna(0)
    )
    scored["graph_novelty_score"] = normalize_score(graph_base)

    if "request_path" in scored.columns:
        unique_paths = scored.groupby(entity_key.fillna(""))["request_path"].transform(lambda values: values.fillna("").astype(str).nunique())
    else:
        unique_paths = pd.Series(0, index=scored.index)
    source_events = entity_counts
    sequence_base = unique_paths + source_events * 0.25
    scored["sequence_anomaly_score"] = normalize_score(sequence_base)

    memory_columns = [column for column in ["tgnn_memory_score", "memory_norm", "source_memory_norm", "target_memory_norm"] if column in scored.columns]
    if memory_columns:
        memory_base = scored[memory_columns].apply(pd.to_numeric, errors="coerce").fillna(0).abs().max(axis=1)
        scored["tgnn_memory_anomaly_score"] = normalize_score(memory_base)
    else:
        scored["tgnn_memory_anomaly_score"] = 0.0

    scored["anomaly_score"] = (
        0.20 * scored["entity_frequency_anomaly_score"]
        + 0.20 * scored["path_rarity_score"]
        + 0.20 * scored["temporal_burst_score"]
        + 0.15 * scored["graph_novelty_score"]
        + 0.15 * scored["sequence_anomaly_score"]
        + 0.10 * scored["tgnn_memory_anomaly_score"]
    ).clip(0, 100).round(3)
    scored["anomaly_level"] = scored["anomaly_score"].apply(_anomaly_level)
    scored["anomaly_reasons"] = scored.apply(_build_reasons, axis=1)
    scored["analyst_note"] = (
        "This event is anomalous-looking and should be reviewed by an analyst. "
        "This is not confirmed attack attribution. "
        "The score reflects graph-temporal triage signals, not production detection certainty."
    )

    for column in OUTPUT_COLUMNS:
        if column not in scored.columns:
            scored[column] = ""

    return scored.sort_values(["anomaly_score", "timestamp"], ascending=[False, True], na_position="last").reset_index(drop=True)


def write_anomaly_outputs(df: pd.DataFrame, output_dir: str | Path, source_name: str) -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    scored_df = compute_anomaly_scores(df) if "anomaly_score" not in df.columns else df.copy()

    output_df = scored_df[[column for column in OUTPUT_COLUMNS if column in scored_df.columns]]
    output_df.to_csv(output_dir / "anomaly_events.csv", index=False)
    output_df.to_json(output_dir / "anomaly_events.json", orient="records", indent=2, date_format="iso")

    summary = generate_anomaly_summary(output_df, source_name)
    (output_dir / "anomaly_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    entity_column = "src_ip" if "src_ip" in output_df.columns else "user"
    entity_group = (
        output_df.groupby(entity_column, dropna=False)
        .agg(event_count=("source_log_id", "count"), average_anomaly_score=("anomaly_score", "mean"), max_anomaly_score=("anomaly_score", "max"))
        .reset_index()
        .sort_values(["max_anomaly_score", "event_count"], ascending=[False, False])
    )
    entity_group.to_csv(output_dir / "top_anomalous_entities.csv", index=False)

    if "request_path" in output_df.columns and output_df["request_path"].fillna("").astype(str).str.len().gt(0).any():
        path_group = (
            output_df.groupby("request_path", dropna=False)
            .agg(event_count=("source_log_id", "count"), average_anomaly_score=("anomaly_score", "mean"), max_anomaly_score=("anomaly_score", "max"))
            .reset_index()
            .sort_values(["max_anomaly_score", "event_count"], ascending=[False, False])
        )
    else:
        path_group = pd.DataFrame(columns=["request_path", "event_count", "average_anomaly_score", "max_anomaly_score"])
    path_group.to_csv(output_dir / "top_anomalous_paths.csv", index=False)

    if "window_id" in scored_df.columns:
        temporal_group = (
            scored_df
            .groupby("window_id", dropna=False)
            .agg(event_count=("source_log_id", "count"), average_anomaly_score=("anomaly_score", "mean"), max_anomaly_score=("anomaly_score", "max"))
            .reset_index()
            .sort_values(["max_anomaly_score", "event_count"], ascending=[False, False])
        )
    else:
        temporal_group = pd.DataFrame(columns=["window_id", "event_count", "average_anomaly_score", "max_anomaly_score"])
    temporal_group.to_csv(output_dir / "temporal_anomaly_windows.csv", index=False)

    return {
        "output_dir": str(output_dir),
        "anomaly_events": str(output_dir / "anomaly_events.csv"),
        "anomaly_summary": str(output_dir / "anomaly_summary.json"),
        "total_events": summary["total_events"],
        "average_anomaly_score": summary["average_anomaly_score"],
        "high_or_critical_count": summary["high_or_critical_count"],
    }
