# GitHub Release Readiness

This checklist tracks what is safe to show in the GitHub repository and what should stay local.

## Current Repository Position

- Project type: defensive cybersecurity AI research MVP.
- Validation: `python -m pytest` currently reports `324 passed`.
- Completed sprint track: Sprint-1 through Sprint-47.
- GitHub visibility recommendation: keep private until a separate public-release cleanup is completed.

## Safe To Include

- Source code under `src/`.
- Tests under `tests/`.
- Project documentation under `docs/`.
- Read-only web demo files under `web_demo/`.
- Synthetic sample data and small generated demo artifacts.
- Review-oriented reports that do not expose secrets or sensitive raw telemetry.

## Keep Local Or Excluded

- `archive.zip`.
- Full CICIDS2017 raw CSV files.
- Live SQLite databases.
- Raw private Cloudflare/taxi telemetry.
- Live collector inbox files.
- Private pilot exports.
- Private anonymization mappings.
- Credentials, tokens, API keys, passwords, private keys, or session material.

## Pre-Public Checklist

- Re-run `python -m pytest`.
- Review `.gitignore` against any newly generated raw telemetry.
- Run a secret scan or equivalent manual search.
- Remove or anonymize any real IP/domain/user telemetry not intended for public release.
- Confirm README keeps all caution language.
- Confirm no claim of production readiness, confirmed attacks, APT detection, actor attribution, automated response, or SIEM/SOAR replacement.
- Prefer a tagged private release first, such as `v0.1-private-mvp`.

## Recommended GitHub Repo Description

```text
Defensive cybersecurity AI research MVP for graph-temporal log analysis, TGNN-style triage, SOC decision support, and cautious analyst review.
```

## Suggested Topics

```text
cybersecurity
graph-learning
temporal-graphs
soc
threat-detection
anomaly-detection
python
research
defensive-security
```
