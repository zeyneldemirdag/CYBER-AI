from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


EXPECTED_ARTIFACTS = {
    "source_code": ["src/"],
    "datasets": ["data/raw/"],
    "processed_data": ["data/processed/"],
    "graph_outputs": ["data/graph/"],
    "neural_temporal_outputs": ["data/neural_temporal/"],
    "SOC outputs": ["reports/soc_outputs/"],
    "anomaly_outputs": ["reports/anomaly_cloudflare/", "reports/anomaly_sample/", "reports/anomaly_cicids/"],
    "correlation_outputs": ["reports/lab_correlation/"],
    "APT-like candidate chain outputs": ["reports/apt_like_correlation/"],
    "decision_router_outputs": ["reports/decision_router/"],
    "dashboard_web_demo_assets": ["web_demo/", "web_demo/decision_router.html", "web_demo/demo_data/decision_router/"],
    "demo_package_files": ["demo_package/"],
    "documentation": ["docs/", "README.md", "PROJECT_STATUS.md"],
    "tests": ["tests/"],
}


def build_artifact_inventory(project_root: str | Path = ".", output_dir: str | Path | None = None) -> dict[str, object]:
    root = Path(project_root)
    output = Path(output_dir) if output_dir else root / "reports" / "release_candidate"
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for category, paths in EXPECTED_ARTIFACTS.items():
        for rel in paths:
            rows.append(_artifact_row(root, category, rel, required_for_demo=_demo_required(rel), required_for_report=True))
    for rel in _sample_existing_files(root):
        category = _category_for_path(rel)
        rows.append(_artifact_row(root, category, rel, required_for_demo=False, required_for_report=False, notes="sampled_existing_artifact"))
    frame = pd.DataFrame(rows).drop_duplicates(subset=["category", "path"]).sort_values(["category", "path"])
    frame.to_csv(output / "artifact_inventory.csv", index=False)
    (output / "artifact_inventory.json").write_text(json.dumps(frame.to_dict("records"), indent=2, default=str), encoding="utf-8")
    missing = frame[(frame["required_for_report"]) & (~frame["exists"])]
    payload = {"missing_count": int(len(missing)), "missing": missing.to_dict("records")}
    (output / "missing_expected_artifacts.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return {"artifact_count": int(len(frame)), "missing_count": int(len(missing)), "output_dir": str(output), "inventory": frame}


def _artifact_row(root: Path, category: str, rel: str, required_for_demo: bool, required_for_report: bool, notes: str = "") -> dict[str, object]:
    path = root / rel
    exists = path.exists()
    stat = path.stat() if exists and path.is_file() else None
    return {
        "category": category,
        "path": rel.replace("\\", "/"),
        "exists": bool(exists),
        "file_size_bytes": int(stat.st_size) if stat else 0,
        "modified_time": stat.st_mtime if stat else None,
        "required_for_demo": required_for_demo,
        "required_for_report": required_for_report,
        "notes": notes,
    }


def _sample_existing_files(root: Path) -> list[str]:
    sampled = []
    for base in ["reports/decision_router", "reports/dashboard_bundle", "web_demo/demo_data/decision_router", "demo_package", "docs"]:
        directory = root / base
        if directory.exists():
            sampled.extend(str(path.relative_to(root)).replace("\\", "/") for path in directory.rglob("*") if path.is_file())
    return sampled[:300]


def _category_for_path(path: str) -> str:
    if path.startswith("reports/decision_router"):
        return "decision_router_outputs"
    if path.startswith("web_demo"):
        return "dashboard_web_demo_assets"
    if path.startswith("demo_package"):
        return "demo_package_files"
    if path.startswith("docs"):
        return "documentation"
    return "other"


def _demo_required(path: str) -> bool:
    return path.startswith("web_demo") or path.startswith("demo_package") or path.startswith("reports/dashboard_bundle")
