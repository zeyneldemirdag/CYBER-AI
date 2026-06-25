from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from release_audit.artifact_inventory import build_artifact_inventory
from release_audit.claim_audit import run_claim_audit
from release_audit.demo_validator import validate_demo
from release_audit.reproducibility_audit import run_reproducibility_audit
from release_audit.report_assembler import assemble_release_reports
from run_sprint30_release_candidate_audit import run_sprint30


def test_artifact_inventory_outputs_files(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)

    result = build_artifact_inventory(tmp_path)

    assert result["artifact_count"] > 0
    assert (tmp_path / "reports" / "release_candidate" / "artifact_inventory.json").exists()
    assert (tmp_path / "reports" / "release_candidate" / "missing_expected_artifacts.json").exists()


def test_claim_audit_classifies_non_claims_as_acceptable(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)
    (tmp_path / "docs" / "claims.md").write_text("This is not APT detection and does not claim confirmed compromise.", encoding="utf-8")

    result = run_claim_audit(tmp_path)

    assert result["critical_count"] == 0
    assert (tmp_path / "docs" / "claim_control_matrix.md").exists()


def test_demo_validator_checks_json_and_writes_checklist(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)

    result = validate_demo(tmp_path)

    assert result["valid"] is True
    assert (tmp_path / "docs" / "demo_verification_checklist.md").exists()


def test_reproducibility_audit_writes_runbook(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)

    result = run_reproducibility_audit(tmp_path)

    assert result["valid"] is True
    assert (tmp_path / "docs" / "reproducibility_runbook.md").exists()


def test_report_assembler_creates_final_docs(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)

    result = assemble_release_reports(tmp_path, {"artifact_count": 1, "missing_count": 0})

    assert Path(result["final_technical_report"]).exists()
    assert Path(result["release_candidate_summary"]).exists()


def test_sprint30_runner_creates_release_candidate_summary(tmp_path: Path) -> None:
    _seed_minimal_project(tmp_path)

    result = run_sprint30(tmp_path)

    assert result["release_candidate_ready"] is True
    assert (tmp_path / "reports" / "release_candidate" / "release_candidate_audit_summary.json").exists()


def test_real_release_candidate_outputs_exist() -> None:
    run_sprint30(PROJECT_ROOT)

    assert (PROJECT_ROOT / "reports" / "release_candidate" / "artifact_inventory.csv").exists()
    assert (PROJECT_ROOT / "docs" / "final_technical_report.md").exists()


def _seed_minimal_project(root: Path) -> None:
    for rel in [
        "src",
        "tests",
        "data/raw",
        "data/processed",
        "data/graph",
        "data/neural_temporal",
        "reports/soc_outputs",
        "reports/anomaly_cloudflare",
        "reports/anomaly_sample",
        "reports/anomaly_cicids",
        "reports/lab_correlation",
        "reports/apt_like_correlation",
        "reports/decision_router",
        "reports/dashboard_bundle",
        "reports/sprint29_dashboard_integration",
        "web_demo/assets",
        "web_demo/demo_data/decision_router",
        "demo_package",
        "docs",
    ]:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in [
        "web_demo/index.html",
        "web_demo/decision_router.html",
        "web_demo/assets/decision_router.js",
        "web_demo/assets/decision_router.css",
        "demo_package/executive_summary_decision_router.md",
        "demo_package/demo_talking_points.md",
        "docs/executive_demo_storyline.md",
        "docs/decision_router_dashboard_guide.md",
        "src/run_sprint28_decision_router.py",
        "src/run_sprint29_dashboard_integration.py",
        "src/run_sprint30_release_candidate_audit.py",
        "requirements.txt",
        "README.md",
    ]:
        (root / rel).write_text("placeholder not production-ready", encoding="utf-8")
    (root / "PROJECT_STATUS.md").write_text("python -m pytest\n192 passed\nnot production, not APT, not confirmed", encoding="utf-8")
    (root / "web_demo" / "demo_data" / "decision_router" / "router_summary.json").write_text(json.dumps({"router_f1": 0.9}), encoding="utf-8")
    (root / "web_demo" / "demo_data" / "decision_router" / "soc_decision_cards.json").write_text(json.dumps([]), encoding="utf-8")
    (root / "reports" / "decision_router" / "router_summary.json").write_text(json.dumps({"router_f1": 0.9, "predictions_loaded": 1}), encoding="utf-8")
