from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


ISSUES = [
    ("local_browser_blocks_json_fetch", "Serve the repository with `python -m http.server 8000` and open `http://localhost:8000/web_demo/decision_router.html`."),
    ("missing_pilot_raw_files", "Place exported CSV/JSON files in `data/pilot/raw/` or run the Sprint-32 sample pack runner."),
    ("unsupported_schema", "Review `schema_detection_summary.json`; unsupported files should be reported, not hidden."),
    ("missing_optional_torch_or_pyg", "Neural dependencies are optional for the demo and should be warnings unless a neural workflow is selected."),
    ("windows_path_issues", "Run commands from the CYBER-AI project root and quote paths that contain spaces or Turkish characters."),
    ("non_utf8_log_files", "Convert exports to UTF-8 when possible or validate parsing on a copy first."),
    ("large_file_memory_warning", "Use limited rows, stratified subsets, or pilot exports before full-scale processing."),
    ("no_dashboard_cards_rendered", "Check that `web_demo/demo_data/decision_router/soc_decision_cards.json` exists and parses."),
    ("stale_reports", "Rerun the relevant Sprint runner and compare timestamps in `reports/`."),
]


def generate_troubleshooting_report(project_root: str | Path = PROJECT_ROOT, output_dir: str | Path = "reports/handoff") -> dict[str, object]:
    root = Path(project_root)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    payload = {
        "issue_count": len(ISSUES),
        "issues": [{"issue": issue, "guidance": guidance} for issue, guidance in ISSUES],
        "caution": "Troubleshooting guidance supports defensive demo review only and does not authorize response actions.",
    }
    (docs / "troubleshooting_guide.md").write_text(_markdown(), encoding="utf-8")
    _write_json(output / "troubleshooting_report.json", payload)
    return payload


def _markdown() -> str:
    body = "\n".join(f"## {issue.replace('_', ' ').title()}\n\n{guidance}\n" for issue, guidance in ISSUES)
    return f"""# Troubleshooting Guide

{body}
## Limitations

This guide supports local demo and pilot validation workflows. It does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.
"""


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

