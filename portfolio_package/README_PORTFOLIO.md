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
