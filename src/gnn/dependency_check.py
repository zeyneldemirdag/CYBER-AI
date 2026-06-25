import json
from importlib import import_module
from importlib.util import find_spec


def check_gnn_dependencies() -> dict:
    torch_available, torch_version = _check_module("torch")
    pyg_available, pyg_version = _check_module("torch_geometric")
    backend_available = torch_available and pyg_available

    if backend_available:
        message = "PyTorch and PyTorch Geometric are available. Optional neural GNN prototype can be built."
    else:
        message = "Optional neural GNN backend is unavailable. CSV/NumPy exports and sklearn baselines remain usable."

    return {
        "torch_available": torch_available,
        "torch_geometric_available": pyg_available,
        "torch_version": torch_version,
        "torch_geometric_version": pyg_version,
        "gnn_backend_available": backend_available,
        "message": message,
    }


def _check_module(module_name: str) -> tuple[bool, str | None]:
    if find_spec(module_name) is None:
        return False, None
    try:
        module = import_module(module_name)
    except Exception:
        return False, None
    return True, getattr(module, "__version__", None)


def main() -> None:
    print(json.dumps(check_gnn_dependencies(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
