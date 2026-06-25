from __future__ import annotations

from importlib import import_module


def _version(module_name: str) -> tuple[bool, str | None, object | None]:
    try:
        module = import_module(module_name)
        return True, getattr(module, "__version__", "unknown"), module
    except Exception:
        return False, None, None


def check_neural_temporal_dependencies() -> dict[str, object]:
    torch_available, torch_version, torch_module = _version("torch")
    pyg_available, pyg_version, _ = _version("torch_geometric")
    pyg_temporal_available, _, _ = _version("torch_geometric_temporal")
    pandas_available, pandas_version, _ = _version("pandas")
    numpy_available, numpy_version, _ = _version("numpy")
    sklearn_available, sklearn_version, _ = _version("sklearn")

    cuda_available = False
    cuda_device_count = 0
    if torch_available and torch_module is not None:
        try:
            cuda_available = bool(torch_module.cuda.is_available())
            cuda_device_count = int(torch_module.cuda.device_count())
        except Exception:
            cuda_available = False
            cuda_device_count = 0

    backend_ready_for_pyg = torch_available and pyg_available
    backend_ready_for_temporal_extension = backend_ready_for_pyg and pyg_temporal_available
    if backend_ready_for_temporal_extension:
        status = "ready"
    elif torch_available:
        status = "partial"
    else:
        status = "unavailable"

    return {
        "torch_available": torch_available,
        "torch_version": torch_version,
        "torch_geometric_available": pyg_available,
        "torch_geometric_version": pyg_version,
        "torch_geometric_temporal_available": pyg_temporal_available,
        "cuda_available": cuda_available,
        "cuda_device_count": cuda_device_count,
        "backend_ready_for_pyg": backend_ready_for_pyg,
        "backend_ready_for_temporal_extension": backend_ready_for_temporal_extension,
        "pandas_available": pandas_available,
        "pandas_version": pandas_version,
        "numpy_available": numpy_available,
        "numpy_version": numpy_version,
        "scikit_learn_available": sklearn_available,
        "scikit_learn_version": sklearn_version,
        "status": status,
    }
