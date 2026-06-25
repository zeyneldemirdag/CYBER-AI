import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

try:
    from ml.baseline_models import build_models
    from ml.feature_builder import (
        add_advanced_graph_features,
        add_edge_aggregation_features,
        build_log_features,
        get_feature_columns,
    )
except ModuleNotFoundError:
    from baseline_models import build_models
    from feature_builder import (
        add_advanced_graph_features,
        add_edge_aggregation_features,
        build_log_features,
        get_feature_columns,
    )


def evaluate_baseline(
    clean_logs_path: str | Path,
    edges_path: str | Path | None,
    output_dir: str | Path,
    feature_mode: str = "basic",
    temporal_edges_path: str | Path | None = None,
) -> dict[str, dict[str, object]]:
    if feature_mode not in {"basic", "graph_enriched"}:
        raise ValueError("feature_mode must be one of: basic, graph_enriched")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    features = build_log_features(clean_logs_path)
    if feature_mode == "graph_enriched":
        features = add_advanced_graph_features(features, clean_logs_path, edges_path, temporal_edges_path)
    else:
        features = add_edge_aggregation_features(features, edges_path)
    features = features.sort_values("timestamp").reset_index(drop=True)

    feature_columns = get_feature_columns(features)
    train_df, test_df, split_metadata = _split_features(features)
    feature_metadata = {
        "feature_mode": feature_mode,
        "used_edge_features": bool(edges_path is not None and Path(edges_path).exists()),
        "used_temporal_features": bool(temporal_edges_path is not None and Path(temporal_edges_path).exists()),
        "feature_count": int(len(feature_columns)),
        "feature_columns": feature_columns,
    }
    split_metadata.update(feature_metadata)

    X_train = train_df[feature_columns]
    y_train = train_df["binary_target"]
    X_test = test_df[feature_columns]
    y_test = test_df["binary_target"]

    metrics: dict[str, dict[str, object]] = {}
    prediction_output = test_df[["source_log_id", "timestamp", "label", "binary_target"]].rename(
        columns={"label": "true_label", "binary_target": "true_binary_target"}
    )

    for model_name, trainer in build_models().items():
        model = trainer(X_train, y_train)
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]

        metrics[model_name] = _compute_metrics(y_test, predictions)
        _save_confusion_matrix(
            y_test,
            predictions,
            output_dir / f"confusion_matrix_{model_name}.png",
        )
        prediction_output[f"{model_name}_prediction"] = predictions
        prediction_output[f"{model_name}_probability"] = probabilities

    _write_json(output_dir / "metrics.json", metrics)
    _write_json(output_dir / "feature_columns.json", feature_columns)
    _write_json(output_dir / "split_metadata.json", split_metadata)
    _write_json(output_dir / "metadata.json", feature_metadata)
    prediction_output.to_csv(output_dir / "predictions.csv", index=False)

    return metrics


def _split_features(features: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    split_index = max(1, int(len(features) * 0.7))
    if split_index >= len(features):
        split_index = len(features) - 1

    train_df = features.iloc[:split_index].copy()
    test_df = features.iloc[split_index:].copy()
    split_metadata = {
        "split_type": "temporal",
        "fallback_used": False,
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
    }

    if train_df["binary_target"].nunique() < 2 or test_df["binary_target"].nunique() < 2:
        train_df, test_df = train_test_split(
            features,
            test_size=0.3,
            random_state=42,
            stratify=features["binary_target"],
        )
        train_df = train_df.sort_values("timestamp").copy()
        test_df = test_df.sort_values("timestamp").copy()
        split_metadata = {
            "split_type": "stratified_fallback",
            "fallback_used": True,
            "train_rows": int(len(train_df)),
            "test_rows": int(len(test_df)),
            "reason": "Temporal split did not contain both classes in train and test sets.",
        }

    return train_df, test_df, split_metadata


def _compute_metrics(y_true: pd.Series, predictions) -> dict[str, object]:
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "precision": float(precision_score(y_true, predictions, zero_division=0)),
        "recall": float(recall_score(y_true, predictions, zero_division=0)),
        "f1": float(f1_score(y_true, predictions, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, predictions, labels=[0, 1]).tolist(),
    }


def _save_confusion_matrix(y_true: pd.Series, predictions, output_path: Path) -> None:
    matrix = confusion_matrix(y_true, predictions, labels=[0, 1])
    display = ConfusionMatrixDisplay(confusion_matrix=matrix, display_labels=["normal", "attack"])
    display.plot(cmap="Blues", values_format="d")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()


def _write_json(output_path: Path, value: object) -> None:
    with output_path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate classical baseline models for attack detection.")
    parser.add_argument("--clean-logs", required=True, help="Path to clean logs CSV.")
    parser.add_argument("--edges", default=None, help="Optional path to edge_table.csv for graph aggregation features.")
    parser.add_argument("--temporal-edges", default=None, help="Optional path to temporal_edges.csv for temporal features.")
    parser.add_argument("--output-dir", required=True, help="Directory for baseline reports.")
    parser.add_argument("--feature-mode", choices=["basic", "graph_enriched"], default="basic")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    evaluate_baseline(
        args.clean_logs,
        args.edges,
        args.output_dir,
        feature_mode=args.feature_mode,
        temporal_edges_path=args.temporal_edges,
    )


if __name__ == "__main__":
    main()
