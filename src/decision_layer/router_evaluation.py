from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, f1_score, precision_score, recall_score, roc_auc_score

from .calibration import _ece


CAUTION = "The decision router is a prototype analyst-support layer. It does not confirm compromise, actor identity, campaign activity, or APT behavior, and it is not production-ready."


def evaluate_router(routed: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for model, prob_col in [
        ("mlp", "mlp_probability"),
        ("static_embedding", "static_embedding_probability"),
        ("temporal_memory", "temporal_memory_probability"),
        ("calibrated_ensemble", "mean_probability"),
        ("decision_router", "routed_probability"),
    ]:
        if prob_col not in routed:
            continue
        rows.append(_metric_row(routed, model, prob_col, "routed_label" if model == "decision_router" else None))
    evaluation = pd.DataFrame(rows)
    evaluation.to_csv(output_dir / "router_evaluation.csv", index=False)
    (output_dir / "router_evaluation.json").write_text(json.dumps(evaluation.to_dict("records"), indent=2), encoding="utf-8")
    summary = _summary(evaluation, routed)
    _write_comparison(output_dir / "router_vs_single_model_comparison.md", summary)
    routed[routed["confidence_level"].eq("high")].to_csv(output_dir / "high_confidence_cases.csv", index=False)
    routed[routed["confidence_level"].isin(["low", "uncertain"])].to_csv(output_dir / "uncertain_cases.csv", index=False)
    routed[routed.get("cold_start_event", False).astype(bool)].to_csv(output_dir / "cold_start_routing_analysis.csv", index=False)
    routed[routed.get("protocol", pd.Series("", index=routed.index)).astype(str).str.contains("hard", case=False, na=False)].to_csv(output_dir / "hard_negative_routing_analysis.csv", index=False)
    return {"evaluation": evaluation, "summary": summary}


def _metric_row(frame: pd.DataFrame, model_name: str, prob_col: str, label_col: str | None = None) -> dict[str, object]:
    y_true = frame["true_label"].astype(int).to_numpy()
    probs = frame[prob_col].fillna(0.5).astype(float).clip(0, 1).to_numpy()
    preds = frame[label_col].astype(int).to_numpy() if label_col else (probs >= 0.5).astype(int)
    high = frame["confidence_level"].eq("high").to_numpy() if "confidence_level" in frame else np.zeros(len(frame), dtype=bool)
    uncertain = frame["confidence_level"].isin(["low", "uncertain"]).to_numpy() if "confidence_level" in frame else np.zeros(len(frame), dtype=bool)
    return {
        "model_name": model_name,
        "accuracy": float(accuracy_score(y_true, preds)),
        "precision": float(precision_score(y_true, preds, zero_division=0)),
        "recall": float(recall_score(y_true, preds, zero_division=0)),
        "f1": float(f1_score(y_true, preds, zero_division=0)),
        "pr_auc": float(average_precision_score(y_true, probs)) if len(set(y_true)) > 1 else 0.0,
        "roc_auc": float(roc_auc_score(y_true, probs)) if len(set(y_true)) > 1 else 0.0,
        "roc_auc_caution": "ROC-AUC should be interpreted with caution under class imbalance.",
        "brier_score": float(brier_score_loss(y_true, probs)),
        "ece": float(_ece(y_true, probs)),
        "coverage": float(1.0 - uncertain.mean()) if len(frame) else 0.0,
        "abstention_rate": float(frame.get("selected_signal", pd.Series("", index=frame.index)).eq("abstain_uncertain").mean()) if model_name == "decision_router" else 0.0,
        "high_confidence_precision": float(precision_score(y_true[high], preds[high], zero_division=0)) if high.any() else 0.0,
        "high_confidence_recall": float(recall_score(y_true[high], preds[high], zero_division=0)) if high.any() else 0.0,
        "uncertain_case_count": int(uncertain.sum()),
        "model_disagreement_error_rate": _disagreement_error_rate(frame, preds),
        "cold_start_subset_f1": _subset_f1(frame, preds, "cold_start_event"),
    }


def _summary(evaluation: pd.DataFrame, routed: pd.DataFrame) -> dict[str, object]:
    router = evaluation[evaluation["model_name"].eq("decision_router")].iloc[0].to_dict() if not evaluation[evaluation["model_name"].eq("decision_router")].empty else {}
    singles = evaluation[evaluation["model_name"].isin(["mlp", "static_embedding", "temporal_memory"])]
    best = singles.sort_values("f1", ascending=False).iloc[0].to_dict() if not singles.empty else {}
    gain = float(router.get("f1", 0.0) - best.get("f1", 0.0)) if router and best else None
    pr_gain = float(router.get("pr_auc", 0.0) - best.get("pr_auc", 0.0)) if router and best else None
    return {
        "best_single_model": best.get("model_name"),
        "router_f1": router.get("f1"),
        "best_single_model_f1": best.get("f1"),
        "router_gain_over_best_single_f1": gain,
        "router_gain_over_static_f1": _gain_against(evaluation, router, "static_embedding", "f1"),
        "router_gain_over_temporal_f1": _gain_against(evaluation, router, "temporal_memory", "f1"),
        "router_pr_auc": router.get("pr_auc"),
        "best_single_model_pr_auc": best.get("pr_auc"),
        "router_gain_over_best_single_pr_auc": pr_gain,
        "router_calibration_gain": _gain_against(evaluation, router, "calibrated_ensemble", "ece", lower_is_better=True),
        "uncertainty_precision_tradeoff": router.get("high_confidence_precision"),
        "high_confidence_precision": router.get("high_confidence_precision"),
        "high_confidence_recall": router.get("high_confidence_recall"),
        "abstention_rate": router.get("abstention_rate"),
        "uncertain_case_count": int(routed["confidence_level"].isin(["low", "uncertain"]).sum()) if not routed.empty else 0,
        "disagreement_case_count": int(routed["disagreement_level"].isin(["medium", "high"]).sum()) if not routed.empty else 0,
        "final_interpretation": _interpret(gain),
        "caution": CAUTION,
    }


def _gain_against(evaluation: pd.DataFrame, router: dict, model: str, metric: str, lower_is_better: bool = False) -> float | None:
    subset = evaluation[evaluation["model_name"].eq(model)]
    if subset.empty or not router:
        return None
    delta = float(router.get(metric, 0.0) - subset.iloc[0][metric])
    return -delta if lower_is_better else delta


def _interpret(gain: float | None) -> str:
    if gain is None:
        return "inconclusive_due_to_missing_predictions"
    if gain > 0.01:
        return "router_improves_over_best_single"
    if gain >= -0.01:
        return "router_matches_best_single_with_better_uncertainty"
    return "router_worse_than_best_single"


def _disagreement_error_rate(frame: pd.DataFrame, preds: np.ndarray) -> float:
    mask = frame.get("disagreement_level", pd.Series("", index=frame.index)).isin(["medium", "high"]).to_numpy()
    if not mask.any():
        return 0.0
    return float((preds[mask] != frame["true_label"].astype(int).to_numpy()[mask]).mean())


def _subset_f1(frame: pd.DataFrame, preds: np.ndarray, column: str) -> float:
    if column not in frame:
        return 0.0
    mask = frame[column].fillna(False).astype(bool).to_numpy()
    if not mask.any():
        return 0.0
    return float(f1_score(frame["true_label"].astype(int).to_numpy()[mask], preds[mask], zero_division=0))


def _write_comparison(path: Path, summary: dict[str, object]) -> None:
    text = f"""# Router vs Single Model Comparison

- best_single_model: {summary.get('best_single_model')}
- router_f1: {summary.get('router_f1')}
- best_single_model_f1: {summary.get('best_single_model_f1')}
- router_gain_over_best_single_f1: {summary.get('router_gain_over_best_single_f1')}
- final_interpretation: {summary.get('final_interpretation')}

{CAUTION}
"""
    path.write_text(text, encoding="utf-8")
