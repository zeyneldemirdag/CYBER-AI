from pathlib import Path

from gnn.graph_exporter import export_gnn_graph
from gnn.validate_gnn_export import validate_gnn_export


GNN_EXPORTS = [
    {
        "graph_name": "sample",
        "graph_dir": Path("data/graph/entity_expanded"),
        "output_dir": Path("data/gnn/sample"),
    },
    {
        "graph_name": "cicids",
        "graph_dir": Path("data/graph/cicids_entity_expanded"),
        "output_dir": Path("data/gnn/cicids"),
    },
]


def run_sprint6_exports() -> list[dict[str, object]]:
    results = []
    for export_config in GNN_EXPORTS:
        graph_dir = export_config["graph_dir"]
        output_dir = export_config["output_dir"]
        metadata = export_gnn_graph(
            graph_dir / "node_table.csv",
            graph_dir / "edge_table.csv",
            graph_dir / "temporal_edges.csv",
            output_dir,
            export_config["graph_name"],
        )
        validation = validate_gnn_export(output_dir)
        results.append(
            {
                "graph_name": export_config["graph_name"],
                "total_nodes": metadata["total_nodes"],
                "total_edges": metadata["total_edges"],
                "total_labels": metadata["total_labels"],
                "validation_valid": validation["valid"],
                "output_dir": str(output_dir),
            }
        )
    return results


def main() -> None:
    for result in run_sprint6_exports():
        print(
            f"graph={result['graph_name']}, nodes={result['total_nodes']}, "
            f"edges={result['total_edges']}, labels={result['total_labels']}, "
            f"valid={result['validation_valid']}, output_dir={result['output_dir']}"
        )


if __name__ == "__main__":
    main()
