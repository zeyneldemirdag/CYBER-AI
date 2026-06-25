# Troubleshooting Guide

## Local Browser Blocks Json Fetch

Serve the repository with `python -m http.server 8000` and open `http://localhost:8000/web_demo/decision_router.html`.

## Missing Pilot Raw Files

Place exported CSV/JSON files in `data/pilot/raw/` or run the Sprint-32 sample pack runner.

## Unsupported Schema

Review `schema_detection_summary.json`; unsupported files should be reported, not hidden.

## Missing Optional Torch Or Pyg

Neural dependencies are optional for the demo and should be warnings unless a neural workflow is selected.

## Windows Path Issues

Run commands from the CYBER-AI project root and quote paths that contain spaces or Turkish characters.

## Non Utf8 Log Files

Convert exports to UTF-8 when possible or validate parsing on a copy first.

## Large File Memory Warning

Use limited rows, stratified subsets, or pilot exports before full-scale processing.

## No Dashboard Cards Rendered

Check that `web_demo/demo_data/decision_router/soc_decision_cards.json` exists and parses.

## Stale Reports

Rerun the relevant Sprint runner and compare timestamps in `reports/`.

## Limitations

This guide supports local demo and pilot validation workflows. It does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.
