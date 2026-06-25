from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CAUTION = "Cyber TGNN AI is a defensive MVP/demo and analyst-support prototype. It is not production ready, does not detect APTs, does not confirm compromise, does not attribute actors, does not replace SIEM/SOAR, and does not execute response actions."


BUNDLE_FILES = {
    "RELEASE_README.md": """# Cyber TGNN AI Release Bundle

This bundle prepares Cyber TGNN AI for portable review. It references the source project, demo commands, limitations, and reviewer checklist without copying large datasets.
""",
    "INSTALL_QUICKSTART.md": """# Install Quickstart

```bash
python -m venv .venv
python -m pip install -r requirements.txt
```
""",
    "DEMO_QUICKSTART.md": """# Demo Quickstart

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
python -m http.server 8000
```

Open `http://localhost:8000/web_demo/decision_router.html`.
""",
    "PROJECT_SUMMARY.md": """# Project Summary

Cyber TGNN AI reads exported defensive telemetry, anonymizes and standardizes events, builds graph-temporal representations, and presents cautious analyst-support outputs.
""",
    "LIMITATIONS_AND_NON_CLAIMS.md": f"""# Limitations And Non-Claims

{CAUTION}

Outputs are candidate triage and review aids only.
""",
    "REVIEWER_CHECKLIST.md": """# Reviewer Checklist

- Install dependencies
- Run `python -m pytest`
- Run `python src/run_sprint33_one_command_handoff.py --mode quick`
- Open the dashboard
- Inspect decision cards
- Review claim-control and limitation documents
""",
    "RELEASE_NOTES.md": """# Release Notes

Portable review package for the Cyber TGNN AI MVP/demo. No new detection model is introduced in Sprint-34.
""",
}


def generate_release_bundle(
    project_root: str | Path = PROJECT_ROOT,
    release_bundle_dir: str | Path = "release_bundle",
    output_dir: str | Path = "reports/release_packaging",
) -> dict[str, object]:
    root = Path(project_root)
    bundle = root / release_bundle_dir if not Path(release_bundle_dir).is_absolute() else Path(release_bundle_dir)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    bundle.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    files = []
    for name, content in BUNDLE_FILES.items():
        path = bundle / name
        path.write_text(content, encoding="utf-8")
        files.append(str(path.relative_to(root)) if path.is_relative_to(root) else str(path))
    manifest = {
        "release_bundle_created": True,
        "release_bundle_dir": str(bundle),
        "files": files,
        "file_count": len(files) + 1,
        "referenced_paths": [
            "src/",
            "tests/",
            "docs/",
            "web_demo/",
            "demo_package/",
            "handoff_package/",
            "reports/handoff/",
            "reports/release_candidate/",
            "reports/pilot_sample_e2e/",
        ],
        "excluded_by_default": ["archive.zip", "real pilot exports", "credentials", "private anonymization mappings", "large raw datasets"],
        "caution": CAUTION,
    }
    (bundle / "ARTIFACT_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _write_json(output / "release_bundle_manifest.json", manifest)
    summary = {"release_bundle_created": True, "release_file_count": manifest["file_count"], "release_bundle_dir": str(bundle), "caution": CAUTION}
    _write_json(output / "release_packaging_summary.json", summary)
    return summary


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

