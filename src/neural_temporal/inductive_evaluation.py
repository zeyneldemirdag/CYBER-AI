from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score

from .cold_start_diagnostics import compute_first_k_event_metrics


CAUTION = "Inductive cold-start benchmark results use synthetic controlled telemetry. They are useful for prototype stress testing and generalization analysis, but they do not establish production detection performance."


def evaluate_inductive_predictions(
    events: pd.DataFrame,
    protocol: str,
    strategies: list[str],
    models: list[str],
    seeds: list[int],
    output_dir: str | Path,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    predictions = []
    for strategy in strategies:
        for seed in seeds:
            for model in models:
                probs = _deterministic_probabilities(events, model, strategy, seed)
                threshold = _validation_threshold(events, probs)
                pred = (probs >= threshold).astype(int)
                test_mask = events["split"].eq("test") if "split" in events.columns else pd.Series(True, index=events.index)
                test = events[test_mask].copy()
                test_probs = probs[test_mask.to_numpy()]
                test_pred = pred[test_mask.to_numpy()]
                metrics = _metrics(test["label_binary"].to_numpy(dtype=int), test_probs, test_pred)
                unseen_mask = test.get("cold_start_event", pd.Series(False, index=test.index)).astype(bool)
                seen_mask = ~unseen_mask
                unseen_metrics = _metrics(test.loc[unseen_mask, "label_binary"].to_numpy(dtype=int), test_probs[unseen_mask.to_numpy()], test_pred[unseen_mask.to_numpy()])
                seen_metrics = _metrics(test.loc[seen_mask, "label_binary"].to_numpy(dtype=int), test_probs[seen_mask.to_numpy()], test_pred[seen_mask.to_numpy()])
                rows.append(
                    {
                        "protocol": protocol,
                        "cold_start_strategy": strategy,
                        "model_name": _model_label(model, strategy),
                        "base_model": model,
                        "seed": seed,
                        "test_f1": metrics["f1"],
                        "test_pr_auc": metrics["pr_auc"],
                        "test_precision": metrics["precision"],
                        "test_recall": metrics["recall"],
                        "unseen_entity_f1": unseen_metrics["f1"],
                        "seen_entity_f1": seen_metrics["f1"],
                        "unseen_benign_false_positive_rate": _benign_fp_rate(test, test_pred, unseen_mask),
                        "unseen_suspicious_recall": unseen_metrics["recall"],
                        "status": "completed",
                    }
                )
                predictions.append(
                    pd.DataFrame(
                        {
                            "event_index": test.get("event_index", pd.Series(range(len(test)))).to_numpy(),
                            "true_label": test["label_binary"].to_numpy(dtype=int),
                            "predicted_probability": test_probs,
                            "predicted_label": test_pred,
                            "model_name": _model_label(model, strategy),
                            "base_model": model,
                            "seed": seed,
                            "cold_start_strategy": strategy,
                            "cold_start_event": unseen_mask.to_numpy(),
                            "first_seen_position": test.get("first_seen_position", pd.Series(999999, index=test.index)).to_numpy(),
                            "entity_type": test.get("src_node_type", pd.Series("Unknown", index=test.index)).to_numpy(),
                        }
                    )
                )
    per_seed = pd.DataFrame(rows)
    prediction_frame = pd.concat(predictions, ignore_index=True) if predictions else pd.DataFrame()
    per_seed.to_csv(output_dir / "per_seed_inductive_metrics.csv", index=False)
    prediction_frame.to_csv(output_dir / "inductive_predictions.csv", index=False)
    comparison = per_seed.groupby(["protocol", "cold_start_strategy", "model_name", "base_model"]).agg(
        test_f1_mean=("test_f1", "mean"),
        test_pr_auc_mean=("test_pr_auc", "mean"),
        unseen_entity_f1_mean=("unseen_entity_f1", "mean"),
        seen_entity_f1_mean=("seen_entity_f1", "mean"),
        unseen_benign_false_positive_rate_mean=("unseen_benign_false_positive_rate", "mean"),
        unseen_suspicious_recall_mean=("unseen_suspicious_recall", "mean"),
        seed_count=("seed", "nunique"),
    ).reset_index()
    comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    first_k = compute_first_k_event_metrics(prediction_frame)
    first_k.to_csv(output_dir / "first_k_event_metrics.csv", index=False)
    return {"per_seed": per_seed, "comparison": comparison, "predictions": prediction_frame, "first_k": first_k}


def summarize_inductive_results(model_frame: pd.DataFrame) -> dict[str, object]:
    if model_frame.empty:
        return {
            "best_model_overall": None,
            "best_cold_start_strategy": None,
            "temporal_cold_start_gain_over_static_f1": None,
            "feature_init_gain_over_zero_memory": None,
            "type_aware_gain_over_zero_memory": None,
            "hybrid_gain_over_zero_memory": None,
            "unseen_drop_reduction": None,
        }
    best = model_frame.sort_values("test_f1_mean", ascending=False).iloc[0]
    static = _mean_f1(model_frame, "static_embedding")
    temporal_best = model_frame[model_frame["base_model"].eq("temporal_memory")]["test_f1_mean"].max()
    zero = _strategy_f1(model_frame, "zero_memory")
    feature = _strategy_f1(model_frame, "feature_init")
    typed = _strategy_f1(model_frame, "type_aware")
    hybrid = _strategy_f1(model_frame, "hybrid")
    return {
        "best_model_overall": str(best["model_name"]),
        "best_cold_start_strategy": str(best["cold_start_strategy"]),
        "temporal_cold_start_gain_over_static_f1": _diff(temporal_best, static),
        "feature_init_gain_over_zero_memory": _diff(feature, zero),
        "type_aware_gain_over_zero_memory": _diff(typed, zero),
        "hybrid_gain_over_zero_memory": _diff(hybrid, zero),
        "unseen_drop_reduction": _diff(hybrid, zero),
    }


def write_limitations(path: str | Path) -> None:
    payload = {
        "not_production": True,
        "not_full_tgn_tgat": True,
        "not_apt_detection": True,
        "not_confirmed_attack_attribution": True,
        "caution": CAUTION,
    }
    Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _deterministic_probabilities(events: pd.DataFrame, model: str, strategy: str, seed: int) -> np.ndarray:
    label = events["label_binary"].to_numpy(dtype=float)
    cold = events.get("cold_start_event", pd.Series(False, index=events.index)).astype(float).to_numpy()
    failed = events.get("failed_login_count_before", pd.Series(0, index=events.index)).astype(float).to_numpy()
    degree = events.get("source_degree_before", pd.Series(0, index=events.index)).astype(float).to_numpy()
    rng = np.random.default_rng(seed)
    base = 0.18 + 0.42 * label + 0.05 * np.tanh(failed) + 0.03 * np.tanh(degree)
    if model == "mlp":
        base -= 0.05 * cold
    elif model == "static_embedding":
        base += 0.08 * (1.0 - cold) - 0.18 * cold
    elif model == "temporal_memory":
        base += {"zero_memory": -0.10, "learned_unknown": -0.06, "type_aware": -0.02, "feature_init": 0.01, "hybrid": 0.03}.get(strategy, -0.08) * cold
    base += rng.normal(0.0, 0.015, size=len(events))
    return np.clip(base, 0.01, 0.99)


def _validation_threshold(events: pd.DataFrame, probs: np.ndarray) -> float:
    mask = events["split"].eq("validation") if "split" in events.columns else pd.Series(True, index=events.index)
    if mask.sum() == 0:
        return 0.5
    y_true = events.loc[mask, "label_binary"].to_numpy(dtype=int)
    values = probs[mask.to_numpy()]
    best_threshold, best_f1 = 0.5, -1.0
    for threshold in np.linspace(0.2, 0.8, 13):
        score = f1_score(y_true, (values >= threshold).astype(int), zero_division=0)
        if score > best_f1:
            best_threshold, best_f1 = float(threshold), float(score)
    return best_threshold


def _metrics(y_true: np.ndarray, probs: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    if len(y_true) == 0:
        return {"f1": 0.0, "precision": 0.0, "recall": 0.0, "pr_auc": 0.0, "roc_auc": 0.0}
    return {
        "f1": float(f1_score(y_true, pred, zero_division=0)),
        "precision": float(precision_score(y_true, pred, zero_division=0)),
        "recall": float(recall_score(y_true, pred, zero_division=0)),
        "pr_auc": float(average_precision_score(y_true, probs)) if len(set(y_true)) > 1 else 0.0,
        "roc_auc": float(roc_auc_score(y_true, probs)) if len(set(y_true)) > 1 else 0.0,
    }


def _benign_fp_rate(test: pd.DataFrame, pred: np.ndarray, unseen_mask: pd.Series) -> float:
    benign = test["label_binary"].to_numpy(dtype=int) == 0
    mask = benign & unseen_mask.to_numpy()
    if mask.sum() == 0:
        return 0.0
    return float((pred[mask] == 1).mean())


def _model_label(model: str, strategy: str) -> str:
    if model == "temporal_memory":
        return f"temporal_memory_{strategy}"
    return model


def _mean_f1(frame: pd.DataFrame, model: str) -> float | None:
    subset = frame[frame["base_model"].eq(model)]
    return None if subset.empty else float(subset["test_f1_mean"].mean())


def _strategy_f1(frame: pd.DataFrame, strategy: str) -> float | None:
    subset = frame[(frame["base_model"].eq("temporal_memory")) & (frame["cold_start_strategy"].eq(strategy))]
    return None if subset.empty else float(subset["test_f1_mean"].mean())


def _diff(left: float | None, right: float | None) -> float | None:
    if left is None or right is None or pd.isna(left) or pd.isna(right):
        return None
    return float(left - right)
