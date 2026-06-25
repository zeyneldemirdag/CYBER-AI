from __future__ import annotations

import time
import tracemalloc
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class RuntimeProfile:
    wall_seconds: float
    peak_memory_mb: float | None
    cuda_peak_memory_mb: float | None = None


def count_parameters(model) -> int:
    return int(sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad))


@contextmanager
def profile_runtime(device: str = "cpu"):
    tracemalloc.start()
    started = time.perf_counter()
    try:
        yield lambda: _snapshot(started, device)
    finally:
        tracemalloc.stop()


def _snapshot(started: float, device: str) -> RuntimeProfile:
    _, peak = tracemalloc.get_traced_memory()
    cuda_peak = None
    if device == "cuda":
        try:
            import torch

            cuda_peak = float(torch.cuda.max_memory_allocated() / (1024 * 1024))
        except Exception:
            cuda_peak = None
    return RuntimeProfile(
        wall_seconds=round(time.perf_counter() - started, 3),
        peak_memory_mb=round(peak / (1024 * 1024), 3),
        cuda_peak_memory_mb=cuda_peak,
    )


def events_per_second(event_count: int, seconds: float) -> float:
    if seconds <= 0:
        return 0.0
    return round(float(event_count) / seconds, 3)
