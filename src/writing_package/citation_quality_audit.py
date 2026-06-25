from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from writing_package.citation_injector import (
    CLAIM_REFERENCE_MAP,
    Reference,
    build_claim_citation_map,
    count_placeholders_in_text,
)


def generate_citation_quality_audit(
    docs_dir: str | Path,
    report_dir: str | Path,
    references: dict[str, Reference],
) -> dict[str, object]:
    docs_path = Path(docs_dir)
    report_path = Path(report_dir)
    report_path.mkdir(parents=True, exist_ok=True)

    paper_text = _read(docs_path / "paper_v1_citation_integrated_en.md")
    claim_map = build_claim_citation_map(references)
    manual_refs = [ref.ref_id for ref in references.values() if ref.manual_verification_required]
    placeholders_remaining = count_placeholders_in_text(paper_text)
    unsupported_claims = [claim for claim, payload in claim_map.items() if not payload["supported"]]
    weak_support = [
        claim for claim, payload in claim_map.items() if len(payload["ref_ids"]) < 2 or payload["manual_verification_required_ref_ids"]
    ]

    audit = {
        "total_references": len(references),
        "references_by_claim": {claim: payload["ref_ids"] for claim, payload in claim_map.items()},
        "claims_with_citation_support": [claim for claim, payload in claim_map.items() if payload["supported"]],
        "claims_with_weak_support": weak_support,
        "manual_verification_required_references": manual_refs,
        "citation_placeholders_remaining": placeholders_remaining,
        "unsupported_claims": unsupported_claims,
        "overclaim_risks": [
            "real_pilot_validation_gap",
            "manual_reference_verification_required",
            "avoid_production_readiness_claim",
            "avoid_confirmed_compromise_or_attribution_claim",
            "avoid_siem_soar_replacement_claim",
        ],
        "academic_submission_ready": False,
    }

    (report_path / "citation_quality_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    _write_traceability_csv(report_path / "claim_to_citation_traceability.csv", references, claim_map)
    _write_markdown_audit(docs_path / "citation_coverage_audit.md", audit)
    return audit


def _write_traceability_csv(
    path: Path,
    references: dict[str, Reference],
    claim_map: dict[str, dict[str, object]],
) -> None:
    columns = [
        "claim_id",
        "ref_ids",
        "bibtex_keys",
        "manual_verification_required_ref_ids",
        "supported",
        "notes",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for claim_id in sorted(CLAIM_REFERENCE_MAP):
            payload = claim_map[claim_id]
            writer.writerow(
                {
                    "claim_id": claim_id,
                    "ref_ids": ";".join(payload["ref_ids"]),
                    "bibtex_keys": ";".join(payload["bibtex_keys"]),
                    "manual_verification_required_ref_ids": ";".join(payload["manual_verification_required_ref_ids"]),
                    "supported": str(payload["supported"]),
                    "notes": _claim_note(claim_id, references, payload),
                }
            )


def _write_markdown_audit(path: Path, audit: dict[str, object]) -> None:
    lines = [
        "# Citation Coverage Audit",
        "",
        f"- Total references: `{audit['total_references']}`",
        f"- Claims with citation support: `{len(audit['claims_with_citation_support'])}`",
        f"- Claims with weak support: `{len(audit['claims_with_weak_support'])}`",
        f"- Citation placeholders remaining: `{audit['citation_placeholders_remaining']}`",
        f"- Academic submission ready: `{audit['academic_submission_ready']}`",
        "",
        "## Manual Verification Required",
        "",
    ]
    for ref_id in audit["manual_verification_required_references"]:
        lines.append(f"- `{ref_id}`")
    lines.extend(
        [
            "",
            "## Overclaim Risks",
            "",
        ]
    )
    for risk in audit["overclaim_risks"]:
        lines.append(f"- `{risk}`")
    lines.extend(
        [
            "",
            "K3 NoDoze and K24 DeepLog must be manually verified before submission. Real pilot validation is still missing, so academic_submission_ready remains false.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def _claim_note(claim_id: str, references: dict[str, Reference], payload: dict[str, object]) -> str:
    flagged = payload["manual_verification_required_ref_ids"]
    if flagged:
        return f"Manual verification required for {', '.join(flagged)}."
    if not payload["supported"]:
        return "No supporting K reference available; preserve citation placeholder."
    return "Supported by merged K1-K39 reference backbone."


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
