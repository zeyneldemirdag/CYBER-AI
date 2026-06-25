import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from utils import ensure_parent_dir


NODE_COLORS = {
    "IP": "#4C78A8",
    "User": "#F58518",
    "Host": "#54A24B",
    "Event": "#B279A2",
}


def visualize_graph(
    nodes_path: str | Path,
    edges_path: str | Path,
    output_path: str | Path,
    max_edges: int = 80,
) -> Path:
    nodes = pd.read_csv(nodes_path)
    edges = pd.read_csv(edges_path).head(max_edges)

    graph = nx.DiGraph()
    node_types = dict(zip(nodes["node_id"], nodes["node_type"]))
    for node_id, node_type in node_types.items():
        graph.add_node(node_id, node_type=node_type)

    for _, row in edges.iterrows():
        graph.add_edge(row["source"], row["target"], edge_type=row["edge_type"])

    visible_nodes = [node for edge in graph.edges() for node in edge]
    graph = graph.subgraph(visible_nodes).copy()
    layout = nx.spring_layout(graph, seed=42)
    colors = [NODE_COLORS.get(graph.nodes[node].get("node_type"), "#BAB0AC") for node in graph.nodes()]

    plt.figure(figsize=(12, 8))
    nx.draw_networkx_nodes(graph, layout, node_size=500, node_color=colors, alpha=0.9)
    nx.draw_networkx_edges(graph, layout, arrows=True, arrowsize=12, width=1.1, alpha=0.45)

    if graph.number_of_nodes() <= 35:
        nx.draw_networkx_labels(graph, layout, font_size=7)

    plt.axis("off")
    plt.tight_layout()

    output_path = Path(output_path)
    ensure_parent_dir(output_path)
    plt.savefig(output_path, dpi=160)
    plt.close()
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a lightweight PNG visualization for graph CSV tables.")
    parser.add_argument("--nodes", required=True, help="Path to node_table.csv.")
    parser.add_argument("--edges", required=True, help="Path to edge_table.csv.")
    parser.add_argument("--output", required=True, help="Path for output PNG.")
    parser.add_argument("--max-edges", type=int, default=80, help="Maximum number of edges to draw.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    visualize_graph(args.nodes, args.edges, args.output, max_edges=args.max_edges)


if __name__ == "__main__":
    main()
