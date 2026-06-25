import argparse
import json
from pathlib import Path

try:
    from gnn.dependency_check import check_gnn_dependencies
    from gnn.gnn_data_loader import load_gnn_export_as_numpy, try_load_as_pyg_data
    from gnn.neural_static_gnn import build_simple_gcn_model, build_simple_graphsage_model
except ModuleNotFoundError:
    from dependency_check import check_gnn_dependencies
    from gnn_data_loader import load_gnn_export_as_numpy, try_load_as_pyg_data
    from neural_static_gnn import build_simple_gcn_model, build_simple_graphsage_model


def run_optional_neural_gnn(gnn_dir: str | Path, output_dir: str | Path) -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    status = check_gnn_dependencies()
    _write_json(output_dir / "dependency_status.json", status)

    arrays = load_gnn_export_as_numpy(gnn_dir)
    pyg_data, pyg_message = try_load_as_pyg_data(gnn_dir)
    if pyg_data is None or not status["gnn_backend_available"]:
        skipped = {
            "skipped": True,
            "reason": pyg_message,
            "node_feature_dim": int(arrays["node_features"].shape[1]),
            "edge_feature_dim": int(arrays["edge_features"].shape[1]),
        }
        _write_json(output_dir / "skipped_neural_gnn.json", skipped)
        print("Neural GNN skipped because optional dependencies are unavailable.")
        return {"status": "skipped", "dependency_status": status, "output_dir": str(output_dir)}

    input_dim = int(arrays["node_features"].shape[1])
    hidden_dim = 16
    output_dim = 2
    build_simple_gcn_model(input_dim, hidden_dim, output_dim)
    build_simple_graphsage_model(input_dim, hidden_dim, output_dim)

    model_config = {
        "input_dim": input_dim,
        "hidden_dim": hidden_dim,
        "output_dim": output_dim,
        "model_names": ["simple_gcn", "simple_graphsage"],
    }
    pyg_summary = {
        "num_nodes": int(pyg_data.num_nodes),
        "num_edges": int(pyg_data.num_edges),
        "node_feature_dim": input_dim,
        "edge_feature_dim": int(arrays["edge_features"].shape[1]),
    }
    _write_json(output_dir / "model_config.json", model_config)
    _write_json(output_dir / "pyg_data_summary.json", pyg_summary)
    return {"status": "ready", "dependency_status": status, "output_dir": str(output_dir)}


def _write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run optional neural GNN readiness checks.")
    parser.add_argument("--gnn-dir", required=True, help="Path to Sprint-6 GNN-ready export directory.")
    parser.add_argument("--output-dir", required=True, help="Directory for neural readiness report files.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_optional_neural_gnn(args.gnn_dir, args.output_dir)


if __name__ == "__main__":
    main()
