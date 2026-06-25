import argparse
import json
import sys
from pathlib import Path

import pandas as pd


REQUIRED_FILES = [
    "node_mapping.json",
    "edge_index.csv",
    "node_features.csv",
    "edge_features.csv",
    "labels.csv",
    "graph_metadata.json",
]


def validate_gnn_export(output_dir: str | Path) -> dict:
    output_dir = Path(output_dir)
    errors: list[str] = []

    for file_name in REQUIRED_FILES:
        if not (output_dir / file_name).exists():
            errors.append(f"Missing required file: {file_name}")

    if errors:
        return {"valid": False, "errors": errors}

    with (output_dir / "node_mapping.json").open("r", encoding="utf-8") as mapping_file:
        node_mapping = json.load(mapping_file)
    edge_index = pd.read_csv(output_dir / "edge_index.csv")
    node_features = pd.read_csv(output_dir / "node_features.csv")
    edge_features = pd.read_csv(output_dir / "edge_features.csv")
    labels = pd.read_csv(output_dir / "labels.csv")
    with (output_dir / "graph_metadata.json").open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)

    mapping_indices = sorted(int(index) for index in node_mapping.values())
    expected_indices = list(range(len(mapping_indices)))
    if mapping_indices != expected_indices:
        errors.append("node_mapping.json indices are not continuous from 0 to N-1")

    node_indices = set(node_features["node_idx"].astype(int))
    if node_features["node_idx"].duplicated().any():
        errors.append("node_features.csv contains duplicate node_idx values")

    if set(edge_index["source_idx"].astype(int)) - node_indices:
        errors.append("edge_index.csv contains source_idx values missing from node_features.csv")
    if set(edge_index["target_idx"].astype(int)) - node_indices:
        errors.append("edge_index.csv contains target_idx values missing from node_features.csv")

    if len(edge_features) != len(edge_index):
        errors.append("edge_features.csv and edge_index.csv row counts differ")

    if set(labels["binary_target"].astype(int).unique()) - {0, 1}:
        errors.append("labels.csv contains binary_target values outside {0, 1}")

    if int(metadata.get("total_nodes", -1)) != len(node_features):
        errors.append("graph_metadata total_nodes does not equal len(node_features)")
    if int(metadata.get("total_edges", -1)) != len(edge_index):
        errors.append("graph_metadata total_edges does not equal len(edge_index)")

    return {"valid": not errors, "errors": errors}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a GNN-ready graph export directory.")
    parser.add_argument("--input-dir", required=True, help="GNN export directory to validate.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = validate_gnn_export(args.input_dir)
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["valid"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
