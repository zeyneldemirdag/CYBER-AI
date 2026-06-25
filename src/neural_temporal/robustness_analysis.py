from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


CAUTION = (
    "This study evaluates robustness on a deterministic pseudo-temporal CICIDS2017 representation. "
    "Positive or negative temporal gains do not establish real-world temporal detection performance."
)


def aggregate_results(results: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    completed = results[results["status"] == "completed"].copy()
    if completed.empty:
        return _empty_summary(results, output_dir)

    grouped = (
        completed.groupby(["model_name", "scale_name", "ablation_name"])
        .agg(
            test_f1_mean=("test_f1", "mean"),
            test_f1_std=("test_f1", "std"),
            test_f1_min=("test_f1", "min"),
            test_f1_max=("test_f1", "max"),
            test_pr_auc_mean=("test_pr_auc", "mean"),
            test_pr_auc_std=("test_pr_auc", "std"),
            test_precision_mean=("test_precision", "mean"),
            test_recall_mean=("test_recall", "mean"),
            training_seconds_mean=("training_seconds", "mean"),
            parameter_count_mean=("parameter_count", "mean"),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
        .fillna(0)
    )
    grouped.to_csv(output_dir / "seed_robustness.csv", index=False)
    rankings = grouped.sort_values(["test_f1_mean", "test_pr_auc_mean"], ascending=False)
    rankings.to_csv(output_dir / "model_rankings.csv", index=False)
    efficiency = grouped.copy()
    efficiency["f1_per_training_second"] = efficiency.apply(
        lambda row: row["test_f1_mean"] / row["training_seconds_mean"] if row["training_seconds_mean"] else 0.0,
        axis=1,
    )
    efficiency.sort_values("f1_per_training_second", ascending=False).to_csv(output_dir / "efficiency_rankings.csv", index=False)

    temporal_gain = compute_temporal_gain(grouped)
    (output_dir / "temporal_gain_summary.json").write_text(json.dumps(temporal_gain, indent=2), encoding="utf-8")
    summary = {
        "completed_run_count": int((results["status"] == "completed").sum()),
        "skipped_run_count": int(results["status"].astype(str).str.startswith("skipped").sum()),
        "failed_run_count": int((results["status"] == "failed").sum()),
        "models_tested": sorted(completed["model_name"].unique().tolist()),
        "scales_tested": sorted(completed["scale_name"].unique().tolist()),
        "ablations_tested": sorted(completed["ablation_name"].unique().tolist()),
        "seeds_tested": sorted(completed["seed"].unique().tolist()),
        "best_model_by_mean_f1": _first_record(rankings),
        "best_model_by_mean_pr_auc": _first_record(grouped.sort_values("test_pr_auc_mean", ascending=False)),
        "most_stable_model": _first_record(grouped.sort_values(["test_f1_std", "test_f1_mean"], ascending=[True, False])),
        "most_efficient_model": _first_record(efficiency.sort_values("f1_per_training_second", ascending=False)),
        "temporal_gain_f1": temporal_gain["temporal_gain_f1"],
        "temporal_gain_pr_auc": temporal_gain["temporal_gain_pr_auc"],
        "node_identity_artifact_detected": None,
        "chronology_artifact_warning": True,
        "final_interpretation": temporal_gain["interpretation"],
        "caution": CAUTION,
    }
    (output_dir / "robustness_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_report(output_dir / "robustness_report.md", summary, temporal_gain)
    return summary


def compute_temporal_gain(grouped: pd.DataFrame) -> dict[str, object]:
    tiny = grouped[grouped["scale_name"] == "tiny"]
    temporal = tiny[(tiny["model_name"] == "temporal_memory") & (tiny["ablation_name"] == "full_temporal_memory")]
    static = tiny[(tiny["model_name"] == "static_embedding")]
    mlp = tiny[(tiny["model_name"] == "mlp")]
    if temporal.empty or static.empty:
        return {
            "temporal_gain_f1": None,
            "temporal_gain_pr_auc": None,
            "temporal_gain_over_mlp_f1": None,
            "temporal_gain_over_mlp_pr_auc": None,
            "interpretation": "inconclusive: temporal or static baseline results are incomplete",
            "caution": CAUTION,
        }
    temporal_row = temporal.iloc[0]
    static_row = static.iloc[0]
    mlp_row = mlp.iloc[0] if not mlp.empty else None
    gain_f1 = float(temporal_row["test_f1_mean"] - static_row["test_f1_mean"])
    gain_pr = float(temporal_row["test_pr_auc_mean"] - static_row["test_pr_auc_mean"])
    interpretation = "temporal memory shows no clear gain"
    if gain_f1 > 0 and gain_pr > 0 and int(temporal_row["seed_count"]) >= 3:
        interpretation = "temporal memory shows consistent gain under this limited pseudo-temporal setting"
    return {
        "temporal_gain_f1": gain_f1,
        "temporal_gain_pr_auc": gain_pr,
        "temporal_gain_over_mlp_f1": float(temporal_row["test_f1_mean"] - mlp_row["test_f1_mean"]) if mlp_row is not None else None,
        "temporal_gain_over_mlp_pr_auc": float(temporal_row["test_pr_auc_mean"] - mlp_row["test_pr_auc_mean"]) if mlp_row is not None else None,
        "interpretation": interpretation,
        "caution": CAUTION,
    }


def _first_record(frame: pd.DataFrame) -> dict[str, object]:
    return frame.head(1).to_dict("records")[0] if not frame.empty else {}


def _empty_summary(results: pd.DataFrame, output_dir: Path) -> dict[str, object]:
    summary = {
        "completed_run_count": 0,
        "skipped_run_count": int(results["status"].astype(str).str.startswith("skipped").sum()) if not results.empty else 0,
        "failed_run_count": int((results["status"] == "failed").sum()) if not results.empty else 0,
        "final_interpretation": "no completed runs",
        "caution": CAUTION,
    }
    (output_dir / "robustness_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _write_report(path: Path, summary: dict, temporal_gain: dict) -> None:
    text = f"""# Sprint-24C Neural Temporal Robustness Report

## Summary

- completed_run_count: {summary['completed_run_count']}
- skipped_run_count: {summary['skipped_run_count']}
- failed_run_count: {summary['failed_run_count']}
- temporal_gain_f1: {temporal_gain['temporal_gain_f1']}
- temporal_gain_pr_auc: {temporal_gain['temporal_gain_pr_auc']}
- final_interpretation: {summary['final_interpretation']}

## Caution

{CAUTION}

The CICIDS2017 representation uses deterministic pseudo timestamps and pseudo entity identities, so these results should not be interpreted as real chronological telemetry validation.
"""
    path.write_text(text, encoding="utf-8")
