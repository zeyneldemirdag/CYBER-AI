from __future__ import annotations

import argparse
import json
from hashlib import md5
from pathlib import Path

import pandas as pd

from dataset_adapters.cicids2017_full_adapter import (
    CICIDS2017FullAdapter,
    detect_cicids2017_mode,
    discover_cicids2017_csv_files,
    normalize_cicids2017_columns,
    normalize_cicids2017_label,
)
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


DEFAULT_INPUT_DIR = Path("data/raw/cicids2017")
DEFAULT_OUTPUT_CSV = Path("data/raw/cicids2017_stratified_subset.csv")
DEFAULT_ADAPTED_OUTPUT = Path("data/raw/adapted_cicids2017_stratified_logs.csv")
DEFAULT_CLEAN_OUTPUT = Path("data/processed/cicids2017_stratified_clean_logs.csv")
DEFAULT_GRAPH_DIR = Path("data/graph/cicids2017_stratified")
DEFAULT_TEMPORAL_OUTPUT = DEFAULT_GRAPH_DIR / "temporal_edges.csv"
DEFAULT_REPORT_DIR = Path("reports/cicids2017_full")
SUMMARY_OUTPUT = DEFAULT_REPORT_DIR / "stratified_subset_summary.json"
PROFILE_ONLY_OUTPUT = DEFAULT_REPORT_DIR / "stratified_profile_only.json"
LABEL_DISTRIBUTION_OUTPUT = DEFAULT_REPORT_DIR / "stratified_label_distribution.csv"
ATTACK_TYPE_DISTRIBUTION_OUTPUT = DEFAULT_REPORT_DIR / "stratified_attack_type_distribution.csv"
FILE_CONTRIBUTION_OUTPUT = DEFAULT_REPORT_DIR / "stratified_file_contribution.csv"

CAUTION = (
    "This is a stratified benchmark subset. CICIDS2017 labels are benchmark labels, "
    "not real-world confirmed attack attribution."
)
PSEUDO_METADATA_CAUTION = (
    "The available CICIDS2017 archive is flow-feature-only. Deterministic pseudo metadata may be used "
    "for graph/temporal plumbing and should not be interpreted as real network topology."
)


def _stable_int(*parts: object) -> int:
    token = "|".join(str(part) for part in parts)
    return int(md5(token.encode("utf-8")).hexdigest()[:8], 16)


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _empty_reports(report_dir: Path, summary: dict[str, object]) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    _write_json(report_dir / SUMMARY_OUTPUT.name, summary)
    pd.DataFrame(columns=["label", "count"]).to_csv(report_dir / LABEL_DISTRIBUTION_OUTPUT.name, index=False)
    pd.DataFrame(columns=["attack_type", "count"]).to_csv(
        report_dir / ATTACK_TYPE_DISTRIBUTION_OUTPUT.name,
        index=False,
    )
    pd.DataFrame(columns=["file_name", "rows_selected", "labels_included"]).to_csv(
        report_dir / FILE_CONTRIBUTION_OUTPUT.name,
        index=False,
    )


def _rows_with_attack_type(chunk: pd.DataFrame) -> pd.DataFrame:
    normalized = normalize_cicids2017_columns(chunk)
    if "label" not in normalized.columns:
        raise ValueError("CICIDS2017 CSV is missing a Label column.")
    rows = chunk.copy()
    rows["__attack_type"] = normalized["label"].apply(normalize_cicids2017_label)
    return rows


def _scan_label_counts(csv_files: list[Path], chunksize: int = 100_000) -> tuple[dict[str, dict[str, int]], dict[str, str]]:
    counts: dict[str, dict[str, int]] = {}
    modes: dict[str, str] = {}
    for path in csv_files:
        header = pd.read_csv(path, nrows=0, skipinitialspace=True)
        modes[path.name] = detect_cicids2017_mode(header)
        counts[path.name] = {}
        for chunk in pd.read_csv(path, chunksize=chunksize, skipinitialspace=True):
            rows = _rows_with_attack_type(chunk)
            for attack_type, count in rows["__attack_type"].value_counts().items():
                counts[path.name][str(attack_type)] = counts[path.name].get(str(attack_type), 0) + int(count)
    return counts, modes


def _target_for_attack_type(attack_type: str, total_available: int, max_per_label: int, max_benign: int) -> int:
    quota = max_benign if attack_type == "none" else max_per_label
    return min(total_available, quota)


def _allocate_quotas(
    counts_by_file: dict[str, dict[str, int]],
    max_per_label: int,
    max_benign: int,
    max_total: int,
) -> dict[str, dict[str, int]]:
    attack_types = sorted({label for labels in counts_by_file.values() for label in labels})
    desired_by_label: dict[str, int] = {}
    for attack_type in attack_types:
        total_available = sum(file_counts.get(attack_type, 0) for file_counts in counts_by_file.values())
        desired_by_label[attack_type] = _target_for_attack_type(
            attack_type,
            total_available,
            max_per_label,
            max_benign,
        )

    total_desired = sum(desired_by_label.values())
    if total_desired > max_total:
        scale = max_total / total_desired
        scaled = {label: int(count * scale) for label, count in desired_by_label.items()}
        remaining = max_total - sum(scaled.values())
        for label in sorted(desired_by_label, key=lambda item: desired_by_label[item], reverse=True):
            if remaining <= 0:
                break
            if scaled[label] < desired_by_label[label]:
                scaled[label] += 1
                remaining -= 1
        desired_by_label = scaled

    allocation = {file_name: {} for file_name in counts_by_file}
    for attack_type, desired in desired_by_label.items():
        if desired <= 0:
            continue
        file_counts = {
            file_name: counts.get(attack_type, 0)
            for file_name, counts in counts_by_file.items()
            if counts.get(attack_type, 0) > 0
        }
        remaining = desired
        file_names = sorted(file_counts)
        for file_name in file_names:
            share = max(1, desired // len(file_names))
            take = min(file_counts[file_name], share, remaining)
            allocation[file_name][attack_type] = take
            remaining -= take
        while remaining > 0:
            progressed = False
            for file_name in sorted(file_names, key=lambda item: file_counts[item], reverse=True):
                current = allocation[file_name].get(attack_type, 0)
                if current < file_counts[file_name]:
                    allocation[file_name][attack_type] = current + 1
                    remaining -= 1
                    progressed = True
                    if remaining <= 0:
                        break
            if not progressed:
                break
    return allocation


def _collect_subset_rows(
    csv_files: list[Path],
    allocation: dict[str, dict[str, int]],
    random_seed: int,
    chunksize: int = 100_000,
) -> pd.DataFrame:
    selected_frames: list[pd.DataFrame] = []
    selected_counts = {file_name: dict(labels) for file_name, labels in allocation.items()}
    remaining = {file_name: dict(labels) for file_name, labels in allocation.items()}

    for path in sorted(csv_files):
        file_remaining = remaining.get(path.name, {})
        if not file_remaining:
            continue
        chunk_index = 0
        for chunk in pd.read_csv(path, chunksize=chunksize, skipinitialspace=True):
            rows = _rows_with_attack_type(chunk)
            for attack_type in sorted(list(file_remaining)):
                needed = file_remaining.get(attack_type, 0)
                if needed <= 0:
                    continue
                candidates = rows[rows["__attack_type"] == attack_type]
                if candidates.empty:
                    continue
                if len(candidates) > needed:
                    candidates = candidates.sample(
                        n=needed,
                        random_state=random_seed + _stable_int(path.name, attack_type, chunk_index),
                    )
                selected = candidates.drop(columns=["__attack_type"])
                selected["__source_file"] = path.name
                selected_frames.append(selected)
                file_remaining[attack_type] = needed - len(selected)
            if all(value <= 0 for value in file_remaining.values()):
                break
            chunk_index += 1
        selected_counts[path.name] = {
            label: allocation.get(path.name, {}).get(label, 0) - max(file_remaining.get(label, 0), 0)
            for label in allocation.get(path.name, {})
        }

    if not selected_frames:
        return pd.DataFrame()
    subset = pd.concat(selected_frames, ignore_index=True)
    return subset.sample(frac=1, random_state=random_seed).reset_index(drop=True)


def _distribution_payload(subset: pd.DataFrame) -> tuple[dict[str, int], dict[str, int]]:
    if subset.empty:
        return {}, {}
    normalized = normalize_cicids2017_columns(subset)
    attack_types = normalized["label"].apply(normalize_cicids2017_label)
    labels = attack_types.apply(lambda value: "normal" if value == "none" else "attack")
    return labels.value_counts().to_dict(), attack_types.value_counts().to_dict()


def _write_distribution_reports(subset: pd.DataFrame, report_dir: Path) -> tuple[dict[str, int], dict[str, int]]:
    label_distribution, attack_type_distribution = _distribution_payload(subset)
    report_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [{"label": label, "count": count} for label, count in sorted(label_distribution.items())],
        columns=["label", "count"],
    ).to_csv(report_dir / LABEL_DISTRIBUTION_OUTPUT.name, index=False)
    pd.DataFrame(
        [{"attack_type": label, "count": count} for label, count in sorted(attack_type_distribution.items())],
        columns=["attack_type", "count"],
    ).to_csv(report_dir / ATTACK_TYPE_DISTRIBUTION_OUTPUT.name, index=False)
    return label_distribution, attack_type_distribution


def _write_file_contribution(subset: pd.DataFrame, report_dir: Path) -> dict[str, dict[str, object]]:
    if subset.empty or "__source_file" not in subset.columns:
        contribution = {}
        pd.DataFrame(columns=["file_name", "rows_selected", "labels_included"]).to_csv(
            report_dir / FILE_CONTRIBUTION_OUTPUT.name,
            index=False,
        )
        return contribution

    rows = []
    contribution: dict[str, dict[str, object]] = {}
    normalized = normalize_cicids2017_columns(subset)
    attack_types = normalized["label"].apply(normalize_cicids2017_label)
    frame = pd.DataFrame({"file_name": subset["__source_file"], "attack_type": attack_types})
    for file_name, group in frame.groupby("file_name"):
        labels = sorted(group["attack_type"].unique().tolist())
        rows.append(
            {
                "file_name": file_name,
                "rows_selected": len(group),
                "labels_included": "|".join(labels),
            }
        )
        contribution[str(file_name)] = {
            "rows_selected": int(len(group)),
            "labels_included": labels,
        }
    pd.DataFrame(rows, columns=["file_name", "rows_selected", "labels_included"]).to_csv(
        report_dir / FILE_CONTRIBUTION_OUTPUT.name,
        index=False,
    )
    return contribution


def build_stratified_subset(
    input_dir: str | Path = DEFAULT_INPUT_DIR,
    output_csv: str | Path = DEFAULT_OUTPUT_CSV,
    max_per_label: int = 20_000,
    max_benign: int = 40_000,
    max_total: int = 250_000,
    random_seed: int = 42,
    run_pipeline: bool = False,
    profile_only: bool = False,
    report_dir: str | Path = DEFAULT_REPORT_DIR,
) -> dict[str, object]:
    input_dir = Path(input_dir)
    output_csv = Path(output_csv)
    report_dir = Path(report_dir)
    csv_files = discover_cicids2017_csv_files(input_dir)

    if not csv_files:
        summary = {
            "skipped": True,
            "reason": "missing_cicids2017_csv_files",
            "files_found": 0,
            "files_used": [],
            "total_rows_selected": 0,
            "max_per_label": max_per_label,
            "max_benign": max_benign,
            "max_total": max_total,
            "random_seed": random_seed,
            "label_distribution": {},
            "attack_type_distribution": {},
            "file_contribution": {},
            "detected_modes_by_file": {},
            "pseudo_metadata_used": False,
            "pipeline_run": False,
            "caution": CAUTION,
            "pseudo_metadata_caution": PSEUDO_METADATA_CAUTION,
        }
        _empty_reports(report_dir, summary)
        print("No CICIDS2017 CSV files found. Stratified subset build skipped safely.")
        return summary

    counts_by_file, modes_by_file = _scan_label_counts(csv_files)
    if profile_only:
        profile = {
            "profile_only": True,
            "files_found": len(csv_files),
            "label_availability_by_file": counts_by_file,
            "detected_modes_by_file": modes_by_file,
            "caution": CAUTION,
            "pseudo_metadata_caution": PSEUDO_METADATA_CAUTION,
        }
        _write_json(report_dir / PROFILE_ONLY_OUTPUT.name, profile)
        print(f"files_found={profile['files_found']}")
        print(f"detected_modes_by_file={modes_by_file}")
        return profile

    allocation = _allocate_quotas(counts_by_file, max_per_label, max_benign, max_total)
    subset = _collect_subset_rows(csv_files, allocation, random_seed)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    subset.to_csv(output_csv, index=False)

    label_distribution, attack_type_distribution = _write_distribution_reports(subset, report_dir)
    file_contribution = _write_file_contribution(subset, report_dir)
    pseudo_metadata_used = "flow_feature_only" in set(modes_by_file.values())

    summary: dict[str, object] = {
        "skipped": False,
        "files_found": len(csv_files),
        "files_used": sorted(file_contribution),
        "total_rows_selected": len(subset),
        "max_per_label": max_per_label,
        "max_benign": max_benign,
        "max_total": max_total,
        "random_seed": random_seed,
        "label_distribution": label_distribution,
        "attack_type_distribution": attack_type_distribution,
        "file_contribution": file_contribution,
        "detected_modes_by_file": modes_by_file,
        "pseudo_metadata_used": pseudo_metadata_used,
        "pipeline_run": False,
        "caution": CAUTION,
        "pseudo_metadata_caution": PSEUDO_METADATA_CAUTION,
    }

    if run_pipeline:
        adapter = CICIDS2017FullAdapter()
        adapted_df = adapter.transform(subset)
        DEFAULT_ADAPTED_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        adapted_df.to_csv(DEFAULT_ADAPTED_OUTPUT, index=False)
        clean_df = preprocess_logs(DEFAULT_ADAPTED_OUTPUT, DEFAULT_CLEAN_OUTPUT)
        node_df, edge_df = build_graph_tables(DEFAULT_CLEAN_OUTPUT, DEFAULT_GRAPH_DIR)
        temporal_df = build_temporal_edges(DEFAULT_GRAPH_DIR / "edge_table.csv", DEFAULT_TEMPORAL_OUTPUT)
        summary.update(
            {
                "pipeline_run": True,
                "adapted_rows": len(adapted_df),
                "clean_rows": len(clean_df),
                "nodes": len(node_df),
                "edges": len(edge_df),
                "temporal_edges": len(temporal_df),
            }
        )

    _write_json(report_dir / SUMMARY_OUTPUT.name, summary)
    for key in [
        "files_found",
        "total_rows_selected",
        "label_distribution",
        "attack_type_distribution",
        "pseudo_metadata_used",
        "pipeline_run",
    ]:
        print(f"{key}={summary[key]}")
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a deterministic stratified CICIDS2017 benchmark subset.")
    parser.add_argument("--input-dir", default=str(DEFAULT_INPUT_DIR), help="Directory containing CICIDS2017 CSV files.")
    parser.add_argument("--output-csv", default=str(DEFAULT_OUTPUT_CSV), help="Path for the raw stratified subset CSV.")
    parser.add_argument("--max-per-label", type=int, default=20_000, help="Maximum rows per non-benign attack type.")
    parser.add_argument("--max-benign", type=int, default=40_000, help="Maximum BENIGN rows.")
    parser.add_argument("--max-total", type=int, default=250_000, help="Maximum total subset rows.")
    parser.add_argument("--random-seed", type=int, default=42, help="Deterministic sampling seed.")
    parser.add_argument("--run-pipeline", action="store_true", help="Run adaptation, preprocessing, graph, and temporal outputs.")
    parser.add_argument("--profile-only", action="store_true", help="Only write label availability profile.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_stratified_subset(
        input_dir=args.input_dir,
        output_csv=args.output_csv,
        max_per_label=args.max_per_label,
        max_benign=args.max_benign,
        max_total=args.max_total,
        random_seed=args.random_seed,
        run_pipeline=args.run_pipeline,
        profile_only=args.profile_only,
    )


if __name__ == "__main__":
    main()
