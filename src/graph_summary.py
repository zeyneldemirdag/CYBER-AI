import argparse
import json
from pathlib import Path

import pandas as pd

from utils import ensure_parent_dir


ENTITY_EDGE_TYPES = {
    "user_to_host",
    "src_ip_to_dst_ip",
    "user_to_dst_ip",
    "host_to_dst_ip",
}


def _count_values(series: pd.Series) -> dict[str, int]:
    return {str(key): int(value) for key, value in series.value_counts().to_dict().items()}


def summarize_graph(nodes_path: str | Path, edges_path: str | Path, output_path: str | Path) -> dict[str, object]:
    nodes = pd.read_csv(nodes_path)
    edges = pd.read_csv(edges_path)

    edge_type_counts = _count_values(edges["edge_type"])
    summary = {
        "total_nodes": int(len(nodes)),
        "total_edges": int(len(edges)),
        "node_type_counts": _count_values(nodes["node_type"]),
        "edge_type_counts": edge_type_counts,
        "label_counts": _count_values(edges["label"]),
        "attack_type_counts": _count_values(edges["attack_type"]),
        "has_entity_edges": bool(ENTITY_EDGE_TYPES.intersection(edge_type_counts)),
    }

    ensure_parent_dir(output_path)
    with Path(output_path).open("w", encoding="utf-8") as output_file:
        json.dump(summary, output_file, indent=2, sort_keys=True)
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a JSON summary for graph node and edge tables.")
    parser.add_argument("--nodes", required=True, help="Path to node_table.csv.")
    parser.add_argument("--edges", required=True, help="Path to edge_table.csv.")
    parser.add_argument("--output", required=True, help="Path for graph_summary.json.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summarize_graph(args.nodes, args.edges, args.output)


if __name__ == "__main__":
    main()
