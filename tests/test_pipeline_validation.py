import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


RAW_LOGS = PROJECT_ROOT / "data" / "raw" / "sample_logs.csv"
CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "clean_logs.csv"
GRAPH_DIR = PROJECT_ROOT / "data" / "graph"
NODE_TABLE = GRAPH_DIR / "node_table.csv"
EDGE_TABLE = GRAPH_DIR / "edge_table.csv"
TEMPORAL_EDGES = GRAPH_DIR / "temporal_edges.csv"


def run_pipeline() -> None:
    preprocess_logs(RAW_LOGS, CLEAN_LOGS)
    build_graph_tables(CLEAN_LOGS, GRAPH_DIR)
    build_temporal_edges(EDGE_TABLE, TEMPORAL_EDGES, window_minutes=5)


def has_attack_chain(clean_logs: pd.DataFrame) -> bool:
    attack_logs = clean_logs[
        (clean_logs["label"] == "attack")
        & (clean_logs["user"] == "mallory")
    ].sort_values("timestamp")

    sequence = attack_logs["event_type"].tolist()
    expected = ["failed_login", "failed_login", "login", "lateral_connection"]
    return sequence[:4] == expected


def test_sprint_1_pipeline_outputs_and_validation_rules():
    run_pipeline()

    assert CLEAN_LOGS.exists()
    assert NODE_TABLE.exists()
    assert EDGE_TABLE.exists()
    assert TEMPORAL_EDGES.exists()

    clean_logs = pd.read_csv(CLEAN_LOGS, parse_dates=["timestamp"])
    edges = pd.read_csv(EDGE_TABLE)
    temporal_edges = pd.read_csv(TEMPORAL_EDGES)

    assert clean_logs["timestamp"].is_monotonic_increasing
    assert edges["source"].notna().all()
    assert edges["target"].notna().all()
    assert (edges["source"].astype(str).str.strip() != "").all()
    assert (edges["target"].astype(str).str.strip() != "").all()
    assert temporal_edges["window_id"].notna().all()
    assert has_attack_chain(clean_logs)
