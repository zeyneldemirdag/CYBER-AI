# Security Policy

Cyber TGNN AI is a defensive cybersecurity research MVP and portfolio/demo project.

## Scope

This repository is intended for:

- defensive log analysis research
- graph-temporal telemetry processing
- SOC-style analyst decision support
- cautious demo and academic review workflows

It is not intended for offensive activity, automated response execution, actor attribution, confirmed compromise claims, or production SOC deployment.

## Sensitive Data

Do not commit:

- credentials
- API keys
- tokens
- private keys
- raw private telemetry
- private anonymization mappings
- live database files
- large raw benchmark archives

The `.gitignore` is configured to exclude known local/private artifacts such as live inboxes, local databases, large CICIDS2017 CSV files, raw Cloudflare/taxi telemetry, and private mapping folders.

## Reporting Issues

If you find a security issue in this research codebase, open a private GitHub security advisory if available, or contact the repository owner directly.

Please do not include real secrets, private logs, IP lists, or customer telemetry in public issues.

## Defensive Use Boundary

Cyber TGNN AI outputs are analyst triage signals. They do not confirm attacks, attribute actors, prove compromise, replace SIEM/SOAR platforms, or execute response actions.
