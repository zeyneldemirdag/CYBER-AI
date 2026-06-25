import re

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class CICIDSAdapter(BaseDatasetAdapter):
    COLUMN_ALIASES = {
        "timestamp": ["Timestamp", "timestamp"],
        "src_ip": ["Source IP", "Src IP", "src_ip"],
        "dst_ip": ["Destination IP", "Dst IP", "dst_ip"],
        "label": ["Label", "label"],
    }

    @property
    def required_columns(self) -> list[str]:
        return list(self.COLUMN_ALIASES.keys())

    def validate_raw_columns(self, df: pd.DataFrame) -> None:
        missing = [
            standard_name
            for standard_name in self.required_columns
            if self._find_column(df, standard_name) is None
        ]
        if missing:
            raise ValueError(f"Missing required CICIDS fields: {missing}")

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)

        timestamp_col = self._find_column(df, "timestamp")
        src_ip_col = self._find_column(df, "src_ip")
        dst_ip_col = self._find_column(df, "dst_ip")
        label_col = self._find_column(df, "label")

        labels = df[label_col].apply(self._normalize_label)
        adapted = pd.DataFrame(
            {
                "timestamp": df[timestamp_col],
                "src_ip": df[src_ip_col],
                "dst_ip": df[dst_ip_col],
                "user": "unknown_user",
                "host": df[dst_ip_col].apply(self._host_from_dst_ip),
                "event_type": "connect",
                "action": "allowed",
                "label": labels.apply(lambda item: item[0]),
                "attack_type": labels.apply(lambda item: item[1]),
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _find_column(self, df: pd.DataFrame, standard_name: str) -> str | None:
        for candidate in self.COLUMN_ALIASES[standard_name]:
            if candidate in df.columns:
                return candidate
        return None

    def _host_from_dst_ip(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown_host"
        return str(value).strip()

    def _normalize_label(self, value: object) -> tuple[str, str]:
        raw_label = "" if pd.isna(value) else str(value).strip()
        normalized = raw_label.lower()
        if normalized in {"benign", "normal"}:
            return "normal", "none"

        attack_type = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")
        return "attack", attack_type or "unknown_attack"
