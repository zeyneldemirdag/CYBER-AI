# Reproducibility Runbook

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
