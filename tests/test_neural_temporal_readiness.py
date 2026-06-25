import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_sprint24a_neural_temporal_readiness as runner
from neural_temporal import (
    audit_temporal_leakage,
    check_neural_temporal_dependencies,
    create_chronological_split,
    export_temporal_tensors,
    prepare_temporal_event_table,
    select_temporal_dataset,
)
from neural_temporal.smoke_test import run_smoke_test


def write_temporal_fixture(root: Path, dataset_name: str = "cicids2017_stratified") -> dict[str, Path]:
    if dataset_name == "cicids2017_stratified":
        clean = root / "data" / "processed" / "cicids2017_stratified_clean_logs.csv"
        graph = root / "data" / "graph" / "cicids2017_stratified"
    else:
        clean = root / "data" / "processed" / "lab_clean_logs.csv"
        graph = root / "data" / "graph" / "lab"
    clean.parent.mkdir(parents=True, exist_ok=True)
    graph.mkdir(parents=True, exist_ok=True)
    clean_df = pd.DataFrame(
        [
            [f"log:{idx:06d}", f"2026-06-12T09:{idx:02d}:00", f"10.0.0.{idx}", "lab_service", "user", "host", "connect", "allowed", "attack" if idx % 2 else "normal", "probe" if idx % 2 else "none"]
            for idx in range(1, 11)
        ],
        columns=["source_log_id", "timestamp", "src_ip", "dst_ip", "user", "host", "event_type", "action", "label", "attack_type"],
    )
    clean_df.to_csv(clean, index=False)
    pd.DataFrame(
        [["ip:10.0.0.1", 0, "IP"], ["event:log:000001", 1, "Event"], ["ip:lab_service", 2, "IP"]],
        columns=["node_id", "node_index", "node_type"],
    )[["node_id", "node_type"]].to_csv(graph / "node_table.csv", index=False)
    edge_rows = []
    temporal_rows = []
    for idx in range(1, 11):
        edge_rows.append([f"ip:10.0.0.{idx}", f"event:log:{idx:06d}", "connect", f"2026-06-12T09:{idx:02d}:00", "attack" if idx % 2 else "normal", "probe" if idx % 2 else "none", f"log:{idx:06d}"])
        temporal_rows.append([f"ip:10.0.0.{idx}", f"event:log:{idx:06d}", "connect", f"2026-06-12T09:{idx:02d}:00", "window_000000", "attack" if idx % 2 else "normal", "probe" if idx % 2 else "none", f"log:{idx:06d}"])
    columns = ["source", "target", "edge_type", "timestamp", "label", "attack_type", "source_log_id"]
    pd.DataFrame(edge_rows, columns=columns).to_csv(graph / "edge_table.csv", index=False)
    pd.DataFrame(temporal_rows, columns=["source", "target", "edge_type", "timestamp", "window_id", "label", "attack_type", "source_log_id"]).to_csv(graph / "temporal_edges.csv", index=False)
    return {"clean": clean, "graph": graph}


def test_dependency_check_returns_structured_fields():
    status = check_neural_temporal_dependencies()

    assert "torch_available" in status
    assert "torch_geometric_available" in status
    assert status["status"] in {"ready", "partial", "unavailable"}


def test_dataset_selector_prefers_cicids2017_stratified(tmp_path):
    write_temporal_fixture(tmp_path, "cicids2017_stratified")
    write_temporal_fixture(tmp_path, "lab")

    selected = select_temporal_dataset(tmp_path)

    assert selected["selected_dataset"] == "cicids2017_stratified"
    assert selected["uses_pseudo_metadata"] is True


def test_chronological_split_preserves_time_order(tmp_path):
    paths = write_temporal_fixture(tmp_path)
    events = prepare_temporal_event_table(paths["clean"], paths["graph"] / "temporal_edges.csv")
    train, validation, test, summary = create_chronological_split(events, 0.6, 0.2, 0.2)

    assert train["timestamp"].max() <= validation["timestamp"].min()
    assert validation["timestamp"].max() <= test["timestamp"].min()
    assert summary["source_log_id_overlap_count"] == 0
    assert summary["chronological_order_valid"] is True


def test_leakage_audit_detects_label_feature_and_pseudo_warning(tmp_path):
    paths = write_temporal_fixture(tmp_path)
    events = prepare_temporal_event_table(paths["clean"], paths["graph"] / "temporal_edges.csv")
    train, validation, test, _ = create_chronological_split(events)

    audit = audit_temporal_leakage(train, validation, test, ["label", "time_delta_from_previous_event"], True)

    assert audit["label_feature_leakage"]["present"] is True
    assert audit["fatal_issue_count"] >= 1
    assert audit["pseudo_metadata_limitations"]


def test_tensor_export_creates_split_files_and_excludes_labels(tmp_path):
    paths = write_temporal_fixture(tmp_path)
    events = prepare_temporal_event_table(paths["clean"], paths["graph"] / "temporal_edges.csv")
    train, validation, test, split_summary = create_chronological_split(events)
    audit = audit_temporal_leakage(train, validation, test, ["time_delta_from_previous_event"], True)
    output_dir = tmp_path / "data" / "neural_temporal" / "fixture"

    export = export_temporal_tensors(train, validation, test, paths["graph"] / "node_table.csv", output_dir, split_summary, audit)
    schema = json.loads((output_dir / "feature_schema.json").read_text(encoding="utf-8"))
    train_events = pd.read_csv(output_dir / "train_events.csv")

    assert (output_dir / "temporal_events.csv").exists()
    assert (output_dir / "validation_events.csv").exists()
    assert (output_dir / "test_events.csv").exists()
    assert schema["label_excluded_from_features"] is True
    assert "label" not in schema["feature_names"]
    assert train_events["source_node_event_count_before"].iloc[0] == 0
    assert export["class_distribution"]["overall"]["total"] == 10


def test_smoke_test_skips_safely_without_torch(tmp_path):
    result = run_smoke_test(tmp_path, tmp_path / "reports", {"torch_available": False})

    assert result["status"] == "skipped"
    assert (tmp_path / "reports" / "smoke_test_result.json").exists()


def test_runner_creates_readiness_summary(tmp_path, monkeypatch):
    write_temporal_fixture(tmp_path, "cicids2017_stratified")
    report_dir = tmp_path / "reports" / "neural_temporal_readiness"
    output_root = tmp_path / "data" / "neural_temporal"
    monkeypatch.setattr(runner, "PROJECT_ROOT", tmp_path)

    summary = runner.run_neural_temporal_readiness(
        output_root=output_root,
        report_dir=report_dir,
        skip_smoke_test=True,
    )

    assert summary["selected_dataset"] == "cicids2017_stratified"
    assert (report_dir / "readiness_summary.json").exists()
    assert (report_dir / "class_distribution_by_split.csv").exists()
    assert (output_root / "cicids2017_stratified" / "train_events.csv").exists()
