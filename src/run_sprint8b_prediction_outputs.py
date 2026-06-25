from pathlib import Path

from soc.prediction_standardizer import standardize_predictions


STANDARDIZATION_RUNS = [
    {
        "model_source": "baseline_sample_graph_enriched",
        "predictions_path": Path("reports/baseline_sample_graph_enriched/predictions.csv"),
        "feature_dataset_path": Path("reports/baseline_sample_graph_enriched/features.csv"),
        "metrics_path": Path("reports/baseline_sample_graph_enriched/metrics.json"),
        "clean_logs_path": Path("data/processed/clean_logs.csv"),
        "edge_table_path": Path("data/graph/entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/soc_outputs/baseline_sample_graph_enriched"),
    },
    {
        "model_source": "baseline_cicids_graph_enriched",
        "predictions_path": Path("reports/baseline_cicids_graph_enriched/predictions.csv"),
        "feature_dataset_path": Path("reports/baseline_cicids_graph_enriched/features.csv"),
        "metrics_path": Path("reports/baseline_cicids_graph_enriched/metrics.json"),
        "clean_logs_path": Path("data/processed/cicids_clean_logs.csv"),
        "edge_table_path": Path("data/graph/cicids_entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/soc_outputs/baseline_cicids_graph_enriched"),
    },
    {
        "model_source": "static_graph_sample",
        "predictions_path": Path("reports/static_graph_sample/predictions.csv"),
        "feature_dataset_path": Path("reports/static_graph_sample/static_graph_dataset.csv"),
        "metrics_path": Path("reports/static_graph_sample/metrics.json"),
        "clean_logs_path": Path("data/processed/clean_logs.csv"),
        "edge_table_path": Path("data/graph/entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/soc_outputs/static_graph_sample"),
    },
    {
        "model_source": "static_graph_cicids",
        "predictions_path": Path("reports/static_graph_cicids/predictions.csv"),
        "feature_dataset_path": Path("reports/static_graph_cicids/static_graph_dataset.csv"),
        "metrics_path": Path("reports/static_graph_cicids/metrics.json"),
        "clean_logs_path": Path("data/processed/cicids_clean_logs.csv"),
        "edge_table_path": Path("data/graph/cicids_entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/soc_outputs/static_graph_cicids"),
    },
]


def run_sprint8b_prediction_outputs() -> list[dict[str, object]]:
    summaries = []
    for standardization_run in STANDARDIZATION_RUNS:
        predictions_path = standardization_run["predictions_path"]
        if not predictions_path.exists():
            print(f"Skipping {standardization_run['model_source']}: missing {predictions_path}")
            continue

        feature_dataset_path = standardization_run["feature_dataset_path"]
        summary = standardize_predictions(
            predictions_path,
            standardization_run["output_dir"],
            standardization_run["model_source"],
            feature_dataset_path if feature_dataset_path.exists() else None,
            standardization_run["metrics_path"],
            standardization_run["clean_logs_path"],
            standardization_run["edge_table_path"],
        )
        summaries.append(summary)
    return summaries


def main() -> None:
    for summary in run_sprint8b_prediction_outputs():
        print(
            f"model_source={summary['model_source']}, total_predictions={summary['total_predictions']}, "
            f"predicted_attacks={summary['predicted_attack_count']}, "
            f"average_risk={summary['average_risk_score']:.3f}, output_dir=reports/soc_outputs/{summary['model_source']}"
        )


if __name__ == "__main__":
    main()
