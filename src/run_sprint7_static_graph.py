from pathlib import Path

from gnn.compare_static_graph_baseline import compare_static_graph_baseline
from gnn.evaluate_static_graph import evaluate_static_graph


STATIC_GRAPH_RUNS = [
    {
        "name": "sample",
        "gnn_dir": Path("data/gnn/sample"),
        "static_output_dir": Path("reports/static_graph_sample"),
        "classical_dir": Path("reports/baseline_sample_graph_enriched"),
        "comparison_json": Path("reports/static_graph_sample_comparison.json"),
        "comparison_csv": Path("reports/static_graph_sample_comparison.csv"),
    },
    {
        "name": "cicids",
        "gnn_dir": Path("data/gnn/cicids"),
        "static_output_dir": Path("reports/static_graph_cicids"),
        "classical_dir": Path("reports/baseline_cicids_graph_enriched"),
        "comparison_json": Path("reports/static_graph_cicids_comparison.json"),
        "comparison_csv": Path("reports/static_graph_cicids_comparison.csv"),
    },
]


def run_sprint7_static_graph() -> dict[str, dict[str, dict[str, float]]]:
    comparisons = {}
    for graph_run in STATIC_GRAPH_RUNS:
        evaluate_static_graph(graph_run["gnn_dir"], graph_run["static_output_dir"])
        comparisons[graph_run["name"]] = compare_static_graph_baseline(
            graph_run["classical_dir"],
            graph_run["static_output_dir"],
            graph_run["comparison_json"],
            graph_run["comparison_csv"],
        )
    return comparisons


def main() -> None:
    comparisons = run_sprint7_static_graph()
    for dataset_name, model_comparisons in comparisons.items():
        for model_family, metrics in model_comparisons.items():
            print(
                f"dataset={dataset_name}, model_family={model_family}, "
                f"graph_enriched_classical_f1={metrics['classical_graph_enriched_f1']:.3f}, "
                f"static_graph_f1={metrics['static_graph_f1']:.3f}, "
                f"delta_f1={metrics['delta_f1']:.3f}"
            )


if __name__ == "__main__":
    main()
