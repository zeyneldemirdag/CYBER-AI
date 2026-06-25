# Literature Visual Survey

## 1. Search Methodology

The Sprint-40 corpus uses metadata-first discovery from existing verified project reference files and legal open-access APIs, with arXiv API queries used for reproducible recent-source discovery. Crossref, OpenAlex, Semantic Scholar, DOI pages, and official venue pages are allowed future enrichment sources. PDFs are downloaded only when an official open-access PDF URL is available, primarily arXiv PDF URLs. Unverified or paywalled PDFs are not downloaded.

Search topics:
- soc_alert_fatigue_analyst_support: soc alert fatigue analyst support
- security_telemetry_correlation: security telemetry correlation graph
- provenance_graph_security: provenance graph security attack
- graph_intrusion_detection: graph intrusion detection cybersecurity
- heterogeneous_graph_cyber: heterogeneous graph cyber attack detection
- temporal_gnn: temporal graph neural network dynamic graph
- temporal_graph_benchmark: temporal graph benchmark dynamic graph
- log_anomaly_detection: log anomaly detection deep learning
- calibration_abstention_uncertainty: calibration uncertainty abstention selective prediction
- privacy_log_anonymization: privacy preserving log anonymization
- soc_visual_analytics: cybersecurity dashboard SOC visual analytics
- attack_chain_sequence_modeling: attack chain multi stage sequence cybersecurity

## 2. Source Quality Policy

Only official open-access PDFs are downloaded. Paywalled, mirrored, or legally unclear PDFs are not downloaded. Existing Deep Research references remain manual-verification items until checked by a human.

## 3. Recent 2022+ Source Summary

- Recent sources: `41`
- Recent papers tend to emphasize reproducible benchmarks, dynamic graph evaluation, SOC triage, and uncertainty-aware evaluation.

## 4. Foundational Pre-2022 Source Summary

- Foundational pre-2022 sources: `29`
- Foundational papers are kept to anchor GraphSAGE, TGAT, TGN, EvolveGCN, DeepLog, LogAnomaly, HOLMES, POIROT, and NoDoze style context.

## 5. Figure Patterns Observed in Strong Papers

- `other`: 62
- `temporal_event_chain`: 22
- `anomaly_score_timeseries`: 12
- `system_architecture`: 9
- `sankey_or_flow`: 8
- `calibration_curve`: 8
- `graphical_abstract`: 3
- `attention_or_memory_mechanism`: 2
- `example_subgraph`: 1
- `heatmap`: 1
- `evaluation_protocol_diagram`: 1

## 6. Table Patterns Observed in Strong Papers

- `evaluation_protocol_summary`: 90
- `dataset_summary`: 7
- `model_comparison`: 1

## 7. Metric Patterns Observed in Strong Papers

- `graph_statistics`: 38
- `F1`: 24
- `temporal_consistency`: 13
- `AUROC`: 9
- `alert_reduction`: 8
- `calibration_error`: 8
- `uncertainty`: 8
- `other`: 6
- `precision`: 4
- `accuracy`: 4
- `abstention_rate`: 4
- `recall`: 3
- `false_positive_rate`: 1

## 8. What Cyber TGNN AI Should Imitate

- Layered pipeline figures that separate intake, graph construction, temporal evaluation, and analyst-facing outputs.
- Evaluation protocol diagrams that make chronological splitting, hard negatives, and cold-start testing explicit.
- Tables that separate dataset summary, metric summary, limitations, and claim-to-evidence traceability.
- Confidence/coverage and calibration visuals for analyst-facing decision systems.

## 9. What Cyber TGNN AI Should Avoid

- Avoid visuals that imply confirmed compromise, actor attribution, production readiness, SIEM/SOAR replacement, or automated response.
- Avoid hiding pseudo metadata or benchmark plumbing limitations.
- Avoid using unverified references as final academic evidence.

## 10. Recommended Final Figure Set for Cyber TGNN AI

- Figure 1: graphical abstract + layered pipeline
- Figure 2: telemetry lifecycle diagram
- Figure 3: deterministic anonymization before/after
- Figure 4: heterogeneous graph schema + example subgraph
- Figure 5: candidate chain sequence timeline
- Figure 6: evaluation protocol + split + hard negatives + cold-start
- Figure 7: evidence-aware router with confidence/coverage curve
- Figure 8: heatmap or temporal intensity/candlestick figure
- Figure 9: SOC decision-card/dashboard mockup
- Figure 10: claim-to-evidence matrix

## 11. Recommended Final Table Set

- Literature positioning matrix
- Dataset/source inventory
- Graph schema
- Sprint/output traceability
- Metric summary
- Evaluation protocol comparison
- Claim-to-evidence matrix
- Limitations and non-claims

## 12. Recommended Metrics for Cyber TGNN AI

- F1, precision, recall, AUPRC/AUROC where class imbalance matters.
- Calibration/confidence, abstention_rate, and coverage for decision-router behavior.
- Detection delay, alert reduction, and analyst workload only after real pilot instrumentation exists.
- Graph statistics and temporal consistency for graph-temporal representation diagnostics.

## 13. Gaps Requiring Real Pilot Validation

Real pilot validation is still required before academic submission or operational claims. Current corpus and manuscript work supports design and positioning, not production validation.
