from __future__ import annotations

import os
import random

import numpy as np


def set_global_seed(seed: int) -> dict[str, object]:
    random.seed(seed)
    np.random.seed(seed)
    report = {"seed": seed, "python_hash_seed": os.environ.get("PYTHONHASHSEED"), "torch_available": False}
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
        torch.use_deterministic_algorithms(False)
        report.update(
            {
                "torch_available": True,
                "torch_version": torch.__version__,
                "cuda_available": torch.cuda.is_available(),
                "device": "cuda" if torch.cuda.is_available() else "cpu",
                "thread_count": torch.get_num_threads(),
                "deterministic_algorithms": False,
            }
        )
    except Exception:
        pass
    return report
