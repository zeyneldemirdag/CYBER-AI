from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run_environment_check(project_root: str | Path = PROJECT_ROOT, output_dir: str | Path = "reports/handoff") -> dict[str, object]:
    root = Path(project_root)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    requirements = _read_requirements(root / "requirements.txt")
    package_checks = {package: _available(_import_name(package)) for package in requirements}
    package_checks.update(
        {
            "pandas": _available("pandas"),
            "numpy": _available("numpy"),
            "sklearn": _available("sklearn"),
            "torch": _available("torch"),
            "torch_geometric": _available("torch_geometric"),
        }
    )
    required_paths = [
        "README.md",
        "PROJECT_STATUS.md",
        "web_demo/decision_router.html",
        "demo_package",
        "reports/decision_router",
        "reports/pilot_sample_e2e",
        "reports/release_candidate",
        "src/run_sprint29_dashboard_integration.py",
        "src/run_sprint30_release_candidate_audit.py",
        "src/run_sprint31_external_telemetry_validation.py",
        "src/run_sprint32_pilot_sample_e2e.py",
    ]
    missing_paths = [path for path in required_paths if not (root / path).exists()]
    warnings = []
    if not package_checks.get("torch"):
        warnings.append("optional_torch_missing")
    if not package_checks.get("torch_geometric"):
        warnings.append("optional_torch_geometric_missing")
    if not package_checks.get("sklearn"):
        warnings.append("sklearn_missing_for_model_report_review")
    failures = []
    if sys.version_info < (3, 10):
        failures.append("python_version_below_3_10")
    if missing_paths:
        failures.append("required_project_artifacts_missing")
    missing_required_packages = [pkg for pkg in requirements if not package_checks.get(pkg)]
    if missing_required_packages:
        failures.append("required_packages_missing")
    status = "pass"
    if warnings:
        status = "pass_with_warnings"
    if failures:
        status = "fail"
    payload = {
        "status": status,
        "python_version": sys.version.split()[0],
        "project_root": str(root),
        "project_root_detected": root.exists(),
        "package_checks": package_checks,
        "missing_required_packages": missing_required_packages,
        "missing_required_paths": missing_paths,
        "warnings": warnings,
        "failures": failures,
        "caution": "Environment checks verify runnable demo prerequisites only and do not imply production readiness.",
    }
    _write_json(output / "environment_check.json", payload)
    (output / "environment_check.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def _read_requirements(path: Path) -> list[str]:
    if not path.exists():
        return []
    packages = []
    for line in path.read_text(encoding="utf-8").splitlines():
        item = line.strip()
        if not item or item.startswith("#"):
            continue
        packages.append(item.split("==")[0].split(">=")[0].split("<")[0].strip())
    return packages


def _available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _import_name(package: str) -> str:
    return {"scikit-learn": "sklearn"}.get(package, package.replace("-", "_"))


def _markdown(payload: dict[str, object]) -> str:
    missing = "\n".join(f"- `{item}`" for item in payload["missing_required_paths"]) or "- None"
    warnings = "\n".join(f"- `{item}`" for item in payload["warnings"]) or "- None"
    return f"""# Environment Check

Status: `{payload['status']}`

Python version: `{payload['python_version']}`

Project root: `{payload['project_root']}`

## Missing Required Paths

{missing}

## Warnings

{warnings}

## Caution

This check validates demo prerequisites only. It does not claim production readiness, confirmed compromise, APT detection, actor attribution, SIEM/SOAR replacement, or automated response.
"""


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

