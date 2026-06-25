from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


CAUTION = "Distribution drift analysis compares telemetry structure, not confirmed detection performance."


def run_distribution_drift(processed_dir: str | Path, graph_dir: str | Path, report_dir: str | Path) -> dict[str, object]:
    processed = Path(processed_dir)
    graph = Path(graph_dir)
    out = Path(report_dir) / "drift"
    out.mkdir(parents=True, exist_ok=True)
    clean_path = processed / "pilot_clean_logs.csv"
    if not clean_path.exists():
        payload = {"status": "insufficient_data", "reason": "pilot_clean_logs_missing", "caution": CAUTION}
        (out / "pilot_distribution_summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload
    clean = pd.read_csv(clean_path)
    edges = pd.read_csv(graph / "edge_table.csv") if (graph / "edge_table.csv").exists() else pd.DataFrame()
    temporal = pd.read_csv(graph / "temporal_edges.csv") if (graph / "temporal_edges.csv").exists() else pd.DataFrame()
    summary = {
        "status": "completed",
        "event_count": len(clean),
        "unique_src_ip": int(clean["src_ip"].nunique()) if "src_ip" in clean else 0,
        "unique_dst_ip": int(clean["dst_ip"].nunique()) if "dst_ip" in clean else 0,
        "event_type_distribution": _counts(clean, "event_type"),
        "action_distribution": _counts(clean, "action"),
        "label_distribution": _counts(clean, "label"),
        "edge_type_distribution": _counts(edges, "edge_type"),
        "temporal_density": _temporal_density(temporal),
        "interpretation": _interpret(len(clean)),
        "caution": CAUTION,
    }
    (out / "pilot_distribution_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    pd.DataFrame([{"metric": "event_type_distribution", "interpretation": summary["interpretation"], "caution": CAUTION}]).to_csv(out / "pilot_vs_reference_drift.csv", index=False)
    _field_coverage(clean).to_csv(out / "field_coverage_report.csv", index=False)
    pd.DataFrame(summary["temporal_density"]).to_csv(out / "temporal_density_report.csv", index=False)
    return summary


def _counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    if frame.empty or column not in frame:
        return {}
    return {str(k): int(v) for k, v in frame[column].fillna("unknown").astype(str).value_counts().to_dict().items()}


def _field_coverage(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([{"field": col, "missing_rate": float(frame[col].isna().mean())} for col in frame.columns])


def _temporal_density(frame: pd.DataFrame) -> list[dict[str, object]]:
    if frame.empty or "window_id" not in frame:
        return []
    return frame["window_id"].value_counts().rename_axis("window_id").reset_index(name="event_count").to_dict("records")


def _interpret(event_count: int) -> str:
    if event_count <= 0:
        return "insufficient_data"
    if event_count < 20:
        return "partially_similar"
    return "distribution_shift_detected"
