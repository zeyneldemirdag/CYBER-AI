import json
import re
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class WazuhAlertAdapter(BaseDatasetAdapter):
    REQUIRED_COLUMNS = ["timestamp", "rule.level", "rule.description", "agent.name"]

    @property
    def required_columns(self) -> list[str]:
        return self.REQUIRED_COLUMNS

    def load(self, input_path: str | Path) -> pd.DataFrame:
        input_path = Path(input_path)
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            records = payload.get("alerts") or payload.get("data") or payload.get("hits") or []
        else:
            records = payload
        if not isinstance(records, list):
            raise ValueError("Wazuh sample JSON must contain a list of alert records")
        return pd.json_normalize(records)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        adapted = pd.DataFrame(
            {
                "timestamp": df["timestamp"],
                "src_ip": self._first_available(df, ["data.srcip", "agent.ip"], "unknown_ip"),
                "dst_ip": self._first_available(df, ["data.dstip", "agent.ip"], "unknown_ip"),
                "user": self._first_available(df, ["data.user"], "unknown_user"),
                "host": self._first_available(df, ["agent.name"], "unknown_host"),
                "event_type": df.apply(self._event_type, axis=1),
                "action": self._first_available(df, ["data.action"], "unknown").apply(self._normalize),
                "label": df.apply(self._label, axis=1),
                "attack_type": df.apply(self._attack_type, axis=1),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _first_available(self, df: pd.DataFrame, columns: list[str], default: str) -> pd.Series:
        result = pd.Series(default, index=df.index, dtype=object)
        for column in columns:
            if column in df.columns:
                values = df[column].fillna("").astype(str)
                result = result.where(result.astype(str).str.len() > 0, values)
        return result.replace("", default)

    def _normalize(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown"
        return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_") or "unknown"

    def _combined(self, row: pd.Series) -> str:
        fields = ["decoder.name", "rule.description", "location", "full_log", "data.url", "data.action", "data.protocol"]
        return " ".join(str(row.get(field, "") or "").lower() for field in fields)

    def _level(self, row: pd.Series) -> int:
        try:
            return int(float(row.get("rule.level", 0)))
        except (TypeError, ValueError):
            return 0

    def _event_type(self, row: pd.Series) -> str:
        combined = self._combined(row)
        if "sshd" in combined or "auth" in combined or "login" in combined:
            return "login"
        if "syscheck" in combined or "integrity" in combined:
            return "file_integrity"
        if "firewall" in combined or "deny" in combined:
            return "firewall"
        if "web" in combined or "http" in combined or "nginx" in combined:
            return "connect"
        if "process" in combined:
            return "process"
        return "wazuh_alert"

    def _label(self, row: pd.Series) -> str:
        combined = self._combined(row)
        if self._level(row) >= 7:
            return "attack"
        if any(token in combined for token in ["attack", "probe", "brute", "scan", "malware", "suspicious"]):
            return "attack"
        return "normal"

    def _attack_type(self, row: pd.Series) -> str:
        if self._label(row) == "normal":
            return "none"
        combined = self._combined(row)
        if "brute" in combined:
            return "brute_force"
        if "failed" in combined or "failure" in combined:
            return "failed_login"
        if "success" in combined or "accepted" in combined:
            return "successful_login"
        if "wp-login" in combined or "xmlrpc" in combined or "wordpress" in combined:
            return "wordpress_scan"
        if "/.env" in combined or "config" in combined or "backup" in combined:
            return "sensitive_file_probe"
        if "union" in combined or "sql" in combined:
            return "sql_injection_probe"
        if "script" in combined or "xss" in combined:
            return "xss_probe"
        if "firewall" in combined or "deny" in combined:
            return "firewall_deny"
        if "process" in combined:
            return "suspicious_process"
        if "syscheck" in combined or "integrity" in combined:
            return "file_integrity_event"
        if "scan" in combined or "probe" in combined:
            return "web_scan"
        return "wazuh_alert"

