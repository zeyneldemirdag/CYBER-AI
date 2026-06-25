from pathlib import Path

from ml.evaluate_baseline import evaluate_baseline


BASELINE_RUNS = [
    {
        "name": "sample",
        "clean_logs": Path("data/processed/clean_logs.csv"),
        "edges": Path("data/graph/entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/baseline_sample"),
    },
    {
        "name": "cicids",
        "clean_logs": Path("data/processed/cicids_clean_logs.csv"),
        "edges": Path("data/graph/cicids_entity_expanded/edge_table.csv"),
        "output_dir": Path("reports/baseline_cicids"),
    },
]


def run_sprint4_baselines() -> dict[str, dict[str, dict[str, object]]]:
    results = {}
    for baseline_run in BASELINE_RUNS:
        metrics = evaluate_baseline(
            baseline_run["clean_logs"],
            baseline_run["edges"],
            baseline_run["output_dir"],
        )
        results[baseline_run["name"]] = metrics
    return results


def main() -> None:
    results = run_sprint4_baselines()
    for baseline_run in BASELINE_RUNS:
        dataset_name = baseline_run["name"]
        output_dir = baseline_run["output_dir"]
        for model_name, metrics in results[dataset_name].items():
            print(
                f"dataset={dataset_name}, model={model_name}, "
                f"accuracy={metrics['accuracy']:.3f}, precision={metrics['precision']:.3f}, "
                f"recall={metrics['recall']:.3f}, f1={metrics['f1']:.3f}, output_dir={output_dir}"
            )


if __name__ == "__main__":
    main()
