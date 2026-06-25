import argparse
from pathlib import Path

import pandas as pd

from utils import edge_type_from_event, ensure_dir, normalize_text, prefixed_node_id


NODE_COLUMNS = ["node_id", "node_type", "raw_value"]
EDGE_COLUMNS = [
    "source",
    "target",
    "edge_type",
    "timestamp",
    "label",
    "attack_type",
    "source_log_id",
]


def build_nodes(clean_logs: pd.DataFrame) -> pd.DataFrame:
    nodes: dict[str, dict[str, str]] = {}

    def add_node(node_id: str, node_type: str, raw_value: object) -> None:
        nodes[node_id] = {
            "node_id": node_id,
            "node_type": node_type,
            "raw_value": str(raw_value),
        }

    for _, row in clean_logs.iterrows():
        for column in ("src_ip", "dst_ip"):
            value = row[column] if pd.notna(row[column]) and str(row[column]).strip() else "unknown_ip"
            add_node(prefixed_node_id("ip", value, "unknown_ip"), "IP", value)

        user_value = row["user"] if pd.notna(row["user"]) and str(row["user"]).strip() else "unknown_user"
        host_value = row["host"] if pd.notna(row["host"]) and str(row["host"]).strip() else "unknown_host"
        add_node(prefixed_node_id("user", user_value, "unknown_user"), "User", user_value)
        add_node(prefixed_node_id("host", host_value, "unknown_host"), "Host", host_value)
        add_node(f"event:{row['source_log_id']}", "Event", row["source_log_id"])

    return pd.DataFrame(nodes.values(), columns=NODE_COLUMNS).sort_values("node_id").reset_index(drop=True)


def build_edges(clean_logs: pd.DataFrame) -> pd.DataFrame:
    edges: list[dict[str, str]] = []

    for _, row in clean_logs.iterrows():
        source_log_id = row["source_log_id"]
        event_node = f"event:{source_log_id}"
        edge_type = edge_type_from_event(row["event_type"])
        metadata = {
            "edge_type": edge_type,
            "timestamp": row["timestamp"],
            "label": row["label"],
            "attack_type": row["attack_type"],
            "source_log_id": source_log_id,
        }

        src_ip_node = prefixed_node_id("ip", row["src_ip"], "unknown_ip")
        dst_ip_node = prefixed_node_id("ip", row["dst_ip"], "unknown_ip")
        user_node = prefixed_node_id("user", row["user"], "unknown_user")
        host_node = prefixed_node_id("host", row["host"], "unknown_host")

        # Event-centered edges preserve every log row while connecting all four node families.
        edges.extend(
            [
                {"source": src_ip_node, "target": event_node, **metadata},
                {"source": user_node, "target": event_node, **metadata},
                {"source": event_node, "target": host_node, **metadata},
                {"source": event_node, "target": dst_ip_node, **metadata},
            ]
        )

    return pd.DataFrame(edges, columns=EDGE_COLUMNS)


def build_entity_edges(clean_logs: pd.DataFrame) -> pd.DataFrame:
    edges: list[dict[str, str]] = []

    for _, row in clean_logs.iterrows():
        source_log_id = row["source_log_id"]
        metadata = {
            "timestamp": row["timestamp"],
            "label": row["label"],
            "attack_type": row["attack_type"],
            "source_log_id": source_log_id,
        }

        user_value = normalize_text(row["user"], default="unknown_user")
        host_value = normalize_text(row["host"], default="unknown_host")
        src_ip_value = normalize_text(row["src_ip"], default="unknown_ip")
        dst_ip_value = normalize_text(row["dst_ip"], default="unknown_ip")

        user_node = prefixed_node_id("user", user_value, "unknown_user")
        host_node = prefixed_node_id("host", host_value, "unknown_host")
        src_ip_node = prefixed_node_id("ip", src_ip_value, "unknown_ip")
        dst_ip_node = prefixed_node_id("ip", dst_ip_value, "unknown_ip")

        candidate_edges = []
        if user_value != "unknown_user" and host_value != "unknown_host":
            candidate_edges.append((user_node, host_node, "user_to_host"))
        if src_ip_value != "unknown_ip" and dst_ip_value != "unknown_ip":
            candidate_edges.append((src_ip_node, dst_ip_node, "src_ip_to_dst_ip"))
        if user_value != "unknown_user" and dst_ip_value != "unknown_ip":
            candidate_edges.append((user_node, dst_ip_node, "user_to_dst_ip"))
        if host_value != "unknown_host" and dst_ip_value != "unknown_ip":
            candidate_edges.append((host_node, dst_ip_node, "host_to_dst_ip"))

        for source, target, edge_type in candidate_edges:
            if source == target:
                continue
            edges.append({"source": source, "target": target, "edge_type": edge_type, **metadata})

    return pd.DataFrame(edges, columns=EDGE_COLUMNS)


def build_graph_tables(
    input_path: str | Path,
    outdir: str | Path,
    include_entity_edges: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    clean_logs = pd.read_csv(input_path)
    if "source_log_id" not in clean_logs.columns:
        raise ValueError("clean_logs.csv must include source_log_id. Run preprocessing.py first.")

    nodes = build_nodes(clean_logs)
    edges = build_edges(clean_logs)
    if include_entity_edges:
        edges = pd.concat([edges, build_entity_edges(clean_logs)], ignore_index=True)

    outdir = Path(outdir)
    ensure_dir(outdir)
    nodes.to_csv(outdir / "node_table.csv", index=False)
    edges.to_csv(outdir / "edge_table.csv", index=False)
    return nodes, edges


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build graph node and edge tables from clean logs.")
    parser.add_argument("--input", required=True, help="Path to data/processed/clean_logs.csv.")
    parser.add_argument("--outdir", required=True, help="Directory for node_table.csv and edge_table.csv.")
    parser.add_argument(
        "--include-entity-edges",
        action="store_true",
        help="Add optional direct entity-to-entity edges for Sprint-3 graph expansion.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_graph_tables(args.input, args.outdir, include_entity_edges=args.include_entity_edges)


if __name__ == "__main__":
    main()
