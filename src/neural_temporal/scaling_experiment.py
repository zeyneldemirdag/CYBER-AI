from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from .ablation_config import build_experiment_matrix
from .ablation_runner import run_ablation_experiment
from .experiment_dataset import TemporalDatasetBundle


def run_scaling_matrix(
    bundle: TemporalDatasetBundle,
    models: list[str],
    scales,
    ablations,
    seeds: list[int],
    args,
    output_dir: str | Path,
) -> pd.DataFrame:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    matrix = build_experiment_matrix(models, scales, ablations, seeds)
    matrix_frame = pd.DataFrame(matrix)
    matrix_frame.to_csv(output_dir / "experiment_matrix.csv", index=False)
    (output_dir / "experiment_matrix.json").write_text(json.dumps(matrix, indent=2), encoding="utf-8")

    if args.max_total_runs:
        matrix = matrix[: args.max_total_runs]

    started = time.perf_counter()
    rows: list[dict[str, object]] = []
    for row in matrix:
        rows.append(run_ablation_experiment(row, bundle, args, output_dir, started_at=started))

    results = pd.DataFrame(rows)
    results.to_csv(output_dir / "scaling_results.csv", index=False)
    results.to_csv(output_dir / "ablation_results.csv", index=False)
    return results
