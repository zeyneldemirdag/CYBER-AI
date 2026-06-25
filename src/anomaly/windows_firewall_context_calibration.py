from __future__ import annotations

import ipaddress
import json
from pathlib import Path

import pandas as pd


def _is_multicast(value: object) -> bool:
    try:
        return ipaddress.ip_address(str(value)).is_multicast
    except ValueError:
        return False


def _context(row: pd.Series) -> str:
    protocol = str(row.get("protocol", "")).lower()
    src_port = str(row.get("src_port", ""))
    dst_port = str(row.get("dst_port", ""))
    src_ip = str(row.get("src_ip", ""))
    dst_ip = str(row.get("dst_ip", ""))
    if protocol == "udp" and src_port == "68" and dst_port == "67" and dst_ip == "255.255.255.255":
        return "routine_dhcp_broadcast_drop"
    if protocol == "udp" and dst_port == "1900" and dst_ip == "239.255.255.250":
        return "routine_ssdp_multicast_drop"
    if protocol == "udp" and dst_port == "5353" and _is_multicast(dst_ip):
        return "routine_mdns_multicast_drop"
    if _is_multicast(dst_ip):
        return "other_multicast_drop"
    if src_ip in {"0.0.0.0", "::"} or dst_ip in {"255.255.255.255", "ff02::1"}:
        return "other_broadcast_drop"
    return "blocked_connection_review"


def calibrate_windows_firewall_packets(scored: pd.DataFrame) -> pd.DataFrame:
    calibrated = scored.copy()
    for column in ["protocol", "src_port", "dst_port", "packet_size", "process_id"]:
        if column not in calibrated.columns:
            calibrated[column] = "unknown"
    calibrated["packet_context"] = calibrated.apply(_context, axis=1)
    routine = calibrated["packet_context"].str.startswith("routine_")
    other_group = calibrated["packet_context"].isin(["other_multicast_drop", "other_broadcast_drop"])
    calibrated["raw_anomaly_score"] = pd.to_numeric(calibrated["anomaly_score"], errors="coerce").fillna(0)
    calibrated["context_adjustment"] = 0.0
    calibrated.loc[routine, "context_adjustment"] = -40.0
    calibrated.loc[other_group, "context_adjustment"] = -20.0
    calibrated["calibrated_score"] = (calibrated["raw_anomaly_score"] + calibrated["context_adjustment"]).clip(0, 100).round(3)
    calibrated["calibrated_level"] = pd.cut(
        calibrated["calibrated_score"],
        bins=[-0.001, 31, 61, 81, 100.001],
        labels=["low", "medium", "high", "critical"],
        right=False,
    ).astype(str)
    calibrated["review_priority"] = "context_required"
    calibrated.loc[routine, "review_priority"] = "deprioritized_network_noise"
    calibrated.loc[other_group, "review_priority"] = "context_required"
    calibrated.loc[
        calibrated["packet_context"].eq("blocked_connection_review")
        & calibrated["calibrated_level"].isin(["high", "critical"]),
        "review_priority",
    ] = "priority_2_review"
    calibrated["decision_note"] = (
        "Windows Firewall DROP context is analyst triage telemetry, not confirmed malicious traffic or compromise."
    )
    return calibrated.sort_values(["calibrated_score", "timestamp"], ascending=[False, True]).reset_index(drop=True)


def write_windows_packet_calibration(calibrated: pd.DataFrame, output_dir: str | Path) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    calibrated.to_csv(output_dir / "context_calibrated_packet_events.csv", index=False)
    calibrated.to_json(output_dir / "context_calibrated_packet_events.json", orient="records", indent=2, date_format="iso")
    raw_high = calibrated["anomaly_level"].isin(["high", "critical"])
    calibrated_high = calibrated["calibrated_level"].isin(["high", "critical"])
    summary = {
        "total_packet_events": int(len(calibrated)),
        "raw_high_or_critical_count": int(raw_high.sum()),
        "calibrated_high_or_critical_count": int(calibrated_high.sum()),
        "packet_context_distribution": calibrated["packet_context"].value_counts().to_dict(),
        "review_priority_distribution": calibrated["review_priority"].value_counts().to_dict(),
        "caution": "Context changes are protocol-aware triage adjustments, not measured false-positive reduction or attack classification accuracy.",
    }
    (output_dir / "packet_context_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
