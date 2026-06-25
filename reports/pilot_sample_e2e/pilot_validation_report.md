# Pilot External Telemetry Validation Report

## Input Files

- files_detected: 7

## Schema Detection

- schema_types: ['cloudflare_firewall', 'wazuh_alerts', 'splunk_export', 'nginx_access', 'linux_auth', 'windows_security']

## Anonymization

- anonymized_files: 6
- Sensitive identifiers are deterministically anonymized in public outputs.

## Intake Validation

- intake_status: {'ready': 6, 'ready_with_warnings': 0, 'not_ready': 0}

## Shadow-Mode Pipeline

- shadow_pipeline_status: completed

## Distribution Drift

- drift_status: completed

## Decision Router Eligibility

Pilot outputs are eligible only after sufficient clean logs, graph outputs, and temporal edges exist. This sprint does not retrain or claim production detection.

## Limitations

- exported files only
- no live SIEM integration
- no production claim
- no confirmed compromise
- no APT detection
- no automated response
- anonymization may remove some useful context

## Recommended Next Steps

- provide richer telemetry
- include DNS/proxy/endpoint logs
- include analyst labels if available
- validate with real SOC analyst feedback
- run dashboard export after pilot outputs
