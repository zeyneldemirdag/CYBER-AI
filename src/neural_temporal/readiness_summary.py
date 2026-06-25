from __future__ import annotations

import json
from pathlib import Path


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _decision(dataset_info: dict, leakage_audit: dict, dependency_status: dict, total_events: int) -> tuple[str, list[str]]:
    blockers = []
    if leakage_audit.get("status") == "fail":
        blockers.append("fatal leakage audit issue")
    if dataset_info.get("uses_pseudo_metadata"):
        blockers.extend(["pseudo chronology", "pseudo entity identities", "missing real flow metadata"])
    if total_events < 100:
        blockers.append("small dataset")
    if not dependency_status.get("torch_available"):
        blockers.append("missing torch/PyG")
    if leakage_audit.get("status") == "fail":
        return "not_ready", blockers
    if blockers:
        return "ready_with_major_cautions", blockers
    return "ready_for_small_neural_baseline", blockers


def generate_readiness_summary(
    report_dir: str | Path,
    selected_dataset: dict,
    dependency_status: dict,
    split_summary: dict,
    leakage_audit: dict,
    export_status: dict,
    torch_status: dict,
    smoke_test_result: dict,
) -> dict[str, object]:
    report_dir = Path(report_dir)
    total_events = split_summary.get("total_events", 0)
    readiness_decision, blockers = _decision(selected_dataset, leakage_audit, dependency_status, total_events)
    summary = {
        "selected_dataset": selected_dataset.get("selected_dataset"),
        "dependency_status": dependency_status,
        "uses_pseudo_metadata": selected_dataset.get("uses_pseudo_metadata"),
        "total_events": total_events,
        "split_counts": {
            "train": split_summary.get("train_count", 0),
            "validation": split_summary.get("validation_count", 0),
            "test": split_summary.get("test_count", 0),
        },
        "leakage_audit_status": leakage_audit.get("status"),
        "class_imbalance_summary": export_status.get("class_distribution", {}).get("overall", {}),
        "tensor_export_status": export_status.get("status"),
        "torch_export_status": torch_status.get("torch_export_status"),
        "PyG_export_status": torch_status.get("pyg_export_status"),
        "smoke_test_status": smoke_test_result.get("status"),
        "blockers_for_sprint24b": blockers,
        "readiness_decision": readiness_decision,
        "caution": "Sprint-24A prepares neural temporal graph data only. It does not complete full TGN/TGAT training or production detection.",
    }
    _write_json(report_dir / "readiness_summary.json", summary)
    _write_report(report_dir / "readiness_report.md", summary)
    return summary


def _write_report(path: Path, summary: dict) -> None:
    lines = [
        "# Neural Temporal Graph Readiness Report",
        "",
        f"- Selected dataset: {summary['selected_dataset']}",
        f"- Total events: {summary['total_events']}",
        f"- Split counts: {summary['split_counts']}",
        f"- Leakage audit status: {summary['leakage_audit_status']}",
        f"- Tensor export status: {summary['tensor_export_status']}",
        f"- Torch export status: {summary['torch_export_status']}",
        f"- PyG export status: {summary['PyG_export_status']}",
        f"- Smoke test status: {summary['smoke_test_status']}",
        f"- Readiness decision: {summary['readiness_decision']}",
        "",
        "## Blockers For Sprint-24B",
        "",
    ]
    blockers = summary.get("blockers_for_sprint24b", [])
    if blockers:
        lines.extend([f"- {item}" for item in blockers])
    else:
        lines.append("- none")
    lines.extend(["", "## Caution", "", summary["caution"]])
    path.write_text("\n".join(lines), encoding="utf-8")
