from pathlib import Path

from gnn.evaluate_tgnn import evaluate_tgnn


TGNN_RUNS = [
    {
        "name": "sample",
        "clean_logs": Path("data/processed/clean_logs.csv"),
        "temporal_edges": Path("data/graph/temporal_edges.csv"),
        "output_dir": Path("reports/tgnn_sample"),
    },
    {
        "name": "cicids",
        "clean_logs": Path("data/processed/cicids_clean_logs.csv"),
        "temporal_edges": Path("data/graph/cicids/temporal_edges.csv"),
        "output_dir": Path("reports/tgnn_cicids"),
    },
    {
        "name": "cloudflare",
        "clean_logs": Path("data/processed/cloudflare_clean_logs.csv"),
        "temporal_edges": Path("data/graph/cloudflare/temporal_edges.csv"),
        "output_dir": Path("reports/tgnn_cloudflare"),
    },
]


def run_sprint13_tgnn_prototype() -> dict[str, dict[str, object]]:
    results = {}
    for run_config in TGNN_RUNS:
        metrics = evaluate_tgnn(
            run_config["clean_logs"],
            run_config["temporal_edges"],
            run_config["output_dir"],
        )
        results[run_config["name"]] = metrics
    return results


def main() -> None:
    results = run_sprint13_tgnn_prototype()
    for dataset_name, metrics in results.items():
        if "skipped" in metrics:
            print(f"dataset={dataset_name}, status=skipped, reason={metrics['skipped']['reason']}")
            continue
        for model_name, model_metrics in metrics.items():
            print(
                f"dataset={dataset_name}, model={model_name}, "
                f"accuracy={model_metrics['accuracy']:.3f}, "
                f"precision={model_metrics['precision']:.3f}, "
                f"recall={model_metrics['recall']:.3f}, "
                f"f1={model_metrics['f1']:.3f}"
            )


if __name__ == "__main__":
    main()
