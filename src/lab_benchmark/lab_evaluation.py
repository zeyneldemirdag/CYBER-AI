from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score


CAUTION = "Real chronological lab benchmark evaluation uses synthetic controlled telemetry. It is suitable for prototype validation, not production performance claims."


def compute_temporal_benefit(per_seed: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    completed = per_seed[per_seed["status"] == "completed"].copy()
    grouped = completed.groupby("model_name").agg(test_f1_mean=("test_f1", "mean"), test_pr_auc_mean=("test_pr_auc", "mean"), test_f1_std=("test_f1", "std"), seed_count=("seed", "nunique")).reset_index().fillna(0)
    def value(model: str, metric: str) -> float | None:
        row = grouped[grouped["model_name"] == model]
        return None if row.empty else float(row.iloc[0][metric])
    temporal_f1 = value("temporal_memory", "test_f1_mean")
    static_f1 = value("static_embedding", "test_f1_mean")
    mlp_f1 = value("mlp", "test_f1_mean")
    temporal_pr = value("temporal_memory", "test_pr_auc_mean")
    static_pr = value("static_embedding", "test_pr_auc_mean")
    mlp_pr = value("mlp", "test_pr_auc_mean")
    gain_f1 = None if temporal_f1 is None or static_f1 is None else temporal_f1 - static_f1
    gain_pr = None if temporal_pr is None or static_pr is None else temporal_pr - static_pr
    interpretation = "temporal memory remains inconclusive"
    if gain_f1 is not None and gain_pr is not None:
        if gain_f1 > 0 and gain_pr > 0 and int(grouped[grouped["model_name"] == "temporal_memory"]["seed_count"].max()) >= 3:
            interpretation = "temporal memory shows consistent gain"
        elif gain_f1 <= 0 and gain_pr <= 0:
            interpretation = "temporal memory shows no clear gain"
    summary = {
        "temporal_gain_f1": gain_f1,
        "temporal_gain_pr_auc": gain_pr,
        "temporal_gain_over_mlp_f1": None if temporal_f1 is None or mlp_f1 is None else temporal_f1 - mlp_f1,
        "temporal_gain_over_mlp_pr_auc": None if temporal_pr is None or mlp_pr is None else temporal_pr - mlp_pr,
        "model_summary": grouped.to_dict("records"),
        "final_interpretation": interpretation,
        "caution": CAUTION,
    }
    (output_dir / "temporal_benefit_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def grouped_prediction_metrics(predictions: pd.DataFrame, group_column: str) -> pd.DataFrame:
    if group_column not in predictions.columns or predictions.empty:
        return pd.DataFrame()
    rows = []
    for value, group in predictions.groupby(group_column):
        rows.append(
            {
                group_column: value,
                "rows": len(group),
                "precision": precision_score(group["true_label"], group["predicted_label"], zero_division=0),
                "recall": recall_score(group["true_label"], group["predicted_label"], zero_division=0),
                "f1": f1_score(group["true_label"], group["predicted_label"], zero_division=0),
                "positive_prediction_rate": float(group["predicted_label"].mean()),
            }
        )
    return pd.DataFrame(rows)


def write_special_reports(predictions: pd.DataFrame, output_dir: str | Path) -> None:
    output_dir = Path(output_dir)
    benign = predictions[predictions["scenario_type_for_evaluation_only"].isin(["benign_scanner", "normal_admin", "maintenance_activity", "normal_backup"])]
    suspicious = predictions[predictions["scenario_type_for_evaluation_only"].astype(str).str.contains("probe|brute_force|lateral|collection", regex=True)]
    benign_report = grouped_prediction_metrics(benign, "scenario_type_for_evaluation_only")
    suspicious_report = grouped_prediction_metrics(suspicious, "scenario_type_for_evaluation_only")
    benign_report.to_csv(output_dir / "benign_lookalike_false_positive_report.csv", index=False)
    suspicious_report.to_csv(output_dir / "suspicious_chain_recall_report.csv", index=False)
