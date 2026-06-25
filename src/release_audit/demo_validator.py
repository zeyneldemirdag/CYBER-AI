from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


DEMO_CHECKS = [
    "web_demo/index.html",
    "web_demo/decision_router.html",
    "web_demo/assets/decision_router.js",
    "web_demo/assets/decision_router.css",
    "web_demo/demo_data/decision_router/router_summary.json",
    "web_demo/demo_data/decision_router/soc_decision_cards.json",
    "demo_package/executive_summary_decision_router.md",
    "demo_package/demo_talking_points.md",
    "docs/executive_demo_storyline.md",
    "docs/decision_router_dashboard_guide.md",
]


def validate_demo(project_root: str | Path = ".", output_dir: str | Path | None = None) -> dict[str, object]:
    root = Path(project_root)
    output = Path(output_dir) if output_dir else root / "reports" / "release_candidate"
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for rel in DEMO_CHECKS:
        path = root / rel
        rows.append({"path": rel, "exists": path.exists(), "json_parseable": _json_ok(path) if path.suffix == ".json" else None})
    frame = pd.DataFrame(rows)
    frame.to_csv(output / "demo_validation_checklist.csv", index=False)
    payload = {"valid": bool(frame["exists"].all()), "missing": frame[~frame["exists"]]["path"].tolist(), "checks": frame.to_dict("records")}
    (output / "demo_validation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    _write_demo_checklist(root / "docs" / "demo_verification_checklist.md", payload)
    return payload


def _json_ok(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return True
    except json.JSONDecodeError:
        return False


def _write_demo_checklist(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = """# Demo Verification Checklist

## Open Local Demo

From the project root:

```bash
python -m http.server 8000
```

Open:

```text
http://localhost:8000/web_demo/decision_router.html
```

## Expected Page Checks

- Page title: Cyber TGNN AI | Decision Router Demo
- Summary cards: router metrics should render.
- Model rows: MLP, static embedding, temporal memory, calibrated ensemble, and decision router should appear when data is available.
- SOC decision cards: top cards should render.
- Caution panel: limitations and prohibited claims must be visible.

## Fallback

If browser security blocks local JSON fetch from `file://`, use the localhost command above.

## Current Validation

"""
    text += json.dumps(payload, indent=2)
    path.write_text(text, encoding="utf-8")
