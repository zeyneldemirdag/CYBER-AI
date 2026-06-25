from __future__ import annotations

import pandas as pd


def _top_from_pipe_column(df: pd.DataFrame, column: str, output_name: str) -> list[dict[str, object]]:
    counts: dict[str, int] = {}
    if column not in df.columns:
        return []
    for value in df[column].dropna():
        for item in str(value).split("|"):
            if not item:
                continue
            counts[item] = counts.get(item, 0) + 1
    return [{output_name: key, "count": value} for key, value in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]]


def generate_correlation_summary(
    events_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    cluster_summary_df: pd.DataFrame,
) -> dict:
    risk_scores = cluster_summary_df["cluster_risk_score"].tolist() if not cluster_summary_df.empty else []
    high_critical = (
        int(cluster_summary_df["cluster_level"].isin(["high", "critical"]).sum()) if not cluster_summary_df.empty else 0
    )
    multi_source = (
        int(cluster_summary_df["telemetry_sources"].apply(lambda value: len(str(value).split("|")) > 1).sum())
        if not cluster_summary_df.empty
        else 0
    )
    top_sequence_rules = _top_from_pipe_column(cluster_summary_df, "possible_sequence_rules", "sequence_rule")
    top_entities = _top_from_pipe_column(events_df, "entity_keys", "entity")

    return {
        "total_events": int(len(events_df)),
        "telemetry_source_distribution": events_df["telemetry_source"].value_counts().to_dict(),
        "total_pairwise_correlations": int(len(correlations_df)),
        "correlation_level_distribution": correlations_df["correlation_level"].value_counts().to_dict()
        if not correlations_df.empty
        else {},
        "total_clusters": int(len(cluster_summary_df)),
        "multi_source_cluster_count": multi_source,
        "high_or_critical_cluster_count": high_critical,
        "average_cluster_risk_score": round(sum(risk_scores) / len(risk_scores), 3) if risk_scores else 0.0,
        "top_sequence_rules": top_sequence_rules,
        "top_entities": top_entities,
        "top_hosts": _top_from_pipe_column(cluster_summary_df, "involved_hosts", "host"),
        "top_users": _top_from_pipe_column(cluster_summary_df, "involved_users", "user"),
        "top_paths": _top_from_pipe_column(cluster_summary_df, "involved_paths", "path"),
        "caution": (
            "Multi-source correlations are analyst decision-support signals. They do not prove common actor identity, "
            "confirmed incidents, APT activity, or production-grade detection certainty."
        ),
    }
