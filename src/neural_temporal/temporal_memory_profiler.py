from __future__ import annotations

import time
from contextlib import contextmanager


@contextmanager
def timed_section():
    started = time.perf_counter()
    yield lambda: round(time.perf_counter() - started, 3)


def build_profile(
    mode: str,
    train_events: int,
    training_seconds: float,
    validation_seconds: float,
    test_seconds: float,
    parameter_count: int,
    memory_update_seconds: float | None = None,
    message_compute_seconds: float | None = None,
    prediction_seconds: float | None = None,
    peak_memory_mb: float | None = None,
) -> dict[str, object]:
    return {
        "mode": mode,
        "events_per_second": round(train_events / training_seconds, 3) if training_seconds else 0.0,
        "training_seconds": training_seconds,
        "validation_seconds": validation_seconds,
        "test_seconds": test_seconds,
        "memory_update_seconds": memory_update_seconds,
        "message_compute_seconds": message_compute_seconds,
        "prediction_seconds": prediction_seconds,
        "peak_memory_mb": peak_memory_mb,
        "parameter_count": parameter_count,
    }
