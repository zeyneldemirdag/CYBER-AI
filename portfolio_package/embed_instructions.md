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
