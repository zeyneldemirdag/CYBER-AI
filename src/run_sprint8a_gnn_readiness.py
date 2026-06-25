from pathlib import Path

from gnn.run_optional_neural_gnn import run_optional_neural_gnn


READINESS_RUNS = [
    {
        "name": "sample",
        "gnn_dir": Path("data/gnn/sample"),
        "output_dir": Path("reports/neural_gnn_sample"),
    },
    {
        "name": "cicids",
        "gnn_dir": Path("data/gnn/cicids"),
        "output_dir": Path("reports/neural_gnn_cicids"),
    },
]


def run_sprint8a_readiness() -> list[dict[str, object]]:
    results = []
    for readiness_run in READINESS_RUNS:
        result = run_optional_neural_gnn(readiness_run["gnn_dir"], readiness_run["output_dir"])
        dependency_status = result["dependency_status"]
        results.append(
            {
                "dataset": readiness_run["name"],
                "torch_available": dependency_status["torch_available"],
                "torch_geometric_available": dependency_status["torch_geometric_available"],
                "gnn_backend_available": dependency_status["gnn_backend_available"],
                "status": result["status"],
                "output_dir": str(readiness_run["output_dir"]),
            }
        )
    return results


def main() -> None:
    for result in run_sprint8a_readiness():
        print(
            f"dataset={result['dataset']}, torch_available={result['torch_available']}, "
            f"torch_geometric_available={result['torch_geometric_available']}, "
            f"gnn_backend_available={result['gnn_backend_available']}, "
            f"status={result['status']}, output_dir={result['output_dir']}"
        )


if __name__ == "__main__":
    main()
