import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dataset_adapters import STANDARD_EVENT_SCHEMA
from run_cicids_pipeline import run_pipeline


RAW_INPUT = PROJECT_ROOT / "data" / "raw" / "cicids_sample.csv"
ADAPTED_OUTPUT = PROJECT_ROOT / "data" / "raw" / "adapted_cicids_logs.csv"
CLEAN_OUTPUT = PROJECT_ROOT / "data" / "processed" / "cicids_clean_logs.csv"
GRAPH_DIR = PROJECT_ROOT / "data" / "graph" / "cicids"
NODE_TABLE = GRAPH_DIR / "node_table.csv"
EDGE_TABLE = GRAPH_DIR / "edge_table.csv"
TEMPORAL_EDGES = GRAPH_DIR / "temporal_edges.csv"


@pytest.fixture(scope="module", autouse=True)
def cicids_pipeline_outputs():
    run_pipeline(window_minutes=5)


def test_cicids_sample_and_pipeline_outputs_exist():
    assert RAW_INPUT.exists()
    assert ADAPTED_OUTPUT.exists()
    assert CLEAN_OUTPUT.exists()
    assert NODE_TABLE.exists()
    assert EDGE_TABLE.exists()
    assert TEMPORAL_EDGES.exists()


def test_cicids_adapted_output_uses_standard_event_schema():
    adapted_df = pd.read_csv(ADAPTED_OUTPUT)

    assert list(adapted_df.columns) == STANDARD_EVENT_SCHEMA
    assert len(adapted_df) >= 20


def test_cicids_label_and_event_normalization():
    adapted_df = pd.read_csv(ADAPTED_OUTPUT)

    benign_rows = adapted_df[adapted_df["attack_type"] == "none"]
    attack_rows = adapted_df[adapted_df["attack_type"] != "none"]

    assert not benign_rows.empty
    assert (benign_rows["label"] == "normal").all()
    assert not attack_rows.empty
    assert (attack_rows["label"] == "attack").all()
    assert set(adapted_df["event_type"]) == {"connect"}
    assert set(adapted_df["action"]) == {"allowed"}


def test_cicids_graph_and_temporal_outputs_are_valid():
    edge_df = pd.read_csv(EDGE_TABLE)
    temporal_df = pd.read_csv(TEMPORAL_EDGES)

    assert edge_df["source"].notna().all()
    assert edge_df["target"].notna().all()
    assert (edge_df["source"].astype(str).str.strip() != "").all()
    assert (edge_df["target"].astype(str).str.strip() != "").all()
    assert temporal_df["window_id"].notna().all()
    assert (temporal_df["window_id"].astype(str).str.strip() != "").all()
