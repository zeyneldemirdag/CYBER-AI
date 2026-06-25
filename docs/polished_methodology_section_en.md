# Polished Methodology Section

Cyber TGNN AI follows a staged defensive telemetry workflow. First, exported telemetry files are ingested through source-specific adapters. Supported formats include sample CSV logs, CICIDS-style flow exports, Cloudflare-like firewall events, Splunk-style CSV exports, Wazuh-like alert JSON, Nginx access logs, Linux authentication logs, and Windows Security-style events. The adapter layer maps each source into a standard event schema while preserving explicit source and limitation notes.

The intake workflow includes deterministic anonymization for sensitive fields before pilot review. This step is designed for shadow-mode validation and does not require live credentials or API access. After anonymization, preprocessing normalizes timestamps, event types, actions, users, hosts, and duplicate rows.

The graph construction stage converts events into entity and event nodes and creates edge tables. Temporal edge construction adds time windows so event order and local timing can be analyzed. Additional Sprint modules add entity-expanded graph variants, graph summaries, GNN-ready exports, static graph feature datasets, TGNN-style memory features, and graph-temporal anomaly triage.

The project also includes multi-source correlation and APT-like candidate behavior sequence analysis. These components produce candidate chains only; they do not confirm attacks, compromise, campaigns, or actor identity. Neural temporal baselines and ablation experiments are included as controlled prototype studies, not as a complete TGN/TGAT claim.

Finally, evidence-aware decision routing compares available model signals, uncertainty, and abstention behavior, then produces SOC decision cards. Dashboard, handoff, release audit, claim-control, and writing-package modules make the MVP reviewable and traceable.

[CITATION_NEEDED: telemetry graph construction and temporal graph learning methods]
