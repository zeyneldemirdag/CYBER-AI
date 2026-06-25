from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from dataset_adapters.cicids2017_full_adapter import (
    detect_cicids2017_mode,
    discover_cicids2017_csv_files,
    normalize_cicids2017_columns,
    normalize_cicids2017_label,
)


DEFAULT_INPUT_DIR = Path("data/raw/cicids2017")
DEFAULT_OUTPUT_DIR = Path("reports/cicids2017_full")


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_empty_csvs(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(columns=["label", "count"]).to_csv(output_dir / "label_distribution.csv", index=False)
    pd.DataFrame(columns=["file_name", "row_count", "detected_mode", "columns"]).to_csv(
        output_dir / "file_summary.csv",
        index=False,
    )


def _count_rows(path: Path) -> int:
    total = 0
    for chunk in pd.read_csv(path, chunksize=100_000, skipinitialspace=True):
        total += len(chunk)
    return total


def _label_distribution(path: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for chunk in pd.read_csv(path, chunksize=100_000, skipinitialspace=True):
        normalized = normalize_cicids2017_columns(chunk)
        if "label" not in normalized.columns:
            continue
        for label, count in normalized["label"].apply(normalize_cicids2017_label).value_counts().items():
            counts[str(label)] = counts.get(str(label), 0) + int(count)
    return counts


def profile_cicids2017_dataset(
    input_dir: str | Path = DEFAULT_INPUT_DIR,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> dict[str, object]:
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    csv_files = discover_cicids2017_csv_files(input_dir)

    if not csv_files:
        payload = {
            "available": False,
            "message": "No CICIDS2017 CSV files found. Place original CSV files under data/raw/cicids2017/.",
            "input_dir": str(input_dir),
            "files_found": 0,
            "total_rows": 0,
            "label_distribution": {},
            "detected_modes_by_file": {},
            "columns_by_file": {},
            "has_source_ip": False,
            "has_destination_ip": False,
            "has_timestamp": False,
            "has_flow_id": False,
            "flow_feature_only_note": "No files were available to profile.",
        }
        _write_json(output_dir / "dataset_profile.json", payload)
        _write_empty_csvs(output_dir)
        print(payload["message"])
        return payload

    file_rows: list[dict[str, object]] = []
    label_counts: dict[str, int] = {}
    columns_by_file: dict[str, list[str]] = {}
    modes_by_file: dict[str, str] = {}
    all_columns: set[str] = set()
    total_rows = 0

    for path in csv_files:
        header_df = pd.read_csv(path, nrows=0, skipinitialspace=True)
        normalized_header = normalize_cicids2017_columns(header_df)
        columns = list(normalized_header.columns)
        mode = detect_cicids2017_mode(header_df)
        row_count = _count_rows(path)
        file_label_counts = _label_distribution(path)

        for label, count in file_label_counts.items():
            label_counts[label] = label_counts.get(label, 0) + count

        columns_by_file[path.name] = columns
        modes_by_file[path.name] = mode
        all_columns.update(columns)
        total_rows += row_count
        file_rows.append(
            {
                "file_name": path.name,
                "row_count": row_count,
                "detected_mode": mode,
                "columns": "|".join(columns),
            }
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(file_rows).to_csv(output_dir / "file_summary.csv", index=False)
    pd.DataFrame(
        [{"label": label, "count": count} for label, count in sorted(label_counts.items())],
        columns=["label", "count"],
    ).to_csv(output_dir / "label_distribution.csv", index=False)

    payload = {
        "available": True,
        "input_dir": str(input_dir),
        "files_found": len(csv_files),
        "total_rows": total_rows,
        "label_distribution": dict(sorted(label_counts.items())),
        "detected_modes_by_file": modes_by_file,
        "columns_by_file": columns_by_file,
        "has_source_ip": "source_ip" in all_columns,
        "has_destination_ip": "destination_ip" in all_columns,
        "has_timestamp": "timestamp" in all_columns,
        "has_flow_id": "flow_id" in all_columns,
        "flow_feature_only_note": (
            "One or more files appear to be flow-feature-only. The adapter will use deterministic "
            "pseudo metadata for timestamps and entities where packet metadata is absent."
        )
        if "flow_feature_only" in set(modes_by_file.values())
        else "",
    }
    _write_json(output_dir / "dataset_profile.json", payload)

    print(f"files_found={payload['files_found']}")
    print(f"total_rows={payload['total_rows']}")
    print(f"detected_modes_by_file={payload['detected_modes_by_file']}")
    print(f"label_distribution={payload['label_distribution']}")
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Profile local CICIDS2017 CSV files.")
    parser.add_argument("--input-dir", default=str(DEFAULT_INPUT_DIR), help="Directory containing CICIDS2017 CSV files.")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="Directory for profile reports.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    profile_cicids2017_dataset(args.input_dir, args.output_dir)


if __name__ == "__main__":
    main()
