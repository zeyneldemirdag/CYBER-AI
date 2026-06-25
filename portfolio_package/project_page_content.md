# Cyber TGNN AI

## Overview

Cyber TGNN AI is a defensive cybersecurity AI MVP that turns firewall and security logs into graph and temporal graph structures. It applies graph-enriched baselines, TGNN-style temporal memory triage, graph-temporal anomaly scoring, possible MITRE ATT&CK mapping, and analyst-oriented recommendations.

The project is a decision-support prototype, not a production SOC or SOAR system. Its purpose is to show how graph-temporal modeling can add triage intelligence on top of existing SIEM/SOAR/firewall/log telemetry.

## What It Does

- Converts cybersecurity logs into a standard event schema.
- Builds event/entity graph structures.
- Creates temporal edge streams.
- Evaluates baseline and graph-enriched models.
- Includes a TGNN-style temporal memory MVP.
- Produces SOC-style risk outputs.
- Maps possible MITRE ATT&CK techniques.
- Generates defensive recommendations.
- Computes graph-temporal anomaly scores.
- Displays results in read-only dashboards and a portfolio web demo.

## Real Cloudflare Telemetry

Real Cloudflare Firewall Events from a live website were integrated into the project. The Cloudflare flow produced 49 cleaned blocked events, 196 temporal graph edges, 26 unique source IPs, and 44 unique requested paths.

TGNN-style temporal triage was applied to the Cloudflare telemetry. Graph-temporal anomaly scoring found 9 high-or-critical anomaly triage events. These results are defensive triage signals only; they are not confirmed attack attribution and not a balanced ML benchmark.

## Graph-Temporal Anomaly Intelligence

This layer computes interpretable anomaly scores using:

- entity frequency anomaly
- path rarity
- temporal burst
- graph novelty
- sequence anomaly
- TGNN-style memory intensity

It is designed to add triage intelligence on top of SIEM/SOAR/firewall/log telemetry. It does not replace SIEM/SOAR and does not claim APT detection.

## Architecture

```text
Log CSV / JSON
-> Adapter
-> Preprocessing
-> Graph Construction
-> Temporal Edges
-> TGNN-style Memory
-> Graph-Temporal Anomaly Score
-> SOC Risk Output
-> MITRE Mapping
-> Recommendations
-> Dashboard / Web Demo
```

## Demo Scope

- Read-only
- Defensive
- No automated response
- No exploit execution
- No production SOC claim
- No confirmed attack attribution
- No APT detection claim
- No SIEM/SOAR replacement claim

## Future Work

- full CICIDS2017 integration
- UNSW-NB15 adapter
- Splunk/Wazuh/SIEM export adapter
- multi-source telemetry schema for APT-like behavioral correlation
- full neural TGN/TGAT implementation
- larger benchmarks
- production-grade SOC dashboard
