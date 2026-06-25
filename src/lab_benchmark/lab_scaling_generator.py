from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .lab_scenario_generator import generate_lab_scenarios


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TARGET_EVENTS = {"tiny": 142, "small": 1000, "medium": 5000, "large": 10000, "large_if_feasible": 10000}


def generate_scaled_lab_benchmark(scale_name: str = "tiny", project_root: str | Path = PROJECT_ROOT, seed: int = 42) -> dict[str, object]:
    if scale_name not in TARGET_EVENTS:
        raise ValueError(f"Unsupported scale: {scale_name}")
    project_root = Path(project_root)
    target = TARGET_EVENTS[scale_name]
    all_frames = []
    total_scenarios = 0
    iteration = 0
    while sum(len(frame) for frame in all_frames) < target:
        scenarios, events = generate_lab_scenarios(seed=seed + iteration, start_time=f"2026-06-13T{9 + (iteration % 10):02d}:00:00")
        events = events.copy()
        events["scenario_id"] = events["scenario_id"].map(lambda value: f"{scale_name}_{iteration:03d}_{value}")
        all_frames.append(events)
        total_scenarios += len(scenarios)
        iteration += 1
    combined = pd.concat(all_frames, ignore_index=True).sort_values("timestamp").head(target).reset_index(drop=True)
    raw_dir = project_root / "data" / "raw" / "lab_benchmark_scaled" / scale_name
    report_dir = project_root / "reports" / "lab_benchmark_scaled" / scale_name
    raw_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    events_path = raw_dir / "lab_benchmark_events.csv"
    combined.to_csv(events_path, index=False)
    metadata = {
        "scale_name": scale_name,
        "target_events": target,
        "event_count": len(combined),
        "scenario_count": int(combined["scenario_id"].nunique()),
        "source": "deterministic synthetic chronological lab benchmark",
        "evaluation_only_fields": ["scenario_id", "scenario_type", "stage_hint_for_evaluation_only"],
        "caution": "Synthetic controlled lab telemetry; not real enterprise telemetry or production detection evidence.",
    }
    (raw_dir / "lab_benchmark_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (report_dir / "lab_benchmark_summary.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return {"events": combined, "metadata": metadata, "events_path": events_path}


def load_or_generate_scale(scale_name: str, generate_scale: bool = False, project_root: str | Path = PROJECT_ROOT) -> tuple[pd.DataFrame, dict[str, object]]:
    project_root = Path(project_root)
    if scale_name == "tiny" and not generate_scale:
        path = project_root / "data" / "raw" / "lab_benchmark" / "lab_benchmark_events.csv"
        meta_path = project_root / "data" / "raw" / "lab_benchmark" / "lab_benchmark_metadata.json"
        if path.exists():
            metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            metadata.setdefault("scale_name", "tiny")
            return pd.read_csv(path), metadata
    raw_path = project_root / "data" / "raw" / "lab_benchmark_scaled" / scale_name / "lab_benchmark_events.csv"
    meta_path = project_root / "data" / "raw" / "lab_benchmark_scaled" / scale_name / "lab_benchmark_metadata.json"
    if generate_scale or not raw_path.exists():
        result = generate_scaled_lab_benchmark(scale_name, project_root)
        return result["events"], result["metadata"]
    return pd.read_csv(raw_path), json.loads(meta_path.read_text(encoding="utf-8"))
