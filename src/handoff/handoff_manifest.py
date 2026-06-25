from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CAUTION = "Cyber TGNN AI is an MVP/demo decision-support prototype. It is not production ready, does not detect APTs, does not confirm compromise, does not attribute actors, does not replace SIEM/SOAR, and does not execute response actions."


PACKAGE_FILES = {
    "HANDOFF_README.md": """# Cyber TGNN AI Handoff Package

Cyber TGNN AI is a defensive cybersecurity AI research MVP/demo. It reads security log exports, anonymizes and standardizes them, builds graph/temporal representations, and presents analyst-facing decision-support outputs.

## Run Demo

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
python -m http.server 8000
```

Open `http://localhost:8000/web_demo/decision_router.html`.

## Run Pilot Sample

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

## Add Real Exported Logs

Place CSV/JSON exports in `data/pilot/raw/`, then run:

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```

## Prohibited Claims

Do not claim production readiness, APT detection, confirmed compromise, actor attribution, complete neural TGN/TGAT capability, SIEM/SOAR replacement, autonomous blocking, or detection guarantees.
""",
    "PROJECT_OVERVIEW.md": """# Project Overview

Cyber TGNN AI is a defensive research prototype for turning security telemetry into graph-temporal analyst support. It combines log preprocessing, adapter-based ingestion, graph construction, temporal windows, baseline models, TGNN-style memory features, anomaly triage, SOC-style output standardization, MITRE possible mappings, quality reports, dashboards, pilot intake, and handoff materials.

The project is designed for transparent review, not production deployment.
""",
    "HOW_TO_RUN_DEMO.md": """# How To Run Demo

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
python -m http.server 8000
```

Open `http://localhost:8000/web_demo/decision_router.html` in a browser.
""",
    "HOW_TO_RUN_PILOT_SAMPLE.md": """# How To Run Pilot Sample

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

Review `reports/pilot_sample_e2e/sample_pilot_e2e_report.md`.
""",
    "HOW_TO_ADD_REAL_EXPORTS.md": """# How To Add Real Exports

Place exported CSV/JSON logs in `data/pilot/raw/`. Do not provide credentials, tokens, secrets, passwords, private keys, or live API access.

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```
""",
    "CLAIMS_AND_LIMITATIONS.md": f"""# Claims And Limitations

{CAUTION}

Outputs are triage and review aids. They are not confirmed incidents or attribution statements.
""",
    "DEMO_CHECKLIST.md": """# Demo Checklist

- Run `python src/run_sprint33_one_command_handoff.py --mode quick`
- Confirm `reports/handoff/sprint33_summary.json` exists
- Confirm `handoff_package/HANDOFF_README.md` exists
- Serve the site with `python -m http.server 8000`
- Open `web_demo/decision_router.html`
- Review caution language before presenting
""",
    "EXECUTIVE_SUMMARY.md": """# Executive Summary

Cyber TGNN AI demonstrates how exported defensive telemetry can be transformed into graph-temporal evidence, cautious decision cards, and read-only dashboards for analyst review. It is useful as a research and portfolio MVP, not as a production SOC platform.
""",
    "TECHNICAL_SUMMARY.md": """# Technical Summary

The MVP includes dataset adapters, preprocessing, graph and temporal builders, baseline ML evaluation, graph-enriched features, static graph prototypes, optional neural readiness checks, TGNN-style memory features, anomaly scoring, decision routing, dashboard exports, pilot intake, and handoff validation.
""",
}


def generate_handoff_package(
    project_root: str | Path = PROJECT_ROOT,
    handoff_dir: str | Path = "handoff_package",
    output_dir: str | Path = "reports/handoff",
) -> dict[str, object]:
    root = Path(project_root)
    package = root / handoff_dir if not Path(handoff_dir).is_absolute() else Path(handoff_dir)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    package.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    files = []
    for name, content in PACKAGE_FILES.items():
        path = package / name
        path.write_text(content, encoding="utf-8")
        files.append(str(path.relative_to(root)))
    artifact_manifest = {
        "package": str(package.relative_to(root)) if package.is_relative_to(root) else str(package),
        "files": files,
        "file_count": len(files),
        "key_reports": [
            "reports/handoff/sprint33_summary.json",
            "reports/handoff/environment_check.json",
            "reports/handoff/demo_health_check.json",
            "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json",
            "reports/release_candidate/release_candidate_audit_summary.json",
        ],
        "caution": CAUTION,
    }
    (package / "ARTIFACT_MANIFEST.json").write_text(json.dumps(artifact_manifest, indent=2), encoding="utf-8")
    files.append(str((package / "ARTIFACT_MANIFEST.json").relative_to(root)))
    summary = {
        "handoff_package_created": True,
        "handoff_dir": str(package),
        "handoff_file_count": len(files),
        "files": files,
        "caution": CAUTION,
    }
    _write_json(output / "handoff_manifest.json", artifact_manifest)
    _write_json(output / "handoff_summary.json", summary)
    return summary


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
