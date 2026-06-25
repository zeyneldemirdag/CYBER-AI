from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


SSH_PATTERN = re.compile(
    r"(?P<month>\w{3})\s+(?P<day>\d{1,2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<host>\S+) sshd\[\d+\]: (?P<message>.*)"
)
SUDO_PATTERN = re.compile(
    r"(?P<month>\w{3})\s+(?P<day>\d{1,2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<host>\S+) sudo: (?P<user>\S+) : (?P<message>.*)"
)


class LinuxAuthLogAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return ["timestamp", "host", "message"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        rows = []
        for line_number, line in enumerate(Path(input_path).read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            row = self._parse_line(line)
            if row is None:
                raise ValueError(f"Could not parse linux auth log line {line_number}")
            rows.append(row)
        return pd.DataFrame(rows)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        adapted = pd.DataFrame(
            {
                "timestamp": df["timestamp"],
                "src_ip": df["src_ip"].fillna("local_host").astype(str),
                "dst_ip": df["host"].fillna("unknown_host").astype(str),
                "user": df["user"].fillna("unknown_user").astype(str),
                "host": df["host"].fillna("unknown_host").astype(str),
                "event_type": df["event_type"],
                "action": df["action"],
                "label": df["label"],
                "attack_type": df["attack_type"],
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def _parse_line(self, line: str) -> dict[str, str] | None:
        ssh_match = SSH_PATTERN.match(line)
        if ssh_match:
            parts = ssh_match.groupdict()
            message = parts["message"]
            user = self._extract_user(message)
            src_ip = self._extract_ip(message)
            failed = "failed password" in message.lower()
            accepted = "accepted " in message.lower()
            return {
                "timestamp": self._timestamp(parts),
                "host": parts["host"],
                "message": message,
                "src_ip": src_ip or "unknown_ip",
                "user": user or "unknown_user",
                "event_type": "failed_login" if failed else "login" if accepted else "connect",
                "action": "failed" if failed else "success" if accepted else "observed",
                "label": "attack" if failed else "normal",
                "attack_type": "ssh_bruteforce_attempt" if failed else "none",
            }

        sudo_match = SUDO_PATTERN.match(line)
        if sudo_match:
            parts = sudo_match.groupdict()
            return {
                "timestamp": self._timestamp(parts),
                "host": parts["host"],
                "message": parts["message"],
                "src_ip": "local_host",
                "user": parts["user"],
                "event_type": "login",
                "action": "privilege_observed",
                "label": "normal",
                "attack_type": "none",
            }
        return None

    def _timestamp(self, parts: dict[str, str]) -> str:
        return f"2026-{self._month_number(parts['month'])}-{int(parts['day']):02d}T{parts['time']}"

    def _month_number(self, month: str) -> str:
        months = {
            "Jan": "01",
            "Feb": "02",
            "Mar": "03",
            "Apr": "04",
            "May": "05",
            "Jun": "06",
            "Jul": "07",
            "Aug": "08",
            "Sep": "09",
            "Oct": "10",
            "Nov": "11",
            "Dec": "12",
        }
        return months.get(month, "01")

    def _extract_ip(self, message: str) -> str | None:
        match = re.search(r" from (?P<src_ip>\d{1,3}(?:\.\d{1,3}){3}) ", message)
        return match.group("src_ip") if match else None

    def _extract_user(self, message: str) -> str | None:
        invalid = re.search(r"invalid user (?P<user>\S+)", message)
        if invalid:
            return invalid.group("user")
        standard = re.search(r" for (?P<user>\S+) from ", message)
        return standard.group("user") if standard else None
