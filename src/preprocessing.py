import argparse
from pathlib import Path

import pandas as pd

from utils import ensure_parent_dir, normalize_text


REQUIRED_COLUMNS = [
    "timestamp",
    "src_ip",
    "dst_ip",
    "user",
    "host",
    "event_type",
    "action",
    "label",
    "attack_type",
]


def validate_columns(df: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {missing}")


def preprocess_logs(input_path: str | Path, output_path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    validate_columns(df)

    # Real exports can mix ISO-8601 UTC timestamps with local-style timestamps.
    # Normalize both forms to UTC-naive values so sorting and CSV output remain stable.
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="mixed", errors="coerce", utc=True).dt.tz_localize(None)
    if df["timestamp"].isna().any():
        invalid_count = int(df["timestamp"].isna().sum())
        raise ValueError(f"Found {invalid_count} rows with invalid timestamps")

    df["user"] = df["user"].fillna("unknown_user").replace("", "unknown_user")
    df["host"] = df["host"].fillna("unknown_host").replace("", "unknown_host")
    df["event_type"] = df["event_type"].apply(normalize_text)
    df["action"] = df["action"].apply(normalize_text)

    df = df.drop_duplicates().sort_values("timestamp").reset_index(drop=True)
    df.insert(0, "source_log_id", [f"log:{idx + 1:06d}" for idx in range(len(df))])

    ensure_parent_dir(output_path)
    df.to_csv(output_path, index=False, date_format="%Y-%m-%dT%H:%M:%S")
    return df


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean CSV cybersecurity logs.")
    parser.add_argument("--input", required=True, help="Path to the raw CSV log file.")
    parser.add_argument("--output", required=True, help="Path for clean_logs.csv.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    preprocess_logs(args.input, args.output)


if __name__ == "__main__":
    main()
