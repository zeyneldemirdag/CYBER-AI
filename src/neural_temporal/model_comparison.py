from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def summarize_model_comparison(output_dir: str | Path, per_seed_rows: list[dict], limitations: dict) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    per_seed = pd.DataFrame(per_seed_rows)
    per_seed.to_csv(output_dir / "per_seed_metrics.csv", index=False)
    if per_seed.empty:
        comparison = pd.DataFrame()
    else:
        comparison = (
            per_seed.groupby("model_name")
            .agg(
                test_f1_mean=("test_f1", "mean"),
                test_f1_std=("test_f1", "std"),
                test_pr_auc_mean=("test_pr_auc", "mean"),
                test_pr_auc_std=("test_pr_auc", "std"),
                test_precision_mean=("test_precision", "mean"),
                test_recall_mean=("test_recall", "mean"),
                parameter_count_mean=("parameter_count", "mean"),
                training_time_seconds_mean=("training_time_seconds", "mean"),
            )
            .reset_index()
            .fillna(0)
        )
    comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    comparison_payload = comparison.to_dict("records")
    (output_dir / "model_comparison.json").write_text(json.dumps(comparison_payload, indent=2), encoding="utf-8")
    if comparison_payload:
        best_f1 = max(comparison_payload, key=lambda row: row["test_f1_mean"])
        best_pr_auc = max(comparison_payload, key=lambda row: row["test_pr_auc_mean"])
    else:
        best_f1 = {}
        best_pr_auc = {}
    best_summary = {"best_by_test_f1": best_f1, "best_by_test_pr_auc": best_pr_auc}
    (output_dir / "best_model_summary.json").write_text(json.dumps(best_summary, indent=2), encoding="utf-8")
    (output_dir / "limitations.json").write_text(json.dumps(limitations, indent=2), encoding="utf-8")
    return best_summary
