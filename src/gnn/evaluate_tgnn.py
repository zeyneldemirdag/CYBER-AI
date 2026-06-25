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
    from gnn.tgnn_dataset import build_tgnn_event_dataset, get_tgnn_feature_columns
    from gnn.tgnn_model import build_tgnn_models
except ModuleNotFoundError:
    from tgnn_dataset import build_tgnn_event_dataset, get_tgnn_feature_columns
    from tgnn_model import build_tgnn_models


def evaluate_tgnn(
    clean_logs_path: str | Path,
    temporal_edges_path: str | Path,
    output_dir: str | Path,
) -> dict[str, dict[str, object]]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    dataset = build_tgnn_event_dataset(clean_logs_path, temporal_edges_path, output_dir / "tgnn_event_dataset.csv")
    feature_columns = get_tgnn_feature_columns(dataset)
    metadata = {
        "prototype_type": "lightweight_temporal_graph_message_passing",
        "neural_backend": "numpy_sklearn",
        "full_tgnn_training": False,
        "event_rows": int(len(dataset)),
        "feature_count": int(len(feature_columns)),
        "class_distribution": dataset["binary_target"].value_counts().sort_index().to_dict(),
        "note": "This is a dependency-light TGNN MVP using temporal node memory features and classical classifiers.",
    }

    if dataset["binary_target"].nunique() < 2 or len(dataset) < 4:
        skip_report = {
            "status": "skipped",
            "reason": "TGNN prototype evaluation requires at least two classes and enough rows for a train/test split.",
            "metadata": metadata,
        }
        _write_json(output_dir / "metrics.json", skip_report)
        _write_json(output_dir / "metadata.json", metadata)
        return {"skipped": skip_report}

    train_df, test_df, split_metadata = _split_dataset(dataset)
    metadata.update(split_metadata)

    X_train = train_df[feature_columns]
    y_train = train_df["binary_target"]
    X_test = test_df[feature_columns]
    y_test = test_df["binary_target"]

    metrics: dict[str, dict[str, object]] = {}
    predictions_output = test_df[["source_log_id", "timestamp", "label", "binary_target"]].rename(
        columns={"label": "true_label", "binary_target": "true_binary_target"}
    )

    for model_name, trainer in build_tgnn_models().items():
        model = trainer(X_train, y_train)
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]
        metrics[model_name] = _compute_metrics(y_test, predictions)
        _save_confusion_matrix(y_test, predictions, output_dir / f"confusion_matrix_{model_name}.png")
        predictions_output[f"{model_name}_prediction"] = predictions
        predictions_output[f"{model_name}_probability"] = probabilities

    _write_json(output_dir / "metrics.json", metrics)
    _write_json(output_dir / "metadata.json", metadata)
    _write_json(output_dir / "feature_columns.json", feature_columns)
    predictions_output.to_csv(output_dir / "predictions.csv", index=False)
    return metrics


def _split_dataset(dataset: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    dataset = dataset.sort_values("timestamp").reset_index(drop=True)
    split_index = max(1, int(len(dataset) * 0.7))
    if split_index >= len(dataset):
        split_index = len(dataset) - 1

    train_df = dataset.iloc[:split_index].copy()
    test_df = dataset.iloc[split_index:].copy()
    split_metadata = {
        "split_type": "temporal",
        "fallback_used": False,
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
    }

    if train_df["binary_target"].nunique() < 2 or test_df["binary_target"].nunique() < 2:
        train_df, test_df = train_test_split(
            dataset,
            test_size=0.3,
            random_state=42,
            stratify=dataset["binary_target"],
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
    parser = argparse.ArgumentParser(description="Evaluate lightweight TGNN temporal memory prototype.")
    parser.add_argument("--clean-logs", required=True, help="Path to clean logs CSV.")
    parser.add_argument("--temporal-edges", required=True, help="Path to temporal_edges.csv.")
    parser.add_argument("--output-dir", required=True, help="Directory for TGNN reports.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    evaluate_tgnn(args.clean_logs, args.temporal_edges, args.output_dir)


if __name__ == "__main__":
    main()
