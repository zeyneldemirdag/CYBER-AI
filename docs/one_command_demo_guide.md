# One-Command Demo Guide

## Quick Start

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
```

## Full Validation

```bash
python src/run_sprint33_one_command_handoff.py --mode full_validation --run-pytest
```

## Open Dashboard

```bash
python -m http.server 8000
```

Open:

```text
http://localhost:8000/web_demo/decision_router.html
```

## Run Pilot Sample

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

## Add Real Export Files

Put CSV/JSON exports into:

```text
data/pilot/raw/
```

Then run:

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```

## Limitations

This workflow is for demo validation and handoff. It does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, full TGN/TGAT, or automated response.

