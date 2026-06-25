from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from release_audit.release_bundle import CAUTION, generate_release_bundle
from release_audit.repository_hygiene import run_repository_hygiene_audit, validate_artifact_policy


DOCS = {
    "docs/github_release_guide.md": """# GitHub / Repository Release Guide

## Repository Positioning

Cyber TGNN AI is a defensive analyst-support MVP for graph-temporal security telemetry review.

## What To Include

- `src/`
- `tests/`
- `docs/`
- `web_demo/`
- `demo_package/`
- `handoff_package/`
- `data/pilot/raw/sample_pack/`
- `requirements.txt`
- `scripts/`

## What Not To Include

- Real pilot data
- Secrets
- Credentials
- Private anonymization mappings
- Private keys
- Tokens
- Large unnecessary generated files

## Suggested Repository Description

Defensive graph-temporal cybersecurity AI MVP for log adaptation, graph/temporal analysis, analyst-support routing, and read-only SOC-style demo review.

## Suggested README Header

Cyber TGNN AI is a defensive MVP/demo that converts exported security telemetry into graph-temporal analyst-support outputs with cautious SOC-style review artifacts.

## Demo Commands

```bash
scripts/setup_dev.ps1
scripts/run_demo.ps1
scripts/run_tests.ps1
```

Unix:

```bash
sh scripts/setup_dev.sh
sh scripts/run_demo.sh
sh scripts/run_tests.sh
```

## Required Caution

Do not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, or automated response.
""",
    "docs/portfolio_project_page.md": """# Cyber TGNN AI

## One-Sentence Summary

Defensive AI MVP for graph-temporal security intelligence, analyst-support decision routing, and read-only SOC decision cards.

## Problem

Security telemetry is fragmented across firewall, SIEM, endpoint, web, and authentication exports. Analysts need context, relationships, timing, and cautious prioritization.

## Solution

Cyber TGNN AI standardizes exported logs, anonymizes sensitive values, builds event/entity graphs, adds temporal views, compares model signals, and presents candidate triage outputs through a dashboard and handoff package.

## Architecture

Adapters -> preprocessing -> graph construction -> temporal edges -> baseline/static/temporal features -> anomaly and decision layers -> dashboard and handoff package.

## Key Features

- Defensive AI MVP
- Graph-temporal security intelligence
- Analyst-support decision router
- SOC decision cards
- Pilot sample intake and anonymization
- Release and handoff packaging

## Technical Stack

Python, pandas, numpy, scikit-learn, networkx, pytest, static HTML/CSS/JavaScript.

## Key Metrics

- Current validation: 221+ tests after Sprint-33
- Pilot sample E2E: 6 generated sources, 6 schemas detected, 6 files anonymized
- Handoff quick check: dashboard ready, pilot sample ready, release candidate ready

## Demo Screenshot Placeholders

- Dashboard overview screenshot
- Decision router cards screenshot
- Pilot sample report screenshot
- Graph/temporal output screenshot

## What I Built

I built the adapters, graph pipeline, temporal outputs, baseline comparisons, TGNN-style memory MVP, anomaly triage, decision router, dashboard exports, pilot intake workflow, and release handoff tooling.

## Limitations

Not production-ready. Not APT detection. No confirmed compromise claim. No actor attribution. No SIEM/SOAR replacement. No automated response.

## Future Work

Real pilot exports, larger benchmark evaluation, stronger temporal neural modeling, controlled SOC feedback, and careful deployment-readiness analysis.
""",
    "docs/demo_video_script.md": """# Demo Video Script

## 1. Opening

This is Cyber TGNN AI, a defensive graph-temporal cybersecurity AI MVP for analyst-support and shadow-mode review.

## 2. Problem

Security teams receive logs from many tools. The hard part is connecting entities, timing, and candidate behavior patterns without overstating certainty.

## 3. System Architecture

The system adapts exported logs, anonymizes values, builds graph and temporal representations, compares model signals, and routes candidate outputs into SOC-style decision cards.

## 4. Pilot Sample Intake

The sample pilot pack shows how Cloudflare-like, Wazuh-like, Splunk-like, Nginx-like, Linux auth-like, and Windows Security-like exports pass through schema detection, anonymization, and shadow-mode processing.

## 5. Decision Router Dashboard

The read-only dashboard shows analyst-support outputs, model agreement, uncertainty, and candidate triage views.

## 6. SOC Decision Card Explanation

Each card is a cautious review aid. It is not confirmed compromise and not production SOC automation.

## 7. Metrics And Validation

The project uses deterministic tests, release audits, pilot E2E validation, and handoff checks to make the demo reviewable.

## 8. Limitations

This is not production SOC, not APT detection, not actor attribution, and not automated response.

## 9. Next Steps

Use anonymized real pilot exports, expand benchmark coverage, and continue validation before any operational claims.
""",
    "docs/reviewer_checklist.md": """# Reviewer Checklist

- Install environment
- Run tests
- Run one-command handoff
- Open dashboard
- Inspect decision cards
- Inspect claim-control docs
- Inspect final technical report
- Inspect pilot sample E2E
- Inspect release audit
- Review limitations
""",
    "docs/artifact_policy.md": """# Artifact Policy

## What Should Be Committed

- Source code
- Tests
- Documentation
- Web demo assets
- Demo package
- Handoff package
- Synthetic sample pilot pack
- Release candidate and handoff reports needed for review

## What Should Not Be Committed

- Real pilot data
- Secrets
- Credentials
- Tokens
- Private keys
- Private anonymization mappings
- Large raw datasets or local archives

## Pilot Data

Real pilot files should be placed only in controlled local folders and reviewed before sharing. Public releases should use synthetic sample data.

## Private Anonymization Mappings

Private mappings must stay outside public release folders.

## Generated Reports

Review-oriented reports may be included when they do not expose secrets or sensitive raw telemetry.

## Synthetic Sample Data

Synthetic sample data under `data/pilot/raw/sample_pack/` is safe for demo workflow validation.
""",
    "docs/docker_demo_guide.md": """# Docker Demo Guide

Docker support is optional. It is intended for local static demo validation only.

```bash
docker compose -f docker-compose.demo.yml up --build
```

Open `http://localhost:8000/web_demo/decision_router.html`.

The container does not require GPU, live credentials, or expensive neural training.
""",
}


def run_sprint34(
    project_root: str | Path = PROJECT_ROOT,
    output_dir: str | Path = "reports/release_packaging",
    release_bundle_dir: str | Path = "release_bundle",
    validate_docker: bool = False,
) -> dict[str, object]:
    root = Path(project_root)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    _write_docs(root)
    hygiene = run_repository_hygiene_audit(root, output)
    artifact_policy = validate_artifact_policy(root)
    release = generate_release_bundle(root, release_bundle_dir, output)
    docker_status = _validate_docker(root, output) if validate_docker else "not_validated"
    summary = {
        "repository_hygiene_status": hygiene["status"],
        "critical_findings": hygiene["critical_findings"],
        "warning_findings": hygiene["warning_findings"],
        "release_bundle_created": release["release_bundle_created"],
        "release_file_count": release["release_file_count"],
        "github_guide_created": (root / "docs" / "github_release_guide.md").exists(),
        "portfolio_page_created": (root / "docs" / "portfolio_project_page.md").exists(),
        "demo_video_script_created": (root / "docs" / "demo_video_script.md").exists(),
        "reviewer_checklist_created": (root / "docs" / "reviewer_checklist.md").exists(),
        "artifact_policy": artifact_policy,
        "docker_status": docker_status,
        "caution_status": "explicit",
        "final_interpretation": "ready_for_portable_review" if hygiene["critical_findings"] == 0 else "review_required",
        "recommended_next_step": "Review release_bundle and run scripts/run_demo for a reviewer walkthrough.",
        "caution": CAUTION,
    }
    _write_json(output / "sprint34_summary.json", summary)
    _write_json(output / "limitations.json", {"caution": CAUTION})
    return summary


def _write_docs(root: Path) -> None:
    for rel, content in DOCS.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def _validate_docker(root: Path, output: Path) -> str:
    if not (root / "Dockerfile.demo").exists():
        payload = {"docker_status": "not_configured"}
    elif shutil.which("docker") is None:
        payload = {"docker_status": "not_validated", "reason": "docker_cli_not_available"}
    else:
        result = subprocess.run(["docker", "--version"], cwd=root, text=True, capture_output=True, check=False)
        payload = {"docker_status": "validated_cli_available" if result.returncode == 0 else "not_validated", "stdout": result.stdout, "stderr": result.stderr}
    _write_json(output / "docker_validation.json", payload)
    return str(payload["docker_status"])


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-34 portable release packaging.")
    parser.add_argument("--output-dir", default="reports/release_packaging")
    parser.add_argument("--release-bundle-dir", default="release_bundle")
    parser.add_argument("--validate-docker", action="store_true")
    parser.add_argument("--quick", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = run_sprint34(PROJECT_ROOT, args.output_dir, args.release_bundle_dir, args.validate_docker)
    keys = [
        "repository_hygiene_status",
        "critical_findings",
        "warning_findings",
        "release_bundle_created",
        "release_file_count",
        "docker_status",
        "portfolio_page_created",
        "demo_video_script_created",
        "reviewer_checklist_created",
    ]
    for key in keys:
        print(f"{key}={summary.get(key)}")
    print(f"output_dir={args.output_dir}")


if __name__ == "__main__":
    main()
