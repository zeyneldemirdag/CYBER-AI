from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from neural_temporal import (
    audit_temporal_leakage,
    check_neural_temporal_dependencies,
    create_chronological_split,
    export_temporal_tensors,
    generate_readiness_summary,
    prepare_temporal_event_table,
    run_smoke_test,
    select_temporal_dataset,
)
from neural_temporal.smoke_test import export_optional_torch_objects


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "data" / "neural_temporal"
DEFAULT_REPORT_DIR = PROJECT_ROOT / "reports" / "neural_temporal_readiness"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _write_distribution_reports(report_dir: Path, class_distribution: dict) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    by_split = class_distribution.get("by_split", {})
    rows = []
    attack_rows = []
    for split, payload in by_split.items():
        rows.append(
            {
                "split": split,
                "normal_count": payload.get("normal_count", 0),
                "attack_count": payload.get("attack_count", 0),
                "positive_ratio": payload.get("positive_ratio", 0.0),
                "negative_ratio": payload.get("negative_ratio", 0.0),
            }
        )
        for attack_type, count in payload.get("attack_type_distribution", {}).items():
            attack_rows.append({"split": split, "attack_type": attack_type, "count": count})
    pd.DataFrame(rows).to_csv(report_dir / "class_distribution_by_split.csv", index=False)
    pd.DataFrame(attack_rows, columns=["split", "attack_type", "count"]).to_csv(
        report_dir / "attack_type_distribution_by_split.csv",
        index=False,
    )
    _write_json(report_dir / "class_distribution.json", class_distribution)


def run_neural_temporal_readiness(
    dataset: str = "auto",
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15,
    output_root: str | Path = DEFAULT_OUTPUT_ROOT,
    report_dir: str | Path = DEFAULT_REPORT_DIR,
    skip_smoke_test: bool = False,
) -> dict[str, object]:
    output_root = Path(output_root)
    report_dir = Path(report_dir)
    dependency_status = check_neural_temporal_dependencies()
    _write_json(report_dir / "dependency_status.json", dependency_status)

    selected = select_temporal_dataset(PROJECT_ROOT, requested=dataset)
    if selected["selected_dataset"] == "unavailable":
        payload = {"skipped": True, "reason": "missing_temporal_dataset", "dataset_selection": selected}
        _write_json(report_dir / "skipped_missing_dataset.json", payload)
        print("selected_dataset=unavailable")
        print("readiness_decision=not_ready")
        return payload

    events = prepare_temporal_event_table(selected["clean_logs_path"], selected["temporal_edges_path"])
    train, validation, test, split_summary = create_chronological_split(
        events,
        train_ratio=train_ratio,
        validation_ratio=validation_ratio,
        test_ratio=test_ratio,
    )
    feature_columns = [
        "time_delta_from_previous_event",
        "source_node_event_count_before",
        "destination_node_event_count_before",
        "edge_type_frequency_before",
        "source_degree_before",
        "destination_degree_before",
        "event_hour_sin",
        "event_hour_cos",
    ]
    leakage = audit_temporal_leakage(train, validation, test, feature_columns, selected["uses_pseudo_metadata"])
    dataset_output_dir = output_root / selected["selected_dataset"]
    export_status = export_temporal_tensors(
        train,
        validation,
        test,
        selected["node_table_path"],
        dataset_output_dir,
        split_summary,
        leakage,
    )
    _write_distribution_reports(report_dir, export_status["class_distribution"])
    torch_status = export_optional_torch_objects(dataset_output_dir, report_dir, dependency_status)
    smoke_result = (
        {"status": "skipped", "reason": "skip_smoke_test_requested"}
        if skip_smoke_test
        else run_smoke_test(dataset_output_dir, report_dir, dependency_status)
    )
    if skip_smoke_test:
        _write_json(report_dir / "smoke_test_result.json", smoke_result)
    readiness = generate_readiness_summary(
        report_dir,
        selected,
        dependency_status,
        split_summary,
        leakage,
        export_status,
        torch_status,
        smoke_result,
    )

    for key, value in [
        ("selected_dataset", selected["selected_dataset"]),
        ("total_events", split_summary["total_events"]),
        ("train_count", split_summary["train_count"]),
        ("validation_count", split_summary["validation_count"]),
        ("test_count", split_summary["test_count"]),
        ("leakage_status", leakage["status"]),
        ("torch_available", dependency_status["torch_available"]),
        ("torch_geometric_available", dependency_status["torch_geometric_available"]),
        ("smoke_test_status", smoke_result["status"]),
        ("readiness_decision", readiness["readiness_decision"]),
    ]:
        print(f"{key}={value}")
    return readiness


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-24A neural temporal graph readiness checks.")
    parser.add_argument("--dataset", choices=["auto", "cicids2017_stratified", "lab"], default="auto")
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--validation-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
    parser.add_argument("--report-dir", default=str(DEFAULT_REPORT_DIR))
    parser.add_argument("--skip-smoke-test", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_neural_temporal_readiness(
        dataset=args.dataset,
        train_ratio=args.train_ratio,
        validation_ratio=args.validation_ratio,
        test_ratio=args.test_ratio,
        output_root=args.output_root,
        report_dir=args.report_dir,
        skip_smoke_test=args.skip_smoke_test,
    )


if __name__ == "__main__":
    main()
