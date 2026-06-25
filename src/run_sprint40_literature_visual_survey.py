from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from literature_corpus.analyze_figures_tables_metrics import build_atlases
from literature_corpus.build_visual_method_atlas import build_reports
from literature_corpus.extract_pdf_visuals import extract_downloaded_pdfs
from literature_corpus.fetch_open_access_sources import build_source_inventory


def run_sprint40(project_root: str | Path = PROJECT_ROOT) -> dict[str, object]:
    root = Path(project_root)
    _ensure_structure(root / "literature_corpus")
    records = build_source_inventory(root, target_max=70, download_limit=20)
    extraction = extract_downloaded_pdfs(root)
    atlas_counts = build_atlases(root)
    downloaded = [record for record in records if record.pdf_status == "downloaded_open_access"]
    recent = [record for record in records if record.is_2022_or_later == "True"]
    foundational = [record for record in records if record.is_foundational_pre2022 == "True"]
    summary = {
        "sources_total": len(records),
        "sources_2022_or_later": len(recent),
        "foundational_pre2022": len(foundational),
        "open_pdfs_downloaded": len(downloaded),
        "legal_download_policy": "official_open_access_only",
        "illegal_sources_used": False,
        "figure_rows": atlas_counts["figure_rows"],
        "table_rows": atlas_counts["table_rows"],
        "metric_rows": atlas_counts["metric_rows"],
        "extracted_sources": len([item for item in extraction.values() if item["extraction_status"] == "text_extracted"]),
        "prohibited_claims_added": False,
    }
    build_reports(root, summary)
    print(f"sources_total={summary['sources_total']}")
    print(f"sources_2022_or_later={summary['sources_2022_or_later']}")
    print(f"open_pdfs_downloaded={summary['open_pdfs_downloaded']}")
    print(f"figure_rows={summary['figure_rows']}")
    print(f"table_rows={summary['table_rows']}")
    print(f"metric_rows={summary['metric_rows']}")
    return summary


def _ensure_structure(corpus: Path) -> None:
    folders = [
        corpus / "metadata",
        corpus / "pdfs" / "open_access",
        corpus / "pdfs" / "unavailable",
        corpus / "extracted" / "figures",
        corpus / "extracted" / "tables",
        corpus / "extracted" / "captions",
        corpus / "extracted" / "methods",
        corpus / "extracted" / "metrics",
        corpus / "reports",
    ]
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    run_sprint40(PROJECT_ROOT)
