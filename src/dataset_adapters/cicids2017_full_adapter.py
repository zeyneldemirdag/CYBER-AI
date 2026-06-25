from __future__ import annotations

import re
from datetime import timedelta
from hashlib import md5
from pathlib import Path

import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


REQUIRED_NORMALIZED_COLUMNS = ["label"]

LABEL_MAP = {
    "benign": "none",
    "dos_hulk": "dos_hulk",
    "ddos": "ddos",
    "portscan": "portscan",
    "bot": "bot",
    "infiltration": "infiltration",
    "web_attack_brute_force": "web_attack_brute_force",
    "web_attack_xss": "web_attack_xss",
    "web_attack_sql_injection": "web_attack_sql_injection",
    "ftp_patator": "ftp_patator",
    "ssh_patator": "ssh_patator",
    "heartbleed": "heartbleed",
}


def discover_cicids2017_csv_files(input_dir: str | Path) -> list[Path]:
    input_dir = Path(input_dir)
    if not input_dir.exists():
        return []
    return sorted(path for path in input_dir.glob("*.csv") if path.is_file())


def _normalize_column_name(column: object) -> str:
    value = str(column).strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def normalize_cicids2017_columns(df: pd.DataFrame) -> pd.DataFrame:
    normalized = df.copy()
    normalized.columns = [_normalize_column_name(column) for column in normalized.columns]
    return normalized


def normalize_cicids2017_label(label: object) -> str:
    if pd.isna(label) or not str(label).strip():
        return "unknown_attack"
    value = str(label).strip().lower()
    value = value.replace("\u2013", " ").replace("\u2014", " ").replace("â€“", " ").replace("â€”", " ").replace("-", " ")
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")
    return LABEL_MAP.get(value, value or "unknown_attack")


def detect_cicids2017_mode(df: pd.DataFrame) -> str:
    normalized_columns = set(normalize_cicids2017_columns(df).columns)
    if {"timestamp", "source_ip", "destination_ip"}.issubset(normalized_columns):
        return "metadata_rich"
    return "flow_feature_only"


def _stable_token(value: str, length: int = 10) -> str:
    return md5(value.encode("utf-8")).hexdigest()[:length]


def add_pseudo_metadata(df: pd.DataFrame, file_name: str | None = None) -> pd.DataFrame:
    enriched = normalize_cicids2017_columns(df)
    base_timestamp = pd.Timestamp("2017-07-03 00:00:00")
    source_files = enriched.get("__source_file")
    if source_files is None:
        source_files = pd.Series(file_name or "cicids2017", index=enriched.index)
    else:
        source_files = source_files.fillna(file_name or "cicids2017").astype(str)

    pseudo_timestamps = [base_timestamp + timedelta(seconds=int(position)) for position in range(len(enriched))]
    destination_port = enriched.get("destination_port", pd.Series("unknown", index=enriched.index)).fillna("unknown").astype(str)
    destination_port = destination_port.str.replace(r"[^A-Za-z0-9]+", "_", regex=True).str.strip("_").replace("", "unknown")

    if "timestamp" not in enriched.columns:
        enriched["timestamp"] = pd.Series(pseudo_timestamps, index=enriched.index).dt.strftime("%Y-%m-%d %H:%M:%S")
    if "source_ip" not in enriched.columns:
        enriched["source_ip"] = [
            f"pseudo_src_{_stable_token(str(source_files.iloc[idx]) + ':' + str(idx), 8)}"
            for idx in range(len(enriched))
        ]
    if "destination_ip" not in enriched.columns:
        enriched["destination_ip"] = destination_port.apply(lambda value: f"pseudo_dst_port_{value}" if value != "unknown" else "pseudo_dst_unknown")
    if "flow_id" not in enriched.columns:
        enriched["flow_id"] = [
            f"pseudo_flow_{_stable_token(str(source_files.iloc[idx]) + ':' + str(idx), 12)}"
            for idx in range(len(enriched))
        ]
    if "host" not in enriched.columns:
        enriched["host"] = enriched["destination_ip"].astype(str)
    enriched["pseudo_metadata_used"] = True
    return enriched


def load_many(paths: list[str | Path], max_rows: int | None = None) -> pd.DataFrame:
    frames = []
    remaining = max_rows
    for path in sorted(Path(item) for item in paths):
        if remaining is not None and remaining <= 0:
            break
        read_kwargs = {"skipinitialspace": True}
        if remaining is not None:
            read_kwargs["nrows"] = remaining
        frame = pd.read_csv(path, **read_kwargs)
        frame["__source_file"] = path.name
        frames.append(frame)
        if remaining is not None:
            remaining -= len(frame)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


class CICIDS2017FullAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return REQUIRED_NORMALIZED_COLUMNS

    def load(self, input_path: str | Path) -> pd.DataFrame:
        return pd.read_csv(input_path, skipinitialspace=True)

    def validate_raw_columns(self, df: pd.DataFrame) -> None:
        normalized = normalize_cicids2017_columns(df)
        missing = [column for column in self.required_columns if column not in normalized.columns]
        if missing:
            raise ValueError(f"Missing required CICIDS2017 fields: {missing}")

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        normalized = self._prepare(df)
        attack_types = normalized["label"].apply(normalize_cicids2017_label)
        labels = attack_types.apply(lambda value: "normal" if value == "none" else "attack")
        adapted = pd.DataFrame(
            {
                "timestamp": normalized["timestamp"],
                "src_ip": normalized["source_ip"].fillna("unknown_ip").astype(str),
                "dst_ip": normalized["destination_ip"].fillna("unknown_ip").astype(str),
                "user": "unknown_user",
                "host": normalized.get("host", normalized["destination_ip"]).apply(self._host_from_destination),
                "event_type": "flow",
                "action": labels.apply(lambda value: "allow" if value == "normal" else "observed"),
                "label": labels,
                "attack_type": attack_types,
            }
        )
        return adapted[STANDARD_EVENT_SCHEMA]

    def transform_with_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return standard schema plus selected numeric CICIDS2017 flow features."""
        normalized = self._prepare(df)
        adapted = self.transform(normalized)
        feature_columns = [
            "source_port",
            "destination_port",
            "protocol",
            "flow_duration",
            "total_fwd_packets",
            "total_backward_packets",
            "flow_bytes_s",
            "flow_packets_s",
            "syn_flag_count",
            "ack_flag_count",
            "rst_flag_count",
            "fwd_packet_length_mean",
            "bwd_packet_length_mean",
        ]
        for column in feature_columns:
            if column in normalized.columns:
                adapted[column] = normalized[column]
        return adapted

    def _prepare(self, df: pd.DataFrame) -> pd.DataFrame:
        normalized = normalize_cicids2017_columns(df)
        missing = [column for column in self.required_columns if column not in normalized.columns]
        if missing:
            raise ValueError(f"Missing required CICIDS2017 fields: {missing}")
        if detect_cicids2017_mode(normalized) == "flow_feature_only":
            return add_pseudo_metadata(normalized)
        normalized["pseudo_metadata_used"] = False
        if "host" not in normalized.columns:
            normalized["host"] = normalized["destination_ip"].astype(str)
        return normalized

    def _host_from_destination(self, value: object) -> str:
        if pd.isna(value) or not str(value).strip():
            return "unknown_host"
        return str(value).strip()

