from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


NGINX_PATTERN = re.compile(
    r'(?P<src_ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>[^"]*?) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+) "(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
)


class NginxAccessLogAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return ["timestamp", "src_ip", "path", "status"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        rows = []
        for line_number, line in enumerate(Path(input_path).read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            match = NGINX_PATTERN.match(line)
            if not match:
                raise ValueError(f"Could not parse nginx access log line {line_number}")
            row = match.groupdict()
            parsed_timestamp = datetime.strptime(row["timestamp"], "%d/%b/%Y:%H:%M:%S %z")
            row["timestamp"] = parsed_timestamp.strftime("%Y-%m-%dT%H:%M:%S")
            rows.append(row)
        return pd.DataFrame(rows)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        adapted = pd.DataFrame(
            {
                "timestamp": df["timestamp"],
                "src_ip": df["src_ip"].fillna("unknown_ip").astype(str),
                "dst_ip": "lab_web_service",
                "user": "unknown_user",
                "host": "lab-web",
                "event_type": "connect",
                "action": df["status"].apply(self._action_from_status),
                "label": df.apply(self._label_from_row, axis=1),
                "attack_type": df.apply(self._attack_type_from_row, axis=1),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _action_from_status(self, status: object) -> str:
        try:
            code = int(status)
        except (TypeError, ValueError):
            return "unknown"
        if code in {401, 403}:
            return "blocked"
        if code >= 400:
            return "observed"
        return "allowed"

    def _label_from_row(self, row: pd.Series) -> str:
        return "normal" if self._attack_type_from_row(row) == "none" else "attack"

    def _attack_type_from_row(self, row: pd.Series) -> str:
        path = str(row.get("path", "") or "").lower()
        user_agent = str(row.get("user_agent", "") or "").lower()
        combined = f"{path} {user_agent}"
        if any(token in combined for token in ["wp-login", "xmlrpc", "wp-admin"]):
            return "wordpress_probe"
        if any(token in combined for token in ["/.env", "backup", "config"]):
            return "sensitive_file_probe"
        if any(token in combined for token in ["sqlmap", "union", " or 1=1", "' or"]):
            return "sql_injection_probe"
        if any(token in combined for token in ["masscan", "scan", "crawler"]):
            return "web_scan"
        return "none"
