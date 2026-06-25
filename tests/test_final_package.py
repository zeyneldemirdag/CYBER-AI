import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint12_final_package import run_sprint12_final_package


def test_final_package_creates_docs_and_manifests():
    run_sprint12_final_package()

    assert (PROJECT_ROOT / "docs").exists()
    assert (PROJECT_ROOT / "docs" / "final_summary.md").exists()
    assert (PROJECT_ROOT / "docs" / "architecture_overview.md").exists()
    assert (PROJECT_ROOT / "docs" / "demo_runbook.md").exists()
    assert (PROJECT_ROOT / "demo_package" / "project_manifest.json").exists()
    assert (PROJECT_ROOT / "demo_package" / "sprint_summary.json").exists()
    assert (PROJECT_ROOT / "demo_package" / "key_outputs_manifest.json").exists()


def test_project_manifest_contains_validation_result():
    run_sprint12_final_package()
    manifest = json.loads((PROJECT_ROOT / "demo_package" / "project_manifest.json").read_text(encoding="utf-8"))

    assert "current_validation_result" in manifest
    assert "79 passed" in manifest["current_validation_result"]


def test_sprint_summary_includes_sprint_1_to_11_completed():
    run_sprint12_final_package()
    sprint_summary = json.loads((PROJECT_ROOT / "demo_package" / "sprint_summary.json").read_text(encoding="utf-8"))
    completed = {item["sprint"]: item["status"] for item in sprint_summary}

    for sprint_number in range(1, 12):
        assert completed[f"Sprint-{sprint_number}"] == "completed"


def test_safety_scope_contains_defensive_only_wording():
    run_sprint12_final_package()
    safety_text = (PROJECT_ROOT / "docs" / "safety_and_scope.md").read_text(encoding="utf-8")

    assert "defensive only" in safety_text.lower()
    assert "no offensive guidance" in safety_text.lower()
