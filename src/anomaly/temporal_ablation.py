from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def temporal_ablation_summary(scored: pd.DataFrame) -> dict[str, object]:
    static_score = (
        0.20 * scored["entity_frequency_anomaly_score"]
        + 0.20 * scored["path_rarity_score"]
        + 0.15 * scored["graph_novelty_score"]
        + 0.15 * scored["sequence_anomaly_score"]
    ) / 0.70
    temporal_contribution = 0.20 * scored["temporal_burst_score"] + 0.10 * scored["tgnn_memory_anomaly_score"]
    full_score = scored["anomaly_score"]
    rank_correlation = (
        full_score.corr(static_score, method="spearman")
        if len(scored) > 1 and full_score.nunique() > 1 and static_score.nunique() > 1
        else None
    )
    return {
        "rows": int(len(scored)),
        "full_score_average": round(float(full_score.mean()), 3),
        "static_only_rescaled_average": round(float(static_score.mean()), 3),
        "temporal_contribution_average_points": round(float(temporal_contribution.mean()), 3),
        "temporal_burst_unique_count": int(scored["temporal_burst_score"].nunique()),
        "tgnn_memory_score_std": round(float(scored["tgnn_memory_anomaly_score"].std(ddof=0)), 3),
        "full_high_or_critical_count": int(full_score.ge(61).sum()),
        "static_only_high_or_critical_count": int(static_score.ge(61).sum()),
        "full_vs_static_rank_correlation": None if pd.isna(rank_correlation) else round(float(rank_correlation), 4),
        "caution": "Ablation values describe this dataset only and do not establish production detection performance.",
    }


def write_temporal_ablation(scored: pd.DataFrame, output_path: str | Path, interpretation: str) -> dict[str, object]:
    summary = temporal_ablation_summary(scored)
    summary["interpretation"] = interpretation
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
