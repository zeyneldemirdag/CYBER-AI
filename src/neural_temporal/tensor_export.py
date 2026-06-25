from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd


FEATURE_COLUMNS = [
    "time_delta_from_previous_event",
    "source_node_event_count_before",
    "destination_node_event_count_before",
    "edge_type_frequency_before",
    "source_degree_before",
    "destination_degree_before",
    "event_hour_sin",
    "event_hour_cos",
]


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _index(values: list[str]) -> dict[str, int]:
    return {value: idx for idx, value in enumerate(sorted(set(values)))}


def build_historical_features(events: pd.DataFrame) -> pd.DataFrame:
    events = events.copy().sort_values(["timestamp", "source_log_id", "edge_id"]).reset_index(drop=True)
    events["timestamp"] = pd.to_datetime(events["timestamp"])
    source_counts: dict[str, int] = {}
    destination_counts: dict[str, int] = {}
    edge_type_counts: dict[str, int] = {}
    source_neighbors: dict[str, set[str]] = {}
    destination_neighbors: dict[str, set[str]] = {}
    previous_timestamp = None
    rows = []

    for _, row in events.iterrows():
        source = str(row.get("source", row.get("src_ip", "unknown_source")))
        target = str(row.get("target", row.get("dst_ip", "unknown_target")))
        edge_type = str(row.get("edge_type", row.get("event_type", "unknown_event")))
        timestamp = row["timestamp"]
        delta = 0.0 if previous_timestamp is None else max(0.0, (timestamp - previous_timestamp).total_seconds())
        hour = timestamp.hour + timestamp.minute / 60.0
        rows.append(
            {
                "time_delta_from_previous_event": delta,
                "source_node_event_count_before": source_counts.get(source, 0),
                "destination_node_event_count_before": destination_counts.get(target, 0),
                "edge_type_frequency_before": edge_type_counts.get(edge_type, 0),
                "source_degree_before": len(source_neighbors.get(source, set())),
                "destination_degree_before": len(destination_neighbors.get(target, set())),
                "event_hour_sin": math.sin(2 * math.pi * hour / 24),
                "event_hour_cos": math.cos(2 * math.pi * hour / 24),
            }
        )
        source_counts[source] = source_counts.get(source, 0) + 1
        destination_counts[target] = destination_counts.get(target, 0) + 1
        edge_type_counts[edge_type] = edge_type_counts.get(edge_type, 0) + 1
        source_neighbors.setdefault(source, set()).add(target)
        destination_neighbors.setdefault(target, set()).add(source)
        previous_timestamp = timestamp
    return pd.concat([events.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def _class_distribution(frame: pd.DataFrame) -> dict[str, object]:
    total = len(frame)
    attack = int((frame["label_binary"] == 1).sum()) if total else 0
    normal = total - attack
    attack_types = frame["attack_type"].value_counts().to_dict() if total else {}
    return {
        "total": total,
        "normal_count": normal,
        "attack_count": attack,
        "positive_ratio": attack / total if total else 0.0,
        "negative_ratio": normal / total if total else 0.0,
        "attack_type_distribution": attack_types,
        "rare_attack_types": [key for key, value in attack_types.items() if value < 50],
    }


def export_temporal_tensors(
    train_df: pd.DataFrame,
    validation_df: pd.DataFrame,
    test_df: pd.DataFrame,
    node_table_path: str | Path,
    output_dir: str | Path,
    split_summary: dict,
    leakage_audit: dict,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    combined = pd.concat([train_df, validation_df, test_df], ignore_index=True)
    combined = build_historical_features(combined)

    nodes = pd.read_csv(node_table_path)
    node_ids = nodes["node_id"].astype(str).tolist()
    for column in ["source", "target"]:
        if column in combined.columns:
            node_ids.extend(combined[column].fillna("unknown_node").astype(str).tolist())
    node_index = _index(node_ids)
    edge_type_index = _index(combined["edge_type"].fillna("unknown_event").astype(str).tolist())

    combined["timestamp_numeric"] = pd.to_datetime(combined["timestamp"]).astype("int64") // 10**9
    combined["src_node_index"] = combined["source"].fillna("unknown_node").astype(str).map(node_index).fillna(-1).astype(int)
    combined["dst_node_index"] = combined["target"].fillna("unknown_node").astype(str).map(node_index).fillna(-1).astype(int)
    combined["edge_type_index"] = combined["edge_type"].fillna("unknown_event").astype(str).map(edge_type_index).astype(int)
    combined["label_binary"] = combined["label"].apply(lambda value: 1 if str(value).lower() == "attack" else 0)

    export_columns = [
        "event_index",
        "source_log_id",
        "timestamp",
        "timestamp_numeric",
        "src_node_index",
        "dst_node_index",
        "edge_type_index",
        "label_binary",
        "attack_type",
        "split",
        *FEATURE_COLUMNS,
    ]
    combined[export_columns].to_csv(output_dir / "temporal_events.csv", index=False)
    combined[combined["split"] == "train"][export_columns].to_csv(output_dir / "train_events.csv", index=False)
    combined[combined["split"] == "validation"][export_columns].to_csv(output_dir / "validation_events.csv", index=False)
    combined[combined["split"] == "test"][export_columns].to_csv(output_dir / "test_events.csv", index=False)

    node_type_lookup = nodes.set_index("node_id")["node_type"].to_dict() if "node_type" in nodes.columns else {}
    node_index_df = pd.DataFrame({"node_id": list(node_index.keys()), "node_index": list(node_index.values())})
    node_index_df["node_type"] = node_index_df["node_id"].map(node_type_lookup).fillna("Unknown")
    node_index_df.to_csv(output_dir / "node_index.csv", index=False)
    pd.DataFrame(
        [{"edge_type": key, "edge_type_index": value} for key, value in edge_type_index.items()]
    ).to_csv(output_dir / "edge_type_index.csv", index=False)

    feature_schema = {
        "feature_names": FEATURE_COLUMNS,
        "target_names": ["label_binary"],
        "categorical_encodings": {"node_index": "integer lookup", "edge_type_index": "integer lookup"},
        "normalization_plan": "Fit normalization on train split only in future model training.",
        "feature_count": len(FEATURE_COLUMNS),
        "label_excluded_from_features": True,
    }
    class_distribution = {
        "overall": _class_distribution(combined),
        "by_split": {split: _class_distribution(combined[combined["split"] == split]) for split in ["train", "validation", "test"]},
        "recommended_metrics": ["precision", "recall", "F1", "PR-AUC", "ROC-AUC with caution", "confusion matrix", "per-class metrics"],
        "recommendations": [
            "Use class weights in future supervised training.",
            "Consider focal loss as optional future work.",
            "Use weighted samplers only if chronology is preserved.",
            "Do not oversample before chronological split.",
            "Report macro and weighted metrics.",
        ],
    }
    manifest = {
        "temporal_events": "temporal_events.csv",
        "train_events": "train_events.csv",
        "validation_events": "validation_events.csv",
        "test_events": "test_events.csv",
        "feature_schema": "feature_schema.json",
        "feature_columns": FEATURE_COLUMNS,
        "label_excluded_from_features": True,
        "row_count": len(combined),
    }

    _write_json(output_dir / "feature_schema.json", feature_schema)
    _write_json(output_dir / "split_summary.json", split_summary)
    _write_json(output_dir / "leakage_audit.json", leakage_audit)
    _write_json(output_dir / "class_distribution.json", class_distribution)
    _write_json(output_dir / "export_manifest.json", manifest)
    return {
        "status": "completed",
        "output_dir": str(output_dir),
        "feature_columns": FEATURE_COLUMNS,
        "class_distribution": class_distribution,
        "manifest": manifest,
        "combined_events": combined,
    }
