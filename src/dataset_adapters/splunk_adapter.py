import re

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class SplunkExportAdapter(BaseDatasetAdapter):
    REQUIRED_COLUMNS = ["_time", "host", "src", "dest", "action"]
    ATTACK_ACTIONS = {"blocked", "block", "deny", "denied", "failure", "failed", "alert", "detected"}

    @property
    def required_columns(self) -> list[str]:
        return self.REQUIRED_COLUMNS

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        adapted = pd.DataFrame(
            {
                "timestamp": df["_time"],
                "src_ip": df["src"].fillna("unknown_ip").astype(str),
                "dst_ip": df["dest"].fillna("unknown_ip").astype(str),
                "user": df.get("user", "unknown_user").fillna("unknown_user").astype(str),
                "host": df["host"].fillna("unknown_host").astype(str),
                "event_type": df.apply(self._event_type, axis=1),
                "action": df["action"].apply(self._normalize),
                "label": df.apply(self._label, axis=1),
                "attack_type": df.apply(self._attack_type, axis=1),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _normalize(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown"
        return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_") or "unknown"

    def _combined(self, row: pd.Series) -> str:
        fields = ["sourcetype", "signature", "rule_name", "url", "method", "status", "severity", "action", "source"]
        return " ".join(str(row.get(field, "") or "").lower() for field in fields)

    def _event_type(self, row: pd.Series) -> str:
        combined = self._combined(row)
        if "login" in combined or "ssh" in combined or "auth" in combined:
            return "login"
        if "dns" in combined:
            return "dns"
        if "firewall" in combined or "deny" in combined:
            return "firewall"
        if "web" in combined or "waf" in combined or "proxy" in combined:
            return "connect"
        if "process" in combined or "edr" in combined:
            return "process"
        return "splunk_security_event"

    def _label(self, row: pd.Series) -> str:
        action = self._normalize(row.get("action"))
        severity = self._normalize(row.get("severity"))
        combined = self._combined(row)
        if action in self.ATTACK_ACTIONS:
            return "attack"
        if severity in {"high", "critical"}:
            return "attack"
        if any(token in combined for token in ["suspicious", "scan", "probe", "attack", "sql", "xss", "malware"]):
            return "attack"
        return "normal"

    def _attack_type(self, row: pd.Series) -> str:
        if self._label(row) == "normal":
            return "none"
        combined = self._combined(row)
        action = self._normalize(row.get("action"))
        if "brute" in combined:
            return "brute_force"
        if "failed" in combined or "failure" in combined:
            return "failed_login"
        if "successful" in combined or "success" in combined:
            return "successful_login"
        if "wp-login" in combined or "xmlrpc" in combined or "wordpress" in combined:
            return "wordpress_scan"
        if "/.env" in combined or "config" in combined or "backup" in combined:
            return "sensitive_file_probe"
        if "union" in combined or "sql" in combined:
            return "sql_injection_probe"
        if "script" in combined or "xss" in combined:
            return "xss_probe"
        if "firewall" in combined or action in {"deny", "denied"}:
            return "firewall_deny"
        if "dns" in combined or "domain" in combined:
            return "dns_suspicious"
        if "process" in combined:
            return "suspicious_process"
        if "scan" in combined or "probe" in combined:
            return "web_scan"
        return "splunk_security_event"

