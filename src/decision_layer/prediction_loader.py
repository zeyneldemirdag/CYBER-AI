from __future__ import annotations

from pathlib import Path

import pandas as pd


STANDARD_COLUMNS = [
    "experiment_source",
    "sprint_id",
    "protocol",
    "scale",
    "seed",
    "model_name",
    "base_model",
    "event_index",
    "source_log_id",
    "timestamp",
    "true_label",
    "predicted_probability",
    "predicted_label",
    "split",
    "scenario_id_for_evaluation_only",
    "scenario_type_for_evaluation_only",
    "hard_negative_family_for_evaluation_only",
    "difficulty_level_for_evaluation_only",
    "cold_start_strategy",
    "src_is_unseen",
    "dst_is_unseen",
    "cold_start_event",
    "telemetry_source",
    "event_type",
]


def load_model_predictions(report_roots: list[str | Path], models: list[str]) -> pd.DataFrame:
    rows = []
    for root in [Path(item) for item in report_roots]:
        if not root.exists():
            continue
        for path in _prediction_paths(root):
            frame = _standardize_file(path, root)
            if frame.empty:
                continue
            allowed = set(models)
            frame = frame[frame["base_model"].isin(allowed) | frame["model_name"].isin(allowed)]
            if not frame.empty:
                rows.append(frame)
    if not rows:
        return pd.DataFrame(columns=STANDARD_COLUMNS)
    loaded = pd.concat(rows, ignore_index=True)
    for column in STANDARD_COLUMNS:
        if column not in loaded.columns:
            loaded[column] = pd.NA
    return loaded[STANDARD_COLUMNS].sort_values(["experiment_source", "protocol", "scale", "seed", "event_index", "model_name"]).reset_index(drop=True)


def _prediction_paths(root: Path) -> list[Path]:
    paths = list(root.rglob("*_test.csv")) + list(root.rglob("inductive_predictions.csv"))
    return [path for path in paths if "predictions" in path.parts or path.name == "inductive_predictions.csv"]


def _standardize_file(path: Path, root: Path) -> pd.DataFrame:
    try:
        frame = pd.read_csv(path)
    except (pd.errors.EmptyDataError, UnicodeDecodeError):
        return pd.DataFrame(columns=STANDARD_COLUMNS)
    if "predicted_probability" not in frame.columns or "true_label" not in frame.columns:
        return pd.DataFrame(columns=STANDARD_COLUMNS)
    meta = _path_metadata(path, root)
    out = pd.DataFrame(index=frame.index)
    out["experiment_source"] = meta["experiment_source"]
    out["sprint_id"] = meta["sprint_id"]
    out["protocol"] = meta["protocol"]
    out["scale"] = meta["scale"]
    out["seed"] = frame.get("seed", meta["seed"])
    out["model_name"] = frame.get("model_name", meta["model_name"]).astype(str)
    out["base_model"] = frame.get("base_model", out["model_name"].map(_base_model)).astype(str)
    out["event_index"] = frame.get("event_index", range(len(frame)))
    out["source_log_id"] = frame.get("source_log_id", out["event_index"].map(lambda value: f"event:{value}"))
    out["timestamp"] = frame.get("timestamp", pd.NA)
    out["true_label"] = frame["true_label"].astype(int)
    out["predicted_probability"] = frame["predicted_probability"].astype(float).clip(0, 1)
    out["predicted_label"] = frame.get("predicted_label", (out["predicted_probability"] >= 0.5).astype(int)).astype(int)
    out["split"] = frame.get("split", "test")
    for column in [
        "scenario_id_for_evaluation_only",
        "scenario_type_for_evaluation_only",
        "hard_negative_family_for_evaluation_only",
        "difficulty_level_for_evaluation_only",
        "cold_start_strategy",
        "src_is_unseen",
        "dst_is_unseen",
        "cold_start_event",
        "telemetry_source",
        "event_type",
    ]:
        out[column] = frame.get(column, meta.get(column, pd.NA))
    return out


def _path_metadata(path: Path, root: Path) -> dict[str, object]:
    rel = path.relative_to(root)
    parts = rel.parts
    root_name = root.name
    meta: dict[str, object] = {"experiment_source": root_name, "sprint_id": "unknown", "protocol": "default", "scale": "unknown", "seed": 0, "model_name": "unknown"}
    if root_name == "lab_benchmark_evaluation":
        meta.update({"sprint_id": "Sprint-25", "protocol": "chronological_lab", "scale": parts[0] if parts else "unknown"})
    elif root_name == "hard_negative_benchmark":
        meta.update({"sprint_id": "Sprint-26", "protocol": parts[0] if len(parts) > 0 else "unknown", "scale": parts[1] if len(parts) > 1 else "unknown"})
    elif root_name == "inductive_cold_start":
        meta.update({"sprint_id": "Sprint-27", "protocol": parts[0] if len(parts) > 0 else "unknown", "scale": parts[1] if len(parts) > 1 else "unknown", "cold_start_strategy": parts[2] if len(parts) > 2 else pd.NA})
    if path.name.endswith("_test.csv"):
        stem = path.stem.replace("_test", "")
        chunks = stem.split("_seed_")
        meta["model_name"] = chunks[0]
        meta["seed"] = int(chunks[1]) if len(chunks) > 1 and chunks[1].isdigit() else 0
    return meta


def _base_model(model_name: str) -> str:
    if str(model_name).startswith("temporal_memory"):
        return "temporal_memory"
    return str(model_name)
