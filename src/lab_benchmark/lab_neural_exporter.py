from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

from .lab_leakage_audit import run_lab_leakage_audit
from .lab_splitter import create_lab_chronological_split


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FEATURE_NAMES = [
    "time_delta_from_previous_event",
    "source_node_event_count_before",
    "destination_node_event_count_before",
    "edge_type_frequency_before",
    "source_degree_before",
    "destination_degree_before",
    "event_hour_sin",
    "event_hour_cos",
    "request_path_length",
    "failed_login_count_before",
]


def export_lab_neural_temporal_dataset(
    events_df: pd.DataFrame,
    scale_name: str,
    output_root: str | Path = PROJECT_ROOT,
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15,
    dataset_name: str | None = None,
) -> dict[str, object]:
    output_root = Path(output_root)
    outdir = output_root / "data" / "neural_temporal" / (dataset_name or f"lab_benchmark_{scale_name}")
    report_dir = output_root / "reports" / "lab_benchmark_evaluation" / scale_name
    outdir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    train, validation, test, split_summary = create_lab_chronological_split(events_df, train_ratio, validation_ratio, test_ratio)
    combined = pd.concat([train, validation, test], ignore_index=True).sort_values("timestamp").reset_index(drop=True)
    temporal, node_index, edge_index = _build_temporal_events(combined)
    temporal.to_csv(outdir / "temporal_events.csv", index=False)
    node_index.to_csv(outdir / "node_index.csv", index=False)
    edge_index.to_csv(outdir / "edge_type_index.csv", index=False)
    for split_name in ["train", "validation", "test"]:
        temporal[temporal["split"] == split_name].to_csv(outdir / f"{split_name}_events.csv", index=False)
    feature_schema = {
        "feature_names": FEATURE_NAMES,
        "target_names": ["label_binary"],
        "label_excluded_from_features": True,
        "evaluation_only_excluded": ["scenario_id_for_evaluation_only", "scenario_type_for_evaluation_only", "stage_hint_for_evaluation_only"],
        "normalization_plan": "train split only via neural_temporal.experiment_dataset",
    }
    (outdir / "feature_schema.json").write_text(json.dumps(feature_schema, indent=2), encoding="utf-8")
    (outdir / "split_summary.json").write_text(json.dumps(split_summary, indent=2, default=str), encoding="utf-8")
    class_distribution = temporal.groupby(["split", "label_binary"]).size().reset_index(name="count").to_dict("records")
    (outdir / "class_distribution.json").write_text(json.dumps(class_distribution, indent=2), encoding="utf-8")
    manifest = {"scale_name": scale_name, "row_count": len(temporal), "feature_count": len(FEATURE_NAMES), "output_dir": str(outdir)}
    (outdir / "export_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    audit = run_lab_leakage_audit(temporal, FEATURE_NAMES, split_summary, report_dir)
    (outdir / "leakage_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return {"dataset_dir": outdir, "report_dir": report_dir, "split_summary": split_summary, "leakage_audit": audit, "row_count": len(temporal)}


def _build_temporal_events(events: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    events = events.copy()
    events["timestamp"] = pd.to_datetime(events["timestamp"])
    events = events.sort_values("timestamp").reset_index(drop=True)
    node_values = sorted(set(events["src_ip"].astype(str)) | set(events["dst_ip"].astype(str)) | set(events["host"].astype(str)) | set(events["user"].astype(str)))
    node_map = {value: idx for idx, value in enumerate(node_values)}
    edge_values = sorted(events["event_type"].astype(str).unique())
    edge_map = {value: idx for idx, value in enumerate(edge_values)}
    rows = []
    last_time = None
    src_counts: dict[int, int] = {}
    dst_counts: dict[int, int] = {}
    edge_counts: dict[int, int] = {}
    src_degree: dict[int, set[int]] = {}
    dst_degree: dict[int, set[int]] = {}
    failed_by_src: dict[int, int] = {}
    for idx, row in events.iterrows():
        src = node_map[str(row["src_ip"])]
        dst = node_map[str(row["dst_ip"])]
        edge = edge_map[str(row["event_type"])]
        timestamp = row["timestamp"]
        delta = 0.0 if last_time is None else max(0.0, (timestamp - last_time).total_seconds())
        hour = timestamp.hour + timestamp.minute / 60.0
        label_binary = 0 if str(row["label"]).lower() == "normal" else 1
        rows.append(
            {
                "event_index": idx,
                "source_log_id": f"lab:{idx + 1:06d}",
                "timestamp": timestamp.isoformat(timespec="seconds"),
                "timestamp_numeric": float(timestamp.timestamp()),
                "src_node_index": src,
                "dst_node_index": dst,
                "edge_type_index": edge,
                "telemetry_source": row["telemetry_source"],
                "event_type": row["event_type"],
                "label_binary": label_binary,
                "attack_type": row["attack_type"],
                "scenario_id_for_evaluation_only": row["scenario_id"],
                "scenario_type_for_evaluation_only": row["scenario_type"],
                "stage_hint_for_evaluation_only": row["stage_hint_for_evaluation_only"],
                "split": row["split"],
                "time_delta_from_previous_event": delta,
                "source_node_event_count_before": src_counts.get(src, 0),
                "destination_node_event_count_before": dst_counts.get(dst, 0),
                "edge_type_frequency_before": edge_counts.get(edge, 0),
                "source_degree_before": len(src_degree.get(src, set())),
                "destination_degree_before": len(dst_degree.get(dst, set())),
                "event_hour_sin": math.sin(2 * math.pi * hour / 24.0),
                "event_hour_cos": math.cos(2 * math.pi * hour / 24.0),
                "request_path_length": len(str(row.get("request_path", ""))),
                "failed_login_count_before": failed_by_src.get(src, 0),
            }
        )
        src_counts[src] = src_counts.get(src, 0) + 1
        dst_counts[dst] = dst_counts.get(dst, 0) + 1
        edge_counts[edge] = edge_counts.get(edge, 0) + 1
        src_degree.setdefault(src, set()).add(dst)
        dst_degree.setdefault(dst, set()).add(src)
        if row["event_type"] == "failed_login":
            failed_by_src[src] = failed_by_src.get(src, 0) + 1
        last_time = timestamp
    temporal = pd.DataFrame(rows)
    node_index = pd.DataFrame({"node_id": node_values, "node_index": [node_map[value] for value in node_values]})
    edge_index = pd.DataFrame({"edge_type": edge_values, "edge_type_index": [edge_map[value] for value in edge_values]})
    return temporal, node_index, edge_index
