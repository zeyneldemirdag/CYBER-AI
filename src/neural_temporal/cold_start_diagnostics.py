from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score


def compute_first_k_event_metrics(predictions: pd.DataFrame, k_values: list[int] | None = None) -> pd.DataFrame:
    k_values = k_values or [1, 3, 5, 10]
    if predictions.empty:
        return pd.DataFrame(columns=["model_name", "k", "f1", "precision", "recall", "event_count"])
    rows = []
    for model_name, model_frame in predictions.groupby("model_name"):
        for k in k_values:
            subset = model_frame[model_frame.get("first_seen_position", 999999) <= k]
            rows.append(_metric_row(subset, model_name, k))
    return pd.DataFrame(rows)


def compute_entity_type_metrics(predictions: pd.DataFrame) -> pd.DataFrame:
    if predictions.empty or "entity_type" not in predictions.columns:
        return pd.DataFrame(columns=["model_name", "entity_type", "f1", "precision", "recall", "event_count"])
    rows = []
    for (model_name, entity_type), subset in predictions.groupby(["model_name", "entity_type"]):
        row = _metric_row(subset, model_name, None)
        row["entity_type"] = entity_type
        rows.append(row)
    return pd.DataFrame(rows).drop(columns=["k"], errors="ignore")


def write_cold_start_diagnostics(events: pd.DataFrame, predictions: pd.DataFrame, output_dir: str | Path) -> dict[str, int]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    unseen_summary = _unseen_summary(events)
    unseen_summary.to_csv(output_dir / "unseen_entity_summary.csv", index=False)
    first_k = compute_first_k_event_metrics(predictions)
    first_k.to_csv(output_dir / "first_k_event_metrics.csv", index=False)
    entity_metrics = compute_entity_type_metrics(predictions)
    entity_metrics.to_csv(output_dir / "entity_type_metrics.csv", index=False)
    strategy_metrics = _strategy_metrics(predictions)
    strategy_metrics.to_csv(output_dir / "cold_start_strategy_metrics.csv", index=False)
    memory_norm = _memory_norm_evolution(events)
    memory_norm.to_csv(output_dir / "memory_norm_evolution.csv", index=False)
    _false_report(predictions, true_label=0, predicted_label=1).to_csv(output_dir / "unseen_false_positive_report.csv", index=False)
    _false_report(predictions, true_label=1, predicted_label=0).to_csv(output_dir / "unseen_false_negative_report.csv", index=False)
    return {
        "unseen_rows": int(events.get("cold_start_event", pd.Series(dtype=bool)).sum()),
        "first_k_rows": int(len(first_k)),
        "entity_metric_rows": int(len(entity_metrics)),
    }


def _metric_row(subset: pd.DataFrame, model_name: str, k: int | None) -> dict[str, object]:
    if subset.empty:
        return {"model_name": model_name, "k": k, "f1": 0.0, "precision": 0.0, "recall": 0.0, "event_count": 0}
    y_true = subset["true_label"].astype(int)
    y_pred = subset["predicted_label"].astype(int)
    return {
        "model_name": model_name,
        "k": k,
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "event_count": int(len(subset)),
    }


def _unseen_summary(events: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for split, subset in events.groupby("split") if "split" in events.columns else [("all", events)]:
        rows.append(
            {
                "split": split,
                "event_count": len(subset),
                "cold_start_events": int(subset.get("cold_start_event", pd.Series(False, index=subset.index)).sum()),
                "src_unseen": int(subset.get("src_is_unseen", pd.Series(False, index=subset.index)).sum()),
                "dst_unseen": int(subset.get("dst_is_unseen", pd.Series(False, index=subset.index)).sum()),
            }
        )
    return pd.DataFrame(rows)


def _strategy_metrics(predictions: pd.DataFrame) -> pd.DataFrame:
    if predictions.empty or "cold_start_strategy" not in predictions.columns:
        return pd.DataFrame(columns=["cold_start_strategy", "model_name", "f1", "precision", "recall", "event_count"])
    rows = []
    for (strategy, model_name), subset in predictions.groupby(["cold_start_strategy", "model_name"]):
        row = _metric_row(subset, model_name, None)
        row["cold_start_strategy"] = strategy
        rows.append(row)
    return pd.DataFrame(rows).drop(columns=["k"], errors="ignore")


def _memory_norm_evolution(events: pd.DataFrame) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame(columns=["event_index", "memory_norm_proxy"])
    proxy = np.sqrt(np.arange(len(events), dtype=float) + 1.0)
    return pd.DataFrame({"event_index": events.get("event_index", pd.Series(range(len(events)))), "memory_norm_proxy": proxy})


def _false_report(predictions: pd.DataFrame, true_label: int, predicted_label: int) -> pd.DataFrame:
    if predictions.empty:
        return pd.DataFrame()
    subset = predictions[(predictions["true_label"].astype(int) == true_label) & (predictions["predicted_label"].astype(int) == predicted_label)]
    return subset.head(50).copy()
