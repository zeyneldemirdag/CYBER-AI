from __future__ import annotations

import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CORPUS = PROJECT_ROOT / "literature_corpus"


def test_literature_corpus_inventory_meets_sprint40_targets() -> None:
    inventory_path = CORPUS / "metadata" / "source_inventory.csv"
    rows = list(csv.DictReader(inventory_path.open(encoding="utf-8")))
    recent = [row for row in rows if row["is_2022_or_later"] == "True"]
    downloaded = [row for row in rows if row["pdf_status"] == "downloaded_open_access"]

    assert 40 <= len(rows) <= 70
    assert len(recent) >= 25
    assert len(downloaded) >= 15
    assert all("sci-hub" not in row["open_pdf_url"].lower() for row in rows)
    assert all("researchgate" not in row["open_pdf_url"].lower() for row in rows)


def test_open_access_downloads_are_official_or_marked_unavailable() -> None:
    rows = list(csv.DictReader((CORPUS / "metadata" / "source_inventory.csv").open(encoding="utf-8")))
    for row in rows:
        if row["pdf_status"] == "downloaded_open_access":
            assert row["open_pdf_url"].startswith("https://arxiv.org/pdf/")
            assert (PROJECT_ROOT / row["download_path"]).exists()
        if row["source_id"] in {"K3", "K24"}:
            assert row["manual_verification_required"] == "True"


def test_visual_table_metric_atlases_and_reports_exist() -> None:
    expected = [
        CORPUS / "metadata" / "figure_table_metric_atlas.csv",
        CORPUS / "metadata" / "table_atlas.csv",
        CORPUS / "metadata" / "metric_atlas.csv",
        CORPUS / "reports" / "literature_visual_survey.md",
        CORPUS / "reports" / "figure_taxonomy.md",
        CORPUS / "reports" / "table_taxonomy.md",
        CORPUS / "reports" / "metric_taxonomy.md",
        CORPUS / "reports" / "manuscript_design_recommendations.md",
        CORPUS / "reports" / "manual_verification_queue.csv",
        CORPUS / "reports" / "source_download_summary.json",
    ]
    for path in expected:
        assert path.exists()
        assert path.stat().st_size > 0


def test_literature_visual_survey_preserves_non_claim_language() -> None:
    report = (CORPUS / "reports" / "literature_visual_survey.md").read_text(encoding="utf-8").lower()
    summary = json.loads((CORPUS / "reports" / "source_download_summary.json").read_text(encoding="utf-8"))

    assert summary["illegal_sources_used"] is False
    assert summary["prohibited_claims_added"] is False
    assert "production readiness" in report
    assert "confirmed compromise" in report
    assert "siem/soar replacement" in report
    assert "real pilot validation is still required" in report
