# SIEM Export Adapter Mapping

## Purpose

This document describes export-file based SIEM integration planning for Cyber TGNN AI. Sprint-19 adds sample Splunk CSV and Wazuh JSON alert adapters that convert exported records into the standard Cyber TGNN AI event schema.

This is not live SIEM API integration. It does not require Splunk or Wazuh server access, credentials, or response permissions.

## Positioning

Cyber TGNN AI does not replace SIEM/SOAR. It consumes exports from SIEM/firewall/log systems and adds graph-temporal anomaly/triage intelligence for analyst decision support.

Outputs are not confirmed attack attribution and do not execute automated response actions.

## Splunk Export Mapping

| Splunk field | Standard schema field | Notes |
| --- | --- | --- |
| `_time` | `timestamp` | Export timestamp. |
| `src` | `src_ip` | Source IP or source entity. |
| `dest` | `dst_ip` | Destination IP or destination entity. |
| `user` | `user` | Defaults to `unknown_user` if missing. |
| `host` | `host` | Splunk host field. |
| `sourcetype`, `signature`, `rule_name` | `event_type` | Used to infer a cautious event type. |
| `action` | `action` | Normalized lowercase token. |
| `action`, `severity`, `signature`, `rule_name`, `url`, `method`, `status` | `label`, `attack_type` | Heuristic label and attack type inference for sample exports only. |

## Wazuh Alert Mapping

| Wazuh field | Standard schema field | Notes |
| --- | --- | --- |
| `timestamp` | `timestamp` | Alert timestamp. |
| `data.srcip`, `agent.ip` | `src_ip` | Uses `data.srcip` first, then `agent.ip`. |
| `data.dstip` | `dst_ip` | Defaults to agent IP or `unknown_ip` if missing. |
| `data.user` | `user` | Defaults to `unknown_user` if missing. |
| `agent.name` | `host` | Wazuh agent name. |
| `decoder.name`, `rule.description`, `location` | `event_type` | Used to infer a cautious event type. |
| `data.action` | `action` | Normalized lowercase token. |
| `rule.level`, `rule.description`, `full_log`, `data.url` | `label`, `attack_type` | Heuristic label and attack type inference for sample exports only. |

## Limitations

- Sample exports only.
- No live Splunk/Wazuh API integration yet.
- Field names vary across deployments.
- Label inference is heuristic.
- Results are not confirmed attack attribution.
- No automated response actions are executed.
- Not production-ready.

## Future Work

- Real Splunk CSV export testing.
- Wazuh real alert JSON testing.
- Elastic/Zeek/Suricata adapters.
- Multi-source telemetry schema.
- APT-like behavior correlation research without claiming attribution.

