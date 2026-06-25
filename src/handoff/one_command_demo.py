from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from .demo_health_check import run_demo_health_check
from .environment_check import run_environment_check
from .handoff_manifest import CAUTION, generate_handoff_package
from .troubleshooting_report import generate_troubleshooting_report


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run_one_command_demo(config: dict[str, object] | None = None) -> dict[str, object]:
    cfg = config or {}
    root = Path(cfg.get("project_root", PROJECT_ROOT))
    output_dir = Path(str(cfg.get("output_dir", "reports/handoff")))
    output = root / output_dir if not output_dir.is_absolute() else output_dir
    handoff_dir = Path(str(cfg.get("handoff_dir", "handoff_package")))
    mode = str(cfg.get("mode", "quick"))
    output.mkdir(parents=True, exist_ok=True)

    environment = run_environment_check(root, output)
    if mode == "full_validation" or cfg.get("regenerate_dashboard"):
        _safe_run(lambda: _run_sprint29(root), "sprint29_dashboard_integration", output)
    if mode == "full_validation":
        _safe_run(lambda: _run_sprint30(root), "sprint30_release_candidate_audit", output)
    if cfg.get("regenerate_pilot_sample") or _pilot_missing(root) or mode == "full_validation":
        _safe_run(lambda: _run_sprint32(root), "sprint32_pilot_sample_e2e", output)
    health = run_demo_health_check(root, output)
    handoff = generate_handoff_package(root, handoff_dir, output)
    troubleshooting = generate_troubleshooting_report(root, output)
    pytest_status = "not_requested"
    if cfg.get("run_pytest"):
        pytest_status = _run_pytest(root, output)
    summary = {
        "mode": mode,
        "environment_status": environment["status"],
        "demo_health_status": health["status"],
        "dashboard_ready": health["dashboard_ready"],
        "decision_router_ready": health["decision_router_ready"],
        "pilot_sample_ready": health["pilot_sample_ready"],
        "release_candidate_ready": health["release_candidate_ready"],
        "handoff_package_created": handoff["handoff_package_created"],
        "handoff_file_count": handoff["handoff_file_count"],
        "pytest_status": pytest_status,
        "troubleshooting_report_created": troubleshooting["issue_count"] > 0,
        "caution_status": "explicit",
        "final_interpretation": "ready_for_review" if health["status"] in {"pass", "pass_with_warnings"} else "review_required",
        "recommended_next_step": "Open the dashboard locally and review the handoff package with caution language.",
        "caution": CAUTION,
    }
    _write_json(output / "sprint33_summary.json", summary)
    _write_json(output / "limitations.json", {"caution": CAUTION})
    _write_json(output / "generated_files_manifest.json", _generated_files(root))
    return summary


def _run_sprint29(root: Path) -> dict[str, object]:
    from run_sprint29_dashboard_integration import run_sprint29

    return run_sprint29(root)


def _run_sprint30(root: Path) -> dict[str, object]:
    from run_sprint30_release_candidate_audit import run_sprint30

    return run_sprint30(root)


def _run_sprint32(root: Path) -> dict[str, object]:
    from pilot_intake.pilot_demo_runner import run_sample_pilot_demo

    return run_sample_pilot_demo(
        raw_dir=root / "data" / "pilot" / "raw" / "sample_pack",
        report_dir=root / "reports" / "pilot_sample_e2e",
        anonymized_dir=root / "data" / "pilot" / "anonymized" / "sample_pack",
        processed_dir=root / "data" / "pilot" / "processed" / "sample_pack",
        graph_dir=root / "data" / "pilot" / "graph" / "sample_pack",
        regenerate=True,
        run_shadow=True,
    )


def _pilot_missing(root: Path) -> bool:
    return not (root / "reports" / "pilot_sample_e2e" / "sample_pilot_e2e_summary.json").exists()


def _run_pytest(root: Path, output: Path) -> str:
    result = subprocess.run([sys.executable, "-m", "pytest"], cwd=root, text=True, capture_output=True, check=False)
    (output / "pytest_output.txt").write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
    return "passed" if result.returncode == 0 else "failed"


def _safe_run(fn, name: str, output: Path) -> None:
    try:
        result = fn()
        _write_json(output / f"{name}.json", {"status": "completed", "result": result})
    except Exception as exc:  # noqa: BLE001
        _write_json(output / f"{name}.json", {"status": "failed", "error": str(exc)})


def _generated_files(root: Path) -> dict[str, object]:
    paths = [
        "src/handoff/__init__.py",
        "src/handoff/environment_check.py",
        "src/handoff/one_command_demo.py",
        "src/handoff/handoff_manifest.py",
        "src/handoff/demo_health_check.py",
        "src/handoff/troubleshooting_report.py",
        "src/run_sprint33_one_command_handoff.py",
        "docs/one_command_demo_guide.md",
        "docs/pilot_handoff_guide.md",
        "docs/troubleshooting_guide.md",
        "docs/non_technical_project_summary.md",
        "tests/test_one_command_handoff.py",
    ]
    return {"files": paths, "existing_count": sum((root / path).exists() for path in paths)}


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

