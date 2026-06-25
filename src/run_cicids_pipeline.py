from pathlib import Path

import pandas as pd

from dataset_adapters import CICIDSAdapter
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


RAW_INPUT = Path("data/raw/cicids_sample.csv")
ADAPTED_OUTPUT = Path("data/raw/adapted_cicids_logs.csv")
CLEAN_OUTPUT = Path("data/processed/cicids_clean_logs.csv")
GRAPH_DIR = Path("data/graph/cicids")
TEMPORAL_OUTPUT = GRAPH_DIR / "temporal_edges.csv"


def run_pipeline(window_minutes: int = 5) -> dict[str, object]:
    raw_df = pd.read_csv(RAW_INPUT)

    adapted_df = CICIDSAdapter().run(RAW_INPUT, ADAPTED_OUTPUT)
    clean_df = preprocess_logs(ADAPTED_OUTPUT, CLEAN_OUTPUT)
    node_df, edge_df = build_graph_tables(CLEAN_OUTPUT, GRAPH_DIR)
    temporal_df = build_temporal_edges(GRAPH_DIR / "edge_table.csv", TEMPORAL_OUTPUT, window_minutes=window_minutes)

    return {
        "raw_rows": len(raw_df),
        "adapted_rows": len(adapted_df),
        "clean_rows": len(clean_df),
        "nodes": len(node_df),
        "edges": len(edge_df),
        "temporal_edges": len(temporal_df),
        "label_distribution": clean_df["label"].value_counts().to_dict(),
        "attack_type_distribution": clean_df["attack_type"].value_counts().to_dict(),
    }


def print_summary(summary: dict[str, object]) -> None:
    print("CICIDS pipeline summary")
    print(f"raw rows: {summary['raw_rows']}")
    print(f"adapted rows: {summary['adapted_rows']}")
    print(f"clean rows: {summary['clean_rows']}")
    print(f"nodes: {summary['nodes']}")
    print(f"edges: {summary['edges']}")
    print(f"temporal edges: {summary['temporal_edges']}")
    print(f"label distribution: {summary['label_distribution']}")
    print(f"attack_type distribution: {summary['attack_type_distribution']}")


def main() -> None:
    print_summary(run_pipeline(window_minutes=5))


if __name__ == "__main__":
    main()
