from pathlib import Path

from graph_builder import build_graph_tables
from graph_summary import summarize_graph
from temporal_builder import build_temporal_edges
from visualize_graph import visualize_graph


WINDOW_MINUTES = 5
MAX_VISUAL_EDGES = 80


GRAPH_RUNS = [
    {
        "name": "sample",
        "input": Path("data/processed/clean_logs.csv"),
        "outdir": Path("data/graph/entity_expanded"),
        "report": Path("reports/sample_entity_expanded_graph.png"),
    },
    {
        "name": "cicids",
        "input": Path("data/processed/cicids_clean_logs.csv"),
        "outdir": Path("data/graph/cicids_entity_expanded"),
        "report": Path("reports/cicids_entity_expanded_graph.png"),
    },
]


def run_graph_expansion() -> list[dict[str, object]]:
    results = []
    for graph_run in GRAPH_RUNS:
        outdir = graph_run["outdir"]
        nodes, edges = build_graph_tables(graph_run["input"], outdir, include_entity_edges=True)
        temporal_edges = build_temporal_edges(
            outdir / "edge_table.csv",
            outdir / "temporal_edges.csv",
            window_minutes=WINDOW_MINUTES,
        )
        summary = summarize_graph(
            outdir / "node_table.csv",
            outdir / "edge_table.csv",
            outdir / "graph_summary.json",
        )
        visualize_graph(
            outdir / "node_table.csv",
            outdir / "edge_table.csv",
            graph_run["report"],
            max_edges=MAX_VISUAL_EDGES,
        )
        results.append(
            {
                "name": graph_run["name"],
                "nodes": len(nodes),
                "edges": len(edges),
                "temporal_edges": len(temporal_edges),
                "has_entity_edges": summary["has_entity_edges"],
                "outdir": str(outdir),
                "report": str(graph_run["report"]),
            }
        )
    return results


def main() -> None:
    for result in run_graph_expansion():
        print(
            f"{result['name']}: nodes={result['nodes']}, edges={result['edges']}, "
            f"temporal_edges={result['temporal_edges']}, has_entity_edges={result['has_entity_edges']}, "
            f"outdir={result['outdir']}, report={result['report']}"
        )


if __name__ == "__main__":
    main()
