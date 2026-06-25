import json
import re
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class CloudflareFirewallAdapter(BaseDatasetAdapter):
    REQUIRED_FIELDS = [
        "datetime",
        "clientIP",
        "clientRequestHTTPHost",
        "action",
    ]

    ATTACK_ACTIONS = {
        "block",
        "challenge",
        "js_challenge",
        "managed_challenge",
        "interactive_challenge",
    }

    @property
    def required_columns(self) -> list[str]:
        return self.REQUIRED_FIELDS

    def load(self, input_path: str | Path) -> pd.DataFrame:
        input_path = Path(input_path)
        with input_path.open("r", encoding="utf-8") as json_file:
            payload = json.load(json_file)

        if isinstance(payload, dict):
            records = payload.get("result") or payload.get("data") or payload.get("events") or []
        else:
            records = payload

        if not isinstance(records, list):
            raise ValueError("Cloudflare firewall JSON must contain a list of event records")

        return pd.json_normalize(records)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)

        actions = df["action"].apply(self._normalize_token)
        adapted = pd.DataFrame(
            {
                "timestamp": df["datetime"],
                "src_ip": df["clientIP"].fillna("unknown_ip"),
                "dst_ip": df["clientRequestHTTPHost"].apply(self._host_or_default),
                "user": "unknown_user",
                "host": df["clientRequestHTTPHost"].apply(self._host_or_default),
                "event_type": "connect",
                "action": actions,
                "label": actions.apply(self._label_from_action),
                "attack_type": df.apply(self._infer_attack_type, axis=1),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _host_or_default(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown_host"
        return str(value).strip().lower()

    def _normalize_token(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown"
        return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_") or "unknown"

    def _label_from_action(self, action: str) -> str:
        if action in self.ATTACK_ACTIONS:
            return "attack"
        return "normal"

    def _infer_attack_type(self, row: pd.Series) -> str:
        action = self._normalize_token(row.get("action"))
        if self._label_from_action(action) == "normal":
            return "none"

        path = str(row.get("clientRequestPath", "") or "").lower()
        description = str(row.get("description", "") or "").lower()
        source = str(row.get("source", "") or "").lower()
        combined = f"{path} {description} {source}"

        if any(token in combined for token in ["wp-login", "wp-admin", "xmlrpc", "wp-", "wordpress"]):
            return "wordpress_scan"
        if any(token in combined for token in ["/.env", "env", "config.php", "backup"]):
            return "sensitive_file_probe"
        if any(token in combined for token in ["sql", "union select", "sqli"]):
            return "sql_injection_probe"
        if any(token in combined for token in ["xss", "script"]):
            return "xss_probe"
        if any(token in combined for token in ["scan", "tarama", "crawler", "bot"]):
            return "web_scan"
        if "rate" in combined:
            return "rate_limit_event"
        return "cloudflare_firewall_event"
