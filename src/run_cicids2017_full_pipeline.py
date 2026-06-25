from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from dataset_adapters.cicids2017_full_adapter import (
    CICIDS2017FullAdapter,
    detect_cicids2017_mode,
    discover_cicids2017_csv_files,
    load_many,
)
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from profile_cicids2017_dataset import profile_cicids2017_dataset
from temporal_builder import build_temporal_edges


RAW_DIR = Path("data/raw/cicids2017")
ADAPTED_OUTPUT = Path("data/raw/adapted_cicids2017_logs.csv")
CLEAN_OUTPUT = Path("data/processed/cicids2017_clean_logs.csv")
GRAPH_DIR = Path("data/graph/cicids2017")
TEMPORAL_OUTPUT = GRAPH_DIR / "temporal_edges.csv"
REPORT_DIR = Path("reports/cicids2017_full")
SKIP_OUTPUT = REPORT_DIR / "skipped_missing_files.json"
SUMMARY_OUTPUT = REPORT_DIR / "pipeline_summary.json"
READINESS_OUTPUT = REPORT_DIR / "benchmark_readiness_summary.json"
CAUTION_NOTE = "CICIDS2017 benchmark labels are dataset labels, not real-world confirmed attribution."


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_readiness(payload: dict[str, object]) -> None:
    _write_json(REPORT_DIR / READINESS_OUTPUT.name, payload)


def _skip_missing_files(input_dir: Path) -> dict[str, object]:
    message = f"No CICIDS2017 CSV files found under {input_dir}. Place the dataset files there and rerun."
    payload = {
        "skipped": True,
        "reason": "missing_cicids2017_csv_files",
        "message": message,
        "expected_input_dir": str(input_dir),
    }
    _write_json(SKIP_OUTPUT, payload)
    _write_readiness(
        {
            "dataset_available": False,
            "rows_profiled": 0,
            "rows_loaded_for_pipeline": 0,
            "class_count": 0,
            "attack_type_count": 0,
            "is_ready_for_future_benchmark": False,
            "recommended_next_step": "Place original CICIDS2017 CSV files under data/raw/cicids2017/ and rerun.",
            "caution": CAUTION_NOTE,
        }
    )
    print(message)
    return payload


def _mode_counts(csv_files: list[Path]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for path in csv_files:
        mode = detect_cicids2017_mode(pd.read_csv(path, nrows=0, skipinitialspace=True))
        counts[mode] = counts.get(mode, 0) + 1
    return counts


def run_pipeline(
    input_dir: str | Path | None = None,
    max_rows: int | None = 200_000,
    full_run: bool = False,
    profile_only: bool = False,
    window_minutes: int = 5,
) -> dict[str, object]:
    input_dir = Path(input_dir) if input_dir is not None else RAW_DIR
    profile = profile_cicids2017_dataset(input_dir, REPORT_DIR)
    csv_files = discover_cicids2017_csv_files(input_dir)

    if profile_only:
        return {
            "skipped": False,
            "profile_only": True,
            "profile": profile,
        }

    if not csv_files:
        return _skip_missing_files(input_dir)

    effective_max_rows = None if full_run else max_rows
    adapter = CICIDS2017FullAdapter()
    raw_df = load_many(csv_files, max_rows=effective_max_rows)
    prepared_df = adapter._prepare(raw_df)
    adapted_df = adapter.transform(prepared_df)
    pseudo_metadata_used = bool(prepared_df.get("pseudo_metadata_used", False).astype(bool).any())

    ADAPTED_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    adapted_df.to_csv(ADAPTED_OUTPUT, index=False)

    clean_df = preprocess_logs(ADAPTED_OUTPUT, CLEAN_OUTPUT)
    node_df, edge_df = build_graph_tables(CLEAN_OUTPUT, GRAPH_DIR)
    temporal_df = build_temporal_edges(GRAPH_DIR / "edge_table.csv", TEMPORAL_OUTPUT, window_minutes=window_minutes)

    label_distribution = clean_df["label"].value_counts().to_dict()
    attack_type_distribution = clean_df["attack_type"].value_counts().to_dict()
    summary = {
        "skipped": False,
        "full_run": full_run,
        "max_rows": effective_max_rows,
        "raw_rows_loaded": len(raw_df),
        "adapted_rows": len(adapted_df),
        "clean_rows": len(clean_df),
        "nodes": len(node_df),
        "edges": len(edge_df),
        "temporal_edges": len(temporal_df),
        "label_distribution": label_distribution,
        "attack_type_distribution": attack_type_distribution,
        "files_processed": [str(path) for path in csv_files],
        "mode_counts": _mode_counts(csv_files),
        "pseudo_metadata_used": pseudo_metadata_used,
        "caution": CAUTION_NOTE,
    }
    _write_json(SUMMARY_OUTPUT, summary)

    _write_readiness(
        {
            "dataset_available": True,
            "rows_profiled": profile.get("total_rows", 0),
            "rows_loaded_for_pipeline": len(raw_df),
            "class_count": len(label_distribution),
            "attack_type_count": len(attack_type_distribution),
            "is_ready_for_future_benchmark": len(label_distribution) >= 2,
            "recommended_next_step": (
                "Run with --full only when the full CICIDS2017 CSV files are present and memory/time are acceptable."
            ),
            "caution": CAUTION_NOTE,
        }
    )

    for key in [
        "raw_rows_loaded",
        "adapted_rows",
        "clean_rows",
        "nodes",
        "edges",
        "temporal_edges",
        "label_distribution",
        "attack_type_distribution",
        "mode_counts",
        "pseudo_metadata_used",
    ]:
        print(f"{key}={summary[key]}")
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the full CICIDS2017 adapter pipeline.")
    parser.add_argument("--input-dir", default=str(RAW_DIR), help="Directory containing original CICIDS2017 CSV files.")
    parser.add_argument(
        "--max-rows",
        type=int,
        default=200_000,
        help="Maximum rows for the default limited run. Ignored with --full.",
    )
    parser.add_argument("--full", action="store_true", help="Process all rows. This can be slow and memory-heavy.")
    parser.add_argument("--profile-only", action="store_true", help="Only write dataset profile reports.")
    parser.add_argument("--window-minutes", type=int, default=5, help="Temporal edge window size.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_pipeline(
        input_dir=args.input_dir,
        max_rows=args.max_rows,
        full_run=args.full,
        profile_only=args.profile_only,
        window_minutes=args.window_minutes,
    )


if __name__ == "__main__":
    main()
