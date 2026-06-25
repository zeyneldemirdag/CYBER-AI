from pathlib import Path

import pandas as pd

from dataset_adapters import CloudflareFirewallAdapter
from graph_builder import build_graph_tables
from preprocessing import preprocess_logs
from temporal_builder import build_temporal_edges


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_INPUT = PROJECT_ROOT / "data" / "raw" / "cloudflare_firewall_events.json"
ADAPTED_OUTPUT = PROJECT_ROOT / "data" / "raw" / "adapted_cloudflare_logs.csv"
CLEAN_OUTPUT = PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv"
GRAPH_DIR = PROJECT_ROOT / "data" / "graph" / "cloudflare"
TEMPORAL_OUTPUT = GRAPH_DIR / "temporal_edges.csv"


def run_cloudflare_pipeline() -> dict[str, object]:
    adapter = CloudflareFirewallAdapter()
    adapted = adapter.run(RAW_INPUT, ADAPTED_OUTPUT)
    clean = preprocess_logs(ADAPTED_OUTPUT, CLEAN_OUTPUT)
    nodes, edges = build_graph_tables(CLEAN_OUTPUT, GRAPH_DIR)
    temporal_edges = build_temporal_edges(GRAPH_DIR / "edge_table.csv", TEMPORAL_OUTPUT, window_minutes=5)

    summary = {
        "raw_rows": len(adapter.load(RAW_INPUT)),
        "adapted_rows": len(adapted),
        "clean_rows": len(clean),
        "nodes": len(nodes),
        "edges": len(edges),
        "temporal_edges": len(temporal_edges),
        "label_distribution": clean["label"].value_counts().to_dict(),
        "action_distribution": clean["action"].value_counts().to_dict(),
        "attack_type_distribution": clean["attack_type"].value_counts().to_dict(),
        "graph_output": str(GRAPH_DIR.relative_to(PROJECT_ROOT)),
    }

    print(f"raw_rows={summary['raw_rows']}")
    print(f"adapted_rows={summary['adapted_rows']}")
    print(f"clean_rows={summary['clean_rows']}")
    print(f"nodes={summary['nodes']}")
    print(f"edges={summary['edges']}")
    print(f"temporal_edges={summary['temporal_edges']}")
    print(f"label_distribution={summary['label_distribution']}")
    print(f"action_distribution={summary['action_distribution']}")
    print(f"attack_type_distribution={summary['attack_type_distribution']}")
    print(f"graph_output={summary['graph_output']}")
    return summary


if __name__ == "__main__":
    run_cloudflare_pipeline()
