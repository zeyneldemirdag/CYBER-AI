from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pandas as pd


def build_intake_manifest(raw_dir: str | Path, report_dir: str | Path = "reports/pilot_validation") -> dict[str, object]:
    raw = Path(raw_dir)
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    rows = [_file_manifest(path) for path in sorted(raw.glob("*")) if path.is_file() and not path.name.startswith("README")]
    frame = pd.DataFrame(rows)
    frame.to_csv(report / "intake_manifest.csv", index=False)
    payload = {"raw_dir": str(raw), "file_count": len(rows), "files": rows}
    (report / "intake_manifest.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def _file_manifest(path: Path) -> dict[str, object]:
    warnings: list[str] = []
    detected_format = _detect_format(path)
    row_count = None
    columns: list[str] = []
    top_level_keys: list[str] = []
    read_status = "ok"
    try:
        if detected_format == "csv":
            with path.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
                reader = csv.reader(handle)
                columns = next(reader, [])
                row_count = sum(1 for _ in reader)
        elif detected_format in {"json", "jsonl"}:
            if detected_format == "jsonl":
                row_count = sum(1 for line in path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip())
            else:
                payload = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(payload, dict):
                    top_level_keys = list(payload.keys())[:50]
                    records = payload.get("alerts") or payload.get("data") or payload.get("result") or payload.get("events")
                    row_count = len(records) if isinstance(records, list) else 1
                elif isinstance(payload, list):
                    row_count = len(payload)
                    if payload and isinstance(payload[0], dict):
                        top_level_keys = list(payload[0].keys())[:50]
    except Exception as exc:  # noqa: BLE001 - manifest should never crash the run
        read_status = "error"
        warnings.append(str(exc))
    return {
        "file_name": path.name,
        "file_path": str(path),
        "extension": path.suffix.lower(),
        "size_bytes": path.stat().st_size,
        "sha256": _sha256(path),
        "detected_format": detected_format,
        "row_count": row_count,
        "top_level_keys": top_level_keys,
        "columns": columns,
        "read_status": read_status,
        "warnings": warnings,
    }


def _detect_format(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return "csv"
    if suffix == ".json":
        return "json"
    if suffix == ".jsonl":
        return "jsonl"
    if suffix == ".txt":
        return "txt"
    return "unknown"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
