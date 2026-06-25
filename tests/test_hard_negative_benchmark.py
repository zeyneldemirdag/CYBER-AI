import argparse
import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from lab_benchmark.entity_reuse_protocol import apply_entity_reuse_protocol
from lab_benchmark.hard_benchmark_exporter import export_hard_negative_benchmark
from lab_benchmark.hard_negative_generator import generate_hard_negative_events
from lab_benchmark.lab_leakage_audit import run_lab_leakage_audit
from run_sprint26_hard_negative_benchmark import run_sprint26


def test_hard_negative_generator_creates_lookalike_pairs():
    events = generate_hard_negative_events("tiny", seed=42)

    assert {"normal", "attack"}.issubset(set(events["label"]))
    assert events["hard_negative_family"].nunique() >= 5
    assert "explanation_for_evaluation_only" in events.columns
    assert events["timestamp"].is_monotonic_increasing


def test_entity_reuse_and_unseen_entity_protocols():
    events = generate_hard_negative_events("tiny", seed=42)
    shared, report = apply_entity_reuse_protocol(events, "shared_entity_chronological")

    assert max(report["normal_suspicious_shared_entity_counts"].values()) > 0
    shared["split"] = ["train"] * (len(shared) - 5) + ["test"] * 5
    unseen, unseen_report = apply_entity_reuse_protocol(shared, "unseen_entity_test")
    unseen["split"] = shared["split"]
    unseen_report = apply_entity_reuse_protocol(unseen, "unseen_entity_test")[1]
    assert unseen_report["expected_difficulty"] == "hardest"


def test_hard_export_excludes_evaluation_metadata_from_features(tmp_path):
    result = export_hard_negative_benchmark("shared_entity_chronological", "tiny", project_root=tmp_path, generate=True)
    schema = json.loads((result["dataset_dir"] / "feature_schema.json").read_text(encoding="utf-8"))

    forbidden = {"scenario_id", "stage_hint_for_evaluation_only", "explanation_for_evaluation_only", "label_binary"}
    assert not forbidden.intersection(schema["feature_names"])
    assert (tmp_path / "data" / "raw" / "hard_negative_benchmark" / "shared_entity_chronological" / "tiny" / "events.csv").exists()
    assert (tmp_path / "data" / "graph" / "hard_negative_benchmark" / "shared_entity_chronological" / "tiny" / "temporal_edges.csv").exists()
    assert result["report"]["leakage_status"] in {"pass", "pass_with_warnings"}


def test_leakage_audit_fails_if_stage_hint_feature_used(tmp_path):
    result = export_hard_negative_benchmark("shared_entity_chronological", "tiny", project_root=tmp_path, generate=True)
    temporal = pd.read_csv(result["dataset_dir"] / "temporal_events.csv")
    audit = run_lab_leakage_audit(temporal, ["stage_hint_for_evaluation_only"], {"scenario_id_overlap_count": 0}, tmp_path / "audit")

    assert audit["status"] == "fail"


def test_quick_runner_creates_overall_summary_and_reports(tmp_path):
    args = argparse.Namespace(
        protocols="shared_entity_chronological,unseen_entity_test",
        scale="tiny",
        generate=True,
        models="mlp,static_embedding,temporal_memory",
        seeds="42",
        epochs=2,
        patience=1,
        quick=True,
        max_runtime_minutes=None,
        max_train_events=None,
        max_validation_events=None,
        max_test_events=None,
        device="cpu",
        output_dir=str(tmp_path / "reports" / "hard_negative_benchmark"),
    )
    summary = run_sprint26(args)
    output_dir = Path(args.output_dir)

    assert summary["protocols_evaluated"]
    assert (output_dir / "overall_sprint26_summary.json").exists()
    assert (output_dir / "lab_vs_hard_negative_comparison.md").exists()
    assert (output_dir / "shared_entity_chronological" / "tiny" / "diagnostics" / "benign_lookalike_false_positive_report.csv").exists()
    assert (output_dir / "unseen_entity_test" / "tiny" / "diagnostics" / "suspicious_lookalike_recall_report.csv").exists()
