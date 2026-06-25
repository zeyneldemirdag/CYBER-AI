from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


STATIC_EXTENSIONS = {
    ".avif",
    ".css",
    ".gif",
    ".ico",
    ".jpeg",
    ".jpg",
    ".js",
    ".map",
    ".png",
    ".svg",
    ".webp",
    ".woff",
    ".woff2",
}

PROBE_PATTERNS = (
    r"(?:^|/)\.env(?:$|[/.])",
    r"wp-(?:admin|content|includes|login)",
    r"wordpress",
    r"xmlrpc\.php",
    r"wlwmanifest\.xml",
    r"(?:^|/)(?:config|configs|backup|shell|adminer|phpinfo)[^/]*\.php$",
    r"wp_filemanager\.php$",
    r"/wp-admin/install\.php$",
    r"cgi-bin/.+\.php$",
    r"(?:^|/)cache\.php$",
)

MITIGATED_ACTIONS = {"block", "challenge", "managed_challenge", "js_challenge", "interactive_challenge"}


def _is_static_asset(path: object) -> bool:
    value = str(path or "").split("?", 1)[0].lower()
    return any(value.endswith(extension) for extension in STATIC_EXTENSIONS)


def _is_probe_path(path: object) -> bool:
    value = str(path or "").lower()
    return any(re.search(pattern, value) for pattern in PROBE_PATTERNS)


def _is_verified_bot(value: object) -> bool:
    normalized = str(value or "").strip().lower()
    return normalized not in {"", "none", "unknown", "nan"}


def _context_type(row: pd.Series) -> str:
    action = str(row.get("action", "unknown")).lower()
    if action in MITIGATED_ACTIONS and (
        bool(row["probe_path_indicator"])
        or (bool(row["php_path_indicator"]) and row["session_event_count"] >= 3)
    ):
        return "mitigated_probe_cluster"
    if action in MITIGATED_ACTIONS:
        return "other_mitigated_request"
    if action not in MITIGATED_ACTIONS | {"allowed"} and (
        bool(row["probe_path_indicator"])
        or (bool(row["php_path_indicator"]) and row["session_event_count"] >= 3)
    ):
        return "unresolved_probe_cluster"
    if (
        action not in MITIGATED_ACTIONS | {"allowed"}
        and row["session_event_count"] >= 3
        and row["session_static_ratio"] >= 0.60
    ):
        return "unresolved_page_load_like_session"
    if action == "allowed" and bool(row["verified_bot_indicator"]):
        return "verified_bot_activity"
    if (
        action == "allowed"
        and bool(row["static_asset_indicator"])
        and row["session_event_count"] >= 3
        and row["session_static_ratio"] >= 0.60
    ):
        return "allowed_asset_burst"
    if action == "allowed" and row["session_event_count"] >= 3 and row["session_static_ratio"] >= 0.60:
        return "allowed_page_load_burst"
    if action == "allowed":
        return "allowed_request_context"
    return "incomplete_sample_context"


def _adjustment(row: pd.Series) -> float:
    context = row["context_type"]
    if context == "mitigated_probe_cluster":
        return 8.0
    if context == "other_mitigated_request":
        return 3.0
    if context == "unresolved_probe_cluster":
        return 3.0
    if context == "unresolved_page_load_like_session":
        return -20.0
    if context == "verified_bot_activity":
        return -25.0
    if context in {"allowed_asset_burst", "allowed_page_load_burst"}:
        return -35.0
    if context == "allowed_request_context":
        return -10.0
    return -5.0


def _level(score: float) -> str:
    if score >= 81:
        return "critical"
    if score >= 61:
        return "high"
    if score >= 31:
        return "medium"
    return "low"


def _review_priority(row: pd.Series) -> str:
    context = row["context_type"]
    score = float(row["calibrated_score"])
    if context == "mitigated_probe_cluster" and score >= 81:
        return "priority_1_review"
    if context == "mitigated_probe_cluster":
        return "priority_2_review"
    if context == "unresolved_probe_cluster" and score >= 61:
        return "priority_2_review"
    if context == "unresolved_probe_cluster":
        return "context_required"
    if context == "unresolved_page_load_like_session":
        return "context_required"
    if context in {"verified_bot_activity", "allowed_asset_burst", "allowed_page_load_burst"}:
        return "deprioritized_context"
    if context == "incomplete_sample_context":
        return "context_required"
    if score >= 61:
        return "analyst_review"
    return "routine_context"


def _calibration_reason(row: pd.Series) -> str:
    return {
        "mitigated_probe_cluster": "Cloudflare mitigation and a probe-like path cluster increase review priority.",
        "other_mitigated_request": "Cloudflare mitigation modestly increases review priority; analyst validation remains required.",
        "unresolved_probe_cluster": "Probe-like path sequence is visible, but mitigation detail is absent; raw Cloudflare context must be checked.",
        "unresolved_page_load_like_session": "Static-asset-heavy sequence resembles a page load, but mitigation detail is absent; context remains required.",
        "verified_bot_activity": "Allowed activity from a Cloudflare-identified bot category is contextually reduced.",
        "allowed_asset_burst": "Allowed static-asset burst resembles a normal page load and is contextually reduced.",
        "allowed_page_load_burst": "Allowed page request belongs to a static-asset-heavy session and is contextually reduced.",
        "allowed_request_context": "Allowed request receives a modest contextual reduction without being discarded.",
        "incomplete_sample_context": "Mitigation detail is absent in the sampled panel row; no action was inferred.",
    }[row["context_type"]]


def calibrate_cloudflare_anomalies(scored: pd.DataFrame) -> pd.DataFrame:
    calibrated = scored.copy()
    calibrated["timestamp"] = pd.to_datetime(calibrated["timestamp"], errors="coerce")
    for column, default in {
        "request_path": "unknown_path",
        "action": "unknown",
        "src_ip": "unknown_ip",
        "host": "unknown_host",
        "verified_bot_category": "unknown",
    }.items():
        if column not in calibrated.columns:
            calibrated[column] = default
        calibrated[column] = calibrated[column].fillna(default)

    calibrated["static_asset_indicator"] = calibrated["request_path"].apply(_is_static_asset)
    calibrated["probe_path_indicator"] = calibrated["request_path"].apply(_is_probe_path)
    calibrated["php_path_indicator"] = calibrated["request_path"].astype(str).str.split("?", n=1).str[0].str.lower().str.contains(r"\.ph(?:p)?$", regex=True)
    calibrated["verified_bot_indicator"] = calibrated["verified_bot_category"].apply(_is_verified_bot)
    calibrated["session_window"] = calibrated["timestamp"].dt.floor("5min")
    calibrated["session_id"] = (
        calibrated["src_ip"].astype(str)
        + "|"
        + calibrated["host"].astype(str)
        + "|"
        + calibrated["session_window"].astype(str)
    )
    grouped = calibrated.groupby("session_id", dropna=False)
    calibrated["session_event_count"] = grouped["source_log_id"].transform("count")
    calibrated["session_unique_paths"] = grouped["request_path"].transform("nunique")
    calibrated["session_static_ratio"] = grouped["static_asset_indicator"].transform("mean").round(3)
    calibrated["context_type"] = calibrated.apply(_context_type, axis=1)
    calibrated["context_adjustment"] = calibrated.apply(_adjustment, axis=1)
    calibrated["raw_anomaly_score"] = pd.to_numeric(calibrated["anomaly_score"], errors="coerce").fillna(0)
    calibrated["calibrated_score"] = (calibrated["raw_anomaly_score"] + calibrated["context_adjustment"]).clip(0, 100).round(3)
    calibrated["calibrated_level"] = calibrated["calibrated_score"].apply(_level)
    calibrated["review_priority"] = calibrated.apply(_review_priority, axis=1)
    calibrated["calibration_reason"] = calibrated.apply(_calibration_reason, axis=1)
    calibrated["decision_note"] = (
        "Context-calibrated analyst triage only; not confirmed attack attribution, compromise, or an automated response decision."
    )
    return calibrated.sort_values(["calibrated_score", "timestamp"], ascending=[False, True]).reset_index(drop=True)


def write_cloudflare_calibration_outputs(calibrated: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    calibrated.to_csv(output_dir / "context_calibrated_events.csv", index=False)
    calibrated.to_json(output_dir / "context_calibrated_events.json", orient="records", indent=2, date_format="iso")

    before_high = calibrated["anomaly_level"].isin(["high", "critical"])
    after_high = calibrated["calibrated_level"].isin(["high", "critical"])
    allowed = calibrated["action"].eq("allowed")
    probe = calibrated["context_type"].eq("mitigated_probe_cluster")
    unresolved_probe = calibrated["context_type"].eq("unresolved_probe_cluster")
    summary = {
        "total_events": int(len(calibrated)),
        "raw_high_or_critical_count": int(before_high.sum()),
        "calibrated_high_or_critical_count": int(after_high.sum()),
        "allowed_high_or_critical_before": int((allowed & before_high).sum()),
        "allowed_high_or_critical_after": int((allowed & after_high).sum()),
        "allowed_high_or_critical_reclassified_count": int((allowed & before_high & ~after_high).sum()),
        "mitigated_probe_events": int(probe.sum()),
        "mitigated_probe_high_or_critical_after": int((probe & after_high).sum()),
        "unresolved_probe_events": int(unresolved_probe.sum()),
        "unresolved_probe_high_or_critical_after": int((unresolved_probe & after_high).sum()),
        "context_distribution": calibrated["context_type"].value_counts().to_dict(),
        "review_priority_distribution": calibrated["review_priority"].value_counts().to_dict(),
        "caution": "Reclassification counts are contextual triage changes, not measured false-positive reduction or detection accuracy.",
    }
    (output_dir / "context_calibration_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    review_columns = [
        "source_log_id",
        "timestamp",
        "src_ip",
        "request_path",
        "action",
        "raw_anomaly_score",
        "calibrated_score",
        "calibrated_level",
        "context_type",
        "review_priority",
        "calibration_reason",
    ]
    calibrated[review_columns].head(50).to_csv(output_dir / "top_contextual_review_candidates.csv", index=False)
    return summary
