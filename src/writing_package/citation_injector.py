from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path


CLAIM_REFERENCE_MAP: dict[str, list[str]] = {
    "C1": ["K1", "K2", "K3", "K4"],
    "C2": ["K2", "K3", "K4", "K5", "K6", "K7", "K9", "K10"],
    "C3": ["K3", "K5", "K6", "K7", "K8", "K9", "K10", "K11", "K12"],
    "C4": ["K12", "K13", "K14", "K15", "K16"],
    "C5": ["K17", "K18", "K19", "K20", "K21", "K22", "K23"],
    "C6": ["K15", "K16", "K17", "K19", "K23"],
    "C7": ["K24", "K25", "K26", "K27", "K28"],
    "C8": ["K1", "K4", "K26", "K27", "K29", "K30", "K31", "K32", "K33"],
    "C9": ["K34", "K35", "K36", "K37", "K38", "K39"],
}

MANUAL_VERIFICATION_REF_IDS = {"K3", "K24"}


@dataclass(frozen=True)
class Reference:
    ref_id: str
    title: str
    authors: str
    year: str
    venue: str
    doi: str
    official_url: str
    open_pdf_status: str
    topic_tags: str
    project_section: str
    supported_claim: str
    short_summary: str
    verification_notes: str
    bibtex_key: str

    @property
    def manual_verification_required(self) -> bool:
        lowered = self.verification_notes.lower()
        return self.ref_id in MANUAL_VERIFICATION_REF_IDS or "manual_verification_required=true" in lowered


def load_references(references_dir: str | Path) -> dict[str, Reference]:
    path = Path(references_dir) / "manual_references.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {row["ref_id"]: _reference_from_row(row) for row in rows}


def load_bibtex_keys(references_dir: str | Path) -> set[str]:
    path = Path(references_dir) / "manual_references.bib"
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8", errors="ignore")
    return set(re.findall(r"@\w+\{([^,]+),", text))


def build_claim_citation_map(references: dict[str, Reference]) -> dict[str, dict[str, object]]:
    citation_map: dict[str, dict[str, object]] = {}
    for claim_id, ref_ids in CLAIM_REFERENCE_MAP.items():
        available = [references[ref_id] for ref_id in ref_ids if ref_id in references]
        citation_map[claim_id] = {
            "ref_ids": [ref.ref_id for ref in available],
            "bibtex_keys": [ref.bibtex_key for ref in available if ref.bibtex_key and ref.bibtex_key != "unknown"],
            "manual_verification_required_ref_ids": [
                ref.ref_id for ref in available if ref.manual_verification_required
            ],
            "citation": citation_for_refs(available),
            "supported": bool(available),
        }
    return citation_map


def citation_for_claim(claim_id: str, references: dict[str, Reference], max_refs: int | None = None) -> str:
    ref_ids = CLAIM_REFERENCE_MAP.get(claim_id, [])
    refs = [references[ref_id] for ref_id in ref_ids if ref_id in references]
    if max_refs is not None:
        refs = refs[:max_refs]
    return citation_for_refs(refs)


def citation_for_ref_ids(ref_ids: list[str], references: dict[str, Reference]) -> str:
    refs = [references[ref_id] for ref_id in ref_ids if ref_id in references]
    return citation_for_refs(refs)


def citation_for_refs(refs: list[Reference]) -> str:
    keys = [ref.bibtex_key for ref in refs if ref.bibtex_key and ref.bibtex_key != "unknown"]
    if not keys:
        return "[CITATION_NEEDED: missing supporting reference]"
    return "[" + "; ".join(f"@{key}" for key in keys) + "]"


def manual_verification_note(refs: list[Reference]) -> str:
    flagged = [ref for ref in refs if ref.manual_verification_required]
    if not flagged:
        return ""
    names = ", ".join(f"{ref.ref_id} {ref.title}" for ref in flagged)
    return f"\n\n> Manual verification note: {names} require final venue, DOI, and open-PDF/source verification before submission."


def count_citations_in_text(text: str) -> int:
    return len(re.findall(r"@\w+", text))


def count_placeholders_in_text(text: str) -> int:
    return len(re.findall(r"\[CITATION_NEEDED:[^\]]+\]", text))


def _reference_from_row(row: dict[str, str]) -> Reference:
    return Reference(
        ref_id=row.get("ref_id", "unknown"),
        title=row.get("title", "unknown"),
        authors=row.get("authors", "unknown"),
        year=row.get("year", "unknown"),
        venue=row.get("venue", "unknown"),
        doi=row.get("doi", "unknown"),
        official_url=row.get("official_url", "unknown"),
        open_pdf_status=row.get("open_pdf_status", "unknown"),
        topic_tags=row.get("topic_tags", "unknown"),
        project_section=row.get("project_section", "unknown"),
        supported_claim=row.get("supported_claim", "unknown"),
        short_summary=row.get("short_summary", "unknown"),
        verification_notes=row.get("verification_notes", "unknown"),
        bibtex_key=row.get("bibtex_key", "unknown"),
    )
