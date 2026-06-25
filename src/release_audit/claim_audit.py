from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROHIBITED_CLAIMS = [
    "production-ready",
    "confirmed compromise",
    "confirmed attack",
    "APT detected",
    "APT detection",
    "actor attribution",
    "same actor confirmed",
    "campaign attribution",
    "replaces SIEM",
    "replaces SOAR",
    "autonomous response",
    "automatic blocking",
    "guaranteed detection",
    "real-world detection performance proven",
    "full TGN",
    "full TGAT",
]

SAFE_NEGATIONS = ["not", "no", "does not", "do not", "without", "never", "should not", "must not", "doesn't", "rather than"]


def run_claim_audit(project_root: str | Path = ".", output_dir: str | Path | None = None) -> dict[str, object]:
    root = Path(project_root)
    output = Path(output_dir) if output_dir else root / "reports" / "release_candidate"
    output.mkdir(parents=True, exist_ok=True)
    files = _text_files(root)
    findings = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        lower = text.lower()
        for claim in PROHIBITED_CLAIMS:
            claim_lower = claim.lower()
            start = 0
            while True:
                idx = lower.find(claim_lower, start)
                if idx == -1:
                    break
                context = text[max(0, idx - 80) : idx + len(claim) + 80].replace("\n", " ")
                severity = _severity(lower[max(0, idx - 120) : idx + len(claim_lower) + 120], claim_lower)
                findings.append(
                    {
                        "path": str(path.relative_to(root)).replace("\\", "/"),
                        "claim": claim,
                        "severity": severity,
                        "context": context,
                        "suggested_replacement": _replacement(claim),
                    }
                )
                start = idx + len(claim_lower)
    frame = pd.DataFrame(findings, columns=["path", "claim", "severity", "context", "suggested_replacement"])
    frame.to_csv(output / "claim_audit_findings.csv", index=False)
    summary = {
        "files_scanned": len(files),
        "finding_count": int(len(frame)),
        "critical_count": int((frame["severity"] == "critical").sum()) if not frame.empty else 0,
        "warning_count": int((frame["severity"] == "warning").sum()) if not frame.empty else 0,
        "acceptable_context_count": int((frame["severity"] == "acceptable_context").sum()) if not frame.empty else 0,
        "prohibited_claims": PROHIBITED_CLAIMS,
    }
    (output / "claim_audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_claim_matrix(root / "docs" / "claim_control_matrix.md", summary, frame)
    return {**summary, "findings": frame}


def _text_files(root: Path) -> list[Path]:
    candidates = []
    for base in ["docs", "demo_package", "web_demo"]:
        directory = root / base
        if directory.exists():
            candidates.extend(
                path
                for path in directory.rglob("*")
                if path.suffix.lower() in {".md", ".html", ".js", ".css", ".json", ".txt"}
                and path.name not in {"claim_control_matrix.md"}
            )
    for name in ["README.md", "PROJECT_STATUS.md"]:
        path = root / name
        if path.exists():
            candidates.append(path)
    return candidates


def _severity(context: str, claim: str) -> str:
    before = context.split(claim)[0][-80:]
    sentence_before = before.split(".")[-1]
    if any(marker in before for marker in SAFE_NEGATIONS) or any(marker in sentence_before for marker in SAFE_NEGATIONS):
        return "acceptable_context"
    if "prohibited claims" in context or "non-claims" in context or "limitations" in context or "honest limitations" in context:
        return "acceptable_context"
    if "not " in context or "does not" in context or "do not" in context or "never treat" in context:
        return "acceptable_context"
    if "prototype" in context or "mvp" in context or "candidate" in context or "possible" in context or "future" in context or "when ready" in context:
        return "warning"
    return "critical"


def _replacement(claim: str) -> str:
    return f"Use cautious wording such as 'prototype analyst-support signal; not {claim}'."


def _write_claim_matrix(path: Path, summary: dict[str, object], findings: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Claim Control Matrix",
        "",
        "## Audit Summary",
        "",
        f"- files_scanned: {summary['files_scanned']}",
        f"- finding_count: {summary['finding_count']}",
        f"- critical_count: {summary['critical_count']}",
        f"- warning_count: {summary['warning_count']}",
        f"- acceptable_context_count: {summary['acceptable_context_count']}",
        "",
        "## Prohibited Claims",
        "",
    ]
    lines.extend(f"- {claim}" for claim in PROHIBITED_CLAIMS)
    lines.extend(["", "## Guidance", "", "Use analyst-support, prototype, MVP, possible relation, candidate chain, synthetic benchmark, and controlled benchmark wording. Preserve explicit non-claims."])
    if not findings.empty:
        lines.extend(["", "## Findings", ""])
        for row in findings.head(50).to_dict("records"):
            lines.append(f"- {row['severity']}: `{row['claim']}` in `{row['path']}`")
    path.write_text("\n".join(lines), encoding="utf-8")
