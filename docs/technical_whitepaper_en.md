# Cyber TGNN AI: A Graph-Temporal Analyst-Support MVP for Security Telemetry Intelligence

## Abstract

Cyber TGNN AI is a defensive MVP/demo that transforms exported security telemetry into graph-temporal analyst-support outputs. It combines file-based telemetry intake, anonymization, graph construction, temporal processing, controlled benchmark outputs, evidence-aware routing, and read-only dashboard packaging. Current validation is `227 passed`.

## 1. Introduction

Security telemetry is fragmented across tools and formats. Cyber TGNN AI explores how graph-temporal representations can support cautious analyst review.

## 2. Problem Context

Security logs arrive from fragmented tools, making entity relationships, event timing, and uncertainty difficult to review together.

## 3. System Overview

The project standardizes and anonymizes logs, builds graph-temporal representations, and turns outputs into shadow-mode decision cards.

## 4. Data Intake and Anonymization

The system supports sample, CICIDS-style, CICIDS2017-prepared, Cloudflare, Splunk, Wazuh, Nginx, Linux auth, and Windows Security-style exports. Missing facts are marked unknown rather than fabricated.

## 5. Graph and Temporal Representation

Logs are converted into standard event schema records, graph tables, temporal edges, and optional entity-expanded graph outputs.

## 6. Anomaly, Correlation, and Candidate Chain Analysis

The project includes graph-temporal anomaly triage, multi-source correlation, and APT-like candidate behavior sequence analysis. These are candidate review artifacts, not confirmed compromise or actor attribution.

## 7. Neural Temporal Baselines

The neural temporal work is a controlled baseline and readiness path. It should not be presented as a complete TGN/TGAT benchmark.

## 8. Hard-Negative and Cold-Start Evaluation

Controlled hard-negative and cold-start evaluations examine identity memorization, generalization, and temporal memory behavior under synthetic benchmark settings.

## 9. Evidence-Aware Decision Router

Router F1 is `0.915702479338843`, best single model F1 is `0.896904288554388`, and high-confidence precision is `0.9382716049382716` in existing local reports.

## 10. Dashboard and SOC Decision Cards

The dashboard is read-only and demo-oriented. SOC decision cards expose candidate evidence, confidence, risk, and limitations.

## 11. Release Candidate and Handoff Package

Sprint-33 and Sprint-34 add one-command handoff, repository hygiene checks, release bundle generation, and reviewer-friendly installation.

## 12. Limitations

The system is not production-ready and does not claim APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated blocking. Current results are limited to controlled/synthetic examples, limited pilot packs, and local benchmark outputs; real-world validation is still required.

## 13. Future Work

Future work includes real pilot-export validation, larger benchmarks, analyst feedback, Docker validation, and canonical TGN/TGAT experiments only if justified.

## 14. Conclusion

Cyber TGNN AI is a traceable, defensive, graph-temporal MVP for analyst-support research and portfolio review.

## External Literature Review Required Before Academic Submission

This whitepaper does not include invented citations. A proper academic submission requires an external literature review covering graph neural networks, temporal graph learning, intrusion detection, SIEM/SOAR workflows, and SOC analyst decision support.
