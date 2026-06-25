from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run_demo_health_check(project_root: str | Path = PROJECT_ROOT, output_dir: str | Path = "reports/handoff") -> dict[str, object]:
    root = Path(project_root)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    required = {
        "decision_router_page": "web_demo/decision_router.html",
        "router_summary": "web_demo/demo_data/decision_router/router_summary.json",
        "soc_decision_cards": "web_demo/demo_data/decision_router/soc_decision_cards.json",
        "executive_demo_package": "demo_package/README_DEMO.md",
        "release_candidate_summary": "reports/release_candidate/release_candidate_audit_summary.json",
        "pilot_sample_e2e_summary": "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json",
        "final_technical_report": "docs/final_technical_report.md",
        "claim_audit": "reports/release_candidate/claim_audit.json",
    }
    checks = {name: (root / path).exists() for name, path in required.items()}
    json_files = [
        "web_demo/demo_data/decision_router/router_summary.json",
        "web_demo/demo_data/decision_router/soc_decision_cards.json",
        "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json",
        "reports/release_candidate/claim_audit.json",
    ]
    json_parse = {path: _json_ok(root / path) for path in json_files if (root / path).exists()}
    claim = _load_json(root / "reports/release_candidate/claim_audit.json")
    claim_critical_count = int(claim.get("critical_count", 0)) if isinstance(claim, dict) else None
    validation_count = _validation_count(root / "PROJECT_STATUS.md")
    warnings = [name for name, ok in checks.items() if not ok]
    failures = []
    if claim_critical_count not in (None, 0):
        failures.append("claim_audit_has_critical_findings")
    if any(not ok for ok in json_parse.values()):
        failures.append("dashboard_or_report_json_parse_error")
    status = "pass"
    if warnings:
        status = "pass_with_warnings"
    if failures:
        status = "fail"
    payload = {
        "status": status,
        "checks": checks,
        "json_parse": json_parse,
        "claim_critical_count": claim_critical_count,
        "validation_count_detected": validation_count,
        "dashboard_ready": checks["decision_router_page"] and checks["router_summary"],
        "decision_router_ready": checks["router_summary"] and checks["soc_decision_cards"],
        "pilot_sample_ready": checks["pilot_sample_e2e_summary"],
        "release_candidate_ready": checks["release_candidate_summary"] and claim_critical_count in (None, 0),
        "warnings": warnings,
        "failures": failures,
        "caution": "Demo health checks validate review artifacts only and do not prove real-world detection performance.",
    }
    _write_json(output / "demo_health_check.json", payload)
    (output / "demo_health_check.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def _json_ok(path: Path) -> bool:
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return True


def _load_json(path: Path) -> dict[str, object]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _validation_count(path: Path) -> int | None:
    if not path.exists():
        return None
    match = re.findall(r"(\d+)\s+passed", path.read_text(encoding="utf-8", errors="ignore"))
    return int(match[-1]) if match else None


def _markdown(payload: dict[str, object]) -> str:
    checks = "\n".join(f"- `{name}`: {ok}" for name, ok in payload["checks"].items())
    warnings = "\n".join(f"- `{item}`" for item in payload["warnings"]) or "- None"
    return f"""# Demo Health Check

Status: `{payload['status']}`

## Checks

{checks}

## Warnings

{warnings}

## Caution

This health check supports demo review only. It does not claim production readiness, confirmed compromise, APT detection, actor attribution, SIEM/SOAR replacement, or automated response.
"""


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

