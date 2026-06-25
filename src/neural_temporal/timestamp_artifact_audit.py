from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def run_timestamp_artifact_audit(train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    combined = pd.concat(
        [train.assign(split="train"), validation.assign(split="validation"), test.assign(split="test")],
        ignore_index=True,
    ).sort_values(["timestamp_numeric", "event_index"]).reset_index(drop=True)

    quartile_distribution = _quartile_label_distribution(combined)
    block_summary = _attack_type_block_summary(combined)
    split_drift = _split_label_drift(combined)
    rank_corr = _safe_corr(combined["timestamp_numeric"], combined["label_binary"])
    long_blocks = _long_same_label_blocks(combined)
    risk, reasons = _risk_level(quartile_distribution, split_drift, rank_corr, long_blocks)
    audit = {
        "label_distribution_by_chronological_quartile": quartile_distribution.to_dict("records"),
        "attack_type_distribution_by_chronological_quartile": _quartile_attack_distribution(combined).to_dict("records"),
        "file_source_distribution_by_split": "not_available" if "file_source" not in combined.columns else combined.groupby(["split", "file_source"]).size().reset_index(name="count").to_dict("records"),
        "label_transition_concentration": _label_transition_concentration(combined),
        "long_contiguous_same_label_blocks": long_blocks,
        "timestamp_rank_correlation_with_label": rank_corr,
        "pseudo_timestamp_monotonic_artifacts": bool(combined["timestamp_numeric"].is_monotonic_increasing),
        "train_validation_test_label_drift": split_drift.to_dict("records"),
        "time_derived_feature_dominance_risk": _time_feature_risk(combined),
        "artifact_risk": risk,
        "reasons": reasons,
        "recommended_mitigation": "Use real chronological lab telemetry and compare against node-identity-masked diagnostics before stronger temporal claims.",
    }
    (output_dir / "timestamp_artifact_audit.json").write_text(json.dumps(audit, indent=2, default=str), encoding="utf-8")
    quartile_distribution.to_csv(output_dir / "chronological_quartile_label_distribution.csv", index=False)
    block_summary.to_csv(output_dir / "attack_type_block_summary.csv", index=False)
    return audit


def _quartile_label_distribution(frame: pd.DataFrame) -> pd.DataFrame:
    local = frame.copy()
    local["chronological_quartile"] = pd.qcut(local.index, q=4, labels=["q1", "q2", "q3", "q4"], duplicates="drop")
    rows = []
    for quartile, group in local.groupby("chronological_quartile", observed=False):
        total = max(1, len(group))
        rows.append(
            {
                "chronological_quartile": str(quartile),
                "rows": len(group),
                "normal_count": int((group["label_binary"] == 0).sum()),
                "attack_count": int((group["label_binary"] == 1).sum()),
                "attack_rate": float((group["label_binary"] == 1).sum() / total),
            }
        )
    return pd.DataFrame(rows)


def _quartile_attack_distribution(frame: pd.DataFrame) -> pd.DataFrame:
    if "attack_type" not in frame.columns:
        return pd.DataFrame()
    local = frame.copy()
    local["chronological_quartile"] = pd.qcut(local.index, q=4, labels=["q1", "q2", "q3", "q4"], duplicates="drop")
    return local.groupby(["chronological_quartile", "attack_type"], observed=False).size().reset_index(name="count")


def _attack_type_block_summary(frame: pd.DataFrame) -> pd.DataFrame:
    if "attack_type" not in frame.columns or frame.empty:
        return pd.DataFrame()
    rows = []
    current = None
    length = 0
    for attack_type in frame["attack_type"].astype(str):
        if attack_type == current:
            length += 1
        else:
            if current is not None:
                rows.append({"attack_type": current, "block_length": length})
            current = attack_type
            length = 1
    if current is not None:
        rows.append({"attack_type": current, "block_length": length})
    return pd.DataFrame(rows).groupby("attack_type")["block_length"].agg(["count", "max", "mean"]).reset_index()


def _split_label_drift(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for split, group in frame.groupby("split"):
        total = max(1, len(group))
        rows.append({"split": split, "rows": len(group), "attack_rate": float((group["label_binary"] == 1).sum() / total)})
    return pd.DataFrame(rows)


def _safe_corr(a: pd.Series, b: pd.Series) -> float:
    if len(set(a.dropna().tolist())) < 2 or len(set(b.dropna().tolist())) < 2:
        return 0.0
    value = pd.Series(a).rank().corr(pd.Series(b).rank())
    return 0.0 if pd.isna(value) else float(value)


def _label_transition_concentration(frame: pd.DataFrame) -> dict[str, object]:
    labels = frame["label_binary"].astype(int).tolist()
    if len(labels) < 2:
        return {"same_label_transition_rate": 0.0}
    same = sum(1 for left, right in zip(labels, labels[1:]) if left == right)
    return {"same_label_transition_rate": float(same / (len(labels) - 1))}


def _long_same_label_blocks(frame: pd.DataFrame) -> dict[str, object]:
    max_block = 0
    current = None
    length = 0
    for label in frame["label_binary"].astype(int):
        if label == current:
            length += 1
        else:
            max_block = max(max_block, length)
            current = label
            length = 1
    max_block = max(max_block, length)
    return {"max_same_label_block_length": int(max_block), "event_count": int(len(frame))}


def _time_feature_risk(frame: pd.DataFrame) -> dict[str, object]:
    candidates = [column for column in frame.columns if "time" in column or "hour" in column]
    correlations = {column: _safe_corr(frame[column], frame["label_binary"]) for column in candidates if pd.api.types.is_numeric_dtype(frame[column])}
    max_abs = max((abs(value) for value in correlations.values()), default=0.0)
    return {"max_abs_time_feature_label_correlation": max_abs, "feature_correlations": correlations}


def _risk_level(quartiles: pd.DataFrame, split_drift: pd.DataFrame, rank_corr: float, blocks: dict[str, object]) -> tuple[str, list[str]]:
    reasons = []
    attack_rates = quartiles["attack_rate"].tolist() if "attack_rate" in quartiles else []
    quartile_spread = max(attack_rates) - min(attack_rates) if attack_rates else 0.0
    split_rates = split_drift["attack_rate"].tolist() if "attack_rate" in split_drift else []
    split_spread = max(split_rates) - min(split_rates) if split_rates else 0.0
    if quartile_spread > 0.35:
        reasons.append("large chronological quartile label drift")
    if split_spread > 0.35:
        reasons.append("large train/validation/test label drift")
    if abs(rank_corr) > 0.35:
        reasons.append("timestamp rank correlates with label")
    if blocks.get("max_same_label_block_length", 0) > max(20, blocks.get("event_count", 1) * 0.1):
        reasons.append("long contiguous same-label blocks")
    if len(reasons) >= 2:
        return "high", reasons
    if reasons:
        return "medium", reasons
    return "low", ["no strong timestamp/file-order artifact detected by current checks"]
