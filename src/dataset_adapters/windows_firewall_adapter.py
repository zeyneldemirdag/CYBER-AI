from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


MANAGEMENT_EVENT_TYPES = {
    2010: ("network_profile_changed", "profile_changed"),
    2011: ("firewall_processing_error", "processing_error"),
    2051: ("firewall_policy_changed", "policy_changed"),
    2052: ("firewall_rule_deleted", "rule_deleted"),
    2059: ("firewall_policy_changed", "policy_changed"),
    2082: ("firewall_setting_changed", "setting_changed"),
    2084: ("firewall_rule_reference", "observed"),
    2097: ("firewall_rule_added", "rule_added"),
    2099: ("firewall_rule_added", "rule_added"),
}


def _stable_private_alias(prefix: str, value: object) -> str:
    normalized = str(value or "").strip().lower()
    if not normalized:
        return f"{prefix}:unknown"
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}:{digest}"


def _basename(value: object) -> str:
    text = str(value or "").strip().replace("/", "\\")
    return text.rsplit("\\", 1)[-1].lower() if text else "unknown_application"


class WindowsFirewallManagementAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return ["timestamp", "event_id", "computer", "event_data"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        payload = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
        records = payload if isinstance(payload, list) else [payload]
        return pd.DataFrame(records)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        records = []
        for _, row in df.iterrows():
            event_data = row.get("event_data") if isinstance(row.get("event_data"), dict) else {}
            event_id = int(row["event_id"])
            event_type, action = MANAGEMENT_EVENT_TYPES.get(event_id, ("firewall_management_event", "observed"))
            modifying_user = event_data.get("ModifyingUser") or row.get("system_user_id") or "unknown_user"
            computer = row.get("computer") or "unknown_host"
            records.append(
                {
                    "timestamp": row["timestamp"],
                    "src_ip": "unknown_ip",
                    "dst_ip": "unknown_ip",
                    "user": _stable_private_alias("sid", modifying_user),
                    "host": _stable_private_alias("host", computer),
                    "event_type": event_type,
                    "action": action,
                    "label": "unknown",
                    "attack_type": "none",
                    "event_id": event_id,
                    "record_id": row.get("record_id", "unknown"),
                    "rule_id": _stable_private_alias("rule", event_data.get("RuleId") or event_data.get("RuleName")),
                    "rule_name_alias": _stable_private_alias("rule_name", event_data.get("RuleName")),
                    "direction_code": event_data.get("Direction", "unknown"),
                    "protocol_code": event_data.get("Protocol", "unknown"),
                    "local_ports": event_data.get("LocalPorts", "unknown"),
                    "remote_ports": event_data.get("RemotePorts", "unknown"),
                    "rule_action_code": event_data.get("Action", "unknown"),
                    "application_name": _basename(event_data.get("ApplicationPath")),
                    "modifying_application_name": _basename(event_data.get("ModifyingApplication")),
                    "interface_alias": _stable_private_alias("interface", event_data.get("InterfaceName")),
                    "old_profile_code": event_data.get("OldProfile", "unknown"),
                    "new_profile_code": event_data.get("NewProfile", "unknown"),
                    "error_code": event_data.get("ErrorCode", "unknown"),
                }
            )
        return pd.DataFrame(records)


class WindowsFirewallPacketLogAdapter(BaseDatasetAdapter):
    DEFAULT_FIELDS = [
        "date",
        "time",
        "action",
        "protocol",
        "src-ip",
        "dst-ip",
        "src-port",
        "dst-port",
        "size",
        "tcpflags",
        "tcpsyn",
        "tcpack",
        "tcpwin",
        "icmptype",
        "icmpcode",
        "info",
        "path",
    ]

    @property
    def required_columns(self) -> list[str]:
        return ["date", "time", "action", "src-ip", "dst-ip"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        lines = Path(input_path).read_text(encoding="utf-8-sig", errors="replace").splitlines()
        fields = self.DEFAULT_FIELDS
        rows: list[list[str]] = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("#Fields:"):
                fields = stripped.split(":", 1)[1].strip().split()
            elif stripped and not stripped.startswith("#"):
                rows.append(re.split(r"\s+", stripped))
        normalized_rows = [row[: len(fields)] + ["-"] * max(0, len(fields) - len(row)) for row in rows]
        return pd.DataFrame(normalized_rows, columns=fields)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        action = df["action"].astype(str).str.lower().map({"drop": "block", "allow": "allowed"}).fillna("unknown")
        output = pd.DataFrame(
            {
                "raw_event_index": range(1, len(df) + 1),
                "timestamp": df["date"].astype(str) + "T" + df["time"].astype(str),
                "src_ip": df["src-ip"].replace("-", "unknown_ip"),
                "dst_ip": df["dst-ip"].replace("-", "unknown_ip"),
                "user": "unknown_user",
                "host": "windows_host_local",
                "event_type": "connect",
                "action": action,
                "label": action.map({"allowed": "normal"}).fillna("unknown"),
                "attack_type": action.map({"block": "firewall_drop", "allowed": "none"}).fillna("unknown"),
            }
        )
        for source, target in {
            "protocol": "protocol",
            "src-port": "src_port",
            "dst-port": "dst_port",
            "path": "application_path",
            "info": "packet_info",
            "size": "packet_size",
            "pid": "process_id",
        }.items():
            output[target] = df[source] if source in df.columns else "unknown"
        return output


def standard_first(df: pd.DataFrame) -> pd.DataFrame:
    extra = [column for column in df.columns if column not in STANDARD_EVENT_SCHEMA]
    return df[STANDARD_EVENT_SCHEMA + extra]
