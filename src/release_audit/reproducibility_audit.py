from __future__ import annotations

import json
from pathlib import Path


REQUIRED_RUNNERS = [
    "src/run_sprint28_decision_router.py",
    "src/run_sprint29_dashboard_integration.py",
    "src/run_sprint30_release_candidate_audit.py",
]


def run_reproducibility_audit(project_root: str | Path = ".", output_dir: str | Path | None = None) -> dict[str, object]:
    root = Path(project_root)
    output = Path(output_dir) if output_dir else root / "reports" / "release_candidate"
    output.mkdir(parents=True, exist_ok=True)
    status = (root / "PROJECT_STATUS.md").read_text(encoding="utf-8", errors="ignore") if (root / "PROJECT_STATUS.md").exists() else ""
    payload = {
        "requirements_exists": (root / "requirements.txt").exists(),
        "readme_exists": (root / "README.md").exists(),
        "pytest_command": "python -m pytest",
        "validation_result_mentions_192_passed": "192 passed" in status,
        "runner_scripts": {runner: (root / runner).exists() for runner in REQUIRED_RUNNERS},
        "project_has_caveats": all(term in status.lower() for term in ["not", "production", "apt", "confirmed"]),
    }
    payload["valid"] = bool(payload["requirements_exists"] and payload["readme_exists"] and all(payload["runner_scripts"].values()))
    (output / "reproducibility_audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    _write_runbook(root / "docs" / "reproducibility_runbook.md")
    return payload


def _write_runbook(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        """# Reproducibility Runbook

## Environment

Install the lightweight Python requirements from `requirements.txt` in a local Python environment.

## Validate Tests

```bash
python -m pytest
```

## Generate Decision Router Outputs

```bash
python src/run_sprint28_decision_router.py --quick
```

## Generate Dashboard Integration

```bash
python src/run_sprint29_dashboard_integration.py
```

## Run Release Candidate Audit

```bash
python src/run_sprint30_release_candidate_audit.py
```

## Open Demo

```bash
python -m http.server 8000
```

Open:

```text
http://localhost:8000/web_demo/decision_router.html
```

## Known Limitations

Synthetic benchmarks, no production validation, no confirmed compromise, no APT detection, no actor attribution, and no SIEM/SOAR replacement.
""",
        encoding="utf-8",
    )
