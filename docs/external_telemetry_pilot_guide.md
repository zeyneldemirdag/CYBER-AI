# External Telemetry Pilot Guide

## Purpose

This guide explains how to validate exported telemetry safely before using it in Cyber TGNN AI shadow-mode analysis.

## Supported Export Types

- Cloudflare firewall exports
- Splunk CSV exports
- Wazuh JSON alerts
- Nginx access logs
- Linux auth logs
- Windows Security exports
- generic firewall/security event CSV or JSON files

## Folder Structure

Place exported files under:

```text
data/pilot/raw/
```

Do not place credentials, API tokens, private keys, passwords, or secrets in the folder.

## Privacy and Anonymization

Sensitive entities such as IPs, users, hosts, domains, paths, and command lines are deterministically anonymized before shadow-mode processing.

## Shadow-Mode Analysis

Shadow-mode means no blocking, no automated response, no live integration, and no confirmed incident claim. The pipeline only creates analysis artifacts for review.

## Expected Outputs

- `reports/pilot_validation/intake_manifest.json`
- `reports/pilot_validation/schema_detection_summary.json`
- `reports/pilot_validation/anonymization_summary.json`
- `reports/pilot_validation/pilot_validation_report.md`
- `reports/pilot_validation/pilot_readiness_checklist.md`

## What This Does Not Prove

This does not prove production performance, confirmed compromise, APT detection, actor attribution, or SIEM/SOAR replacement.
