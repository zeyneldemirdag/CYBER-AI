# Cyber TGNN AI Handoff Package

Cyber TGNN AI is a defensive cybersecurity AI research MVP/demo. It reads security log exports, anonymizes and standardizes them, builds graph/temporal representations, and presents analyst-facing decision-support outputs.

## Run Demo

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
python -m http.server 8000
```

Open `http://localhost:8000/web_demo/decision_router.html`.

## Run Pilot Sample

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

## Add Real Exported Logs

Place CSV/JSON exports in `data/pilot/raw/`, then run:

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```

## Prohibited Claims

Do not claim production readiness, APT detection, confirmed compromise, actor attribution, complete neural TGN/TGAT capability, SIEM/SOAR replacement, autonomous blocking, or detection guarantees.
