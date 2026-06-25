from __future__ import annotations

import csv
import json
import re
from pathlib import Path


def extract_downloaded_pdfs(project_root: str | Path) -> dict[str, dict[str, object]]:
    root = Path(project_root)
    corpus = root / "literature_corpus"
    captions_dir = corpus / "extracted" / "captions"
    figures_dir = corpus / "extracted" / "figures"
    tables_dir = corpus / "extracted" / "tables"
    methods_dir = corpus / "extracted" / "methods"
    metrics_dir = corpus / "extracted" / "metrics"
    for path in [captions_dir, figures_dir, tables_dir, methods_dir, metrics_dir]:
        path.mkdir(parents=True, exist_ok=True)

    inventory = list(csv.DictReader((corpus / "metadata" / "source_inventory.csv").open(encoding="utf-8")))
    extraction: dict[str, dict[str, object]] = {}
    for row in inventory:
        source_id = row["source_id"]
        download_path = row.get("download_path", "")
        if not download_path:
            extraction[source_id] = {"extraction_status": "not_downloaded", "page_count": 0, "figure_caption_count": 0, "table_caption_count": 0}
            continue
        pdf_path = root / download_path
        text, page_count, status = _extract_text(pdf_path)
        figure_captions = _captions(text, r"(Figure|Fig\.)\s+\d+[^.\n]*(?:\.|:)[^\n]{0,500}")
        table_captions = _captions(text, r"Table\s+\d+[^.\n]*(?:\.|:)[^\n]{0,500}")
        (captions_dir / f"{source_id}_captions.txt").write_text(
            "\n".join(figure_captions + table_captions) or "No captions extracted.",
            encoding="utf-8",
        )
        (methods_dir / f"{source_id}_methods.txt").write_text(_section_excerpt(text, "method"), encoding="utf-8")
        (metrics_dir / f"{source_id}_metrics.txt").write_text(_metric_excerpt(text), encoding="utf-8")
        (figures_dir / source_id).mkdir(parents=True, exist_ok=True)
        extraction[source_id] = {
            "extraction_status": status,
            "page_count": page_count,
            "figure_caption_count": len(figure_captions),
            "table_caption_count": len(table_captions),
        }
    (corpus / "reports" / "source_extraction_status.json").parent.mkdir(parents=True, exist_ok=True)
    (corpus / "reports" / "source_extraction_status.json").write_text(
        json.dumps(extraction, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return extraction


def _extract_text(pdf_path: Path) -> tuple[str, int, str]:
    try:
        from pypdf import PdfReader
    except Exception:
        return "", 0, "failed_missing_pypdf"
    try:
        reader = PdfReader(str(pdf_path))
        pages = []
        for page in reader.pages[:30]:
            pages.append(page.extract_text() or "")
        return "\n".join(pages), len(reader.pages), "text_extracted"
    except Exception:
        return "", 0, "failed_text_extraction"


def _captions(text: str, pattern: str) -> list[str]:
    found = [re.sub(r"\s+", " ", match.group(0)).strip() for match in re.finditer(pattern, text, flags=re.I)]
    deduped = []
    for item in found:
        if item not in deduped:
            deduped.append(item)
    return deduped[:20]


def _section_excerpt(text: str, needle: str) -> str:
    match = re.search(rf"(.{{0,800}}{needle}.{{0,2500}})", text, flags=re.I | re.S)
    return re.sub(r"\s+", " ", match.group(1)).strip() if match else "Method section excerpt not extracted."


def _metric_excerpt(text: str) -> str:
    keywords = ["F1", "precision", "recall", "AUC", "AUROC", "AUPRC", "accuracy", "false positive", "calibration", "abstention"]
    snippets = []
    for keyword in keywords:
        match = re.search(rf"(.{{0,200}}{re.escape(keyword)}.{{0,300}})", text, flags=re.I | re.S)
        if match:
            snippets.append(re.sub(r"\s+", " ", match.group(1)).strip())
    return "\n".join(snippets[:12]) or "No metric excerpt extracted."
