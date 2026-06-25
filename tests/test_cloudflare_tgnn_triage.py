import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_cloudflare_tgnn_triage import run_cloudflare_tgnn_triage


def test_cloudflare_tgnn_triage_creates_required_outputs():
    run_cloudflare_tgnn_triage()
    output_dir = PROJECT_ROOT / "reports" / "tgnn_cloudflare"

    assert (output_dir / "cloudflare_tgnn_summary.json").exists()
    assert (output_dir / "cloudflare_tgnn_triage_output.json").exists()
    assert (output_dir / "cloudflare_tgnn_triage_output.csv").exists()
    assert (output_dir / "tgnn_memory_features.csv").exists()
    assert (output_dir / "top_risky_sources.csv").exists()
    assert (output_dir / "top_risky_paths.csv").exists()
    assert (output_dir / "temporal_bursts.csv").exists()


def test_cloudflare_tgnn_triage_risk_scores_and_explanations_are_valid():
    run_cloudflare_tgnn_triage()
    triage = pd.read_csv(PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_triage_output.csv")

    assert triage["risk_score"].between(0, 100).all()
    assert triage["risk_level"].notna().all()
    assert triage["explanation"].fillna("").str.len().gt(0).all()
    assert triage["explanation"].str.contains("Cloudflare blocked this request").all()
    assert not triage["explanation"].str.lower().str.contains("confirmed attack").any()


def test_cloudflare_tgnn_summary_contains_single_class_limitation_note():
    run_cloudflare_tgnn_triage()
    summary = json.loads((PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_summary.json").read_text(encoding="utf-8"))

    assert summary["total_events"] > 0
    assert summary["total_temporal_edges"] > 0
    assert "single-class blocked-event telemetry" in summary["note"]
    assert "attack_type_distribution" in summary
    assert "risk_level_distribution" in summary


def test_cloudflare_tgnn_triage_does_not_require_classifier_metrics():
    run_cloudflare_tgnn_triage()
    summary = json.loads((PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_summary.json").read_text(encoding="utf-8"))

    assert "accuracy" not in summary
    assert "precision" not in summary
    assert "recall" not in summary
    assert "f1" not in summary
