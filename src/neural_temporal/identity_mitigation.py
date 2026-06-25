from __future__ import annotations

import random

import pandas as pd


NODE_COLUMNS = ("src_node_index", "dst_node_index")


def apply_identity_mitigation(
    events_df: pd.DataFrame,
    strategy: str,
    config: dict | None = None,
    split: str = "train",
) -> tuple[pd.DataFrame, dict[str, object]]:
    config = config or {}
    transformed = events_df.copy()
    report: dict[str, object] = {"strategy": strategy, "split": split, "changed_rows": 0}

    if strategy in {"none", ""}:
        report["status"] = "unchanged"
        return transformed, report

    if strategy in {"mask_all", "identity_free"}:
        for column in NODE_COLUMNS:
            transformed[column] = 0
        report.update({"unknown_node_index": 0, "changed_rows": int(len(transformed)), "status": "applied"})
        return transformed, report

    if strategy == "hash_bucket":
        bucket_count = int(config.get("bucket_count", 128))
        if bucket_count <= 0:
            raise ValueError("bucket_count must be positive")
        for column in NODE_COLUMNS:
            transformed[column] = transformed[column].astype(int).map(lambda value: int(value) % bucket_count)
        report.update({"bucket_count": bucket_count, "changed_rows": int(len(transformed)), "status": "applied"})
        return transformed, report

    if strategy == "frequency_cap":
        top_k = int(config.get("top_k", 256))
        rare_index = int(config.get("rare_node_index", top_k))
        counts = pd.concat([events_df["src_node_index"], events_df["dst_node_index"]]).astype(int).value_counts()
        keep = set(counts.head(top_k).index.astype(int).tolist())
        node_map = {node: idx for idx, node in enumerate(sorted(keep))}
        for column in NODE_COLUMNS:
            transformed[column] = transformed[column].astype(int).map(lambda value: node_map.get(int(value), rare_index))
        report.update({"top_k": top_k, "rare_node_index": rare_index, "changed_rows": int(len(transformed)), "status": "applied"})
        return transformed, report

    if strategy == "node_dropout_train_only":
        probability = float(config.get("dropout_probability", 0.2))
        seed = int(config.get("seed", 42))
        if split != "train":
            report["status"] = "skipped_non_train_split"
            return transformed, report
        rng = random.Random(seed)
        changed = 0
        for idx in transformed.index:
            if rng.random() < probability:
                transformed.at[idx, "src_node_index"] = 0
                transformed.at[idx, "dst_node_index"] = 0
                changed += 1
        report.update({"dropout_probability": probability, "seed": seed, "changed_rows": changed, "status": "applied"})
        return transformed, report

    raise ValueError(f"Unsupported identity mitigation strategy: {strategy}")
