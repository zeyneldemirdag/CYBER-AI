from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_DIR = PROJECT_ROOT / "portfolio_package"


ASSETS = [
    ("web_demo/index.html", "Standalone portfolio web demo entry point."),
    ("web_demo/styles.css", "Dark navy/cyan web demo styling."),
    ("web_demo/app.js", "Static web demo data rendering logic."),
    ("web_demo/demo_data/", "Generated JSON data used by the static web demo."),
    ("web_demo/demo_data/cloudflare_tgnn_summary.json", "Cloudflare TGNN-style temporal triage summary for the web demo."),
    ("web_demo/demo_data/anomaly_cloudflare_summary.json", "Cloudflare graph-temporal anomaly summary for the web demo."),
    ("web_demo/demo_data/anomaly_cloudflare_events.json", "Cloudflare example anomaly events for the web demo."),
    ("reports/sample_entity_expanded_graph.png", "Sample entity-expanded graph visualization."),
    ("reports/cicids_entity_expanded_graph.png", "CICIDS-style entity-expanded graph visualization."),
    ("reports/tgnn_cloudflare/cloudflare_tgnn_summary.json", "Source Cloudflare TGNN-style temporal triage summary."),
    ("reports/anomaly_cloudflare/anomaly_summary.json", "Source Cloudflare graph-temporal anomaly summary."),
    ("reports/anomaly_cloudflare/anomaly_events.csv", "Source Cloudflare anomaly event table."),
    ("reports/anomaly_cloudflare/top_anomalous_entities.csv", "Source Cloudflare top anomalous entity table."),
    ("reports/anomaly_cloudflare/top_anomalous_paths.csv", "Source Cloudflare top anomalous path table."),
    ("reports/anomaly_cloudflare/temporal_anomaly_windows.csv", "Source Cloudflare temporal anomaly window table."),
    ("docs/final_summary.md", "Final project summary document."),
    ("docs/architecture_overview.md", "Project architecture overview document."),
    ("docs/demo_runbook.md", "Demo runbook for project presentation."),
    ("PROJECT_STATUS.md", "Current sprint and validation status."),
    ("README.md", "Main project README."),
]


PROJECT_CARD = {
    "project_name": "Cyber TGNN AI",
    "subtitle": "Defensive Cybersecurity AI MVP for Log-to-Graph Attack Triage",
    "short_description": (
        "A defensive cyber-AI MVP that converts firewall and security logs into graph and temporal structures, "
        "applies TGNN-style temporal triage and graph-temporal anomaly scoring, and presents SOC-oriented "
        "decision-support outputs with possible MITRE mappings and analyst recommendations."
    ),
    "status": "MVP/demo prototype",
    "category": "Cybersecurity AI / Graph ML / SOC Decision Support",
    "demo_type": "Read-only portfolio demo",
    "positioning": "Graph-temporal anomaly and triage intelligence layer on top of SIEM/SOAR/firewall/log telemetry; not a SIEM/SOAR replacement.",
    "key_metrics": {
        "tests": "89 passed",
        "completed_sprints": 17,
        "cloudflare_events": 49,
        "cloudflare_temporal_edges": 196,
        "cloudflare_unique_source_ips": 26,
        "cloudflare_unique_paths": 44,
        "cloudflare_anomaly_high_or_critical": 9,
    },
    "badges": [
        "Defensive AI",
        "Graph ML",
        "TGNN-style MVP",
        "Temporal Anomaly Scoring",
        "SOC Triage",
        "MITRE Mapping",
        "Cloudflare Telemetry",
        "Read-only Demo",
    ],
    "links": {
        "web_demo": "web_demo/index.html",
        "web_demo_anomaly_section": "web_demo/index.html#anomaly",
        "streamlit_dashboard": "dashboard/streamlit_app.py",
        "docs": "docs/final_summary.md",
    },
    "disclaimer": (
        "Read-only defensive MVP/demo. Does not confirm attacks, does not execute response actions, does not claim "
        "APT detection, does not claim production readiness, and does not replace SIEM/SOAR platforms."
    ),
}


TECH_STACK_TAGS = [
    "Python",
    "Pandas",
    "scikit-learn",
    "NetworkX",
    "Matplotlib",
    "Graph ML",
    "Temporal Graphs",
    "TGNN-style Temporal Memory",
    "Anomaly Scoring",
    "SOC Triage",
    "MITRE ATT&CK",
    "Cloudflare Firewall Events",
    "Streamlit",
    "HTML",
    "CSS",
    "JavaScript",
]


def detect_validation_result() -> str:
    status_path = PROJECT_ROOT / "PROJECT_STATUS.md"
    if not status_path.exists():
        return PROJECT_CARD["key_metrics"]["tests"]
    text = status_path.read_text(encoding="utf-8")
    matches = re.findall(r"(\d+\s+passed)", text)
    return matches[-1] if matches else PROJECT_CARD["key_metrics"]["tests"]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def build_asset_manifest() -> dict:
    assets = []
    for relative_path, purpose in ASSETS:
        path = PROJECT_ROOT / relative_path
        assets.append({"path": relative_path, "exists": path.exists(), "purpose": purpose})
    return {
        "generated_for": "Cyber TGNN AI portfolio integration",
        "asset_count": len(assets),
        "assets_found": sum(1 for asset in assets if asset["exists"]),
        "assets": assets,
    }


def project_page_content() -> str:
    return """
# Cyber TGNN AI

## Overview

Cyber TGNN AI is a defensive cybersecurity AI MVP that turns firewall and security logs into graph and temporal graph structures. It applies graph-enriched baselines, TGNN-style temporal memory triage, graph-temporal anomaly scoring, possible MITRE ATT&CK mapping, and analyst-oriented recommendations.

The project is a decision-support prototype, not a production SOC or SOAR system. Its purpose is to show how graph-temporal modeling can add triage intelligence on top of existing SIEM/SOAR/firewall/log telemetry.

## What It Does

- Converts cybersecurity logs into a standard event schema.
- Builds event/entity graph structures.
- Creates temporal edge streams.
- Evaluates baseline and graph-enriched models.
- Includes a TGNN-style temporal memory MVP.
- Produces SOC-style risk outputs.
- Maps possible MITRE ATT&CK techniques.
- Generates defensive recommendations.
- Computes graph-temporal anomaly scores.
- Displays results in read-only dashboards and a portfolio web demo.

## Real Cloudflare Telemetry

Real Cloudflare Firewall Events from a live website were integrated into the project. The Cloudflare flow produced 49 cleaned blocked events, 196 temporal graph edges, 26 unique source IPs, and 44 unique requested paths.

TGNN-style temporal triage was applied to the Cloudflare telemetry. Graph-temporal anomaly scoring found 9 high-or-critical anomaly triage events. These results are defensive triage signals only; they are not confirmed attack attribution and not a balanced ML benchmark.

## Graph-Temporal Anomaly Intelligence

This layer computes interpretable anomaly scores using:

- entity frequency anomaly
- path rarity
- temporal burst
- graph novelty
- sequence anomaly
- TGNN-style memory intensity

It is designed to add triage intelligence on top of SIEM/SOAR/firewall/log telemetry. It does not replace SIEM/SOAR and does not claim APT detection.

## Architecture

```text
Log CSV / JSON
-> Adapter
-> Preprocessing
-> Graph Construction
-> Temporal Edges
-> TGNN-style Memory
-> Graph-Temporal Anomaly Score
-> SOC Risk Output
-> MITRE Mapping
-> Recommendations
-> Dashboard / Web Demo
```

## Demo Scope

- Read-only
- Defensive
- No automated response
- No exploit execution
- No production SOC claim
- No confirmed attack attribution
- No APT detection claim
- No SIEM/SOAR replacement claim

## Future Work

- full CICIDS2017 integration
- UNSW-NB15 adapter
- Splunk/Wazuh/SIEM export adapter
- multi-source telemetry schema for APT-like behavioral correlation
- full neural TGN/TGAT implementation
- larger benchmarks
- production-grade SOC dashboard
"""


def project_highlights() -> str:
    return """
# Project Highlights

- End-to-end cybersecurity AI pipeline
- Standard adapter layer for security logs
- Graph-based log modeling
- Temporal edge stream processing
- TGNN-style temporal memory MVP
- Graph-temporal anomaly scoring
- Real Cloudflare Firewall telemetry integration
- SOC-style alert standardization
- Possible MITRE ATT&CK mapping
- Defensive recommendation generation
- Read-only Streamlit dashboard
- Portfolio-ready web demo with dark navy/cyan neon UI
"""


def demo_disclaimer() -> str:
    return """
# Demo Disclaimer

This is a defensive MVP/demo.

It does not confirm attacks.
It does not execute automated blocking or response actions.
It does not claim APT detection.
It does not claim production SOC readiness.
It does not replace SIEM/SOAR systems.
Cloudflare events are single-class blocked-event telemetry.
MITRE mappings are possible technique mappings, not attribution.
The TGNN-style MVP is not a full neural TGN/TGAT implementation.
"""


def embed_instructions() -> str:
    return """
# Embed Instructions

## Option A: Link To Standalone Demo

Link directly to `web_demo/index.html` from your personal website project page.

## Option B: Copy Static Demo Folder

Copy the full `web_demo/` folder into your personal website, for example:

```text
public/demo/cyber-ai/
```

Preserve the relative paths to `demo_data/` so the static JavaScript can load JSON snapshots correctly.

## Option C: Generate A Dynamic Project Card

Use `portfolio_package/project_card.json` as a data source for a React, Next.js, Astro, or static-site project card.

## Option D: Use Ready-Made Snippet

Paste `portfolio_snippet.html` and `portfolio_snippet.css` into a project card section.

## Suggested Routes

- `/projects/cyber-tgnn-ai`
- `/demo/cyber-ai`
- `/portfolio/cyber-tgnn-ai`

## Deployment Notes

The static `web_demo/` can be served by any static hosting setup. If importing into another site, preserve relative paths to `demo_data`. For React/Next/personal sites, `project_card.json` can be used as the data source.
"""


def portfolio_snippet_html() -> str:
    badges = "".join(f'<span class="cyber-ai-badge">{badge}</span>' for badge in PROJECT_CARD["badges"][:6])
    return f"""
<article class="cyber-ai-card">
  <div class="cyber-ai-card__header">
    <span class="cyber-ai-kicker">{PROJECT_CARD["category"]}</span>
    <h3>{PROJECT_CARD["project_name"]}</h3>
    <p class="cyber-ai-subtitle">{PROJECT_CARD["subtitle"]}</p>
  </div>
  <p class="cyber-ai-description">{PROJECT_CARD["short_description"]}</p>
  <div class="cyber-ai-badges">
    {badges}
  </div>
  <div class="cyber-ai-metrics">
    <span><strong>{PROJECT_CARD["key_metrics"]["tests"]}</strong> tests</span>
    <span><strong>{PROJECT_CARD["key_metrics"]["cloudflare_events"]}</strong> Cloudflare events</span>
    <span><strong>{PROJECT_CARD["key_metrics"]["cloudflare_anomaly_high_or_critical"]}</strong> high/critical anomaly signals</span>
  </div>
  <div class="cyber-ai-actions">
    <a href="web_demo/index.html">View Demo</a>
    <a href="web_demo/index.html#anomaly">View Anomaly Section</a>
    <a href="docs/final_summary.md">View Technical Summary</a>
  </div>
  <p class="cyber-ai-disclaimer">Read-only defensive MVP/demo. No confirmed attack attribution. Not a SIEM/SOAR replacement.</p>
</article>
"""


def portfolio_snippet_css() -> str:
    return """
.cyber-ai-card {
  max-width: 760px;
  padding: 28px;
  border: 1px solid rgba(56, 189, 248, 0.35);
  border-radius: 18px;
  background:
    radial-gradient(circle at 18% 12%, rgba(56, 189, 248, 0.16), transparent 18rem),
    rgba(8, 18, 35, 0.78);
  color: #e5f3ff;
  box-shadow: 0 0 32px rgba(56, 189, 248, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(18px);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.cyber-ai-kicker {
  color: #38bdf8;
  font-size: 0.78rem;
  font-weight: 900;
  text-transform: uppercase;
}

.cyber-ai-card h3 {
  margin: 8px 0;
  font-size: clamp(2rem, 5vw, 3.4rem);
  line-height: 0.95;
}

.cyber-ai-subtitle,
.cyber-ai-description,
.cyber-ai-disclaimer {
  color: #94a3b8;
}

.cyber-ai-description {
  font-size: 1rem;
  line-height: 1.65;
}

.cyber-ai-badges,
.cyber-ai-actions,
.cyber-ai-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 18px;
}

.cyber-ai-badge,
.cyber-ai-metrics span {
  padding: 7px 10px;
  border: 1px solid rgba(56, 189, 248, 0.24);
  border-radius: 999px;
  background: rgba(56, 189, 248, 0.08);
  color: #cbd5e1;
  font-size: 0.82rem;
  font-weight: 800;
}

.cyber-ai-metrics strong {
  color: #38bdf8;
}

.cyber-ai-actions a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0 16px;
  border: 1px solid rgba(56, 189, 248, 0.4);
  border-radius: 12px;
  color: #e5f3ff;
  text-decoration: none;
  font-weight: 900;
  background: rgba(3, 12, 24, 0.72);
  transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
}

.cyber-ai-actions a:hover {
  transform: translateY(-2px);
  border-color: rgba(56, 189, 248, 0.72);
  box-shadow: 0 0 28px rgba(56, 189, 248, 0.24);
}

.cyber-ai-disclaimer {
  margin: 18px 0 0;
  font-size: 0.84rem;
}
"""


def readme_portfolio() -> str:
    return """
# CYBER-AI Portfolio Package

This folder contains reusable portfolio integration assets for the Cyber TGNN AI project.

Recommended project category:

```text
Cybersecurity AI / Graph ML / SOC Decision Support
```

## Files

- `project_card.json`: short structured project-card data.
- `project_page_content.md`: full project page copy.
- `project_highlights.md`: short bullet highlights.
- `tech_stack_tags.json`: tags for website filters or badges.
- `demo_disclaimer.md`: cautious safety and scope wording.
- `asset_manifest.json`: available demo/report/documentation asset list.
- `embed_instructions.md`: integration guidance for personal websites.
- `portfolio_snippet.html`: paste-ready HTML project card.
- `portfolio_snippet.css`: matching dark navy/cyan card styling.

## Short Project Card

Use `project_card.json` for a compact project card. It includes title, subtitle, short description, badges, key metrics, links, and disclaimer text.

## Full Project Page

Use `project_page_content.md` for a longer project-detail page. It includes overview, what the project does, Cloudflare telemetry notes, anomaly intelligence positioning, architecture, demo scope, and future work.

## Demo Links

Standalone demo:

```text
web_demo/index.html
```

Anomaly intelligence section:

```text
web_demo/index.html#anomaly
```

## Website Integration

For a personal website, copy `web_demo/` into a public demo directory or link to it as a standalone static demo. For React/Next/Astro sites, use `project_card.json` as the data source and keep the demo disclaimer visible.

## Safety Wording

Cyber TGNN AI is a read-only defensive MVP/demo. It does not confirm attacks, execute response actions, claim APT detection, claim production readiness, or replace SIEM/SOAR systems.
"""


def write_portfolio_files() -> dict:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    validation_result = detect_validation_result()
    project_card = dict(PROJECT_CARD)
    project_card["key_metrics"] = dict(PROJECT_CARD["key_metrics"])
    project_card["key_metrics"]["tests"] = validation_result

    write_json(PACKAGE_DIR / "project_card.json", project_card)
    write_text(PACKAGE_DIR / "project_page_content.md", project_page_content())
    write_text(PACKAGE_DIR / "project_highlights.md", project_highlights())
    write_json(PACKAGE_DIR / "tech_stack_tags.json", TECH_STACK_TAGS)
    write_text(PACKAGE_DIR / "demo_disclaimer.md", demo_disclaimer())
    write_json(PACKAGE_DIR / "asset_manifest.json", build_asset_manifest())
    write_text(PACKAGE_DIR / "embed_instructions.md", embed_instructions())
    write_text(PACKAGE_DIR / "portfolio_snippet.html", portfolio_snippet_html())
    write_text(PACKAGE_DIR / "portfolio_snippet.css", portfolio_snippet_css())
    write_text(PACKAGE_DIR / "README_PORTFOLIO.md", readme_portfolio())

    manifest = build_asset_manifest()
    return {
        "package_path": str(PACKAGE_DIR),
        "detected_validation_result": validation_result,
        "assets_found": manifest["assets_found"],
        "recommended_demo_entry_path": "web_demo/index.html",
        "recommended_anomaly_section_path": "web_demo/index.html#anomaly",
    }


def main() -> dict:
    result = write_portfolio_files()
    print(f"package_path={result['package_path']}")
    print(f"detected_validation_result={result['detected_validation_result']}")
    print(f"assets_found={result['assets_found']}")
    print(f"recommended_demo_entry_path={result['recommended_demo_entry_path']}")
    print(f"recommended_anomaly_section_path={result['recommended_anomaly_section_path']}")
    return result


if __name__ == "__main__":
    main()

