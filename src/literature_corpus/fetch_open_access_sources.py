from __future__ import annotations

import csv
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from pathlib import Path

from literature_corpus.source_search_plan import SEARCH_TOPICS


ARXIV_API = "https://export.arxiv.org/api/query"


@dataclass
class SourceRecord:
    source_id: str
    title: str
    authors: str
    year: str
    venue: str
    doi: str
    official_url: str
    open_pdf_url: str
    pdf_status: str
    download_path: str
    topic_group: str
    is_2022_or_later: str
    is_foundational_pre2022: str
    source_quality: str
    manual_verification_required: str
    notes: str


def build_source_inventory(project_root: str | Path, target_max: int = 70, download_limit: int = 20) -> list[SourceRecord]:
    root = Path(project_root)
    corpus = root / "literature_corpus"
    metadata_dir = corpus / "metadata"
    pdf_dir = corpus / "pdfs" / "open_access"
    unavailable_dir = corpus / "pdfs" / "unavailable"
    for path in [metadata_dir, pdf_dir, unavailable_dir]:
        path.mkdir(parents=True, exist_ok=True)

    records = _load_existing_references(root / "references" / "manual_references.csv")
    seen = {_norm_title(record.title) for record in records}

    for topic_group, query in SEARCH_TOPICS:
        if len(records) >= target_max:
            break
        for record in _query_arxiv(topic_group, query, max_results=4):
            if len(records) >= target_max:
                break
            key = _norm_title(record.title)
            if key and key not in seen:
                records.append(record)
                seen.add(key)
        time.sleep(0.4)

    download_count = 0
    for record in records:
        if download_count >= download_limit:
            if record.pdf_status == "open_access_not_downloaded":
                record.pdf_status = "not_downloaded_limit_reached"
            continue
        if record.open_pdf_url.startswith("https://arxiv.org/pdf/"):
            filename = f"{record.source_id}.pdf"
            output = pdf_dir / filename
            if _download_pdf(record.open_pdf_url, output):
                record.pdf_status = "downloaded_open_access"
                record.download_path = str(output.relative_to(root))
                download_count += 1
            else:
                record.pdf_status = "download_failed"
                record.download_path = ""
        elif record.pdf_status == "open_access_not_downloaded":
            record.pdf_status = "not_downloaded_paywall_or_unverified"

    _write_inventory(metadata_dir / "source_inventory.csv", records)
    _write_bibtex(metadata_dir / "source_inventory.bib", records)
    return records


def _load_existing_references(path: Path) -> list[SourceRecord]:
    records: list[SourceRecord] = []
    if not path.exists():
        return records
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            ref_id = row.get("ref_id", "unknown")
            year = row.get("year", "unknown")
            official = row.get("official_url", "unknown")
            arxiv_id = _extract_arxiv_id(" ".join([official, row.get("open_pdf_url", ""), row.get("venue", "")]))
            open_pdf_url = f"https://arxiv.org/pdf/{arxiv_id}" if arxiv_id else row.get("open_pdf_url", "unknown")
            is_recent = _is_recent(year)
            manual = "True" if "manual_verification_required=True" in row.get("verification_notes", "") else "False"
            pdf_status = "open_access_not_downloaded" if open_pdf_url.startswith("https://arxiv.org/pdf/") else "not_downloaded_paywall_or_unverified"
            records.append(
                SourceRecord(
                    source_id=ref_id,
                    title=row.get("title", "unknown"),
                    authors=row.get("authors", "unknown"),
                    year=year,
                    venue=row.get("venue", "unknown"),
                    doi=row.get("doi", "unknown"),
                    official_url=_official_url_from_arxiv_id(arxiv_id) or official,
                    open_pdf_url=open_pdf_url,
                    pdf_status=pdf_status,
                    download_path="",
                    topic_group=row.get("topic_tags", "existing_manual_reference"),
                    is_2022_or_later=str(is_recent),
                    is_foundational_pre2022=str(not is_recent),
                    source_quality="existing_project_reference_needs_manual_verification",
                    manual_verification_required=manual,
                    notes=row.get("verification_notes", "Deep Research draft source; verify before submission."),
                )
            )
    return records


def _query_arxiv(topic_group: str, query: str, max_results: int) -> list[SourceRecord]:
    params = urllib.parse.urlencode(
        {
            "search_query": _arxiv_query(query),
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
    )
    url = f"{ARXIV_API}?{params}"
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            payload = response.read()
    except Exception:
        return []
    root = ET.fromstring(payload)
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    records: list[SourceRecord] = []
    for entry in root.findall("atom:entry", ns):
        title = _clean(entry.findtext("atom:title", default="unknown", namespaces=ns))
        authors = "; ".join(
            _clean(author.findtext("atom:name", default="unknown", namespaces=ns))
            for author in entry.findall("atom:author", ns)
        )
        published = entry.findtext("atom:published", default="", namespaces=ns)
        year = published[:4] if published else "unknown"
        arxiv_abs = entry.findtext("atom:id", default="", namespaces=ns)
        doi = entry.findtext("arxiv:doi", default="unknown", namespaces=ns) or "unknown"
        arxiv_id = arxiv_abs.rstrip("/").split("/")[-1] if arxiv_abs else ""
        pdf_url = f"https://arxiv.org/pdf/{arxiv_id}" if arxiv_id else "unknown"
        source_id = f"ARXIV{re.sub(r'[^0-9A-Za-z]', '', arxiv_id)[:18]}"
        records.append(
            SourceRecord(
                source_id=source_id,
                title=title,
                authors=authors or "unknown",
                year=year,
                venue="arXiv preprint",
                doi=doi,
                official_url=arxiv_abs or "unknown",
                open_pdf_url=pdf_url,
                pdf_status="open_access_not_downloaded",
                download_path="",
                topic_group=topic_group,
                is_2022_or_later=str(_is_recent(year)),
                is_foundational_pre2022=str(not _is_recent(year)),
                source_quality="arxiv_api_metadata",
                manual_verification_required="True",
                notes="Discovered through arXiv API; verify final venue version before manuscript submission.",
            )
        )
    return records


def _download_pdf(url: str, output: Path) -> bool:
    if output.exists() and output.stat().st_size > 1000:
        return True
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "CYBER-AI literature corpus builder"})
        with urllib.request.urlopen(request, timeout=30) as response:
            content_type = response.headers.get("content-type", "")
            data = response.read()
        if b"%PDF" not in data[:2048] and "pdf" not in content_type.lower():
            return False
        output.write_bytes(data)
        return output.stat().st_size > 1000
    except Exception:
        return False


def _write_inventory(path: Path, records: list[SourceRecord]) -> None:
    columns = list(asdict(records[0]).keys()) if records else [field.name for field in SourceRecord.__dataclass_fields__.values()]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for record in records:
            writer.writerow(asdict(record))


def _write_bibtex(path: Path, records: list[SourceRecord]) -> None:
    entries = []
    for record in records:
        key = _bibtex_key(record)
        entry_type = "article" if "arXiv" in record.venue else "misc"
        fields = [
            f"  title={{{record.title}}}",
            f"  author={{{record.authors.replace(';', ' and')}}}",
            f"  year={{{record.year}}}",
            f"  howpublished={{{record.official_url}}}",
            f"  note={{{record.notes}}}",
        ]
        if record.doi not in {"", "unknown"}:
            fields.append(f"  doi={{{record.doi}}}")
        entries.append(f"@{entry_type}{{{key},\n" + ",\n".join(fields) + "\n}")
    path.write_text("\n\n".join(entries) + ("\n" if entries else ""), encoding="utf-8")


def _bibtex_key(record: SourceRecord) -> str:
    first_author = record.authors.split(";")[0].split(",")[0].split()[-1] if record.authors != "unknown" else record.source_id
    slug = re.sub(r"[^A-Za-z0-9]", "", first_author).lower()
    return f"{slug}{record.year}{re.sub(r'[^A-Za-z0-9]', '', record.source_id).lower()[:8]}"


def _extract_arxiv_id(text: str) -> str:
    match = re.search(r"(?:arXiv:|arxiv.org/(?:abs|pdf)/)(\d{4}\.\d{4,5})(?:v\d+)?", text, flags=re.I)
    return match.group(1) if match else ""


def _official_url_from_arxiv_id(arxiv_id: str) -> str:
    return f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ""


def _is_recent(year: str) -> bool:
    return year.isdigit() and int(year) >= 2022


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", title.lower())[:120]


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _arxiv_query(query: str) -> str:
    terms = [term for term in re.split(r"\s+", query.strip()) if term]
    if not terms:
        return "all:cybersecurity"
    return " AND ".join(f"all:{term}" for term in terms[:6])
