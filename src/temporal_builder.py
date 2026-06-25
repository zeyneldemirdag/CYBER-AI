import argparse
from pathlib import Path

import pandas as pd

from utils import ensure_parent_dir


TEMPORAL_EDGE_COLUMNS = [
    "source",
    "target",
    "edge_type",
    "timestamp",
    "window_id",
    "label",
    "attack_type",
    "source_log_id",
]


def add_temporal_windows(edges: pd.DataFrame, window_minutes: int = 5) -> pd.DataFrame:
    if window_minutes <= 0:
        raise ValueError("window_minutes must be greater than zero")

    edges = edges.copy()
    edges["timestamp"] = pd.to_datetime(edges["timestamp"], errors="coerce")
    if edges["timestamp"].isna().any():
        invalid_count = int(edges["timestamp"].isna().sum())
        raise ValueError(f"Found {invalid_count} edges with invalid timestamps")

    edges = edges.sort_values("timestamp").reset_index(drop=True)
    start_time = edges["timestamp"].min()
    elapsed_minutes = (edges["timestamp"] - start_time).dt.total_seconds() // 60
    edges["window_id"] = (elapsed_minutes // window_minutes).astype(int).map(lambda idx: f"window_{idx:06d}")

    return edges[TEMPORAL_EDGE_COLUMNS]


def build_temporal_edges(
    input_path: str | Path,
    output_path: str | Path,
    window_minutes: int = 5,
) -> pd.DataFrame:
    edges = pd.read_csv(input_path)
    temporal_edges = add_temporal_windows(edges, window_minutes=window_minutes)

    ensure_parent_dir(output_path)
    temporal_edges.to_csv(output_path, index=False, date_format="%Y-%m-%dT%H:%M:%S")
    return temporal_edges


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Assign graph edges to temporal windows.")
    parser.add_argument("--input", required=True, help="Path to data/graph/edge_table.csv.")
    parser.add_argument("--output", required=True, help="Path for temporal_edges.csv.")
    parser.add_argument("--window-minutes", type=int, default=5, help="Temporal window size in minutes.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_temporal_edges(args.input, args.output, args.window_minutes)


if __name__ == "__main__":
    main()
