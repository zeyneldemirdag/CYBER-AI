from __future__ import annotations

from pathlib import Path


def _dataset_paths(project_root: Path, name: str) -> dict[str, Path]:
    if name == "cicids2017_stratified":
        return {
            "clean_logs_path": project_root / "data" / "processed" / "cicids2017_stratified_clean_logs.csv",
            "node_table_path": project_root / "data" / "graph" / "cicids2017_stratified" / "node_table.csv",
            "edge_table_path": project_root / "data" / "graph" / "cicids2017_stratified" / "edge_table.csv",
            "temporal_edges_path": project_root / "data" / "graph" / "cicids2017_stratified" / "temporal_edges.csv",
        }
    return {
        "clean_logs_path": project_root / "data" / "processed" / "lab_clean_logs.csv",
        "node_table_path": project_root / "data" / "graph" / "lab" / "node_table.csv",
        "edge_table_path": project_root / "data" / "graph" / "lab" / "edge_table.csv",
        "temporal_edges_path": project_root / "data" / "graph" / "lab" / "temporal_edges.csv",
    }


def _available(paths: dict[str, Path]) -> bool:
    return all(path.exists() for path in paths.values())


def select_temporal_dataset(project_root: str | Path, requested: str = "auto") -> dict[str, object]:
    project_root = Path(project_root)
    warnings: list[str] = []
    candidates = ["cicids2017_stratified", "lab"] if requested == "auto" else [requested]
    for candidate in candidates:
        paths = _dataset_paths(project_root, candidate)
        if _available(paths):
            uses_pseudo = candidate == "cicids2017_stratified"
            if uses_pseudo:
                warnings.append(
                    "Temporal ordering and entity identities use deterministic benchmark plumbing where raw metadata is unavailable."
                )
            if candidate == "lab":
                warnings.append("Lab telemetry is small controlled sample data and is not suitable for production calibration.")
            return {
                "selected_dataset": candidate,
                **{key: str(value) for key, value in paths.items()},
                "uses_pseudo_metadata": uses_pseudo,
                "selection_reason": f"Selected {candidate} because all required temporal graph files are available.",
                "warnings": warnings,
            }
    return {
        "selected_dataset": "unavailable",
        "clean_logs_path": None,
        "node_table_path": None,
        "edge_table_path": None,
        "temporal_edges_path": None,
        "uses_pseudo_metadata": False,
        "selection_reason": "No complete temporal dataset was available.",
        "warnings": ["No complete CICIDS2017 stratified or lab temporal graph files were found."],
    }
