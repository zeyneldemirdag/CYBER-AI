from __future__ import annotations

from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class WindowsSecurityEventAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return ["timestamp", "host", "event_id", "user", "src_ip", "status"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        return pd.read_csv(input_path)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        adapted = pd.DataFrame(
            {
                "timestamp": df["timestamp"],
                "src_ip": df["src_ip"].fillna("unknown_ip").astype(str),
                "dst_ip": df["host"].fillna("unknown_host").astype(str),
                "user": df["user"].fillna("unknown_user").astype(str),
                "host": df["host"].fillna("unknown_host").astype(str),
                "event_type": df.apply(self._event_type, axis=1),
                "action": df["status"].fillna("observed").astype(str).str.lower(),
                "label": df.apply(self._label, axis=1),
                "attack_type": df.apply(self._attack_type, axis=1),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _event_type(self, row: pd.Series) -> str:
        event_id = str(row.get("event_id", "")).strip()
        if event_id == "4625":
            return "failed_login"
        if event_id in {"4624", "4672"}:
            return "login"
        return "unknown_event"

    def _label(self, row: pd.Series) -> str:
        return "attack" if self._event_type(row) == "failed_login" else "normal"

    def _attack_type(self, row: pd.Series) -> str:
        if self._event_type(row) == "failed_login":
            return "windows_failed_logon"
        return "none"
