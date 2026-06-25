from __future__ import annotations

import pandas as pd


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, round(value, 3)))


def chain_level(score: float) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def score_candidate_chain(
    stage_rows: pd.DataFrame,
    cluster_pairwise_scores: list[float],
    transition_count: int,
    anomaly_support_score: float = 0.0,
) -> dict[str, float | str]:
    stages = sorted(set(stage_rows["candidate_stage"]))
    source_count = int(stage_rows["telemetry_source"].nunique())
    event_count = int(stage_rows["event_id"].nunique())
    avg_stage_score = float(stage_rows["stage_score"].mean()) if not stage_rows.empty else 0.0
    duration_seconds = (
        pd.to_datetime(stage_rows["timestamp"]).max() - pd.to_datetime(stage_rows["timestamp"]).min()
    ).total_seconds()
    users = [str(item) for item in stage_rows.get("user", pd.Series(dtype=str)).dropna().unique()]
    hosts = [str(item) for item in stage_rows.get("host", pd.Series(dtype=str)).dropna().unique()]

    stage_coverage_score = _clamp((len(stages) / 6) * 100)
    sequence_coherence_score = _clamp((transition_count / max(1, len(stages) - 1)) * 100)
    cross_source_evidence_score = _clamp((source_count / 3) * 100)
    correlation_support_score = _clamp(sum(cluster_pairwise_scores) / len(cluster_pairwise_scores)) if cluster_pairwise_scores else 0.0
    anomaly_support_score = _clamp(anomaly_support_score)
    temporal_consistency_score = _clamp(100 - min(100, duration_seconds / 144))  # 4 hours -> near zero
    entity_continuity_score = _clamp(40 + min(30, len(users) * 10) + min(30, len(hosts) * 10)) if event_count > 1 else 0.0
    evidence_quality_score = _clamp(avg_stage_score)

    chain_confidence_score = _clamp(
        0.18 * stage_coverage_score
        + 0.18 * sequence_coherence_score
        + 0.14 * cross_source_evidence_score
        + 0.14 * correlation_support_score
        + 0.08 * anomaly_support_score
        + 0.10 * temporal_consistency_score
        + 0.08 * entity_continuity_score
        + 0.10 * evidence_quality_score
    )

    if chain_confidence_score >= 80 and not (
        len(stages) >= 3 and source_count >= 2 and transition_count >= 1 and evidence_quality_score >= 55
    ):
        chain_confidence_score = 79.0

    return {
        "stage_coverage_score": stage_coverage_score,
        "sequence_coherence_score": sequence_coherence_score,
        "cross_source_evidence_score": cross_source_evidence_score,
        "correlation_support_score": correlation_support_score,
        "anomaly_support_score": anomaly_support_score,
        "temporal_consistency_score": temporal_consistency_score,
        "entity_continuity_score": entity_continuity_score,
        "evidence_quality_score": evidence_quality_score,
        "chain_confidence_score": chain_confidence_score,
        "chain_level": chain_level(chain_confidence_score),
    }
