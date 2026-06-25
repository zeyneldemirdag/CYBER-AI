from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd


SENSITIVE_FIELDS = {
    "src_ip": "IP",
    "dst_ip": "IP",
    "client_ip": "IP",
    "clientip": "IP",
    "remote_addr": "IP",
    "data.srcip": "IP",
    "agent.ip": "IP",
    "ipaddress": "IP",
    "src": "IP",
    "dest": "IP",
    "user": "USER",
    "username": "USER",
    "host": "HOST",
    "hostname": "HOST",
    "agent.name": "HOST",
    "clientrequesthttphost": "DOMAIN",
    "domain": "DOMAIN",
    "email": "EMAIL",
    "url": "URL",
    "request_path": "PATH",
    "request": "PATH",
    "process": "PROCESS",
    "commandline": "PROCESS",
    "file_path": "PATH",
}


def anonymize_file(
    input_path: str | Path,
    output_path: str | Path,
    source_type: str,
    salt: str = "cyber_ai_local_pilot_salt",
    shift_timestamps: bool = False,
    save_private_mapping: bool = False,
) -> dict[str, object]:
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = _load_frame(input_path)
    mapping: dict[str, dict[str, str]] = {}
    anonymized = df.copy()
    for column in anonymized.columns:
        kind = SENSITIVE_FIELDS.get(column.lower())
        if kind:
            anonymized[column], mapping[column] = _map_series(anonymized[column], kind, salt)
    if shift_timestamps:
        anonymized = _shift_timestamps(anonymized)
    anonymized.to_csv(output_path, index=False)
    if save_private_mapping:
        private = output_path.parent / "private_mapping"
        private.mkdir(parents=True, exist_ok=True)
        (private / f"{input_path.stem}_mapping_sensitive.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    summary = {
        "input_file": input_path.name,
        "output_file": str(output_path),
        "source_type": source_type,
        "rows": len(anonymized),
        "anonymized_fields": sorted(mapping.keys()),
        "private_mapping_saved": bool(save_private_mapping),
        "timestamp_shifted": bool(shift_timestamps),
        "raw_values_in_public_summary": False,
    }
    return summary


def write_anonymization_summary(summaries: list[dict[str, object]], report_dir: str | Path) -> dict[str, object]:
    payload = {"file_count": len(summaries), "files": summaries, "caution": "Public anonymization summaries do not contain raw sensitive values."}
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    (report / "anonymization_summary.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def _load_frame(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    payload = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    records = payload
    if isinstance(payload, dict):
        records = payload.get("alerts") or payload.get("data") or payload.get("events") or [payload]
    return pd.json_normalize(records)


def _map_series(series: pd.Series, kind: str, salt: str) -> tuple[pd.Series, dict[str, str]]:
    mapping: dict[str, str] = {}
    values = []
    for value in series.fillna("unknown").astype(str):
        if value not in mapping:
            prefix = _ip_prefix(value) if kind == "IP" else kind
            mapping[value] = f"{prefix}_{len(mapping) + 1:04d}"
        values.append(mapping[value])
    return pd.Series(values, index=series.index), mapping


def _ip_prefix(value: str) -> str:
    if value.startswith("10.") or value.startswith("192.168.") or re.match(r"^172\.(1[6-9]|2\d|3[01])\.", value):
        return "PRIVATE_IP"
    return "PUBLIC_IP"


def _shift_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    shifted = df.copy()
    for column in [c for c in shifted.columns if "time" in c.lower() or c.lower() in {"timestamp", "_time"}]:
        parsed = pd.to_datetime(shifted[column], errors="coerce")
        if parsed.notna().any():
            shifted[column] = (parsed + pd.Timedelta(days=17, hours=3)).dt.strftime("%Y-%m-%dT%H:%M:%S")
    return shifted
