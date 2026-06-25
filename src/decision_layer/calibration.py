from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss


@dataclass
class ProbabilityCalibrator:
    method: str = "none"
    model: object | None = None
    fitted_on_validation_only: bool = True
    skipped_reason: str | None = None

    def transform(self, probabilities: np.ndarray) -> np.ndarray:
        probabilities = np.asarray(probabilities, dtype=float).clip(1e-6, 1 - 1e-6)
        if self.method == "none" or self.model is None:
            return probabilities
        if self.method == "temperature_scaling":
            temperature = float(self.model)
            logits = np.log(probabilities / (1 - probabilities)) / max(temperature, 1e-6)
            return 1 / (1 + np.exp(-logits))
        if self.method == "sigmoid":
            return self.model.predict_proba(probabilities.reshape(-1, 1))[:, 1]
        if self.method == "isotonic":
            return self.model.predict(probabilities).clip(0, 1)
        return probabilities


def fit_calibrators(predictions: pd.DataFrame, method: str, output_dir: str | Path) -> dict[str, ProbabilityCalibrator]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    calibrators: dict[str, ProbabilityCalibrator] = {}
    summary_rows = []
    by_model = {}
    for model_name, frame in predictions.groupby("base_model"):
        validation = frame[frame["split"].eq("validation")]
        if validation.empty or validation["true_label"].nunique() < 2 or method == "none":
            calibrator = ProbabilityCalibrator("none", skipped_reason="validation_predictions_unavailable_or_method_none")
        else:
            calibrator = _fit(validation["predicted_probability"].to_numpy(), validation["true_label"].to_numpy(dtype=int), method)
        test = frame[frame["split"].eq("test")]
        before = _calibration_metrics(test["true_label"].to_numpy(dtype=int), test["predicted_probability"].to_numpy()) if not test.empty else {}
        after_probs = calibrator.transform(test["predicted_probability"].to_numpy()) if not test.empty else np.array([])
        after = _calibration_metrics(test["true_label"].to_numpy(dtype=int), after_probs) if not test.empty else {}
        calibrators[str(model_name)] = calibrator
        row = {
            "model_name": model_name,
            "method_requested": method,
            "method_used": calibrator.method,
            "skipped_reason": calibrator.skipped_reason,
            "fit_split": "validation_only",
            "test_brier_before": before.get("brier_score"),
            "test_brier_after": after.get("brier_score"),
            "test_ece_before": before.get("ece"),
            "test_ece_after": after.get("ece"),
        }
        summary_rows.append(row)
        by_model[str(model_name)] = row
    pd.DataFrame(summary_rows).to_csv(output_dir / "calibration_summary.csv", index=False)
    (output_dir / "calibration_by_model.json").write_text(json.dumps(by_model, indent=2), encoding="utf-8")
    _reliability_bins(predictions).to_csv(output_dir / "reliability_bins.csv", index=False)
    return calibrators


def apply_calibration(predictions: pd.DataFrame, calibrators: dict[str, ProbabilityCalibrator]) -> pd.DataFrame:
    frame = predictions.copy()
    frame["calibrated_probability"] = frame["predicted_probability"]
    for model_name, calibrator in calibrators.items():
        mask = frame["base_model"].eq(model_name)
        frame.loc[mask, "calibrated_probability"] = calibrator.transform(frame.loc[mask, "predicted_probability"].to_numpy())
    frame["calibrated_label"] = (frame["calibrated_probability"] >= 0.5).astype(int)
    return frame


def _fit(probabilities: np.ndarray, labels: np.ndarray, method: str) -> ProbabilityCalibrator:
    probabilities = probabilities.clip(1e-6, 1 - 1e-6)
    if method == "temperature_scaling":
        best_temperature, best_loss = 1.0, float("inf")
        for temperature in np.linspace(0.5, 3.0, 26):
            transformed = ProbabilityCalibrator("temperature_scaling", float(temperature)).transform(probabilities)
            loss = brier_score_loss(labels, transformed)
            if loss < best_loss:
                best_temperature, best_loss = float(temperature), float(loss)
        return ProbabilityCalibrator("temperature_scaling", best_temperature)
    if method == "isotonic":
        return ProbabilityCalibrator("isotonic", IsotonicRegression(out_of_bounds="clip").fit(probabilities, labels))
    if method in {"sigmoid", "sigmoid_platt_scaling"}:
        model = LogisticRegression(random_state=42).fit(probabilities.reshape(-1, 1), labels)
        return ProbabilityCalibrator("sigmoid", model)
    return ProbabilityCalibrator("none", skipped_reason="unsupported_method")


def _calibration_metrics(labels: np.ndarray, probabilities: np.ndarray) -> dict[str, float]:
    if len(labels) == 0:
        return {"brier_score": 0.0, "ece": 0.0}
    return {"brier_score": float(brier_score_loss(labels, probabilities)), "ece": float(_ece(labels, probabilities))}


def _ece(labels: np.ndarray, probabilities: np.ndarray, bins: int = 10) -> float:
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for start, end in zip(edges[:-1], edges[1:]):
        mask = (probabilities >= start) & (probabilities < end if end < 1 else probabilities <= end)
        if mask.any():
            total += float(mask.mean() * abs(probabilities[mask].mean() - labels[mask].mean()))
    return total


def _reliability_bins(predictions: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    rows = []
    for model_name, frame in predictions.groupby("base_model"):
        labels = frame["true_label"].to_numpy(dtype=int)
        probs = frame["predicted_probability"].to_numpy(dtype=float)
        edges = np.linspace(0, 1, bins + 1)
        for idx, (start, end) in enumerate(zip(edges[:-1], edges[1:])):
            mask = (probs >= start) & (probs < end if end < 1 else probs <= end)
            rows.append({"model_name": model_name, "bin": idx, "bin_start": start, "bin_end": end, "count": int(mask.sum()), "avg_probability": float(probs[mask].mean()) if mask.any() else 0.0, "positive_rate": float(labels[mask].mean()) if mask.any() else 0.0})
    return pd.DataFrame(rows)
