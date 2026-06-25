from __future__ import annotations

import json
from pathlib import Path

from release_audit.artifact_inventory import build_artifact_inventory
from release_audit.claim_audit import run_claim_audit
from release_audit.demo_validator import validate_demo
from release_audit.report_assembler import CAUTION, assemble_release_reports
from release_audit.reproducibility_audit import run_reproducibility_audit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "reports" / "release_candidate"


def run_sprint30(project_root: str | Path = PROJECT_ROOT) -> dict[str, object]:
    root = Path(project_root)
    output = root / "reports" / "release_candidate"
    output.mkdir(parents=True, exist_ok=True)
    inventory = build_artifact_inventory(root, output)
    claim = run_claim_audit(root, output)
    demo = validate_demo(root, output)
    reproducibility = run_reproducibility_audit(root, output)
    aggregate = {
        "artifact_count": inventory["artifact_count"],
        "missing_count": inventory["missing_count"],
        "critical_count": claim["critical_count"],
        "warning_count": claim["warning_count"],
        "demo_valid": demo["valid"],
        "reproducibility_valid": reproducibility["valid"],
    }
    reports = assemble_release_reports(root, aggregate)
    summary = {
        "sprint": "Sprint-30",
        "release_candidate_ready": bool(demo["valid"] and reproducibility["valid"]),
        "artifact_count": inventory["artifact_count"],
        "missing_expected_artifacts": inventory["missing_count"],
        "claim_critical_count": claim["critical_count"],
        "claim_warning_count": claim["warning_count"],
        "demo_valid": demo["valid"],
        "reproducibility_valid": reproducibility["valid"],
        "reports": reports,
        "caution": CAUTION,
    }
    _write_json(output / "release_candidate_audit_summary.json", summary)
    _write_json(output / "limitations.json", {"not_production_ready": True, "not_apt_detection": True, "not_confirmed_compromise": True, "not_actor_attribution": True, "not_siem_soar_replacement": True, "caution": CAUTION})
    print(f"release_candidate_ready={summary['release_candidate_ready']}")
    print(f"artifact_count={summary['artifact_count']}")
    print(f"missing_expected_artifacts={summary['missing_expected_artifacts']}")
    print(f"claim_critical_count={summary['claim_critical_count']}")
    print(f"demo_valid={summary['demo_valid']}")
    print(f"reproducibility_valid={summary['reproducibility_valid']}")
    print(f"output_dir={output}")
    print(f"caution={CAUTION}")
    return summary


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def main() -> None:
    run_sprint30(PROJECT_ROOT)


if __name__ == "__main__":
    main()
