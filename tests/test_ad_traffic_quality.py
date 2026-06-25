from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from ad_traffic import build_click_chains, prepare_click_events, score_click_events
from run_sprint40_ad_traffic_quality import build_lab_sample, run


def test_click_quality_schema_and_scoring_are_deterministic() -> None:
    prepared = prepare_click_events(build_lab_sample())
    first = score_click_events(prepared)
    second = score_click_events(prepared)

    pd.testing.assert_series_equal(first["traffic_quality_score"], second["traffic_quality_score"])
    assert not first["automatic_action_performed"].any()
    assert not first["confirmed_invalid_click"].any()


def test_click_quality_scoring_does_not_use_lab_scenario_labels() -> None:
    original = build_lab_sample()
    changed = original.copy()
    changed["lab_scenario"] = "different_untrusted_label"

    original_scores = score_click_events(prepare_click_events(original))["traffic_quality_score"]
    changed_scores = score_click_events(prepare_click_events(changed))["traffic_quality_score"]

    pd.testing.assert_series_equal(original_scores, changed_scores)


def test_temporal_click_chains_capture_repeated_context() -> None:
    scored = score_click_events(prepare_click_events(build_lab_sample()))
    links, chains = build_click_chains(scored)

    assert not links.empty
    assert not chains.empty
    assert set(links["relationship"]) == {"POSSIBLY_RELATED_AD_CLICK"}
    assert chains["event_count"].max() >= 6


def test_runner_writes_shadow_mode_outputs_and_safe_skip(tmp_path: Path) -> None:
    summary = run(output_dir=tmp_path / "reports", project_root=tmp_path)

    assert summary["synthetic_lab_data"] is True
    assert summary["features_use_labels"] is False
    assert summary["automatic_blocking_performed"] is False
    assert (tmp_path / "reports" / "click_quality_events.csv").exists()
    assert (tmp_path / "reports" / "candidate_click_chains.csv").exists()
    assert (tmp_path / "reports" / "cloudflare_ad_attribution_readiness.json").exists()
