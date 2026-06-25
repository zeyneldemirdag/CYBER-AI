from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


SOURCE_SIGNATURES = {
    "cloudflare_firewall": {"datetime", "clientip", "action", "source", "ruleid", "useragent", "rayid"},
    "splunk_export": {"_time", "host", "src", "dest", "sourcetype", "index"},
    "wazuh_alerts": {"timestamp", "rule.level", "rule.description", "agent.name", "decoder.name"},
    "nginx_access": {"remote_addr", "request", "status", "http_user_agent"},
    "linux_auth": {"timestamp", "host", "user", "src_ip", "auth_result"},
    "windows_security": {"eventid", "computer", "targetusername", "ipaddress"},
    "generic_firewall": {"timestamp", "src_ip", "dst_ip", "action", "protocol"},
    "generic_json_security_events": {"timestamp", "event_type", "action"},
}


ADAPTERS = {
    "cloudflare_firewall": "cloudflare_adapter",
    "splunk_export": "splunk_adapter",
    "wazuh_alerts": "wazuh_adapter",
    "nginx_access": "nginx_adapter",
    "linux_auth": "linux_auth_adapter",
    "windows_security": "windows_event_adapter",
    "generic_firewall": "generic_minimal",
    "generic_json_security_events": "generic_minimal",
    "unknown": None,
}


def detect_schema(file_path: str | Path) -> dict[str, object]:
    path = Path(file_path)
    fields = _fields(path)
    lowered = {field.lower().replace(" ", "").replace("-", "").replace("_", "").replace(".", "") for field in fields}
    scores = {}
    for source, signature in SOURCE_SIGNATURES.items():
        normalized_signature = {item.lower().replace(".", "").replace("_", "") for item in signature}
        scores[source] = len(lowered & normalized_signature) / max(1, len(normalized_signature))
    detected = max(scores, key=scores.get) if scores else "unknown"
    confidence = float(scores.get(detected, 0.0))
    if confidence < 0.20:
        detected = "unknown"
    recommended = _recommended_missing(detected, fields)
    return {
        "file_path": str(path),
        "detected_source_type": detected,
        "confidence": round(confidence, 3),
        "detected_fields": sorted(fields),
        "missing_recommended_fields": recommended,
        "compatible_adapter": ADAPTERS.get(detected) is not None,
        "recommended_adapter": ADAPTERS.get(detected),
        "mapping_notes": _mapping_notes(detected),
        "caution": "Schema detection is heuristic and supports shadow-mode validation only.",
    }


def write_schema_detection_summary(files: list[str | Path], report_dir: str | Path) -> dict[str, object]:
    report = Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    rows = [detect_schema(path) for path in files]
    pd.DataFrame(rows).to_csv(report / "schema_detection_summary.csv", index=False)
    payload = {"file_count": len(rows), "schemas": rows}
    (report / "schema_detection_summary.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def _fields(path: Path) -> set[str]:
    try:
        if path.suffix.lower() == ".csv":
            return set(pd.read_csv(path, nrows=5).columns)
        payload = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
        records = payload
        if isinstance(payload, dict):
            records = payload.get("alerts") or payload.get("data") or payload.get("events") or [payload]
        if isinstance(records, list) and records:
            return set(pd.json_normalize(records[:5]).columns)
    except Exception:
        return set()
    return set()


def _recommended_missing(source: str, fields: set[str]) -> list[str]:
    if source == "unknown":
        return ["timestamp", "source entity", "destination or host", "action or event type"]
    required = SOURCE_SIGNATURES.get(source, set())
    normalized = {field.lower() for field in fields}
    return sorted(item for item in required if item.lower() not in normalized)


def _mapping_notes(source: str) -> str:
    if source == "unknown":
        return "No strong schema match. Use generic shadow-mode only if timestamp and entity fields are present."
    return f"Likely compatible with {ADAPTERS.get(source)} in exported-file shadow mode."
