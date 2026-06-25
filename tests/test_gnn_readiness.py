import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from gnn.dependency_check import check_gnn_dependencies
from gnn.gnn_data_loader import load_gnn_export_as_numpy, try_load_as_pyg_data
from gnn.run_optional_neural_gnn import run_optional_neural_gnn


SAMPLE_GNN_DIR = PROJECT_ROOT / "data" / "gnn" / "sample"
CICIDS_GNN_DIR = PROJECT_ROOT / "data" / "gnn" / "cicids"


def test_check_gnn_dependencies_returns_required_keys():
    status = check_gnn_dependencies()
    required_keys = {
        "torch_available",
        "torch_geometric_available",
        "torch_version",
        "torch_geometric_version",
        "gnn_backend_available",
        "message",
    }
    assert required_keys.issubset(status)


def test_load_gnn_export_as_numpy_works_for_sample_and_cicids():
    for gnn_dir in [SAMPLE_GNN_DIR, CICIDS_GNN_DIR]:
        arrays = load_gnn_export_as_numpy(gnn_dir)
        assert arrays["edge_index"].shape[0] == 2
        assert arrays["edge_index"].shape[1] > 0
        assert arrays["node_features"].shape[0] > 0
        assert arrays["node_features"].shape[1] > 0
        assert arrays["edge_features"].shape[0] == arrays["edge_index"].shape[1]
        assert "label" in arrays["labels"].columns


def test_try_load_as_pyg_data_returns_data_or_skip_status():
    data, message = try_load_as_pyg_data(SAMPLE_GNN_DIR)

    assert message
    if data is not None:
        assert hasattr(data, "x")
        assert hasattr(data, "edge_index")
        assert hasattr(data, "edge_attr")


def test_run_optional_neural_gnn_creates_expected_readiness_files(tmp_path):
    output_dir = tmp_path / "neural_gnn_sample"
    result = run_optional_neural_gnn(SAMPLE_GNN_DIR, output_dir)

    assert (output_dir / "dependency_status.json").exists()
    status = json.loads((output_dir / "dependency_status.json").read_text(encoding="utf-8"))
    assert result["status"] in {"ready", "skipped"}

    if status["gnn_backend_available"]:
        assert (output_dir / "model_config.json").exists()
        assert (output_dir / "pyg_data_summary.json").exists()
    else:
        assert (output_dir / "skipped_neural_gnn.json").exists()
