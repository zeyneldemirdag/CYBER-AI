from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .schema_detector import detect_schema


SECRET_PATTERNS = ["password", "passwd", "secret", "token", "api_key", "apikey", "private_key", "credential"]


def validate_intake_files(files: list[str | Path], report_dir: str | Path = "reports/pilot_validation") -> dict[str, object]:
    rows = [validate_file(path) for path in files]
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(report / "intake_validation.csv", index=False)
    payload = {"files": rows, "summary": _summary(rows)}
    (report / "intake_validation.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def validate_file(file_path: str | Path) -> dict[str, object]:
    path = Path(file_path)
    schema = detect_schema(path)
    fields = [str(field).lower() for field in schema["detected_fields"]]
    warnings: list[str] = []
    critical: list[str] = []
    if not path.exists() or path.stat().st_size == 0:
        critical.append("file_missing_or_empty")
    if not any("time" in field or "date" in field or field == "timestamp" for field in fields):
        warnings.append("timestamp_field_not_detected")
    if not any(token in field for field in fields for token in ["src", "dst", "ip", "user", "host", "agent", "client"]):
        warnings.append("entity_field_not_detected")
    if schema["detected_source_type"] == "unknown":
        warnings.append("unknown_source_type")
    if any(any(secret in field for secret in SECRET_PATTERNS) for field in fields) or _contains_private_key(path):
        critical.append("secret_or_credential_field_detected")
    status = "ready"
    if warnings:
        status = "ready_with_warnings"
    if critical:
        status = "not_ready"
    return {
        "file_path": str(path),
        "detected_source_type": schema["detected_source_type"],
        "compatible_adapter": schema["compatible_adapter"],
        "status": status,
        "warnings": warnings,
        "critical": critical,
        "recommended_adapter": schema["recommended_adapter"],
    }


def _summary(rows: list[dict[str, object]]) -> dict[str, int]:
    return {
        "ready": sum(row["status"] == "ready" for row in rows),
        "ready_with_warnings": sum(row["status"] == "ready_with_warnings" for row in rows),
        "not_ready": sum(row["status"] == "not_ready" for row in rows),
    }


def _contains_private_key(path: Path) -> bool:
    try:
        sample = path.read_text(encoding="utf-8", errors="ignore")[:10000].lower()
    except Exception:
        return False
    return "begin private key" in sample or "api_key" in sample or "password" in sample
