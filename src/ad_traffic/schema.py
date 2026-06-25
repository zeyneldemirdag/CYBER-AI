from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


REQUIRED_CLICK_COLUMNS = [
    "timestamp",
    "click_id",
    "campaign_id",
    "source_ip",
    "session_id",
    "device_id",
    "request_path",
    "conversion",
    "challenge_outcome",
]

OPTIONAL_CLICK_COLUMNS = ["country", "asn", "user_agent", "referrer"]

UNKNOWN_TOKENS = {"", "unknown", "none", "nan", "null", "n/a"}


def validate_click_schema(frame: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_CLICK_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Advertising click input is missing required columns: {', '.join(missing)}")


def normalize_text(value: object, fallback: str) -> str:
    if pd.isna(value) or not str(value).strip():
        return fallback
    return str(value).strip()


def parse_boolean(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and not pd.isna(value):
        return bool(value)
    return str(value).strip().lower() in {"1", "true", "yes", "y", "converted"}


def known(value: object) -> bool:
    return str(value).strip().lower() not in UNKNOWN_TOKENS


def completeness_score(row: pd.Series, fields: Iterable[str]) -> float:
    values = list(fields)
    if not values:
        return 0.0
    present = sum(known(row.get(field, "unknown")) for field in values)
    return round(100.0 * present / len(values), 3)
