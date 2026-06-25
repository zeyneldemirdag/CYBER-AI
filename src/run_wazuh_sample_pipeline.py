from pathlib import Path

from dataset_adapters import WazuhAlertAdapter
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


RAW_INPUT = Path("data/raw/wazuh_sample_alerts.json")
ADAPTED_OUTPUT = Path("data/raw/adapted_wazuh_logs.csv")
CLEAN_OUTPUT = Path("data/processed/wazuh_clean_logs.csv")
GRAPH_DIR = Path("data/graph/wazuh")
TEMPORAL_OUTPUT = GRAPH_DIR / "temporal_edges.csv"


def run_pipeline(window_minutes: int = 5) -> dict[str, object]:
    adapter = WazuhAlertAdapter()
    raw_df = adapter.load(RAW_INPUT)
    adapted_df = adapter.run(RAW_INPUT, ADAPTED_OUTPUT)
    clean_df = preprocess_logs(ADAPTED_OUTPUT, CLEAN_OUTPUT)
    node_df, edge_df = build_graph_tables(CLEAN_OUTPUT, GRAPH_DIR)
    temporal_df = build_temporal_edges(GRAPH_DIR / "edge_table.csv", TEMPORAL_OUTPUT, window_minutes=window_minutes)

    summary = {
        "raw_rows": len(raw_df),
        "adapted_rows": len(adapted_df),
        "clean_rows": len(clean_df),
        "nodes": len(node_df),
        "edges": len(edge_df),
        "temporal_edges": len(temporal_df),
        "label_distribution": clean_df["label"].value_counts().to_dict(),
        "attack_type_distribution": clean_df["attack_type"].value_counts().to_dict(),
    }
    for key, value in summary.items():
        print(f"{key}={value}")
    return summary


if __name__ == "__main__":
    run_pipeline()

