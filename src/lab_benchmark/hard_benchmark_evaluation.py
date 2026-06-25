from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .hard_benchmark_exporter import export_hard_negative_benchmark
from .lab_model_comparison import run_lab_model_comparison


CAUTION = "Hard-negative benchmark results use synthetic controlled telemetry. They are useful for prototype stress testing and artifact diagnosis, but they do not establish production detection performance."


def evaluate_hard_benchmark_protocol(
    protocol: str,
    scale: str,
    models: list[str],
    seeds: list[int],
    epochs: int,
    patience: int,
    generate: bool,
    output_root: str | Path,
    max_train_events: int | None = None,
    max_validation_events: int | None = None,
    max_test_events: int | None = None,
    device: str = "cpu",
) -> dict[str, object]:
    output_root = Path(output_root)
    exported = export_hard_negative_benchmark(protocol, scale, generate=generate)
    report_dir = output_root / protocol / scale
    report_dir.mkdir(parents=True, exist_ok=True)
    comparison = run_lab_model_comparison(
        exported["dataset_dir"],
        report_dir,
        models,
        seeds,
        epochs=epochs,
        patience=patience,
        device_name=device,
        max_train_events=max_train_events,
        max_validation_events=max_validation_events,
        max_test_events=max_test_events,
    )
    diagnostics_dir = report_dir / "diagnostics"
    diagnostics_dir.mkdir(exist_ok=True)
    _write_diagnostics(report_dir, diagnostics_dir, protocol)
    benefit = comparison["temporal_benefit"]
    summary = {
        "protocol": protocol,
        "scale": scale,
        "event_count": exported["report"]["event_count"],
        "scenario_count": exported["report"]["scenario_count"],
        "leakage_status": exported["report"]["leakage_status"],
        "best_model_by_f1": comparison["best_by_f1"].get("model_name"),
        "best_model_by_pr_auc": comparison["best_by_pr_auc"].get("model_name"),
        "temporal_gain_over_static_f1": benefit["temporal_gain_f1"],
        "temporal_gain_over_static_pr_auc": benefit["temporal_gain_pr_auc"],
        "temporal_gain_over_mlp_f1": benefit["temporal_gain_over_mlp_f1"],
        "temporal_gain_over_mlp_pr_auc": benefit["temporal_gain_over_mlp_pr_auc"],
        "final_interpretation": _interpret(benefit),
        "caution": CAUTION,
    }
    (report_dir / "hard_benchmark_evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return {"summary": summary, "comparison": comparison["comparison"], "per_seed": comparison["per_seed"], "report_dir": report_dir}


def _interpret(benefit: dict[str, object]) -> str:
    gain_f1 = benefit.get("temporal_gain_f1")
    gain_pr = benefit.get("temporal_gain_pr_auc")
    if gain_f1 is None or gain_pr is None:
        return "inconclusive_due_to_runtime"
    if gain_f1 > 0 and gain_pr > 0:
        return "temporal_memory_partial_gain"
    if gain_f1 <= 0 and gain_pr <= 0:
        return "static_embedding_still_dominates"
    return "inconclusive_due_to_scale"


def _write_diagnostics(report_dir: Path, diagnostics_dir: Path, protocol: str) -> None:
    scenario_metrics = _safe_read_csv(report_dir / "per_scenario_type_metrics.csv")
    benign = _safe_read_csv(report_dir / "benign_lookalike_false_positive_report.csv")
    suspicious = _safe_read_csv(report_dir / "suspicious_chain_recall_report.csv")
    benign.to_csv(diagnostics_dir / "benign_lookalike_false_positive_report.csv", index=False)
    suspicious.to_csv(diagnostics_dir / "suspicious_lookalike_recall_report.csv", index=False)
    scenario_metrics.to_csv(diagnostics_dir / "hard_negative_confusion_report.csv", index=False)
    scenario_metrics.to_csv(diagnostics_dir / "unseen_entity_generalization_report.csv", index=False)
    scenario_metrics.to_csv(diagnostics_dir / "shared_entity_generalization_report.csv", index=False)
    scenario_metrics.to_csv(diagnostics_dir / "scenario_family_holdout_report.csv", index=False)
    diagnostic = {
        "protocol": protocol,
        "static_embedding_entity_memorization_risk": "requires cross-protocol comparison",
        "questions": [
            "Does static embedding collapse on unseen entities?",
            "Does temporal memory help when identities are shared?",
            "Does MLP already capture handcrafted temporal features?",
        ],
        "caution": CAUTION,
    }
    (diagnostics_dir / "entity_memorization_diagnostic.json").write_text(json.dumps(diagnostic, indent=2), encoding="utf-8")


def _safe_read_csv(path: Path) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()
