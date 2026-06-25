from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd

from utils import prefixed_node_id


EDGE_COLUMNS = ["source", "target", "edge_type", "timestamp", "label", "attack_type", "source_log_id"]


def _token(prefix: str, value: object) -> str:
    normalized = str(value or "").strip().lower()
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:{digest}"


def _known(value: object, unknown: str) -> bool:
    text = str(value or "").strip().lower()
    return bool(text and text not in {unknown, "unknown", "-", "nan"})


def expand_windows_process_graph(clean_logs_path: str | Path, graph_dir: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    clean = pd.read_csv(clean_logs_path)
    graph_dir = Path(graph_dir)
    nodes = pd.read_csv(graph_dir / "node_table.csv")
    edges = pd.read_csv(graph_dir / "edge_table.csv")
    node_records = {row["node_id"]: row.to_dict() for _, row in nodes.iterrows()}
    extra_edges: list[dict[str, object]] = []

    def add_node(node_id: str, node_type: str, raw_value: object) -> None:
        node_records[node_id] = {"node_id": node_id, "node_type": node_type, "raw_value": str(raw_value)}

    def add_edge(source: str, target: str, edge_type: str, row: pd.Series) -> None:
        if source == target:
            return
        extra_edges.append(
            {
                "source": source,
                "target": target,
                "edge_type": edge_type,
                "timestamp": row["timestamp"],
                "label": row["label"],
                "attack_type": row["attack_type"],
                "source_log_id": row["source_log_id"],
            }
        )

    for _, row in clean.iterrows():
        process_guid = row.get("process_guid", "unknown_process_guid")
        process_name = row.get("process_name", "unknown_process")
        process_node = None
        binary_node = None
        if _known(process_name, "unknown_process"):
            binary_node = _token("binary", process_name)
            add_node(binary_node, "Binary", process_name)
        if _known(process_guid, "unknown_process_guid"):
            process_node = _token("process", process_guid)
            add_node(process_node, "Process", process_guid)
            if binary_node:
                add_edge(binary_node, process_node, "BINARY_INSTANCE", row)
            add_edge(process_node, prefixed_node_id("host", row["host"], "unknown_host"), "PROCESS_ON_HOST", row)
            if _known(row.get("user"), "unknown_user"):
                add_edge(prefixed_node_id("user", row["user"], "unknown_user"), process_node, "USER_STARTED_PROCESS", row)

        actor_node = process_node or binary_node
        parent_guid = row.get("parent_process_guid", "unknown_process_guid")
        parent_name = row.get("parent_process_name", "unknown_process")
        parent_node = None
        if _known(parent_guid, "unknown_process_guid"):
            parent_node = _token("process", parent_guid)
            add_node(parent_node, "Process", parent_guid)
        elif _known(parent_name, "unknown_process"):
            parent_node = _token("binary", parent_name)
            add_node(parent_node, "Binary", parent_name)
        if parent_node and actor_node:
            add_edge(parent_node, actor_node, "PARENT_OF", row)

        target_guid = row.get("target_process_guid", "unknown_process_guid")
        target_name = row.get("target_process_name", "unknown_process")
        target_node = None
        if _known(target_guid, "unknown_process_guid"):
            target_node = _token("process", target_guid)
            add_node(target_node, "Process", target_guid)
        elif _known(target_name, "unknown_process"):
            target_node = _token("binary", target_name)
            add_node(target_node, "Binary", target_name)
        if actor_node and target_node:
            add_edge(actor_node, target_node, "PROCESS_ACCESSED", row)

        if actor_node and _known(row.get("dst_ip"), "unknown_ip"):
            destination = prefixed_node_id("ip", row["dst_ip"], "unknown_ip")
            add_edge(actor_node, destination, "PROCESS_CONNECTED_TO", row)
        if actor_node and _known(row.get("target_filename"), "unknown_file"):
            file_node = _token("file", row["target_filename"])
            add_node(file_node, "File", row["target_filename"])
            add_edge(actor_node, file_node, "PROCESS_CREATED_FILE", row)
        if actor_node and _known(row.get("query_name"), "unknown_query"):
            domain_node = _token("domain", row["query_name"])
            add_node(domain_node, "Domain", row["query_name"])
            add_edge(actor_node, domain_node, "PROCESS_QUERIED_DOMAIN", row)

    expanded_nodes = pd.DataFrame(node_records.values(), columns=["node_id", "node_type", "raw_value"])
    expanded_nodes = expanded_nodes.sort_values("node_id").reset_index(drop=True)
    expanded_edges = pd.concat([edges, pd.DataFrame(extra_edges, columns=EDGE_COLUMNS)], ignore_index=True)
    expanded_nodes.to_csv(graph_dir / "node_table.csv", index=False)
    expanded_edges.to_csv(graph_dir / "edge_table.csv", index=False)
    return expanded_nodes, expanded_edges
