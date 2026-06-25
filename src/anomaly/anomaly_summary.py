from __future__ import annotations

from collections import Counter

import pandas as pd


def _top_counts(series: pd.Series, limit: int = 10) -> list[dict]:
    if series.empty:
        return []
    counts = series.dropna().astype(str)
    counts = counts[counts != ""].value_counts().head(limit)
    return [{"value": index, "count": int(value)} for index, value in counts.items()]


def _top_reason_counts(series: pd.Series, limit: int = 10) -> list[dict]:
    counter: Counter[str] = Counter()
    for value in series.dropna().astype(str):
        for reason in [part.strip() for part in value.split(";") if part.strip()]:
            counter[reason] += 1
    return [{"reason": reason, "count": count} for reason, count in counter.most_common(limit)]


def generate_anomaly_summary(anomaly_df: pd.DataFrame, source_name: str) -> dict:
    """Create a deterministic high-level summary for anomaly outputs."""
    if anomaly_df.empty:
        return {
            "source_name": source_name,
            "total_events": 0,
            "average_anomaly_score": 0.0,
            "max_anomaly_score": 0.0,
            "anomaly_level_distribution": {},
            "top_entities": [],
            "top_paths": [],
            "top_attack_types": [],
            "top_anomaly_reasons": [],
            "high_or_critical_count": 0,
            "note": "No anomaly events were available for this source.",
        }

    score = pd.to_numeric(anomaly_df.get("anomaly_score", pd.Series(dtype=float)), errors="coerce").fillna(0)
    levels = anomaly_df.get("anomaly_level", pd.Series(dtype=str)).fillna("low").astype(str)
    entity_column = "src_ip" if "src_ip" in anomaly_df.columns else "user"
    if entity_column not in anomaly_df.columns:
        entity_column = "host" if "host" in anomaly_df.columns else "source_log_id"

    note = "Anomaly scores are graph-temporal triage signals for analyst review, not confirmed attack attribution or production detection certainty."
    if source_name == "cloudflare":
        note = (
            "Cloudflare data is single-class blocked-event telemetry and is used for anomaly-style triage, "
            "not balanced ML benchmark evaluation. Scores are not confirmed attack attribution."
        )

    return {
        "source_name": source_name,
        "total_events": int(len(anomaly_df)),
        "average_anomaly_score": round(float(score.mean()), 3),
        "max_anomaly_score": round(float(score.max()), 3),
        "anomaly_level_distribution": {str(k): int(v) for k, v in levels.value_counts().sort_index().items()},
        "top_entities": _top_counts(anomaly_df.get(entity_column, pd.Series(dtype=str))),
        "top_paths": _top_counts(anomaly_df.get("request_path", pd.Series(dtype=str))),
        "top_attack_types": _top_counts(anomaly_df.get("attack_type", pd.Series(dtype=str))),
        "top_anomaly_reasons": _top_reason_counts(anomaly_df.get("anomaly_reasons", pd.Series(dtype=str))),
        "high_or_critical_count": int(levels.isin(["high", "critical"]).sum()),
        "note": note,
    }

