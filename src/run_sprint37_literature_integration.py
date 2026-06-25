from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_COLUMNS = [
    "ref_id",
    "title",
    "authors",
    "year",
    "venue",
    "doi",
    "official_url",
    "open_pdf_status",
    "open_pdf_url",
    "topic_tags",
    "project_section",
    "supported_claim",
    "short_summary",
    "reviewed_status",
    "relevance_level",
    "verification_notes",
    "bibtex_key",
]


def run_sprint37(project_root: str | Path = PROJECT_ROOT) -> dict[str, object]:
    root = Path(project_root)
    references_dir = root / "references"
    report_dir = root / "reports" / "literature_integration"
    references_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    input_paths = _collect_reports(root, references_dir)
    existing_records = _read_existing_references(references_dir / "manual_references.csv")
    existing_bibtex = _read_text(references_dir / "manual_references.bib")

    parsed_records: list[dict[str, str]] = []
    parsed_bibtex: list[str] = []
    warnings: list[dict[str, str]] = []
    k1_k27_records: list[dict[str, str]] = []
    k1_k27_warnings: list[dict[str, str]] = []

    for input_path in input_paths:
        text = input_path.read_text(encoding="utf-8", errors="replace")
        report_records, report_bibtex, report_warnings = _parse_deep_research(text)
        parsed_records.extend(report_records)
        parsed_bibtex.extend(report_bibtex)
        warnings.extend(report_warnings)
        if input_path.name == "deep-research-report-k1-k27.md":
            k1_k27_records = [record for record in report_records if 1 <= _ref_number(record["ref_id"]) <= 27]
            k1_k27_warnings.extend(report_warnings)

    k1_k27_path = references_dir / "deep-research-report-k1-k27.md"
    if not k1_k27_path.exists():
        k1_k27_warnings.append(
            _warning(
                "K1-K27",
                "warning",
                "k1_k27_report_missing",
                "references/deep-research-report-k1-k27.md was not found; K1-K27 citations were not fabricated.",
            )
        )

    records = _merge_records(existing_records, parsed_records)
    bibtex_entries = _merge_bibtex_entries(existing_bibtex, parsed_bibtex)

    _write_csv(references_dir / "manual_references.csv", records, REFERENCE_COLUMNS)
    (references_dir / "manual_references.bib").write_text(
        "\n\n".join(bibtex_entries) + ("\n" if bibtex_entries else ""),
        encoding="utf-8",
    )
    _write_csv(report_dir / "full_reference_inventory_after_merge.csv", records, REFERENCE_COLUMNS)

    coverage = _coverage(root, records)
    warnings.extend(_missing_k_warnings(records, range(1, 40)))
    k1_k27_warnings.extend(_missing_k_warnings(records, range(1, 28)))

    _write_csv(
        report_dir / "deep_research_ingestion_warnings.csv",
        warnings,
        ["ref_id", "severity", "warning", "details"],
    )
    _write_csv(
        report_dir / "k1_k27_ingestion_warnings.csv",
        k1_k27_warnings,
        ["ref_id", "severity", "warning", "details"],
    )

    k1_k27_summary = {
        "input_report": "references/deep-research-report-k1-k27.md",
        "status": "parsed" if k1_k27_path.exists() else "missing_input",
        "records_parsed": len(k1_k27_records),
        "found_ref_ids": [record["ref_id"] for record in k1_k27_records],
        "missing_ref_ids": [
            f"K{i}" for i in range(1, 28) if f"K{i}" not in {record["ref_id"] for record in records}
        ],
        "manual_verification_required_ref_ids": [
            ref_id for ref_id in ["K3", "K24"] if ref_id in {record["ref_id"] for record in records}
        ],
        "warning_count": len(k1_k27_warnings),
        "human_verification_required": True,
        "caution": "K1-K27 literature recovery sources require final human verification before academic submission; missing entries were not fabricated.",
    }
    (report_dir / "k1_k27_ingestion_summary.json").write_text(
        json.dumps(k1_k27_summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    summary = {
        "deep_research_reports": [str(input_path.relative_to(root)) for input_path in input_paths],
        "records_parsed": len(records),
        "bibtex_entries_extracted": len(bibtex_entries),
        "expected_ref_range": "K1-K39",
        "found_ref_ids": [record["ref_id"] for record in records],
        "missing_ref_ids": [
            f"K{i}" for i in range(1, 40) if f"K{i}" not in {record["ref_id"] for record in records}
        ],
        "citation_coverage": coverage,
        "warning_count": len(warnings),
        "human_verification_required": True,
        "caution": "Deep Research report is treated as a draft source list. All sources require final human verification before academic submission.",
    }
    (report_dir / "deep_research_ingestion_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (report_dir / "literature_integration_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return summary


def _collect_reports(root: Path, references_dir: Path) -> list[Path]:
    root_report = root / "deep-research-report.md"
    reference_report = references_dir / "deep-research-report.md"
    if root_report.exists():
        shutil.copy2(root_report, reference_report)

    k1_k27_root = root / "deep-research-report-k1-k27.md"
    k1_k27_reference = references_dir / "deep-research-report-k1-k27.md"
    if k1_k27_root.exists():
        shutil.copy2(k1_k27_root, k1_k27_reference)

    paths = [path for path in [k1_k27_reference, reference_report] if path.exists()]
    if not paths:
        raise FileNotFoundError("No Deep Research markdown report was found in project root or references/.")
    return paths


def _parse_deep_research(text: str) -> tuple[list[dict[str, str]], list[str], list[dict[str, str]]]:
    records: list[dict[str, str]] = []
    bibtex_entries: list[str] = []
    warnings: list[dict[str, str]] = []
    for ref_id, title, body in _iter_k_entries(text):
        bibtex = _extract_bibtex(body)
        bibtex_key = _bibtex_key(bibtex)
        if bibtex:
            bibtex_entries.append(bibtex)
        record = {
            "ref_id": ref_id,
            "title": _clean(title),
            "authors": _line_field(body, ["Authors", "Yazarlar"])
            or _field(body, r"(?:Authors|Yazarlar):\s*(.*?)\.\s*(?:Year/Venue|Yil/Venue|Yıl/Venue):"),
            "year": _year(body),
            "venue": _venue(body),
            "doi": _doi(body, bibtex),
            "official_url": _official_url(body, bibtex),
            "open_pdf_status": _open_pdf_status(body),
            "open_pdf_url": _open_pdf_url(body, bibtex),
            "topic_tags": _line_field(body, ["Topic tags"]) or _topic_tags(title, body),
            "project_section": _line_field(body, ["Supports project section"])
            or _field(body, r"Proje b[Ãöo]l[Ãüu]m[Ãüu]:\s*\*\*(.*?)\*\*"),
            "supported_claim": _line_field(body, ["Supported claim"]) or _field(body, r"Claim:\s*\*\*(.*?)\*\*"),
            "short_summary": _line_field(body, ["Short summary"])
            or _field(body, r"K[Äıi]sa [Ãöo]zet:\s*(.*?)\.\s*Proje b"),
            "reviewed_status": "skimmed",
            "relevance_level": "medium",
            "verification_notes": _verification_notes(body),
            "bibtex_key": bibtex_key,
        }
        if ref_id in {"K3", "K24"}:
            record["verification_notes"] = f"{record['verification_notes']} manual_verification_required=True."
        record = {key: (_clean(value) if value else "unknown") for key, value in record.items()}
        if not bibtex:
            warnings.append(
                _warning(ref_id, "warning", "bibtex_missing", "No BibTeX entry was extracted; BibTeX was not fabricated.")
            )
        if record["doi"] == "unknown":
            warnings.append(_warning(ref_id, "info", "doi_missing", "DOI was not extracted; field left as unknown."))
        if _has_uncertainty(body):
            warnings.append(
                _warning(
                    ref_id,
                    "warning",
                    "open_pdf_or_source_not_verified",
                    "The source report contains an access, PDF, or manual-verification uncertainty note.",
                )
            )
        records.append(record)
    return records, bibtex_entries, warnings


def _iter_k_entries(text: str) -> list[tuple[str, str, str]]:
    heading_pattern = re.compile(
        r"(?:^|\n)(?:#{1,6}\s*)?\*\*(K\d+)\s+[-–—â€“â€”]\s+([^*\n]+?)\*\*"
        r"|(?:^|\n)#{1,6}\s+(K\d+)\s+[-–—â€“â€”]\s+([^\n]+)",
        flags=re.S,
    )
    matches = list(heading_pattern.finditer(text))
    entries: list[tuple[str, str, str]] = []
    for index, match in enumerate(matches):
        ref_id = match.group(1) or match.group(3)
        title = match.group(2) or match.group(4) or "unknown"
        body_start = match.end()
        body_end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[body_start:body_end]
        body = re.split(r"\n---\s*\n# CSV|\n# CSV|\n## Yaz", body, maxsplit=1)[0]
        entries.append((ref_id, title.strip(), body))
    return entries


def _field(text: str, pattern: str) -> str:
    match = re.search(pattern, text, flags=re.S | re.I)
    return match.group(1).strip() if match else "unknown"


def _line_field(text: str, labels: list[str]) -> str:
    terminators = [
        "Authors",
        "Yazarlar",
        "Year/Venue",
        "Yil/Venue",
        "Yıl/Venue",
        "DOI or official URL",
        "DOI/resmi sayfa",
        "DOI/official page",
        "Open PDF status",
        "Open PDF URL if officially available",
        "Açık PDF",
        "Kısa özet",
        "Short summary",
        "Supports project section",
        "Proje bölümü",
        "Supported claim",
        "Claim",
        "Topic tags",
        "Manual verification",
        "BibTeX",
    ]
    for label in labels:
        match = re.search(rf"^\s*{re.escape(label)}:\s*(.*?)\s*$", text, flags=re.M | re.I)
        if match:
            value = match.group(1).strip().rstrip()
            stop_labels = [item for item in terminators if item.lower() != label.lower()]
            split_pattern = r"\s+(?:" + "|".join(re.escape(item) for item in stop_labels) + r"):\s*"
            return re.split(split_pattern, value, maxsplit=1, flags=re.I)[0].strip()
    return ""


def _year(text: str) -> str:
    field = _line_field(text, ["Year/Venue", "Yil/Venue", "Yıl/Venue"])
    if not field:
        field = _field(text, r"(?:Year/Venue|Yil/Venue|Yıl/Venue):\s*(.*?)\.\s*(?:DOI/resmi|DOI/official|DOI)")
    match = re.search(r"(19|20)\d{2}", field)
    return match.group(0) if match else "unknown"


def _venue(text: str) -> str:
    field = _line_field(text, ["Year/Venue", "Yil/Venue", "Yıl/Venue"])
    if not field:
        field = _field(text, r"(?:Year/Venue|Yil/Venue|Yıl/Venue):\s*(.*?)\.\s*(?:DOI/resmi|DOI/official|DOI)")
    if field == "unknown":
        return "unknown"
    return re.sub(r"^\s*(19|20)\d{2}\s*,?\s*", "", field).strip() or "unknown"


def _doi(text: str, bibtex: str) -> str:
    doi_text = _line_field(text, ["DOI or official URL", "DOI/resmi sayfa", "DOI/official page", "DOI"])
    if not doi_text:
        doi_text = _field(text, r"(?:DOI/resmi sayfa|DOI/official page|DOI):\s*(.*?)\.\s*(?:A[Ãçc][Äıi]k PDF|Open PDF)")
    match = re.search(r"10\.\d{4,9}/[^\s`;.,}]+", doi_text + " " + bibtex)
    return match.group(0) if match else ""


def _official_url(text: str, bibtex: str) -> str:
    urls = re.findall(r"https?://[^)\s}]+", text + " " + bibtex)
    if urls:
        return urls[0]
    official = _line_field(text, ["DOI or official URL", "DOI/resmi sayfa", "DOI/official page"])
    return official if official else "unknown"


def _open_pdf_status(text: str) -> str:
    status = _line_field(text, ["Open PDF status", "Açık PDF"])
    if not status:
        status = _field(text, r"(?:A[Ãçc][Äıi]k PDF|Open PDF):\s*(.*?)\.\s*(?:K[Äıi]sa [Ãöo]zet|Short summary)")
    return status if status != "unknown" else "unknown"


def _open_pdf_url(text: str, bibtex: str) -> str:
    explicit = _line_field(text, ["Open PDF URL if officially available", "Open PDF URL"])
    if explicit and explicit.lower() != "unknown":
        return explicit
    urls = re.findall(r"https?://[^)\s}]+", text + " " + bibtex)
    for url in urls:
        lower = url.lower()
        if lower.endswith(".pdf") or "arxiv.org" in lower or "pdf" in lower:
            return url
    return "unknown"


def _extract_bibtex(text: str) -> str:
    match = re.search(r"BibTeX:\s*`(@\w+\{.*?\})`", text, flags=re.S)
    if not match:
        match = re.search(r"BibTeX:\s*```(?:bibtex|bib)?\s*(@\w+\{.*?\})\s*```", text, flags=re.S | re.I)
    return match.group(1).strip() if match else ""


def _bibtex_key(bibtex: str) -> str:
    match = re.match(r"@\w+\{([^,]+),", bibtex)
    return match.group(1) if match else "unknown"


def _topic_tags(title: str, body: str) -> str:
    joined = f"{title} {body}".lower()
    tags = []
    for tag, needles in {
        "log_anomaly": ["deeplog", "logbert", "log anomaly", "software logs"],
        "gnn_tgnn": ["graph neural", "gnn", "tgnn", "temporal graph", "tgat", "tgn"],
        "intrusion_detection": ["intrusion", "ids", "cicids", "network attack"],
        "uncertainty_calibration": ["calibration", "uncertainty", "ensembles", "abstain", "selectivenet", "gamblers"],
        "privacy_anonymization": ["privacy", "anonymization", "anonymized", "prefix-preserving", "sensitive"],
        "analyst_support": ["decision router", "analyst", "confidence", "abstention"],
    }.items():
        if any(needle in joined for needle in needles):
            tags.append(tag)
    return ";".join(tags) if tags else "unknown"


def _verification_notes(text: str) -> str:
    notes = ["Deep Research draft source; final human verification required before academic submission."]
    lowered = text.lower()
    if _has_uncertainty(text):
        notes.append("Open PDF/source access or citation details were not fully verified in the source report.")
    if "arxiv" in lowered:
        notes.append("May be preprint; verify publication status and venue before final citation.")
    return " ".join(notes)


def _has_uncertainty(text: str) -> bool:
    lowered = text.lower()
    return any(
        needle in lowered
        for needle in [
            "teyit etmedim",
            "doğrulamad",
            "dogrulamad",
            "net olarak",
            "open pdf not verified",
            "manual verification",
            "manual_verification",
            "manual verification: required",
            "uncertain",
        ]
    )


def _coverage(root: Path, records: list[dict[str, str]]) -> dict[str, object]:
    placeholder_path = root / "docs" / "citation_placeholder_matrix.md"
    placeholder_text = placeholder_path.read_text(encoding="utf-8", errors="ignore") if placeholder_path.exists() else ""
    placeholders = re.findall(r"\[CITATION_NEEDED:[^\]]+\]", placeholder_text)
    topic_text = " ".join(record["topic_tags"] + " " + record["title"] for record in records).lower()
    covered = []
    for placeholder in placeholders:
        lower = placeholder.lower()
        if any(token in topic_text for token in _tokens(lower)):
            covered.append(placeholder)
    return {
        "placeholder_count_before": len(placeholders),
        "matched_placeholder_count": len(set(covered)),
        "missing_placeholder_count_after_manual_refs": max(0, len(placeholders) - len(set(covered))),
        "matched_placeholders": sorted(set(covered)),
    }


def _tokens(text: str) -> list[str]:
    keywords = ["log", "uncertainty", "calibration", "privacy", "anonymized", "graph", "temporal", "soc", "analyst"]
    return [item for item in keywords if item in text]


def _missing_k_warnings(records: list[dict[str, str]], ref_range: range) -> list[dict[str, str]]:
    found = {record["ref_id"] for record in records}
    return [
        _warning(f"K{i}", "warning", "missing_reference_entry", "K entry was not present in the available markdown; not fabricated.")
        for i in ref_range
        if f"K{i}" not in found
    ]


def _warning(ref_id: str, severity: str, warning: str, details: str) -> dict[str, str]:
    return {"ref_id": ref_id, "severity": severity, "warning": warning, "details": details}


def _clean(value: str) -> str:
    value = re.sub(r"\s+", " ", str(value)).strip()
    value = value.strip("` ")
    return value or "unknown"


def _write_csv(path: Path, rows: list[dict[str, str]], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "unknown") for column in columns})


def _read_existing_references(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return [
            {column: row.get(column, "unknown") or "unknown" for column in REFERENCE_COLUMNS}
            for row in csv.DictReader(handle)
        ]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def _merge_records(existing_records: list[dict[str, str]], parsed_records: list[dict[str, str]]) -> list[dict[str, str]]:
    merged: dict[str, dict[str, str]] = {}
    for record in existing_records + parsed_records:
        ref_id = record.get("ref_id", "unknown")
        if not ref_id or ref_id == "unknown":
            continue
        merged[ref_id] = {column: record.get(column, "unknown") or "unknown" for column in REFERENCE_COLUMNS}
    return [merged[ref_id] for ref_id in sorted(merged, key=lambda item: (_ref_number(item), item))]


def _merge_bibtex_entries(existing_bibtex: str, parsed_entries: list[str]) -> list[str]:
    entries: dict[str, str] = {}
    for entry in _split_bibtex_entries(existing_bibtex):
        key = _bibtex_key(entry)
        if key != "unknown":
            entries[key] = entry.strip()
    for entry in parsed_entries:
        key = _bibtex_key(entry)
        if key != "unknown":
            entries[key] = entry.strip()
    return [entries[key] for key in sorted(entries)]


def _split_bibtex_entries(text: str) -> list[str]:
    starts = [match.start() for match in re.finditer(r"@\w+\{", text)]
    entries = []
    for index, start in enumerate(starts):
        end = starts[index + 1] if index + 1 < len(starts) else len(text)
        entry = text[start:end].strip()
        if entry:
            entries.append(entry)
    return entries


def _ref_number(ref_id: str) -> int:
    match = re.search(r"\d+", ref_id or "")
    return int(match.group(0)) if match else 10_000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest Deep Research markdown references for Sprint-37.")
    return parser.parse_args()


def main() -> None:
    _ = parse_args()
    summary = run_sprint37(PROJECT_ROOT)
    for key in ["records_parsed", "bibtex_entries_extracted", "warning_count"]:
        print(f"{key}={summary.get(key)}")
    print(f"missing_ref_ids={summary.get('missing_ref_ids')}")
    print(f"human_verification_required={summary.get('human_verification_required')}")


if __name__ == "__main__":
    main()
