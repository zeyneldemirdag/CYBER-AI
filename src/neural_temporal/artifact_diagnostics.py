from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .ablation_config import ABLATIONS
from .ablation_runner import run_ablation_experiment
from .experiment_dataset import TemporalDatasetBundle


def run_artifact_diagnostics(bundle: TemporalDatasetBundle, args, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    split_drift = _split_distribution_drift(bundle)
    feature_shift = _feature_shift_summary(bundle)
    node_concentration = _node_concentration(bundle)
    node_ablation = _node_identity_ablation(bundle, args, output_dir)
    node_drop = None
    if len(node_ablation) >= 2:
        normal = node_ablation[node_ablation["diagnostic"] == "normal_node_identity"]
        masked = node_ablation[node_ablation["diagnostic"] == "masked_node_identity"]
        if not normal.empty and not masked.empty:
            node_drop = float(normal.iloc[0]["test_f1"] - masked.iloc[0]["test_f1"])

    diagnostics = {
        "label_distribution_drift_across_splits": split_drift.to_dict("records"),
        "attack_type_drift_across_splits": _attack_type_drift(bundle).to_dict("records"),
        "node_index_concentration": node_concentration,
        "source_destination_pseudo_entity_frequency_concentration": node_concentration,
        "timestamp_monotonicity_artifacts": _timestamp_artifact(bundle),
        "file_order_artifacts": True,
        "attack_type_block_ordering": True,
        "same_pseudo_destination_port_dominating_labels": "not_measured_in_current_feature_schema",
        "train_validation_test_feature_distribution_shift": feature_shift.to_dict("records"),
        "model_reliance_on_node_identity_versus_event_features": {
            "node_identity_f1_drop": node_drop,
            "interpretation": _node_identity_interpretation(node_drop),
        },
        "caution": "Temporal results should not be interpreted as real sequence-learning evidence when pseudo chronology or pseudo identities dominate.",
    }
    (output_dir / "artifact_diagnostics.json").write_text(json.dumps(diagnostics, indent=2, default=str), encoding="utf-8")
    split_drift.to_csv(output_dir / "split_distribution_drift.csv", index=False)
    feature_shift.to_csv(output_dir / "feature_shift_summary.csv", index=False)
    node_ablation.to_csv(output_dir / "node_identity_ablation.csv", index=False)
    return diagnostics


def _split_distribution_drift(bundle: TemporalDatasetBundle) -> pd.DataFrame:
    rows = []
    for split_name, frame in [("train", bundle.train), ("validation", bundle.validation), ("test", bundle.test)]:
        total = max(1, len(frame))
        rows.append(
            {
                "split": split_name,
                "rows": len(frame),
                "normal_count": int((frame["label_binary"] == 0).sum()),
                "attack_count": int((frame["label_binary"] == 1).sum()),
                "attack_rate": float((frame["label_binary"] == 1).sum() / total),
            }
        )
    return pd.DataFrame(rows)


def _attack_type_drift(bundle: TemporalDatasetBundle) -> pd.DataFrame:
    rows = []
    for split_name, frame in [("train", bundle.train), ("validation", bundle.validation), ("test", bundle.test)]:
        if "attack_type" not in frame.columns:
            continue
        counts = frame["attack_type"].astype(str).value_counts().to_dict()
        for attack_type, count in counts.items():
            rows.append({"split": split_name, "attack_type": attack_type, "count": int(count)})
    return pd.DataFrame(rows)


def _feature_shift_summary(bundle: TemporalDatasetBundle) -> pd.DataFrame:
    rows = []
    for feature in bundle.feature_names:
        train_mean = float(bundle.train[feature].mean())
        for split_name, frame in [("validation", bundle.validation), ("test", bundle.test)]:
            rows.append(
                {
                    "feature": feature,
                    "split": split_name,
                    "train_mean": train_mean,
                    "split_mean": float(frame[feature].mean()),
                    "absolute_mean_shift": abs(float(frame[feature].mean()) - train_mean),
                }
            )
    return pd.DataFrame(rows)


def _node_concentration(bundle: TemporalDatasetBundle) -> dict[str, object]:
    frame = pd.concat([bundle.train, bundle.validation, bundle.test], ignore_index=True)
    counts = pd.concat([frame["src_node_index"], frame["dst_node_index"]]).value_counts()
    total = max(1, int(counts.sum()))
    top_share = float(counts.head(10).sum() / total)
    return {"top_10_node_event_share": top_share, "unique_nodes_observed": int(counts.shape[0])}


def _timestamp_artifact(bundle: TemporalDatasetBundle) -> dict[str, object]:
    return {
        "train_monotonic": bool(bundle.train["timestamp_numeric"].is_monotonic_increasing),
        "validation_monotonic": bool(bundle.validation["timestamp_numeric"].is_monotonic_increasing),
        "test_monotonic": bool(bundle.test["timestamp_numeric"].is_monotonic_increasing),
        "warning": "Monotonic pseudo timestamps may encode file order rather than real chronology.",
    }


def _node_identity_ablation(bundle: TemporalDatasetBundle, args, output_dir: Path) -> pd.DataFrame:
    diagnostics_dir = output_dir / "artifact_diagnostic_runs"
    rows = []
    base = {
        "model_name": "static_embedding",
        "scale_name": "tiny",
        "ablation_name": "node_identity_diagnostic",
        "seed": 42,
        "train_events": min(512, len(bundle.train)),
        "validation_events": min(128, len(bundle.validation)),
        "test_events": min(128, len(bundle.test)),
        **ABLATIONS["full_temporal_memory"].to_dict(),
    }
    for diagnostic, masked in [("normal_node_identity", False), ("masked_node_identity", True)]:
        row = {**base, "experiment_id": f"artifact__{diagnostic}", "mask_node_identity": masked}
        result = run_ablation_experiment(row, bundle, args, diagnostics_dir)
        rows.append({"diagnostic": diagnostic, "test_f1": result.get("test_f1"), "test_pr_auc": result.get("test_pr_auc"), "status": result.get("status")})
    return pd.DataFrame(rows)


def _node_identity_interpretation(drop: float | None) -> str:
    if drop is None:
        return "node identity diagnostic incomplete"
    if drop > 0.1:
        return "Static embedding performance drops after node-ID masking, indicating likely dependence on pseudo identity structure."
    return "No sharp static embedding drop was observed under the small node-ID masking diagnostic."
