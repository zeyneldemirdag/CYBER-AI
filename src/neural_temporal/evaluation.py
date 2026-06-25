from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def select_threshold_from_validation(y_true: np.ndarray, probabilities: np.ndarray) -> dict[str, float]:
    best = {"threshold": 0.5, "f1": -1.0}
    for threshold in np.linspace(0.1, 0.9, 17):
        preds = (probabilities >= threshold).astype(int)
        f1 = f1_score(y_true, preds, zero_division=0)
        if f1 > best["f1"]:
            best = {"threshold": float(threshold), "f1": float(f1)}
    return best


def compute_metrics(y_true: np.ndarray, probabilities: np.ndarray, threshold: float = 0.5) -> dict[str, object]:
    preds = (probabilities >= threshold).astype(int)
    metrics = {
        "accuracy": float(accuracy_score(y_true, preds)),
        "precision": float(precision_score(y_true, preds, zero_division=0)),
        "recall": float(recall_score(y_true, preds, zero_division=0)),
        "f1": float(f1_score(y_true, preds, zero_division=0)),
        "pr_auc": float(average_precision_score(y_true, probabilities)) if len(set(y_true)) > 1 else 0.0,
        "roc_auc": float(roc_auc_score(y_true, probabilities)) if len(set(y_true)) > 1 else 0.0,
        "positive_prediction_rate": float(preds.mean()) if len(preds) else 0.0,
        "support": {"normal": int((y_true == 0).sum()), "attack": int((y_true == 1).sum())},
        "threshold": float(threshold),
        "roc_auc_caution": "ROC-AUC should be interpreted with caution under class imbalance.",
    }
    cm = confusion_matrix(y_true, preds, labels=[0, 1])
    metrics["confusion_matrix"] = {"tn": int(cm[0, 0]), "fp": int(cm[0, 1]), "fn": int(cm[1, 0]), "tp": int(cm[1, 1])}
    return metrics


def save_evaluation_outputs(
    output_dir: str | Path,
    split_name: str,
    model_name: str,
    seed: int,
    frame: pd.DataFrame,
    probabilities: np.ndarray,
    threshold: float,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    y_true = frame["label_binary"].to_numpy(dtype=int)
    metrics = compute_metrics(y_true, probabilities, threshold)
    predictions = pd.DataFrame(
        {
            "event_index": frame["event_index"],
            "source_log_id": frame["source_log_id"],
            "timestamp": frame["timestamp"],
            "true_label": y_true,
            "predicted_probability": probabilities,
            "predicted_label": (probabilities >= threshold).astype(int),
            "split": split_name,
            "model_name": model_name,
            "seed": seed,
        }
    )
    predictions.to_csv(output_dir / f"predictions_{split_name}.csv", index=False)
    pd.DataFrame([metrics["confusion_matrix"]]).to_csv(output_dir / f"confusion_matrix_{split_name}.csv", index=False)
    (output_dir / f"{split_name}_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics
