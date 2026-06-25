# Demo Verification Checklist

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

{
  "valid": true,
  "missing": [],
  "checks": [
    {
      "path": "web_demo/index.html",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "web_demo/decision_router.html",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "web_demo/assets/decision_router.js",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "web_demo/assets/decision_router.css",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "web_demo/demo_data/decision_router/router_summary.json",
      "exists": true,
      "json_parseable": true
    },
    {
      "path": "web_demo/demo_data/decision_router/soc_decision_cards.json",
      "exists": true,
      "json_parseable": true
    },
    {
      "path": "demo_package/executive_summary_decision_router.md",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "demo_package/demo_talking_points.md",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "docs/executive_demo_storyline.md",
      "exists": true,
      "json_parseable": null
    },
    {
      "path": "docs/decision_router_dashboard_guide.md",
      "exists": true,
      "json_parseable": null
    }
  ]
}