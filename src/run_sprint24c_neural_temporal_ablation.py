from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from neural_temporal.ablation_config import (
    DEFAULT_MODELS,
    DEFAULT_SEEDS,
    parse_csv,
    parse_int_csv,
    selected_ablations,
    selected_scales,
)
from neural_temporal.artifact_diagnostics import run_artifact_diagnostics
from neural_temporal.dependency_check import check_neural_temporal_dependencies
from neural_temporal.experiment_dataset import load_experiment_dataset
from neural_temporal.memory_leakage_check import run_memory_leakage_audit
from neural_temporal.robustness_analysis import CAUTION, aggregate_results
from neural_temporal.scaling_experiment import run_scaling_matrix


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = PROJECT_ROOT / "data" / "neural_temporal" / "cicids2017_stratified"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "neural_temporal_ablation"


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def run_sprint24c(args: argparse.Namespace) -> dict[str, object]:
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    dependencies = check_neural_temporal_dependencies()
    write_json(output_dir / "dependency_status.json", dependencies)
    if not dependencies.get("torch_available", False):
        skipped = {"status": "skipped", "reason": "torch_unavailable"}
        write_json(output_dir / "skipped_missing_torch.json", skipped)
        return skipped

    if args.quick:
        args.scales = "tiny"
        args.seeds = "42"
        args.epochs = 2
        args.patience = 1
        args.ablations = "full_temporal_memory,no_time_encoding,no_node_memory"
        args.max_total_runs = args.max_total_runs or 5

    models = parse_csv(args.models or ",".join(DEFAULT_MODELS))
    scales = selected_scales(args.scales)
    ablations = selected_ablations(args.ablations)
    seeds = parse_int_csv(args.seeds or ",".join(str(seed) for seed in DEFAULT_SEEDS))
    bundle = load_experiment_dataset(args.dataset_dir)
    write_json(
        output_dir / "experiment_config.json",
        {
            **vars(args),
            "models": models,
            "scales": [scale.name for scale in scales],
            "ablations": [ablation.name for ablation in ablations],
            "seeds": seeds,
            "caution": CAUTION,
        },
    )
    run_memory_leakage_audit(output_dir)
    write_json(
        output_dir / "test_set_discipline.json",
        {
            "threshold_selected_on_validation": True,
            "early_stopping_on_validation": True,
            "test_used_for_model_selection": False,
            "test_used_for_hyperparameter_tuning": False,
            "status": "locked",
        },
    )
    results = run_scaling_matrix(bundle, models, scales, ablations, seeds, args, output_dir)
    summary = aggregate_results(results, output_dir)
    diagnostics = None
    if not args.skip_artifact_diagnostics:
        diagnostics = run_artifact_diagnostics(bundle, args, output_dir)
        summary["node_identity_artifact_detected"] = _node_artifact_detected(diagnostics)
        summary["chronology_artifact_warning"] = bool(diagnostics.get("file_order_artifacts", True))
        write_json(output_dir / "robustness_summary.json", summary)
    _write_limitations(output_dir)
    print(f"output_dir={output_dir}")
    print(f"completed_run_count={summary.get('completed_run_count')}")
    print(f"skipped_run_count={summary.get('skipped_run_count')}")
    print(f"failed_run_count={summary.get('failed_run_count')}")
    print(f"best_model_by_mean_f1={summary.get('best_model_by_mean_f1', {}).get('model_name')}")
    print(f"temporal_gain_f1={summary.get('temporal_gain_f1')}")
    print(f"caution={CAUTION}")
    return summary


def _node_artifact_detected(diagnostics: dict | None) -> bool | None:
    if not diagnostics:
        return None
    drop = diagnostics.get("model_reliance_on_node_identity_versus_event_features", {}).get("node_identity_f1_drop")
    return bool(drop is not None and drop > 0.1)


def _write_limitations(output_dir: Path) -> None:
    write_json(
        output_dir / "limitations.json",
        {
            "not_full_tgn_tgat": True,
            "not_production_benchmark": True,
            "not_real_chronological_telemetry_validation": True,
            "not_apt_detection": True,
            "pseudo_timestamps": "Deterministic pseudo timestamps may encode archive/file ordering.",
            "pseudo_entities": "Pseudo entity identities may make static embeddings look stronger than true temporal learning.",
            "test_discipline": "Validation metrics select thresholds and early stopping; test metrics are reported after fixed configuration.",
            "caution": CAUTION,
        },
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-24C neural temporal robustness and ablation study.")
    parser.add_argument("--dataset-dir", default=str(DEFAULT_DATASET_DIR))
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--scales", default="tiny,small,medium")
    parser.add_argument(
        "--ablations",
        default="full_temporal_memory,no_time_encoding,no_edge_type_embedding,no_structural_features,reset_memory_per_split,frozen_memory,no_node_memory,reduced_memory_dim",
    )
    parser.add_argument("--seeds", default="42,52,62")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--patience", type=int, default=3)
    parser.add_argument("--batch-events", type=int, default=256)
    parser.add_argument("--memory-dim", type=int, default=64)
    parser.add_argument("--embedding-dim", type=int, default=32)
    parser.add_argument("--hidden-dim", type=int, default=64)
    parser.add_argument("--dropout", type=float, default=0.2)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--weight-decay", type=float, default=0.0001)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--max-total-runs", type=int, default=None)
    parser.add_argument("--max-runtime-minutes", type=float, default=None)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--skip-artifact-diagnostics", action="store_true")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    run_sprint24c(parse_args())


if __name__ == "__main__":
    main()
