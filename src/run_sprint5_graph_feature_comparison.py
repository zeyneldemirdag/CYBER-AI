from pathlib import Path

from ml.compare_baselines import compare_baselines
from ml.evaluate_baseline import evaluate_baseline


GRAPH_ENRICHED_RUNS = [
    {
        "name": "sample",
        "clean_logs": Path("data/processed/clean_logs.csv"),
        "edges": Path("data/graph/entity_expanded/edge_table.csv"),
        "temporal_edges": Path("data/graph/entity_expanded/temporal_edges.csv"),
        "baseline_dir": Path("reports/baseline_sample"),
        "graph_dir": Path("reports/baseline_sample_graph_enriched"),
        "comparison": Path("reports/baseline_sample_comparison.json"),
    },
    {
        "name": "cicids",
        "clean_logs": Path("data/processed/cicids_clean_logs.csv"),
        "edges": Path("data/graph/cicids_entity_expanded/edge_table.csv"),
        "temporal_edges": Path("data/graph/cicids_entity_expanded/temporal_edges.csv"),
        "baseline_dir": Path("reports/baseline_cicids"),
        "graph_dir": Path("reports/baseline_cicids_graph_enriched"),
        "comparison": Path("reports/baseline_cicids_comparison.json"),
    },
]


def run_sprint5_comparison() -> dict[str, dict[str, dict[str, float]]]:
    comparisons = {}
    for graph_run in GRAPH_ENRICHED_RUNS:
        evaluate_baseline(
            graph_run["clean_logs"],
            graph_run["edges"],
            graph_run["graph_dir"],
            feature_mode="graph_enriched",
            temporal_edges_path=graph_run["temporal_edges"],
        )
        comparisons[graph_run["name"]] = compare_baselines(
            graph_run["baseline_dir"],
            graph_run["graph_dir"],
            graph_run["comparison"],
        )
    return comparisons


def main() -> None:
    comparisons = run_sprint5_comparison()
    for dataset_name, model_comparisons in comparisons.items():
        for model_name, metrics in model_comparisons.items():
            print(
                f"dataset={dataset_name}, model={model_name}, "
                f"baseline_f1={metrics['baseline_f1']:.3f}, "
                f"graph_enriched_f1={metrics['graph_enriched_f1']:.3f}, "
                f"delta_f1={metrics['delta_f1']:.3f}"
            )


if __name__ == "__main__":
    main()
