from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from handoff.demo_health_check import run_demo_health_check
from handoff.environment_check import run_environment_check
from handoff.handoff_manifest import generate_handoff_package
from handoff.one_command_demo import run_one_command_demo
from handoff.troubleshooting_report import generate_troubleshooting_report


def test_environment_check_returns_structured_status(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = run_environment_check(root, tmp_path / "reports")

    assert result["status"] in {"pass", "pass_with_warnings", "fail"}
    assert "package_checks" in result
    assert (tmp_path / "reports" / "environment_check.json").exists()


def test_demo_health_check_handles_missing_optional_files_gracefully(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = run_demo_health_check(root, tmp_path / "reports")

    assert result["status"] in {"pass", "pass_with_warnings", "fail"}
    assert "checks" in result
    assert (tmp_path / "reports" / "demo_health_check.md").exists()


def test_handoff_manifest_generates_package_readme(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = generate_handoff_package(root, tmp_path / "handoff_package", tmp_path / "reports")

    assert result["handoff_package_created"] is True
    assert (tmp_path / "handoff_package" / "HANDOFF_README.md").exists()
    assert (tmp_path / "reports" / "handoff_manifest.json").exists()


def test_non_technical_summary_contains_caution_language() -> None:
    text = (PROJECT_ROOT / "docs" / "non_technical_project_summary.md").read_text(encoding="utf-8").lower()

    assert "not production ready" in text
    assert "does not claim apt detection" in text
    assert "confirmed compromise" in text
    assert "siem/soar replacement" in text


def test_troubleshooting_guide_is_created(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    result = generate_troubleshooting_report(root, tmp_path / "reports")

    assert result["issue_count"] > 0
    assert (root / "docs" / "troubleshooting_guide.md").exists()
    assert (tmp_path / "reports" / "troubleshooting_report.json").exists()


def test_one_command_runner_quick_mode_creates_summary(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)

    summary = run_one_command_demo(
        {
            "project_root": root,
            "mode": "quick",
            "output_dir": tmp_path / "reports" / "handoff",
            "handoff_dir": tmp_path / "handoff_package",
        }
    )

    assert summary["handoff_package_created"] is True
    assert (tmp_path / "reports" / "handoff" / "sprint33_summary.json").exists()


def test_handoff_outputs_do_not_introduce_prohibited_positive_claims(tmp_path: Path) -> None:
    root = _minimal_root(tmp_path)
    generate_handoff_package(root, tmp_path / "handoff_package", tmp_path / "reports")

    combined = "\n".join(path.read_text(encoding="utf-8").lower() for path in (tmp_path / "handoff_package").glob("*.md"))

    assert "guaranteed detection" not in combined
    assert "automatic blocking" not in combined
    assert "replaces siem" not in combined


def _minimal_root(root: Path) -> Path:
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "web_demo" / "demo_data" / "decision_router").mkdir(parents=True, exist_ok=True)
    (root / "demo_package").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "decision_router").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "pilot_sample_e2e").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "release_candidate").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("README", encoding="utf-8")
    (root / "PROJECT_STATUS.md").write_text("214 passed", encoding="utf-8")
    (root / "requirements.txt").write_text("pandas\nnumpy\npytest\n", encoding="utf-8")
    (root / "web_demo" / "decision_router.html").write_text("<html></html>", encoding="utf-8")
    (root / "demo_package" / "README_DEMO.md").write_text("demo", encoding="utf-8")
    (root / "docs" / "final_technical_report.md").write_text("report", encoding="utf-8")
    (root / "web_demo" / "demo_data" / "decision_router" / "router_summary.json").write_text("{}", encoding="utf-8")
    (root / "web_demo" / "demo_data" / "decision_router" / "soc_decision_cards.json").write_text("[]", encoding="utf-8")
    (root / "reports" / "pilot_sample_e2e" / "sample_pilot_e2e_summary.json").write_text("{}", encoding="utf-8")
    (root / "reports" / "release_candidate" / "release_candidate_audit_summary.json").write_text("{}", encoding="utf-8")
    (root / "reports" / "release_candidate" / "claim_audit.json").write_text(json.dumps({"critical_count": 0}), encoding="utf-8")
    for runner in [
        "run_sprint29_dashboard_integration.py",
        "run_sprint30_release_candidate_audit.py",
        "run_sprint31_external_telemetry_validation.py",
        "run_sprint32_pilot_sample_e2e.py",
    ]:
        (root / "src" / runner).write_text("# runner", encoding="utf-8")
    return root
