from __future__ import annotations

import json
from pathlib import Path

from dashboard_exports.decision_router_export import CAUTION, export_decision_router_dashboard_data
from dashboard_exports.executive_demo_export import export_executive_demo_package


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "reports" / "sprint29_dashboard_integration"


def run_sprint29(project_root: str | Path = PROJECT_ROOT) -> dict[str, object]:
    root = Path(project_root)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    router_export = export_decision_router_dashboard_data(root)
    executive_export = export_executive_demo_package(root)
    validation = _validate(root, router_export)
    manifest = _manifest(router_export, executive_export, validation)
    summary = {
        "router_data_exported": bool(router_export.get("router_data_exported")),
        "web_demo_updated": validation["web_demo_page_exists"],
        "decision_cards_exported": bool((root / "web_demo" / "demo_data" / "decision_router" / "soc_decision_cards.json").exists()),
        "executive_package_created": bool(executive_export.get("executive_package_created")),
        "output_paths": manifest["files"],
        "caution": CAUTION,
    }
    _write_json(REPORT_DIR / "sprint29_summary.json", summary)
    _write_json(REPORT_DIR / "exported_files_manifest.json", manifest)
    _write_json(REPORT_DIR / "dashboard_validation.json", validation)
    _write_json(REPORT_DIR / "limitations.json", {"not_production": True, "not_apt_detection": True, "not_confirmed_compromise": True, "not_siem_soar_replacement": True, "caution": CAUTION})
    print(f"router_data_exported={summary['router_data_exported']}")
    print(f"web_demo_updated={summary['web_demo_updated']}")
    print(f"decision_cards_exported={summary['decision_cards_exported']}")
    print(f"executive_package_created={summary['executive_package_created']}")
    print(f"output_paths={summary['output_paths']}")
    print(f"caution={summary['caution']}")
    return summary


def _validate(root: Path, router_export: dict[str, object]) -> dict[str, object]:
    required = [
        root / "web_demo" / "decision_router.html",
        root / "web_demo" / "assets" / "decision_router.js",
        root / "web_demo" / "assets" / "decision_router.css",
        root / "web_demo" / "demo_data" / "decision_router" / "router_summary.json",
        root / "web_demo" / "demo_data" / "decision_router" / "soc_decision_cards.json",
        root / "demo_package" / "decision_router_demo_manifest.json",
        root / "demo_package" / "executive_summary_decision_router.md",
    ]
    missing = [str(path) for path in required if not path.exists()]
    return {
        "web_demo_page_exists": (root / "web_demo" / "decision_router.html").exists(),
        "js_exists": (root / "web_demo" / "assets" / "decision_router.js").exists(),
        "css_exists": (root / "web_demo" / "assets" / "decision_router.css").exists(),
        "router_export_skipped": bool(router_export.get("skipped")),
        "missing_required_files": missing,
        "valid": not missing or bool(router_export.get("skipped")),
        "caution": CAUTION,
    }


def _manifest(router_export: dict[str, object], executive_export: dict[str, object], validation: dict[str, object]) -> dict[str, object]:
    files = list(router_export.get("files", [])) + list(executive_export.get("files", []))
    return {"sprint": "Sprint-29", "files": files, "file_count": len(files), "validation": validation, "caution": CAUTION}


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def main() -> None:
    run_sprint29(PROJECT_ROOT)


if __name__ == "__main__":
    main()
