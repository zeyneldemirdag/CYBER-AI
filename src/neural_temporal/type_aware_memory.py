from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

try:
    import torch
except ImportError:  # pragma: no cover - torch is expected in neural temporal sprints
    torch = None


SUPPORTED_NODE_TYPES = ["IP", "User", "Host", "Process", "Path", "Domain", "Port", "Unknown"]


def infer_node_type(node_id: str) -> str:
    value = str(node_id).strip()
    lower = value.lower()
    if lower.startswith("ip:") or _looks_like_ip(value):
        return "IP"
    if lower.startswith("user:") or "user" in lower:
        return "User"
    if lower.startswith("host:") or "host" in lower:
        return "Host"
    if lower.startswith("process:") or lower.endswith(".exe"):
        return "Process"
    if lower.startswith("path:") or lower.startswith("/"):
        return "Path"
    if lower.startswith("domain:") or "." in lower and not _looks_like_ip(value):
        return "Domain"
    if lower.startswith("port:") or lower.isdigit():
        return "Port"
    return "Unknown"


def build_node_type_table(node_index_df: pd.DataFrame) -> pd.DataFrame:
    if "node_id" not in node_index_df.columns:
        raise ValueError("node_index_df must include node_id")
    table = node_index_df.copy()
    if "node_index" not in table.columns:
        table["node_index"] = range(len(table))
    table["node_type"] = table["node_id"].map(infer_node_type)
    return table[["node_index", "node_id", "node_type"]]


def create_type_aware_initial_memory(
    num_nodes: int,
    node_type_table: pd.DataFrame,
    memory_dim: int,
    seed: int = 42,
):
    rng = np.random.default_rng(seed)
    type_vectors = {
        node_type: rng.normal(0.0, 0.05, size=memory_dim).astype(np.float32)
        for node_type in SUPPORTED_NODE_TYPES
    }
    memory = np.zeros((num_nodes, memory_dim), dtype=np.float32)
    for row in node_type_table.itertuples(index=False):
        idx = int(getattr(row, "node_index"))
        if 0 <= idx < num_nodes:
            memory[idx] = type_vectors.get(getattr(row, "node_type"), type_vectors["Unknown"])
    if torch is not None:
        return torch.tensor(memory, dtype=torch.float32)
    return memory


def report_node_type_distribution(node_type_table: pd.DataFrame, output_path: str | Path) -> pd.DataFrame:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    distribution = node_type_table["node_type"].value_counts().rename_axis("node_type").reset_index(name="count")
    distribution.to_csv(output_path, index=False)
    return distribution


def _looks_like_ip(value: str) -> bool:
    parts = value.replace("ip:", "").split(".")
    if len(parts) != 4:
        return False
    try:
        return all(0 <= int(part) <= 255 for part in parts)
    except ValueError:
        return False
