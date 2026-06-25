# Pilot Sample Pack Guide

## Purpose

The pilot sample pack validates the external telemetry intake workflow with deterministic synthetic export files. It is a safe rehearsal before using real customer, lab, or enterprise exports.

## Generated Sample Sources

- Cloudflare-like firewall events
- Wazuh-like alerts
- Splunk-like CSV exports
- Nginx-like access logs
- Linux auth-like events
- Windows Security-like events

## How to Run

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

## Where Outputs Go

- `data/pilot/raw/sample_pack/`
- `data/pilot/anonymized/sample_pack/`
- `data/pilot/processed/sample_pack/`
- `data/pilot/graph/sample_pack/`
- `reports/pilot_sample_e2e/`

## How to Replace With Real Export

Place real exported telemetry files under `data/pilot/raw/` and run the Sprint-31 external telemetry validation runner. Real pilot exports should be reviewed for privacy and scope before analysis.

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```

## Privacy Warning

Do not include credentials, secrets, API tokens, passwords, private keys, session cookies, or other sensitive raw values in shared pilot files or public reports.

## Limitations

Synthetic sample files validate workflow plumbing only. They do not prove production detection, confirmed compromise, APT detection, actor attribution, live SIEM integration, or automated response capability.
