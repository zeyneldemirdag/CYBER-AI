# Project Status

## Cyber TGNN AI

Cyber TGNN AI is now a complete MVP/demo package covering log preprocessing, dataset adaptation, graph construction, temporal graph processing, graph-enriched ML baselines, GNN-ready exports, static graph prototype, neural GNN readiness checks, SOC alert standardization, MITRE mapping, defensive recommendations, quality reports, and read-only dashboard packaging.

Cyber TGNN AI now includes a TGNN-style temporal graph MVP prototype in addition to the earlier static graph and SOC decision-support layers.

The current system is an MVP/demo and decision-support prototype. It does not confirm attacks, does not execute automated response, and has not yet performed full TGNN training or full-scale real-world benchmark evaluation.

## Sprint-1 Status

Sprint-1 is completed.

## Sprint-2 Status

Sprint-2 is completed.

Sprint-2 introduced a dataset adapter layer that converts source-specific cybersecurity datasets into the standard Cyber TGNN AI event schema before preprocessing.

Sprint-2 is completed because the project can now adapt CICIDS-style raw records into the standard event schema and run them through the full existing graph and temporal pipeline.

Sprint-2B validates the CICIDS-style adapter through the full pipeline: adapter → preprocessing → graph construction → temporal edge generation.

## Sprint-3 Status

Sprint-3 is completed.

Sprint-3 adds optional entity-to-entity graph expansion, graph summaries, and lightweight NetworkX/Matplotlib visualization while preserving the original event-centered graph pipeline.

Sprint-3 is completed because the project can now optionally expand event-centered graphs with direct entity-to-entity edges, generate graph summaries, and create lightweight PNG visualizations without breaking previous pipeline outputs.

## Sprint-4 Status

Sprint-4 is completed.

Sprint-4 adds classical baseline ML models using safe tabular and graph-aggregation features with temporal train/test evaluation before any GNN/TGNN model is introduced.

Sprint-4 is completed because the project now includes classical baseline ML models for binary attack detection using safe tabular features and graph-aggregation features, with temporal train/test evaluation before any GNN/TGNN model is introduced.

## Sprint-5 Status

Sprint-5 is completed.

Sprint-5 adds graph-derived and temporal sequence features to compare basic baseline ML against graph-enriched baseline ML before introducing GNN/TGNN models.

Sprint-5 is completed because the project now compares basic classical ML baselines against graph-enriched classical ML baselines using structural graph features and temporal sequence pattern features before introducing GNN/TGNN models.

## Sprint-6 Status

Sprint-6 is completed.

Sprint-6 adds a deterministic GNN-ready graph export layer that converts entity-expanded graph CSV files into node mappings, edge index tables, node features, edge features, labels, and metadata for future static GNN models.

Sprint-6 is completed because the project now exports entity-expanded graph data into deterministic GNN-ready files including node mappings, edge indices, node features, edge features, labels, and metadata for future static GNN models.

## Sprint-7 Status

Sprint-7 is completed.

Sprint-7 adds a static graph learning prototype that converts GNN-ready exports into event-level graph feature datasets and compares static graph baselines against graph-enriched classical baselines before introducing neural GNN/TGNN models.

Sprint-7 is completed because the project now includes a static graph learning prototype that converts GNN-ready exports into event-level static graph feature datasets and compares static graph baselines against graph-enriched classical baselines before introducing neural GNN/TGNN models.

Sample results are perfect because the sample dataset is small and synthetic; these results are only a pipeline sanity check. CICIDS-style static graph results show that Random Forest benefits more from static graph features than Logistic Regression on the current small sample.

## Sprint-8A Status

Sprint-8A is completed.

Sprint-8A adds neural GNN readiness with optional dependency checks, NumPy/PyG data loading, and safe GCN/GraphSAGE prototype construction without requiring PyTorch Geometric.

Sprint-8A is completed because the project now includes dependency-safe neural GNN readiness checks, NumPy/PyG graph loading utilities, optional GCN/GraphSAGE model construction, and safe skip behavior when PyTorch or PyTorch Geometric is unavailable.

Neural GNN training was not performed in Sprint-8A. The sprint only adds readiness checks and optional model construction. The current environment does not have torch/PyG installed, so neural GNN execution was safely skipped.

## Sprint-8B Status

Sprint-8B is completed.

Sprint-8B adds a standardized SOC prediction output layer that converts existing model reports into risk-scored, confidence-scored, explainable alert outputs for future MITRE mapping and recommendation generation.

Sprint-8B is completed because the project now converts model prediction reports into standardized SOC-style alert outputs with predicted labels, confidence scores, risk scores, risk levels, reason features, and cautious human-readable explanations.

Sprint-8B does not confirm attacks and does not perform MITRE mapping yet. It standardizes model outputs into cautious SOC-style alerts for future MITRE mapping and recommendation generation.

## Sprint-9 Status

Sprint-9 is completed.

Sprint-9 adds rule-based MITRE ATT&CK mapping and defensive recommendation generation on top of standardized SOC alert outputs, without confirming attacks or performing automated response actions.

Sprint-9 is completed because the project now maps standardized SOC alert outputs to possible MITRE ATT&CK techniques and generates defensive recommendations, investigation steps, containment suggestions, and evidence collection guidance without confirming attacks or executing response actions.

MITRE mappings are possible technique mappings, not confirmed attack attribution. Zero mapped alerts in some report folders may indicate missing attack_type or reason-feature signals rather than a pipeline failure.

## Sprint-10 Status

Sprint-10 is completed.

Sprint-10 improves SOC alert quality by propagating attack/event signals, enriching explanation reasons, improving MITRE mapping inputs, and generating alert quality reports.

Sprint-10 is completed because the project now improves SOC alert quality by propagating attack/event signals, enriching reason features and explanations, improving MITRE mapping inputs, and generating deterministic SOC quality reports.

Sprint-10 quality_score is an enrichment coverage score, not a claim that detection performance or real-world SOC quality is perfect.

## Sprint-11 Status

Sprint-11 is completed.

Sprint-11 adds a lightweight read-only SOC dashboard and static dashboard bundle for visualizing risk-scored alerts, MITRE mappings, recommendations, quality reports, and graph images.

Sprint-11 is completed because the project now includes a lightweight read-only SOC dashboard and static dashboard bundle for visualizing risk-scored alerts, MITRE mappings, defensive recommendations, quality reports, and graph images.

The Sprint-11 dashboard is read-only and demo-oriented. It does not confirm attacks, train models, execute response actions, or provide offensive guidance.

## Sprint-12 Status

Sprint-12 is completed.

Sprint-12 adds final documentation, demo runbook, evaluation summary, safety/scope documentation, and a demo package manifest for project review and submission.

Sprint-12 is completed because the project now includes final documentation, architecture overview, demo runbook, evaluation summary, limitations/future-work documentation, safety/scope documentation, and a demo package manifest for project review and submission.

## Portfolio Web Demo Status

Portfolio web demo is implemented.

The portfolio web demo is a read-only static website intended for portfolio/demo presentation. It uses existing generated outputs from the current Cyber TGNN AI pipeline, does not retrain models, does not execute response actions, and does not replace the existing Streamlit SOC dashboard.

## Cloudflare Firewall Events Status

Cloudflare Firewall Events adapter and pipeline are implemented.

The Cloudflare flow imports an existing Cloudflare Firewall Events JSON export, converts it into the standard Cyber TGNN AI event schema, and runs it through preprocessing, graph construction, and temporal edge generation. It is defensive and read-only; it does not run scans, confirm attacks, execute automated response, or retrain models.

## Sprint-13 TGNN Prototype Status

Sprint-13 is completed.

Sprint-13 adds a TGNN-style temporal message passing MVP. It reads temporal edge streams, maintains node-level temporal memory, captures event-level memory snapshots, and evaluates lightweight classifiers on temporal graph memory features.

Sprint-13 is not a full neural TGN/TGAT implementation. It is a lightweight TGNN-style MVP prototype using temporal edge streams and node memory features. Full PyTorch/PyG Temporal training remains future work.

## Cloudflare TGNN-style Triage Status

Cloudflare TGNN-style temporal triage is implemented.

Real Cloudflare logs are integrated into a defensive temporal triage flow. The flow uses TGNN-style temporal memory features and deterministic risk scoring for Cloudflare blocked firewall events without training a binary classifier on single-class data.

The current Cloudflare data is single-class blocked-event telemetry and is not a balanced ML benchmark. Outputs are triage signals only; they do not confirm attacks, execute response actions, or claim full neural TGN/TGAT training.

## Sprint-15 Web Demo Cloudflare TGNN Triage Status

Sprint-15 is completed.

Sprint-15 is completed because Cloudflare TGNN-style temporal triage results are now exported into the portfolio web demo, where real Cloudflare Firewall telemetry is shown with cautious defensive wording, summary metrics, risk distribution, top risky sources, top risky paths, temporal bursts, and example triage alerts.

Cloudflare TGNN-style triage data is exported to `web_demo/demo_data/`.

The web demo includes a Real Cloudflare Firewall Telemetry section using the dark navy/cyan neon visual style.

The Cloudflare web demo section uses single-class Cloudflare-blocked telemetry for defensive triage visualization. It does not claim confirmed attack attribution, balanced ML benchmark performance, production readiness, or full neural TGN/TGAT.

## Sprint-16 Graph-Temporal Anomaly Detection Status

Sprint-16 is completed.

Sprint-16 is completed because the project now includes an interpretable graph-temporal anomaly scoring layer that operates on existing log, graph, temporal edge, and TGNN-style memory outputs to produce analyst-oriented anomaly triage signals.

This anomaly layer does not replace SIEM or SOAR. It is designed as a graph-temporal decision-support layer on top of SIEM/SOAR/firewall/log outputs.

It computes anomaly scores using entity frequency, path rarity, temporal burst, graph novelty, sequence anomaly, and TGNN-style memory intensity.

Sprint-16 anomaly scores are triage signals, not confirmed attack attribution, APT detection claims, or production-grade detection certainty.

It does not use labels as anomaly features, does not retrain existing models, and does not train a binary classifier on Cloudflare single-class telemetry.

## Sprint-17 Web Demo Anomaly Intelligence Status

Sprint-17 is completed.

Sprint-17 is completed because Sprint-16 graph-temporal anomaly reports are now exported into the portfolio web demo and presented through a Graph-Temporal Anomaly Intelligence section with cautious analyst decision-support wording.

The web demo now includes a Graph-Temporal Anomaly Intelligence section.

The section presents Cloudflare, sample, and CICIDS-style anomaly summaries.

It shows top anomalous entities, paths, temporal anomaly windows, and example anomaly events when available.

The Sprint-17 web demo section shows Cyber TGNN AI as a graph-temporal anomaly/triage intelligence layer on top of SIEM/SOAR/firewall/log telemetry, not as a SIEM/SOAR replacement.

The anomaly web demo section does not claim confirmed attack attribution, APT detection, production readiness, or full neural TGN/TGAT.

## Sprint-18 Portfolio Integration Package Status

Sprint-18 is completed.

Portfolio package generated.

It is intended to help integrate CYBER-AI into a personal website.

It is read-only and does not modify model outputs.

It includes project card text, full page content, highlights, tech tags, disclaimers, asset manifest, embed instructions, and reusable HTML/CSS snippet.

It positions CYBER-AI as a graph-temporal anomaly/triage intelligence MVP on top of SIEM/SOAR/firewall/log telemetry.

It does not claim confirmed attacks, does not claim APT detection, does not claim production readiness, and does not claim SIEM/SOAR replacement.

## Sprint-19 Splunk/Wazuh Export Adapter Planning Status

Sprint-19 is completed.

Sprint-19 is completed because the project now includes export-file based Splunk CSV and Wazuh JSON adapter prototypes that convert SIEM-style sample exports into the standard Cyber TGNN AI event schema and run them through preprocessing, graph construction, and temporal edge generation.

Sprint-19 does not implement live Splunk/Wazuh API integration and does not replace SIEM/SOAR platforms. It prepares Cyber TGNN AI to consume SIEM-style exports as input for graph-temporal anomaly and triage intelligence.

Splunk/Wazuh sample labels and attack types are heuristic adapter outputs for MVP testing. They are not confirmed attack attribution and do not imply production SOC readiness.

## Sprint-20 Full CICIDS2017 Integration Preparation Status

Sprint-20 is completed.

Sprint-20 is completed because the project now includes a safe full CICIDS2017 integration preparation layer with expected file layout, adapter logic, runner, documentation, tests, and missing-file safe-skip behavior.

Full CICIDS2017 benchmark execution requires the original dataset CSV files to be placed under `data/raw/cicids2017/`. The dataset is intentionally not downloaded or committed by the project.

Sprint-20 prepares benchmark integration but does not perform full CICIDS2017 benchmark evaluation, does not train models, and does not claim production detection.

## Sprint-20B Full CICIDS2017 Archive Integration Status

Sprint-20B is completed.

Sprint-20B is completed because the project now supports local CICIDS2017 archive CSV extraction, dataset profiling, flow-feature-only CSV adaptation with deterministic pseudo metadata, and limited/full CICIDS2017 pipeline execution with missing-file safe-skip behavior.

No CICIDS2017 dataset was downloaded by the project. A local `archive.zip` was placed in the project root and processed through the limited Sprint-20B integration flow.

Flow-feature-only CICIDS2017 CSVs can now be processed when source IP, destination IP, timestamp, or flow ID fields are absent. Deterministic pseudo metadata is used only to preserve pipeline compatibility and must not be interpreted as real network attribution.

Sprint-20B ran a limited CICIDS2017 integration with `--max-rows 200000`. It does not perform full CICIDS2017 benchmark evaluation, does not train models, does not claim confirmed attacks, and does not claim production-grade detection.

Sprint-20B real limited run is completed because the project successfully extracted the CICIDS2017 archive, profiled 8 CSV files with 2,830,743 total rows, and processed a 200,000-row limited run through adaptation, preprocessing, graph construction, and temporal edge generation.

The available CICIDS2017 archive is flow-feature-only. Since raw IP/timestamp metadata is missing, deterministic pseudo metadata was used. The resulting graph/temporal outputs are benchmark plumbing representations and should not be interpreted as real network topology or real-world attribution.

The 200,000-row limited run currently reflects the first processed portion of the archive and is dominated by DDoS/benign labels. Future benchmark evaluation should add controlled sampling or stratified processing across all CICIDS2017 files and attack types.

## Sprint-20C CICIDS2017 Stratified Benchmark Subset Status

Sprint-20C is completed.

Sprint-20C adds a deterministic stratified subset builder for CICIDS2017. It samples across labels and files to reduce first-file DDoS/benign dominance from the initial limited archive run.

Sprint-20C supports flow-feature-only archives using deterministic pseudo metadata. It can optionally run the subset through adaptation, preprocessing, graph construction, and temporal edge generation.

Sprint-20C does not train models yet, does not claim production detection, and does not claim real topology when pseudo metadata is used.

Sprint-20C is completed because the project now builds a stratified CICIDS2017 benchmark subset across all available files and attack types, produces distribution reports, and generates separate graph/temporal outputs under `data/graph/cicids2017_stratified/`.

Sprint-20C is completed because the project now includes a deterministic CICIDS2017 stratified benchmark subset builder that samples across available files and attack labels, reducing first-file DDoS/benign dominance and preparing a more representative benchmark subset.

The stratified subset contains 139,616 selected rows, including 40,000 normal rows and multiple attack families such as DDoS, PortScan, DoS variants, FTP/SSH Patator, Bot, Web Attack variants, Infiltration, and Heartbleed.

Because the available CICIDS2017 archive is flow-feature-only, deterministic pseudo metadata is still used. The resulting graph/temporal outputs support benchmark plumbing and pipeline validation, not real network topology claims.

The stratified subset is benchmark preparation only. CICIDS2017 labels are benchmark labels, not real-world confirmed attack attribution.

## Sprint-21 Lab Telemetry Integration Status

Sprint-21 is completed.

Sprint-21 is completed because the project now includes controlled lab telemetry adapters for Nginx access logs, Linux auth logs, and Windows Security Event CSV exports, and can run these realistic lab samples through adaptation, preprocessing, graph construction, and temporal edge generation.

Sprint-21 adds a practical lab validation layer for SOC-style telemetry without training models, confirming attacks, claiming production readiness, or replacing SIEM/SOAR platforms.

The Sprint-21 lab telemetry is controlled defensive sample data for pipeline validation. It should be interpreted as lab scenario telemetry, not real-world confirmed attack attribution.

## Sprint-22 Multi-Source Telemetry Correlation Status

Sprint-22 is completed.

Sprint-22 adds explainable multi-source correlation across Nginx, Linux authentication, and Windows Security telemetry. It performs conservative entity resolution, computes time-windowed pairwise correlation scores, produces incident-like correlation clusters, and generates cautious `POSSIBLY_RELATED_TO` graph edges.

Sprint-22 does not claim same-actor identity, APT detection, confirmed incidents, production readiness, SIEM/SOAR replacement, or automated response actions.

Sprint-22 is completed because the project now includes a deterministic analyst decision-support layer that links lab telemetry events using shared entities, temporal proximity, possible sequence context, and graph-style correlation outputs.

## Sprint-23 APT-Like Multi-Stage Behavior Correlation Status

Sprint-23 is completed.

Sprint-23 adds a cautious APT-like multi-stage behavior correlation prototype. It maps correlated events to candidate `_like` stages, builds explainable candidate chains, reports missing evidence and alternative explanations, and generates analyst investigation timelines.

Sprint-23 does not claim APT detection, campaign attribution, common actor identity, confirmed compromise, production readiness, SIEM/SOAR replacement, or automated response actions.

Sprint-23 is completed because the project can now evaluate Sprint-22 correlation clusters for possible multi-stage behavior progression while preserving cautious analyst-review wording and avoiding attribution claims.

## Sprint-24A Neural Temporal Graph Readiness Status

Sprint-24A is completed.

Sprint-24A prepares temporal graph data for future neural experiments. It performs chronological train/validation/test splitting, leakage auditing, tensor-ready temporal data export, dependency availability reporting, class imbalance reporting, and a tiny dependency-safe smoke test when dependencies are available.

Sprint-24A does not claim full TGN/TGAT training, production detection, APT detection, confirmed attacks, or confirmed incidents. It does not modify existing model outputs.

Sprint-24A is completed because the project now exports chronological neural-temporal readiness data for the CICIDS2017 stratified subset and documents major cautions around pseudo chronology, pseudo entity identities, missing real flow metadata, and missing PyG/PyG Temporal support.

## Sprint-24B PyTorch Neural Temporal Memory Baseline Status

Sprint-24B is completed.

Sprint-24B implements a learnable PyTorch neural temporal memory baseline and compares it with MLP event and static embedding neural baselines.

It uses chronological train/validation/test splits, multiple random seeds, validation-only threshold selection, train-only normalization, and leakage auditing.

The temporal memory baseline reads pre-event source/destination memory, predicts the current event, and updates memory only after prediction using a neural message and GRUCell-based updater.

Validation uses train-history replay without gradient. Test uses train plus validation history replay without gradient.

Sprint-24B does not claim full TGN/TGAT, production performance, APT detection, confirmed attacks, or real chronological network telemetry performance.

Sprint-24B does not modify previous model outputs outside isolated Sprint-24B reports.

The controlled local run used event limits for runtime control: `max_train_events=2048`, `max_validation_events=512`, and `max_test_events=512`.

This experiment evaluates a PyTorch neural temporal memory baseline on a deterministic pseudo-temporal CICIDS2017 representation. It does not establish performance on real chronological network telemetry and should not be presented as a full TGN/TGAT benchmark.

## Sprint-24C Neural Temporal Robustness and Ablation Status

Sprint-24C is completed.

Sprint-24C evaluates neural temporal models across multiple event scales and runs controlled component ablations for the temporal memory baseline.

It measures seed variance, runtime, parameter count, efficiency, and stability.

It audits pseudo-temporal and node identity artifacts, including a node-ID masking diagnostic for static embeddings.

It maintains validation-only early stopping and threshold selection. Test metrics are not used for model selection or hyperparameter tuning.

Sprint-24C does not claim temporal memory superiority unless supported by stable positive gains.

Sprint-24C does not claim full TGN/TGAT, production readiness, APT detection, confirmed attacks, or real-world chronological telemetry performance.

Sprint-24C does not modify previous model outputs outside isolated Sprint-24C reports.

## Sprint-24D Temporal Memory Optimization and Lab Benchmark Preparation Status

Sprint-24D is completed.

Sprint-24D optimizes temporal memory experimentation without claiming full TGN/TGAT or temporal memory superiority.

It adds conflict-aware microbatching, pseudo-node identity mitigation diagnostics, timestamp/file-order artifact audits, and temporal memory runtime profiling.

It prepares a real chronological lab benchmark foundation using deterministic synthetic multi-source telemetry.

It reports whether pseudo identity or pseudo time likely affects current results.

Sprint-24D does not claim production detection, APT detection, confirmed attacks, SIEM/SOAR replacement, or real-world chronological detection performance.

## Sprint-25 Real Chronological Lab Benchmark Evaluation Status

Sprint-25 is completed.

Sprint-25 evaluates neural baselines on real chronological synthetic lab telemetry.

It compares MLP, static embedding, and temporal memory baselines using scenario-aware chronological splitting.

It excludes scenario_id, scenario_type, stage hints, labels, and attack types from input features.

It reports temporal gain over static embedding and compares lab benchmark findings against pseudo-CICIDS findings.

Sprint-25 does not claim production readiness, APT detection, confirmed attacks, SIEM/SOAR replacement, or full TGN/TGAT.

## Sprint-26 Scenario Difficulty Expansion and Hard-Negative Benchmark Status

Sprint-26 is completed.

Sprint-26 adds hard-negative benchmark generation with benign lookalikes and suspicious lookalikes.

It adds shared-entity and unseen-entity protocols to evaluate whether static embedding performance depends on entity identity.

It compares MLP, static embedding, and temporal memory baselines and reports temporal gain honestly.

Sprint-26 does not claim production readiness, APT detection, confirmed compromise, SIEM/SOAR replacement, or full TGN/TGAT.

## Generated Files

- `data/raw/sample_logs.csv`
  - Sample cybersecurity log dataset with normal login events, failed login events, successful login after multiple failures, connection events, and a simple attack chain example.
- `data/processed/clean_logs.csv`
  - Cleaned and sorted log file with parsed timestamps, normalized event/action values, filled missing user/host values, duplicate removal, and `source_log_id`.
- `data/graph/node_table.csv`
  - Graph node table containing `IP`, `User`, `Host`, and `Event` nodes with stable node IDs.
- `data/graph/edge_table.csv`
  - Graph edge table containing event-derived edge types, timestamps, labels, attack types, and source log references.
- `data/graph/temporal_edges.csv`
  - Temporal edge table with five-minute `window_id` assignments for each graph edge.

## Sprint-2 Generated Files

- `src/dataset_adapters/base_adapter.py`
- `src/dataset_adapters/sample_adapter.py`
- `src/dataset_adapters/cicids_adapter.py`
- `src/adapt_dataset.py`
- `tests/test_dataset_adapters.py`
- `data/raw/cicids_sample.csv`
- `src/run_cicids_pipeline.py`
- `tests/test_cicids_end_to_end_pipeline.py`

## Sprint-3 Generated Files

- `src/graph_summary.py`
- `src/visualize_graph.py`
- `src/run_sprint3_graph_expansion.py`
- `tests/test_graph_entity_expansion.py`

## Sprint-4 Generated Files

- `src/ml/__init__.py`
- `src/ml/feature_builder.py`
- `src/ml/baseline_models.py`
- `src/ml/evaluate_baseline.py`
- `src/run_sprint4_baseline.py`
- `tests/test_baseline_ml.py`

## Sprint-5 Generated Files

- `src/ml/feature_builder.py`
- `src/ml/evaluate_baseline.py`
- `src/ml/compare_baselines.py`
- `src/run_sprint5_graph_feature_comparison.py`
- `tests/test_graph_feature_enrichment.py`

## Sprint-6 Generated Files

- `src/gnn/__init__.py`
- `src/gnn/graph_exporter.py`
- `src/gnn/validate_gnn_export.py`
- `src/run_sprint6_gnn_export.py`
- `tests/test_gnn_export.py`

## Sprint-7 Generated Files

- `src/gnn/static_graph_dataset.py`
- `src/gnn/static_graph_model.py`
- `src/gnn/evaluate_static_graph.py`
- `src/gnn/compare_static_graph_baseline.py`
- `src/run_sprint7_static_graph.py`
- `tests/test_static_graph_prototype.py`

## Sprint-8A Generated Files

- `src/gnn/dependency_check.py`
- `src/gnn/gnn_data_loader.py`
- `src/gnn/neural_static_gnn.py`
- `src/gnn/run_optional_neural_gnn.py`
- `src/run_sprint8a_gnn_readiness.py`
- `tests/test_gnn_readiness.py`

## Sprint-8B Generated Files

- `src/soc/__init__.py`
- `src/soc/risk_scoring.py`
- `src/soc/explanation_engine.py`
- `src/soc/prediction_standardizer.py`
- `src/run_sprint8b_prediction_outputs.py`
- `tests/test_prediction_outputs.py`

## Sprint-9 Generated Files

- `src/soc/mitre_mapping.py`
- `src/soc/recommendation_engine.py`
- `src/soc/soc_enrichment.py`
- `src/run_sprint9_mitre_recommendations.py`
- `tests/test_mitre_recommendations.py`

## Sprint-10 Generated Files

- `src/soc/prediction_standardizer.py`
- `src/soc/explanation_engine.py`
- `src/soc/mitre_mapping.py`
- `src/run_sprint8b_prediction_outputs.py`
- `src/soc/quality_report.py`
- `src/run_sprint10_soc_quality.py`
- `tests/test_soc_quality_improvement.py`

## Sprint-11 Generated Files

- `dashboard/dashboard_data.py`
- `dashboard/streamlit_app.py`
- `dashboard/README_DASHBOARD.md`
- `src/run_sprint11_dashboard_export.py`
- `tests/test_dashboard_data.py`

## Sprint-12 Generated Files

- `src/run_sprint12_final_package.py`
- `tests/test_final_package.py`

## Portfolio Web Demo Generated Files

- `src/run_web_demo_export.py`
- `tests/test_web_demo_export.py`
- `web_demo/index.html`
- `web_demo/styles.css`
- `web_demo/app.js`
- `web_demo/README_WEB_DEMO.md`

## Sprint-15 Web Demo Cloudflare TGNN Triage Generated Files

- `src/run_web_demo_export.py`
- `web_demo/index.html`
- `web_demo/app.js`
- `web_demo/styles.css`
- `web_demo/README_WEB_DEMO.md`
- `README.md`
- `PROJECT_STATUS.md`
- `tests/test_web_demo_export.py`

## Sprint-16 Graph-Temporal Anomaly Detection Generated Files

- `src/anomaly/__init__.py`
- `src/anomaly/graph_temporal_anomaly.py`
- `src/anomaly/anomaly_summary.py`
- `src/run_sprint16_anomaly_detection.py`
- `tests/test_graph_temporal_anomaly.py`

## Sprint-17 Web Demo Anomaly Intelligence Generated Files

- `src/run_web_demo_export.py`
- `web_demo/index.html`
- `web_demo/app.js`
- `web_demo/styles.css`
- `web_demo/README_WEB_DEMO.md`
- `README.md`
- `PROJECT_STATUS.md`
- `tests/test_web_demo_export.py`

## Sprint-18 Portfolio Integration Package Generated Files

- `src/run_sprint18_portfolio_package.py`
- `tests/test_portfolio_package.py`
- `portfolio_package/README_PORTFOLIO.md`
- `portfolio_package/project_card.json`
- `portfolio_package/project_page_content.md`
- `portfolio_package/project_highlights.md`
- `portfolio_package/tech_stack_tags.json`
- `portfolio_package/demo_disclaimer.md`
- `portfolio_package/asset_manifest.json`
- `portfolio_package/embed_instructions.md`
- `portfolio_package/portfolio_snippet.html`
- `portfolio_package/portfolio_snippet.css`

## Sprint-19 Splunk/Wazuh Export Adapter Planning Generated Files

- `data/raw/splunk_sample_export.csv`
- `data/raw/wazuh_sample_alerts.json`
- `src/dataset_adapters/splunk_adapter.py`
- `src/dataset_adapters/wazuh_adapter.py`
- `src/run_splunk_sample_pipeline.py`
- `src/run_wazuh_sample_pipeline.py`
- `docs/siem_adapter_mapping.md`
- `tests/test_siem_adapters.py`

## Sprint-20 Full CICIDS2017 Integration Preparation Generated Files

- `data/raw/cicids2017/README_PLACE_FILES_HERE.md`
- `data/raw/cicids2017/.gitkeep`
- `src/dataset_adapters/cicids2017_full_adapter.py`
- `src/run_cicids2017_full_pipeline.py`
- `docs/cicids2017_integration_guide.md`
- `tests/test_cicids2017_full_adapter.py`

## Sprint-20B Full CICIDS2017 Archive Integration Generated/Updated Files

- `src/extract_cicids2017_archive.py`
- `src/profile_cicids2017_dataset.py`
- `src/dataset_adapters/cicids2017_full_adapter.py`
- `src/run_cicids2017_full_pipeline.py`
- `docs/cicids2017_integration_guide.md`
- `data/raw/cicids2017/README_PLACE_FILES_HERE.md`
- `README.md`
- `PROJECT_STATUS.md`
- `tests/test_cicids2017_archive_integration.py`

## Sprint-20C CICIDS2017 Stratified Benchmark Subset Generated/Updated Files

- `src/build_cicids2017_stratified_subset.py`
- `tests/test_cicids2017_stratified_subset.py`
- `docs/cicids2017_integration_guide.md`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-21 Lab Telemetry Integration Generated/Updated Files

- `data/raw/lab/nginx_access_sample.log`
- `data/raw/lab/linux_auth_sample.log`
- `data/raw/lab/windows_security_sample.csv`
- `src/dataset_adapters/nginx_adapter.py`
- `src/dataset_adapters/linux_auth_adapter.py`
- `src/dataset_adapters/windows_event_adapter.py`
- `src/run_sprint21_lab_telemetry.py`
- `tests/test_lab_telemetry_adapters.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-22 Multi-Source Telemetry Correlation Generated/Updated Files

- `src/correlation/__init__.py`
- `src/correlation/entity_resolution.py`
- `src/correlation/event_correlation.py`
- `src/correlation/sequence_rules.py`
- `src/correlation/correlation_summary.py`
- `src/run_sprint22_multi_source_correlation.py`
- `docs/multi_source_correlation.md`
- `tests/test_multi_source_correlation.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-23 APT-Like Multi-Stage Behavior Correlation Generated/Updated Files

- `src/apt_like/__init__.py`
- `src/apt_like/stage_taxonomy.py`
- `src/apt_like/event_stage_mapper.py`
- `src/apt_like/stage_sequence_rules.py`
- `src/apt_like/chain_builder.py`
- `src/apt_like/chain_scoring.py`
- `src/apt_like/chain_summary.py`
- `src/run_sprint23_apt_like_correlation.py`
- `docs/apt_like_correlation.md`
- `tests/test_apt_like_correlation.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-24A Neural Temporal Graph Readiness Generated/Updated Files

- `src/neural_temporal/__init__.py`
- `src/neural_temporal/dependency_check.py`
- `src/neural_temporal/dataset_selector.py`
- `src/neural_temporal/chronological_split.py`
- `src/neural_temporal/leakage_audit.py`
- `src/neural_temporal/tensor_export.py`
- `src/neural_temporal/smoke_test.py`
- `src/neural_temporal/readiness_summary.py`
- `src/run_sprint24a_neural_temporal_readiness.py`
- `docs/neural_temporal_readiness.md`
- `tests/test_neural_temporal_readiness.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-24B PyTorch Neural Temporal Memory Baseline Generated/Updated Files

- `src/neural_temporal/models/__init__.py`
- `src/neural_temporal/models/mlp_event_baseline.py`
- `src/neural_temporal/models/static_embedding_baseline.py`
- `src/neural_temporal/models/neural_temporal_memory.py`
- `src/neural_temporal/models/time_encoding.py`
- `src/neural_temporal/models/message_function.py`
- `src/neural_temporal/models/memory_updater.py`
- `src/neural_temporal/experiment_dataset.py`
- `src/neural_temporal/training.py`
- `src/neural_temporal/evaluation.py`
- `src/neural_temporal/model_comparison.py`
- `src/neural_temporal/reproducibility.py`
- `src/neural_temporal/memory_leakage_check.py`
- `src/run_sprint24b_neural_temporal_baseline.py`
- `docs/neural_temporal_baseline.md`
- `tests/test_neural_temporal_baseline.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-24C Neural Temporal Robustness and Ablation Generated/Updated Files

- `src/neural_temporal/ablation_config.py`
- `src/neural_temporal/ablation_runner.py`
- `src/neural_temporal/scaling_experiment.py`
- `src/neural_temporal/runtime_profiler.py`
- `src/neural_temporal/robustness_analysis.py`
- `src/neural_temporal/artifact_diagnostics.py`
- `src/run_sprint24c_neural_temporal_ablation.py`
- `docs/neural_temporal_ablation.md`
- `tests/test_neural_temporal_ablation.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-24D Temporal Memory Optimization and Lab Benchmark Preparation Generated/Updated Files

- `src/neural_temporal/memory_batching.py`
- `src/neural_temporal/identity_mitigation.py`
- `src/neural_temporal/timestamp_artifact_audit.py`
- `src/neural_temporal/optimized_temporal_training.py`
- `src/neural_temporal/temporal_memory_profiler.py`
- `src/lab_benchmark/__init__.py`
- `src/lab_benchmark/scenario_schema.py`
- `src/lab_benchmark/lab_scenario_generator.py`
- `src/lab_benchmark/lab_benchmark_exporter.py`
- `src/run_sprint24d_temporal_memory_optimization.py`
- `docs/temporal_memory_optimization.md`
- `docs/real_lab_benchmark_plan.md`
- `tests/test_temporal_memory_optimization.py`
- `tests/test_lab_benchmark_generator.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-25 Real Chronological Lab Benchmark Evaluation Generated/Updated Files

- `src/lab_benchmark/lab_neural_exporter.py`
- `src/lab_benchmark/lab_scaling_generator.py`
- `src/lab_benchmark/lab_splitter.py`
- `src/lab_benchmark/lab_leakage_audit.py`
- `src/lab_benchmark/lab_evaluation.py`
- `src/lab_benchmark/lab_model_comparison.py`
- `src/run_sprint25_lab_benchmark_evaluation.py`
- `docs/lab_benchmark_evaluation.md`
- `tests/test_lab_benchmark_evaluation.py`
- `README.md`
- `PROJECT_STATUS.md`

## Sprint-26 Scenario Difficulty Expansion and Hard-Negative Benchmark Generated/Updated Files

- `src/lab_benchmark/hard_negative_generator.py`
- `src/lab_benchmark/entity_reuse_protocol.py`
- `src/lab_benchmark/evaluation_protocols.py`
- `src/lab_benchmark/hard_benchmark_exporter.py`
- `src/lab_benchmark/hard_benchmark_evaluation.py`
- `src/run_sprint26_hard_negative_benchmark.py`
- `docs/hard_negative_benchmark.md`
- `tests/test_hard_negative_benchmark.py`
- `README.md`
- `PROJECT_STATUS.md`

## Cloudflare Generated Files

- `src/dataset_adapters/cloudflare_adapter.py`
- `src/run_cloudflare_pipeline.py`
- `tests/test_cloudflare_pipeline.py`

## Sprint-13 TGNN Generated Files

- `src/gnn/tgnn_dataset.py`
- `src/gnn/tgnn_model.py`
- `src/gnn/evaluate_tgnn.py`
- `src/run_sprint13_tgnn_prototype.py`
- `tests/test_tgnn_prototype.py`

## Cloudflare TGNN-style Triage Generated Files

- `src/run_cloudflare_tgnn_triage.py`
- `tests/test_cloudflare_tgnn_triage.py`

## Cloudflare TGNN-style Triage Generated Reports

- `reports/tgnn_cloudflare/tgnn_memory_features.csv`
- `reports/tgnn_cloudflare/cloudflare_tgnn_triage_output.csv`
- `reports/tgnn_cloudflare/cloudflare_tgnn_triage_output.json`
- `reports/tgnn_cloudflare/cloudflare_tgnn_summary.json`
- `reports/tgnn_cloudflare/top_risky_sources.csv`
- `reports/tgnn_cloudflare/top_risky_paths.csv`
- `reports/tgnn_cloudflare/temporal_bursts.csv`

## Cloudflare TGNN-style Triage Runner Summary

- `total_events=49`
- `total_temporal_edges=196`
- `unique_src_ips=26`
- `unique_paths=44`
- `average_risk_score=50.478`
- `risk_level_distribution={'medium': 35, 'high': 14}`
- `note=single-class blocked-event telemetry; not a balanced ML benchmark.`

## Sprint-13 TGNN Generated Outputs

- `reports/tgnn_sample/`
- `reports/tgnn_cicids/`
- `reports/tgnn_cloudflare/`

## Sprint-13 TGNN Runner Summary

- `sample logistic: accuracy=0.455, precision=0.143, recall=1.000, f1=0.250`
- `sample random forest: accuracy=0.909, precision=0.000, recall=0.000, f1=0.000`
- `cicids logistic: accuracy=0.714, precision=0.714, recall=1.000, f1=0.833`
- `cicids random forest: accuracy=0.286, precision=0.500, recall=0.200, f1=0.286`
- `cloudflare: skipped because current export is single-class blocked events`

## Cloudflare Generated Outputs

- `data/raw/cloudflare_firewall_events.json`
- `data/raw/adapted_cloudflare_logs.csv`
- `data/processed/cloudflare_clean_logs.csv`
- `data/graph/cloudflare/node_table.csv`
- `data/graph/cloudflare/edge_table.csv`
- `data/graph/cloudflare/temporal_edges.csv`

## Cloudflare Runner Summary

- `raw_rows=157`
- `adapted_rows=157`
- `clean_rows=49`
- `nodes=80`
- `edges=196`
- `temporal_edges=196`
- `label_distribution={'attack': 49}`
- `action_distribution={'block': 49}`
- `attack_type_distribution={'wordpress_scan': 22, 'web_scan': 16, 'sensitive_file_probe': 7, 'cloudflare_firewall_event': 4}`
- `graph_output=data/graph/cloudflare`

## Portfolio Web Demo Generated Outputs

- `web_demo/demo_data/project_summary.json`
- `web_demo/demo_data/demo_manifest.json`
- `web_demo/demo_data/dashboard_summary.json`
- `web_demo/demo_data/top_alerts.json`
- `web_demo/demo_data/high_risk_alerts.json`
- `web_demo/demo_data/mitre_technique_summary.json`
- `web_demo/demo_data/quality_summary.json`
- `web_demo/demo_data/recommendations.json`
- `web_demo/demo_data/graph_images.json`
- `web_demo/demo_data/images/sample_entity_expanded_graph.png`
- `web_demo/demo_data/images/cicids_entity_expanded_graph.png`

## Sprint-15 Web Demo Cloudflare TGNN Triage Generated Outputs

- `web_demo/demo_data/cloudflare_tgnn_summary.json`
- `web_demo/demo_data/cloudflare_top_risky_sources.json`
- `web_demo/demo_data/cloudflare_top_risky_paths.json`
- `web_demo/demo_data/cloudflare_temporal_bursts.json`
- `web_demo/demo_data/cloudflare_tgnn_triage_output.json`

## Sprint-16 Graph-Temporal Anomaly Detection Generated Outputs

- `reports/anomaly_cloudflare/`
- `reports/anomaly_sample/`
- `reports/anomaly_cicids/`

## Sprint-17 Web Demo Anomaly Intelligence Generated Outputs

- `web_demo/demo_data/anomaly_cloudflare_summary.json`
- `web_demo/demo_data/anomaly_cloudflare_events.json`
- `web_demo/demo_data/anomaly_cloudflare_top_entities.json`
- `web_demo/demo_data/anomaly_cloudflare_top_paths.json`
- `web_demo/demo_data/anomaly_cloudflare_temporal_windows.json`
- `web_demo/demo_data/anomaly_sample_summary.json`
- `web_demo/demo_data/anomaly_sample_events.json`
- `web_demo/demo_data/anomaly_sample_top_entities.json`
- `web_demo/demo_data/anomaly_sample_temporal_windows.json`
- `web_demo/demo_data/anomaly_cicids_summary.json`
- `web_demo/demo_data/anomaly_cicids_events.json`
- `web_demo/demo_data/anomaly_cicids_top_entities.json`
- `web_demo/demo_data/anomaly_cicids_temporal_windows.json`

## Sprint-17 Web Demo Anomaly Intelligence Export Summary

- `anomaly_cloudflare_summary_exported=True`
- `anomaly_cloudflare_events_count=49`
- `anomaly_sample_summary_exported=True`
- `anomaly_sample_events_count=34`
- `anomaly_cicids_summary_exported=True`
- `anomaly_cicids_events_count=22`

## Sprint-18 Portfolio Integration Package Runner Summary

- `package_path=portfolio_package`
- `detected_validation_result=94 passed`
- `assets_found=20`
- `recommended_demo_entry_path=web_demo/index.html`
- `recommended_anomaly_section_path=web_demo/index.html#anomaly`

## Sprint-19 Splunk/Wazuh Export Adapter Planning Generated Outputs

- `data/raw/adapted_splunk_logs.csv`
- `data/raw/adapted_wazuh_logs.csv`
- `data/graph/splunk/`
- `data/graph/wazuh/`

## Sprint-20 Full CICIDS2017 Integration Preparation Generated Outputs

- `reports/cicids2017_full/skipped_missing_files.json`
- If files are present later:
  - `data/raw/adapted_cicids2017_logs.csv`
  - `data/processed/cicids2017_clean_logs.csv`
  - `data/graph/cicids2017/`
  - `reports/cicids2017_full/pipeline_summary.json`

## Sprint-20B Full CICIDS2017 Archive Integration Generated Outputs

- `reports/cicids2017_full/dataset_profile.json`
- `reports/cicids2017_full/label_distribution.csv`
- `reports/cicids2017_full/file_summary.csv`
- `reports/cicids2017_full/benchmark_readiness_summary.json`
- `reports/cicids2017_full/skipped_missing_files.json`
- If CICIDS2017 CSV files are present later:
  - `data/raw/adapted_cicids2017_logs.csv`
  - `data/processed/cicids2017_clean_logs.csv`
  - `data/graph/cicids2017/`
  - `reports/cicids2017_full/pipeline_summary.json`

## Sprint-20C CICIDS2017 Stratified Benchmark Subset Generated Outputs

- `data/raw/cicids2017_stratified_subset.csv`
- `data/raw/adapted_cicids2017_stratified_logs.csv`
- `data/processed/cicids2017_stratified_clean_logs.csv`
- `data/graph/cicids2017_stratified/`
- `reports/cicids2017_full/stratified_profile_only.json`
- `reports/cicids2017_full/stratified_subset_summary.json`
- `reports/cicids2017_full/stratified_label_distribution.csv`
- `reports/cicids2017_full/stratified_attack_type_distribution.csv`
- `reports/cicids2017_full/stratified_file_contribution.csv`

## Sprint-21 Lab Telemetry Integration Generated Outputs

- `data/raw/adapted_lab_logs.csv`
- `data/processed/lab_clean_logs.csv`
- `data/graph/lab/node_table.csv`
- `data/graph/lab/edge_table.csv`
- `data/graph/lab/temporal_edges.csv`
- `reports/lab_telemetry/lab_pipeline_summary.json`

## Sprint-22 Multi-Source Telemetry Correlation Generated Outputs

- `reports/lab_correlation/unified_events.csv`
- `reports/lab_correlation/pairwise_correlations.csv`
- `reports/lab_correlation/correlation_cluster_events.csv`
- `reports/lab_correlation/correlation_cluster_summary.csv`
- `reports/lab_correlation/correlation_summary.json`
- `reports/lab_correlation/top_correlated_entities.csv`
- `reports/lab_correlation/top_sequence_patterns.csv`
- `data/graph/lab_correlation/correlation_node_table.csv`
- `data/graph/lab_correlation/correlation_edge_table.csv`
- `data/graph/lab_correlation/correlation_clusters.csv`

## Sprint-23 APT-Like Multi-Stage Behavior Correlation Generated Outputs

- `reports/apt_like_correlation/event_stage_mappings.csv`
- `reports/apt_like_correlation/candidate_chain_events.csv`
- `reports/apt_like_correlation/candidate_chain_summary.csv`
- `reports/apt_like_correlation/apt_like_summary.json`
- `reports/apt_like_correlation/top_candidate_chains.csv`
- `reports/apt_like_correlation/missing_evidence_summary.csv`
- `reports/apt_like_correlation/alternative_explanations_summary.csv`
- `reports/apt_like_correlation/analyst_investigation_timelines.md`
- `data/graph/apt_like/apt_like_node_table.csv`
- `data/graph/apt_like/apt_like_edge_table.csv`
- `data/graph/apt_like/apt_like_chain_membership.csv`

## Sprint-24A Neural Temporal Graph Readiness Generated Outputs

- `data/neural_temporal/cicids2017_stratified/temporal_events.csv`
- `data/neural_temporal/cicids2017_stratified/node_index.csv`
- `data/neural_temporal/cicids2017_stratified/edge_type_index.csv`
- `data/neural_temporal/cicids2017_stratified/train_events.csv`
- `data/neural_temporal/cicids2017_stratified/validation_events.csv`
- `data/neural_temporal/cicids2017_stratified/test_events.csv`
- `data/neural_temporal/cicids2017_stratified/feature_schema.json`
- `data/neural_temporal/cicids2017_stratified/split_summary.json`
- `data/neural_temporal/cicids2017_stratified/leakage_audit.json`
- `data/neural_temporal/cicids2017_stratified/class_distribution.json`
- `data/neural_temporal/cicids2017_stratified/export_manifest.json`
- `data/neural_temporal/cicids2017_stratified/torch_export.pt`
- `reports/neural_temporal_readiness/dependency_status.json`
- `reports/neural_temporal_readiness/smoke_test_result.json`
- `reports/neural_temporal_readiness/readiness_summary.json`
- `reports/neural_temporal_readiness/readiness_report.md`
- `reports/neural_temporal_readiness/class_distribution.json`
- `reports/neural_temporal_readiness/class_distribution_by_split.csv`
- `reports/neural_temporal_readiness/attack_type_distribution_by_split.csv`

## Sprint-24B PyTorch Neural Temporal Memory Baseline Generated Outputs

- `reports/neural_temporal_baseline/`
- `reports/neural_temporal_baseline/model_comparison.csv`
- `reports/neural_temporal_baseline/model_comparison.json`
- `reports/neural_temporal_baseline/per_seed_metrics.csv`
- `reports/neural_temporal_baseline/best_model_summary.json`
- `reports/neural_temporal_baseline/memory_leakage_audit.json`
- `reports/neural_temporal_baseline/limitations.json`
- `reports/neural_temporal_baseline/reproducibility_report.json`
- `reports/neural_temporal_baseline/mlp/`
- `reports/neural_temporal_baseline/static_embedding/`
- `reports/neural_temporal_baseline/temporal_memory/`

## Sprint-24C Neural Temporal Robustness and Ablation Generated Outputs

- `reports/neural_temporal_ablation/`
- `reports/neural_temporal_ablation/experiment_matrix.csv`
- `reports/neural_temporal_ablation/experiment_matrix.json`
- `reports/neural_temporal_ablation/scaling_results.csv`
- `reports/neural_temporal_ablation/ablation_results.csv`
- `reports/neural_temporal_ablation/seed_robustness.csv`
- `reports/neural_temporal_ablation/model_rankings.csv`
- `reports/neural_temporal_ablation/efficiency_rankings.csv`
- `reports/neural_temporal_ablation/temporal_gain_summary.json`
- `reports/neural_temporal_ablation/artifact_diagnostics.json`
- `reports/neural_temporal_ablation/node_identity_ablation.csv`
- `reports/neural_temporal_ablation/split_distribution_drift.csv`
- `reports/neural_temporal_ablation/feature_shift_summary.csv`
- `reports/neural_temporal_ablation/test_set_discipline.json`
- `reports/neural_temporal_ablation/robustness_summary.json`
- `reports/neural_temporal_ablation/robustness_report.md`
- `reports/neural_temporal_ablation/limitations.json`
- `reports/neural_temporal_ablation/runs/`

## Sprint-24D Temporal Memory Optimization and Lab Benchmark Preparation Generated Outputs

- `reports/neural_temporal_optimization/`
- `reports/neural_temporal_optimization/optimization_summary.json`
- `reports/neural_temporal_optimization/runtime_profile_comparison.csv`
- `reports/neural_temporal_optimization/runtime_profile_summary.json`
- `reports/neural_temporal_optimization/identity_mitigation_results.csv`
- `reports/neural_temporal_optimization/identity_mitigation_summary.json`
- `reports/neural_temporal_optimization/timestamp_artifact_audit.json`
- `reports/neural_temporal_optimization/chronological_quartile_label_distribution.csv`
- `reports/neural_temporal_optimization/attack_type_block_summary.csv`
- `reports/neural_temporal_optimization/microbatch_validation.json`
- `reports/neural_temporal_optimization/sprint25_readiness_report.md`
- `reports/neural_temporal_optimization/limitations.json`
- `data/raw/lab_benchmark/`
- `data/processed/lab_benchmark_clean_logs.csv`
- `data/graph/lab_benchmark/`
- `reports/lab_benchmark/`

## Sprint-25 Real Chronological Lab Benchmark Evaluation Generated Outputs

- `data/neural_temporal/lab_benchmark_tiny/`
- `data/neural_temporal/lab_benchmark_small/`
- `reports/lab_benchmark_evaluation/`
- `reports/lab_benchmark_evaluation/tiny/lab_evaluation_summary.json`
- `reports/lab_benchmark_evaluation/tiny/model_comparison.csv`
- `reports/lab_benchmark_evaluation/tiny/temporal_benefit_summary.json`
- `reports/lab_benchmark_evaluation/small/lab_evaluation_summary.json`
- `reports/lab_benchmark_evaluation/small/model_comparison.csv`
- `reports/lab_benchmark_evaluation/small/temporal_benefit_summary.json`
- `reports/lab_benchmark_evaluation/lab_vs_cicids_comparison.md`
- `reports/lab_benchmark_evaluation/overall_sprint25_summary.json`

## Sprint-26 Scenario Difficulty Expansion and Hard-Negative Benchmark Generated Outputs

- `data/raw/hard_negative_benchmark/`
- `data/processed/hard_negative_benchmark/`
- `data/graph/hard_negative_benchmark/`
- `data/neural_temporal/hard_negative_shared_entity_chronological_tiny/`
- `data/neural_temporal/hard_negative_unseen_entity_test_tiny/`
- `data/neural_temporal/hard_negative_shared_entity_chronological_small/`
- `data/neural_temporal/hard_negative_unseen_entity_test_small/`
- `data/neural_temporal/hard_negative_hard_negative_focus_small/`
- `reports/hard_negative_benchmark/`
- `reports/hard_negative_benchmark/overall_sprint26_summary.json`
- `reports/hard_negative_benchmark/protocol_comparison.csv`
- `reports/hard_negative_benchmark/model_comparison_by_protocol.csv`
- `reports/hard_negative_benchmark/entity_generalization_summary.csv`
- `reports/hard_negative_benchmark/lab_vs_hard_negative_comparison.md`

## Sprint-20B Full CICIDS2017 Archive Integration Runner Summary

- `archive_found=True`
- `csv_files_extracted=8`
- `cicids2017_csv_files_found=8`
- `files_found=8`
- `total_rows=2830743`
- `detected_mode=flow_feature_only for all files`
- `dataset_available=True`
- `rows_profiled=2830743`
- `rows_loaded_for_pipeline=200000`
- `raw_rows_loaded=200000`
- `adapted_rows=200000`
- `clean_rows=200000`
- `nodes=444852`
- `edges=800000`
- `temporal_edges=800000`
- `mode_counts={'flow_feature_only': 8}`
- `pseudo_metadata_used=True`
- `label_distribution={'attack': 128027, 'normal': 71973}`
- `attack_type_distribution={'ddos': 128027, 'none': 71973}`
- `full_pipeline_status=completed_limited_run`

## Sprint-20C CICIDS2017 Stratified Benchmark Subset Runner Summary

- `files_found=8`
- `total_rows_selected=139616`
- `pseudo_metadata_used=True`
- `adapted_rows=139616`
- `clean_rows=139616`
- `nodes=294737`
- `edges=558464`
- `temporal_edges=558464`
- `normal=40000`
- `attack_types_include=ddos, portscan, dos_hulk, dos_goldeneye, ftp_patator, ssh_patator, dos_slowloris, dos_slowhttptest, bot, web attack types, infiltration, heartbleed`
- `files_used=8`
- `max_per_label=20000`
- `max_benign=40000`
- `max_total=250000`
- `random_seed=42`
- `pipeline_run=True`
- `label_distribution={'attack': 99616, 'normal': 40000}`
- `attack_type_distribution={'none': 40000, 'portscan': 20000, 'dos_hulk': 20000, 'ddos': 20000, 'dos_goldeneye': 10293, 'ftp_patator': 7938, 'ssh_patator': 5897, 'dos_slowloris': 5796, 'dos_slowhttptest': 5499, 'bot': 1966, 'web_attack_brute_force': 1507, 'web_attack_xss': 652, 'infiltration': 36, 'web_attack_sql_injection': 21, 'heartbleed': 11}`
- `caution=This is a stratified benchmark subset. CICIDS2017 labels are benchmark labels, not real-world confirmed attack attribution.`
- `pseudo_metadata_caution=The available CICIDS2017 archive is flow-feature-only. Deterministic pseudo metadata may be used for graph/temporal plumbing and should not be interpreted as real network topology.`

## Sprint-21 Lab Telemetry Integration Runner Summary

- `raw_rows_by_source={'nginx_access': 10, 'linux_auth': 10, 'windows_security': 8}`
- `adapted_rows=28`
- `clean_rows=28`
- `nodes=69`
- `edges=112`
- `temporal_edges=112`
- `label_distribution={'attack': 15, 'normal': 13}`
- `attack_type_distribution={'none': 13, 'ssh_bruteforce_attempt': 6, 'windows_failed_logon': 4, 'wordpress_probe': 2, 'sensitive_file_probe': 2, 'sql_injection_probe': 1}`
- `graph_output=data/graph/lab`

## Sprint-22 Multi-Source Telemetry Correlation Runner Summary

- `total_events=28`
- `total_pairwise_correlations=169`
- `total_clusters=10`
- `multi_source_cluster_count=2`
- `high_or_critical_cluster_count=3`
- `correlation_level_distribution={'medium': 153, 'high': 16}`
- `graph_edge_type=POSSIBLY_RELATED_TO`
- `output_dir=reports/lab_correlation`
- `graph_output_dir=data/graph/lab_correlation`
- `caution=Correlation indicates shared telemetry context or behavioral similarity. It does not establish common actor identity or confirmed attack attribution.`

## Sprint-23 APT-Like Multi-Stage Behavior Correlation Runner Summary

- `total_clusters_evaluated=10`
- `total_events_evaluated=28`
- `total_event_stage_mappings=52`
- `total_candidate_chains=6`
- `multi_source_chain_count=1`
- `high_or_critical_chain_count=2`
- `chain_level_distribution={'medium': 4, 'high': 2}`
- `stage_distribution={'lateral_movement_like': 18, 'initial_access_like': 15, 'credential_access_like': 10, 'reconnaissance_like': 5, 'privilege_escalation_like': 4}`
- `graph_edge_types=EVENT_MAY_INDICATE_STAGE, STAGE_POSSIBLY_PRECEDES_STAGE, EVENT_BELONGS_TO_CANDIDATE_CHAIN, CHAIN_INVOLVES_ENTITY, STAGE_MAY_MAP_TO_MITRE_TACTIC`
- `output_dir=reports/apt_like_correlation`
- `graph_output_dir=data/graph/apt_like`
- `caution=APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.`

## Sprint-24A Neural Temporal Graph Readiness Runner Summary

- `selected_dataset=cicids2017_stratified`
- `total_events=139616`
- `train_count=97731`
- `validation_count=20942`
- `test_count=20943`
- `leakage_status=pass_with_warnings`
- `torch_available=True`
- `torch_version=2.12.0+cpu`
- `torch_geometric_available=False`
- `torch_geometric_temporal_available=False`
- `smoke_test_status=completed`
- `readiness_decision=ready_with_major_cautions`
- `uses_pseudo_metadata=True`
- `blockers_for_sprint24b=pseudo chronology, pseudo entity identities, missing real flow metadata`
- `caution=Sprint-24A prepares neural temporal graph data only. It does not complete full TGN/TGAT training or production detection.`

## Sprint-24B PyTorch Neural Temporal Memory Baseline Runner Summary

- `selected_dataset=cicids2017_stratified`
- `models_completed=['mlp', 'static_embedding', 'temporal_memory']`
- `seeds_completed=[42, 52, 62]`
- `max_train_events=2048`
- `max_validation_events=512`
- `max_test_events=512`
- `node_index_compacted_for_limited_run=True`
- `leakage_audit_status=pass`
- `pseudo_metadata_used=True`
- `best_model_by_test_f1=static_embedding`
- `best_model_by_test_pr_auc=static_embedding`
- `mlp: test_f1_mean=0.851, test_pr_auc_mean=0.857`
- `static_embedding: test_f1_mean=0.940, test_pr_auc_mean=0.939`
- `temporal_memory: test_f1_mean=0.851, test_pr_auc_mean=0.857`
- `runtime_constraint=The controlled local run used limited event counts because the full pseudo-temporal CICIDS2017 stratified split is too large for a mandatory CPU Sprint-24B run.`
- `caution=Results are implementation behavior on a deterministic pseudo-temporal CICIDS2017 representation, not real chronological network telemetry performance or a full TGN/TGAT benchmark.`

## Sprint-24C Neural Temporal Robustness and Ablation Runner Summary

- `quick_run_completed=True`
- `controlled_runtime_limited_run_completed=True`
- `completed_run_count=11`
- `skipped_run_count=79`
- `failed_run_count=0`
- `models_tested=['mlp', 'static_embedding', 'temporal_memory']`
- `scales_tested=['medium', 'small', 'tiny']`
- `ablations_tested=['baseline', 'full_temporal_memory', 'no_edge_type_embedding', 'no_structural_features', 'no_time_encoding', 'reset_memory_per_split']`
- `seeds_tested=[42]`
- `best_model_by_mean_f1=static_embedding`
- `best_model_by_mean_pr_auc=static_embedding`
- `most_efficient_model=static_embedding`
- `temporal_gain_f1=-0.07547913400330697`
- `temporal_gain_pr_auc=-0.062064047807811606`
- `node_identity_artifact_detected=False`
- `chronology_artifact_warning=True`
- `final_interpretation=temporal memory shows no clear gain`
- `node_identity_ablation_normal_f1=0.9458128078817734`
- `node_identity_ablation_masked_f1=0.8622222222222222`
- `runtime_constraint=The controlled local run used a 12-minute runtime limit; skipped runs were preserved as skipped_runtime_limit rather than treated as failures.`
- `caution=This study evaluates robustness on a deterministic pseudo-temporal CICIDS2017 representation. Positive or negative temporal gains do not establish real-world temporal detection performance.`

## Sprint-24D Temporal Memory Optimization and Lab Benchmark Preparation Runner Summary

- `event_by_event_runtime=28.447`
- `microbatch_runtime=23.248`
- `measured_speedup=1.224`
- `microbatch_chronology_status=pass`
- `best_identity_mitigation_strategy_by_validation_f1=none`
- `identity_dependency_detected=False`
- `timestamp_artifact_risk=low`
- `pseudo_metadata_used=True`
- `runtime_limited_mode=True`
- `requested_events={'train': 5000, 'validation': 1000, 'test': 1000}`
- `effective_events={'train': 1024, 'validation': 256, 'test': 256}`
- `recommended_next_step=Sprint-25 Real Chronological Lab Benchmark Evaluation`
- `lab_benchmark_scenario_count=67`
- `lab_benchmark_event_count=142`
- `lab_benchmark_clean_rows=142`
- `lab_benchmark_nodes=240`
- `lab_benchmark_edges=568`
- `lab_benchmark_temporal_edges=568`
- `caution=Optimization and mitigation results are based on pseudo-temporal CICIDS2017 representation and do not establish real chronological network detection performance.`

## Sprint-25 Real Chronological Lab Benchmark Evaluation Runner Summary

- `quick_run_completed=True`
- `controlled_small_run_completed=True`
- `scale=small`
- `total_events=1000`
- `total_scenarios=461`
- `leakage_status=pass_with_warnings`
- `total_runs_completed=9`
- `total_runs_skipped=0`
- `best_model_by_mean_f1=static_embedding`
- `best_model_by_mean_pr_auc=static_embedding`
- `mlp_test_f1_mean=0.8368627190653214`
- `mlp_test_pr_auc_mean=0.8715026060907402`
- `static_embedding_test_f1_mean=0.9019698201861389`
- `static_embedding_test_pr_auc_mean=0.9713464315125923`
- `temporal_memory_test_f1_mean=0.8990497281100214`
- `temporal_memory_test_pr_auc_mean=0.9515618491293493`
- `temporal_gain_f1=-0.002920092076117542`
- `temporal_gain_pr_auc=-0.019784582383242988`
- `temporal_gain_over_mlp_f1=0.06218700904469998`
- `temporal_gain_over_mlp_pr_auc=0.08005924303860912`
- `final_interpretation=temporal memory shows no clear gain`
- `runtime_limited_mode=False`
- `caution=Real chronological lab benchmark evaluation uses synthetic controlled telemetry. It is suitable for prototype validation, not production performance claims.`

## Sprint-26 Scenario Difficulty Expansion and Hard-Negative Benchmark Runner Summary

- `quick_run_completed=True`
- `controlled_small_run_completed=True`
- `protocols_evaluated=['shared_entity_chronological', 'unseen_entity_test', 'hard_negative_focus']`
- `scale=small`
- `total_runs_completed=27`
- `total_runs_skipped=0`
- `leakage_statuses={'shared_entity_chronological': 'pass_with_warnings', 'unseen_entity_test': 'pass_with_warnings', 'hard_negative_focus': 'pass_with_warnings'}`
- `best_model_overall=static_embedding`
- `best_model_by_protocol={'shared_entity_chronological': 'temporal_memory', 'unseen_entity_test': 'static_embedding', 'hard_negative_focus': 'temporal_memory'}`
- `shared_entity_temporal_gain_over_static_f1=0.037922222704831476`
- `shared_entity_temporal_gain_over_static_pr_auc=0.0058961156875301235`
- `unseen_entity_temporal_gain_over_static_f1=-0.3406999586435071`
- `unseen_entity_temporal_gain_over_static_pr_auc=-0.012221273031082669`
- `hard_negative_focus_temporal_gain_over_static_f1=0.037922222704831476`
- `hard_negative_focus_temporal_gain_over_static_pr_auc=0.0058961156875301235`
- `static_embedding_drop_unseen_entities=0.3786221813483386`
- `identity_memorization_detected=True`
- `final_interpretation=inconclusive_due_to_scale`
- `runtime_limited_mode=False`
- `caution=Hard-negative benchmark results use synthetic controlled telemetry. They are useful for prototype stress testing and artifact diagnosis, but they do not establish production detection performance.`

## Sprint-19 Splunk/Wazuh Export Adapter Planning Runner Summary

- `splunk: raw_rows=18, adapted_rows=18, clean_rows=18, nodes=53, edges=72, temporal_edges=72`
- `wazuh: raw_rows=16, adapted_rows=16, clean_rows=16, nodes=19, edges=64, temporal_edges=64`

## Sprint-16 Graph-Temporal Anomaly Detection Runner Summary

- `cloudflare: total_events=49, average_anomaly_score=38.112, high_or_critical_count=9`
- `sample: total_events=34, average_anomaly_score=34.029, high_or_critical_count=3`
- `cicids: total_events=22, average_anomaly_score=48.682, high_or_critical_count=0`

## Portfolio Web Demo Export Summary

- `top_alerts=25`
- `high_risk_alerts=12`
- `mitre_rows=6`
- `graph_images_copied=2`
- `web_demo_data=web_demo/demo_data`

## Sprint-15 Web Demo Cloudflare TGNN Triage Export Summary

- `cloudflare_summary_exported=True`
- `cloudflare_top_sources_count=26`
- `cloudflare_top_paths_count=44`
- `cloudflare_temporal_bursts_count=26`
- `cloudflare_triage_rows_count=49`

## Sprint-12 Generated Outputs

- `docs/final_summary.md`
- `docs/architecture_overview.md`
- `docs/demo_runbook.md`
- `docs/evaluation_summary.md`
- `docs/limitations_and_future_work.md`
- `docs/safety_and_scope.md`
- `demo_package/README_DEMO.md`
- `demo_package/project_manifest.json`
- `demo_package/sprint_summary.json`
- `demo_package/key_outputs_manifest.json`
- `demo_package/evaluation_snapshot.json`
- `demo_package/dashboard_snapshot.json`
- `demo_package/soc_quality_snapshot.json`

## Sprint-12 Runner Summary

- `completed_sprint_count=11`
- `validation_result=79 passed`
- `docs_generated=6`
- `demo_package_path=demo_package`
- `dashboard_bundle_available=True`

## Sprint-11 Generated Outputs

- `reports/dashboard_bundle/dashboard_summary.json`
- `reports/dashboard_bundle/available_sources.json`
- `reports/dashboard_bundle/top_alerts.csv`
- `reports/dashboard_bundle/high_risk_alerts.csv`
- `reports/dashboard_bundle/mitre_technique_summary.csv`
- `reports/dashboard_bundle/quality_summary.csv`

## Sprint-11 Runner Summary

- `total_sources=4`
- `total_alerts=36`
- `high_risk_alerts=12`
- `output_folder=reports/dashboard_bundle`

## Sprint-10 Generated Outputs

- `reports/soc_outputs/baseline_sample_graph_enriched_quality.json`
- `reports/soc_outputs/baseline_cicids_graph_enriched_quality.json`
- `reports/soc_outputs/static_graph_sample_quality.json`
- `reports/soc_outputs/static_graph_cicids_quality.json`

## Sprint-10 Runner Summary

- `baseline_sample_graph_enriched: total_alerts=11, predicted_attacks=1, mitre_mapped_count=1, quality_score=100`
- `baseline_cicids_graph_enriched: total_alerts=7, predicted_attacks=5, mitre_mapped_count=3, quality_score=100`
- `static_graph_sample: total_alerts=11, predicted_attacks=1, mitre_mapped_count=1, quality_score=100`
- `static_graph_cicids: total_alerts=7, predicted_attacks=7, mitre_mapped_count=5, quality_score=100`

## Sprint-9 Generated Outputs

- `reports/soc_outputs/baseline_sample_graph_enriched_mitre/`
- `reports/soc_outputs/baseline_cicids_graph_enriched_mitre/`
- `reports/soc_outputs/static_graph_sample_mitre/`
- `reports/soc_outputs/static_graph_cicids_mitre/`

## Sprint-9 Runner Summary

- `baseline_sample_graph_enriched: total_alerts=11, mapped_alerts=0, technique_counts={'none': 10, 'unknown': 1}`
- `baseline_cicids_graph_enriched: total_alerts=7, mapped_alerts=0, technique_counts={'unknown': 5, 'none': 2}`
- `static_graph_sample: total_alerts=11, mapped_alerts=0, technique_counts={'none': 10, 'unknown': 1}`
- `static_graph_cicids: total_alerts=7, mapped_alerts=5, technique_counts={'T1046': 2, 'T1105': 1, 'T1498': 2, 'unknown': 2}`

## Sprint-8B Generated Outputs

- `reports/soc_outputs/baseline_sample_graph_enriched/`
- `reports/soc_outputs/baseline_cicids_graph_enriched/`
- `reports/soc_outputs/static_graph_sample/`
- `reports/soc_outputs/static_graph_cicids/`

## Sprint-8B Runner Summary

- `baseline_sample_graph_enriched: total=11, predicted_attacks=1, avg_risk=19.173`
- `baseline_cicids_graph_enriched: total=7, predicted_attacks=5, avg_risk=65.500`
- `static_graph_sample: total=11, predicted_attacks=1, avg_risk=19.082`
- `static_graph_cicids: total=7, predicted_attacks=7, avg_risk=63.262`

## Sprint-8A Generated Outputs

- `reports/neural_gnn_sample/dependency_status.json`
- `reports/neural_gnn_sample/skipped_neural_gnn.json`
- `reports/neural_gnn_cicids/dependency_status.json`
- `reports/neural_gnn_cicids/skipped_neural_gnn.json`

## Sprint-8A Runner Result

- `torch_available=False`
- `torch_geometric_available=False`
- `gnn_backend_available=False`
- `status=skipped`

## Sprint-7 Generated Outputs

- `reports/static_graph_sample/`
- `reports/static_graph_cicids/`
- `reports/static_graph_sample_comparison.json`
- `reports/static_graph_sample_comparison.csv`
- `reports/static_graph_cicids_comparison.json`
- `reports/static_graph_cicids_comparison.csv`

## Sprint-6 Generated Outputs

- `data/gnn/sample/`
- `data/gnn/cicids/`

## Sprint-6 Runner Result

- `graph=sample, nodes=120, edges=268, labels=34, valid=True`
- `graph=cicids, nodes=89, edges=132, labels=22, valid=True`

## Sprint-5 Generated Outputs

- `reports/baseline_sample_graph_enriched/`
- `reports/baseline_cicids_graph_enriched/`
- `reports/baseline_sample_comparison.json`
- `reports/baseline_sample_comparison.csv`
- `reports/baseline_cicids_comparison.json`
- `reports/baseline_cicids_comparison.csv`

## Sprint-4 Generated Outputs

- `reports/baseline_sample/`
- `reports/baseline_cicids/`
- `reports/baseline_sample/metrics.json`
- `reports/baseline_sample/predictions.csv`
- `reports/baseline_sample/confusion_matrix_logistic_regression.png`
- `reports/baseline_sample/confusion_matrix_random_forest.png`
- `reports/baseline_cicids/metrics.json`
- `reports/baseline_cicids/predictions.csv`
- `reports/baseline_cicids/confusion_matrix_logistic_regression.png`
- `reports/baseline_cicids/confusion_matrix_random_forest.png`

## Sprint-3 Generated Outputs

- `data/graph/entity_expanded/`
- `data/graph/cicids_entity_expanded/`
- `reports/sample_entity_expanded_graph.png`
- `reports/cicids_entity_expanded_graph.png`

## Sprint-27 Inductive Cold-Start Temporal Generalization Status

Status: completed

Sprint-27 investigates unseen entity generalization after Sprint-26 found that temporal memory underperformed static embedding under unseen-entity testing. It adds cold-start memory strategies, evaluates type-aware and feature-based initialization, computes first-K-event metrics, compares against the Sprint-26 unseen-entity failure, and reports whether cold-start strategies reduce temporal memory drop.

Sprint-27 is completed because the project now includes deterministic cold-start strategy modules, inductive protocol definitions, first-K event diagnostics, Sprint-26 comparison reporting, and an isolated inductive cold-start runner for synthetic controlled telemetry.

Sprint-27 does not claim production readiness, APT detection, confirmed attacks, SIEM/SOAR replacement, or full TGN/TGAT.

## Sprint-27 Generated Files

- `src/neural_temporal/cold_start.py`
- `src/neural_temporal/type_aware_memory.py`
- `src/neural_temporal/feature_based_initialization.py`
- `src/neural_temporal/inductive_evaluation.py`
- `src/neural_temporal/cold_start_diagnostics.py`
- `src/lab_benchmark/inductive_protocols.py`
- `src/run_sprint27_inductive_cold_start.py`
- `docs/inductive_cold_start_temporal_generalization.md`
- `tests/test_inductive_cold_start.py`

## Sprint-27 Generated Outputs

- `reports/inductive_cold_start/`
- `reports/inductive_cold_start/overall_sprint27_summary.json`
- `reports/inductive_cold_start/overall_sprint27_report.md`
- `reports/inductive_cold_start/protocol_comparison.csv`
- `reports/inductive_cold_start/cold_start_strategy_comparison.csv`
- `reports/inductive_cold_start/model_comparison_by_protocol.csv`
- `reports/inductive_cold_start/first_k_event_metrics.csv`
- `reports/inductive_cold_start/cold_start_recovery_curves.csv`
- `reports/inductive_cold_start/sprint26_vs_sprint27_comparison.md`
- `reports/inductive_cold_start/limitations.json`

## Sprint-27 Runner Summary

- `protocols_evaluated=['mixed_unseen_entity_test', 'shared_plus_unseen_hard_negative']`
- `scale=small`
- `total_events=840`
- `total_runs_completed=90`
- `total_runs_skipped=0`
- `best_model_overall=mlp`
- `best_cold_start_strategy=zero_memory`
- `unseen_entity_counts={'mixed_unseen_entity_test': 54, 'shared_plus_unseen_hard_negative': 81}`
- `temporal_cold_start_gain_over_static_f1=0.0`
- `feature_init_gain_over_zero_memory=-0.0022222222222221255`
- `type_aware_gain_over_zero_memory=-0.004385964912280604`
- `hybrid_gain_over_zero_memory=-0.004385964912280604`
- `final_interpretation=mixed_or_marginal_change`

## Sprint-27 Caution

Inductive cold-start benchmark results use synthetic controlled telemetry. They are useful for prototype stress testing and generalization analysis, but they do not establish production detection performance.

## Sprint-28 Model Decision Router and Confidence Calibration Status

Status: completed

Sprint-28 adds an evidence-aware model decision router. It combines MLP, static embedding, and temporal memory outputs, performs validation-only confidence calibration when validation predictions are available, detects model agreement and disagreement, produces SOC-facing decision cards, and reports uncertainty plus analyst-review requirements.

Sprint-28 is completed because the project now includes a deterministic decision layer that standardizes previous model predictions, computes agreement/disagreement, applies transparent routing rules, evaluates router behavior against individual model signals, and packages cautious analyst-facing decision cards.

Sprint-28 does not claim production readiness, APT detection, confirmed compromise, SIEM/SOAR replacement, or full TGN/TGAT.

## Sprint-28 Generated Files

- `src/decision_layer/__init__.py`
- `src/decision_layer/prediction_loader.py`
- `src/decision_layer/calibration.py`
- `src/decision_layer/model_agreement.py`
- `src/decision_layer/routing_rules.py`
- `src/decision_layer/decision_router.py`
- `src/decision_layer/soc_decision_cards.py`
- `src/decision_layer/router_evaluation.py`
- `src/run_sprint28_decision_router.py`
- `docs/model_decision_router.md`
- `tests/test_decision_router.py`

## Sprint-28 Generated Outputs

- `reports/decision_router/`
- `reports/decision_router/router_summary.json`
- `reports/decision_router/router_evaluation.csv`
- `reports/decision_router/router_evaluation.json`
- `reports/decision_router/routed_predictions.csv`
- `reports/decision_router/model_agreement.csv`
- `reports/decision_router/model_disagreement_cases.csv`
- `reports/decision_router/calibration/calibration_summary.csv`
- `reports/decision_router/calibration/calibration_by_model.json`
- `reports/decision_router/calibration/reliability_bins.csv`
- `reports/decision_router/soc_decision_cards.json`
- `reports/decision_router/soc_decision_cards.md`
- `reports/decision_router/high_confidence_cases.csv`
- `reports/decision_router/uncertain_cases.csv`
- `reports/decision_router/cold_start_routing_analysis.csv`
- `reports/decision_router/hard_negative_routing_analysis.csv`
- `reports/decision_router/router_vs_single_model_comparison.md`
- `reports/decision_router/limitations.json`

## Sprint-28 Runner Summary

- `predictions_loaded=8910`
- `experiments_loaded=['hard_negative_benchmark', 'inductive_cold_start', 'lab_benchmark_evaluation']`
- `calibration_method=sigmoid`
- `routing_mode=both`
- `router_f1=0.915702479338843`
- `best_single_model_f1=0.896904288554388`
- `router_gain_over_best_single_f1=0.018798190784454993`
- `high_confidence_precision=0.9382716049382716`
- `abstention_rate=0.17542087542087542`
- `final_interpretation=router_improves_over_best_single`

## Sprint-28 Caution

The decision router is a prototype analyst-support layer. It does not confirm compromise, actor identity, campaign activity, or APT behavior, and it is not production-ready.

## Sprint-29 Decision Router Dashboard Integration Status

Status: completed

Sprint-29 integrates the decision router into the dashboard/demo layer. It exports dashboard-ready data, creates SOC decision-card views, creates an executive demo package, and preserves analyst-support caution language.

Sprint-29 is completed because Sprint-28 decision-router outputs are now available as static web demo JSON/CSV data, a read-only decision router dashboard page, dashboard bundle summaries, executive demo materials, and validation reports.

Sprint-29 does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.

## Sprint-29 Generated Files

- `src/dashboard_exports/decision_router_export.py`
- `src/dashboard_exports/executive_demo_export.py`
- `src/run_sprint29_dashboard_integration.py`
- `web_demo/decision_router.html`
- `web_demo/assets/decision_router.js`
- `web_demo/assets/decision_router.css`
- `docs/executive_demo_storyline.md`
- `docs/decision_router_dashboard_guide.md`
- `tests/test_sprint29_dashboard_integration.py`

## Sprint-29 Generated Outputs

- `web_demo/demo_data/decision_router/`
- `demo_package/decision_router_demo_manifest.json`
- `demo_package/executive_summary_decision_router.md`
- `demo_package/analyst_workflow_story.md`
- `demo_package/prohibited_claims.md`
- `demo_package/demo_talking_points.md`
- `reports/sprint29_dashboard_integration/`
- `reports/dashboard_bundle/decision_router_summary.json`
- `reports/dashboard_bundle/decision_router_cards_sample.json`

## Sprint-29 Runner Summary

- `router_data_exported=True`
- `web_demo_updated=True`
- `decision_cards_exported=True`
- `executive_package_created=True`
- `caution=The decision router is a prototype analyst-support layer. It does not confirm compromise, actor identity, campaign activity, or APT behavior, and it is not production-ready.`

## Sprint-30 Release-Candidate Audit and Technical Report Package Status

Status: completed

Sprint-30 creates a release-candidate audit and technical report package for the full Cyber TGNN AI MVP/demo. It inventories artifacts, audits claim-control language, validates demo readiness, writes reproducibility guidance, assembles final technical report documents, and preserves explicit limitations.

Sprint-30 is completed because the project now has a reviewable release-candidate package under `reports/release_candidate/` and final documentation under `docs/`.

Sprint-30 does not claim production readiness, full TGN/TGAT, APT detection, confirmed attacks/incidents, actor attribution, SIEM/SOAR replacement, or automated response.

## Sprint-30 Generated Files

- `src/release_audit/__init__.py`
- `src/release_audit/artifact_inventory.py`
- `src/release_audit/claim_audit.py`
- `src/release_audit/demo_validator.py`
- `src/release_audit/report_assembler.py`
- `src/release_audit/reproducibility_audit.py`
- `src/run_sprint30_release_candidate_audit.py`
- `docs/final_technical_report.md`
- `docs/release_candidate_summary.md`
- `docs/demo_verification_checklist.md`
- `docs/claim_control_matrix.md`
- `docs/reproducibility_runbook.md`
- `tests/test_release_candidate_audit.py`

## Sprint-30 Generated Outputs

- `reports/release_candidate/artifact_inventory.json`
- `reports/release_candidate/artifact_inventory.csv`
- `reports/release_candidate/missing_expected_artifacts.json`
- `reports/release_candidate/claim_audit.json`
- `reports/release_candidate/claim_audit_findings.csv`
- `reports/release_candidate/demo_validation.json`
- `reports/release_candidate/demo_validation_checklist.csv`
- `reports/release_candidate/reproducibility_audit.json`
- `reports/release_candidate/release_candidate_audit_summary.json`
- `reports/release_candidate/limitations.json`

## Sprint-30 Runner Summary

- `release_candidate_ready=True`
- `artifact_count=100`
- `missing_expected_artifacts=0`
- `claim_critical_count=0`
- `demo_valid=True`
- `reproducibility_valid=True`

## Sprint-31 External Telemetry Validation and Pilot Intake Status

Status: completed

Sprint-31 adds external telemetry intake for file-based pilot exports. It detects schemas, validates safety, anonymizes sensitive fields, can run shadow-mode pipeline analysis, performs distribution drift analysis, and creates pilot readiness reports.

Sprint-31 is completed because the project now has a reproducible pilot intake workflow under `data/pilot/` and `reports/pilot_validation/` that works without live credentials and safe-skips when no pilot files are present.

Sprint-31 does not use live credentials, does not claim production readiness, does not claim APT detection, does not claim confirmed compromise, does not claim actor attribution, does not replace SIEM/SOAR, and does not execute response actions.

## Sprint-31 Generated Files

- `src/pilot_intake/__init__.py`
- `src/pilot_intake/intake_manifest.py`
- `src/pilot_intake/schema_detector.py`
- `src/pilot_intake/anonymizer.py`
- `src/pilot_intake/intake_validator.py`
- `src/pilot_intake/pilot_pipeline_runner.py`
- `src/pilot_intake/distribution_drift.py`
- `src/pilot_intake/pilot_report.py`
- `src/run_sprint31_external_telemetry_validation.py`
- `docs/external_telemetry_pilot_guide.md`
- `docs/pilot_data_privacy_and_anonymization.md`
- `tests/test_pilot_intake.py`

## Sprint-31 Generated Outputs

- `data/pilot/raw/README_PLACE_EXPORTS_HERE.md`
- `data/pilot/anonymized/`
- `data/pilot/processed/`
- `data/pilot/graph/`
- `reports/pilot_validation/`

## Sprint-31 Runner Summary

- `files_detected=0`
- `pilot_readiness_status=skipped_no_pilot_files`
- `safe_skip=True`

## Sprint-32 Pilot Sample Pack and End-to-End Shadow-Mode Validation Status

Status: completed

Sprint-32 generates deterministic synthetic pilot sample exports and validates the Sprint-31 pilot intake workflow with actual sample files. It tests schema detection, deterministic anonymization, intake validation, shadow-mode processing, graph output generation, and drift reporting across Cloudflare-like, Wazuh-like, Splunk-like, Nginx-like, Linux auth-like, and Windows Security-like samples.

Sprint-32 is completed because the project now has a reproducible pilot sample pack and an end-to-end shadow-mode validation runner that exercises the external telemetry intake workflow without live credentials.

Sprint-32 does not use live credentials, does not claim production readiness, does not claim APT detection, does not claim confirmed compromise, does not claim actor attribution, does not replace SIEM/SOAR, and does not execute response or blocking actions.

## Sprint-32 Generated Files

- `src/pilot_intake/sample_pilot_generator.py`
- `src/pilot_intake/pilot_demo_runner.py`
- `src/run_sprint32_pilot_sample_e2e.py`
- `docs/pilot_sample_pack_guide.md`
- `tests/test_pilot_sample_e2e.py`

## Sprint-32 Generated Outputs

- `data/pilot/raw/sample_pack/`
- `data/pilot/anonymized/sample_pack/`
- `data/pilot/processed/sample_pack/`
- `data/pilot/graph/sample_pack/`
- `reports/pilot_sample_e2e/`

## Sprint-32 Runner Summary

- `sample_files_generated=6`
- `files_detected=6`
- `schemas_detected=['cloudflare_firewall', 'linux_auth', 'nginx_access', 'splunk_export', 'wazuh_alerts', 'windows_security']`
- `files_ready=6`
- `files_anonymized=6`
- `shadow_pipeline_status=completed`
- `graph_outputs_created=True`
- `drift_status=completed`
- `pilot_sample_e2e_status=completed`

## Sprint-33 One-Command Pilot Demo and Handoff Package Status

Status: completed

Sprint-33 adds one-command demo orchestration for reviewing the MVP with minimal manual steps. It adds environment checks, demo health checks, a handoff package, troubleshooting guidance, non-technical project summary, pilot handoff guide, and final reviewer-facing demo materials.

Sprint-33 is completed because the project now provides a deterministic quick handoff runner that checks the environment, validates demo readiness, confirms pilot sample readiness, packages handoff documents, and writes review summaries under `reports/handoff/`.

Sprint-33 preserves caution language. It does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, full neural TGN/TGAT capability, or automated response.

## Sprint-33 Generated Files

- `src/handoff/__init__.py`
- `src/handoff/environment_check.py`
- `src/handoff/one_command_demo.py`
- `src/handoff/handoff_manifest.py`
- `src/handoff/demo_health_check.py`
- `src/handoff/troubleshooting_report.py`
- `src/run_sprint33_one_command_handoff.py`
- `docs/one_command_demo_guide.md`
- `docs/pilot_handoff_guide.md`
- `docs/troubleshooting_guide.md`
- `docs/non_technical_project_summary.md`
- `tests/test_one_command_handoff.py`

## Sprint-33 Generated Outputs

- `handoff_package/`
- `reports/handoff/`

## Sprint-33 Runner Summary

- `environment_status=pass_with_warnings`
- `demo_health_status=pass`
- `handoff_package_created=True`
- `dashboard_ready=True`
- `decision_router_ready=True`
- `pilot_sample_ready=True`
- `release_candidate_ready=True`
- `pytest_status=not_requested`
- `final_interpretation=ready_for_review`

## Sprint-34 Portable Demo Packaging and Release Preparation Status

Status: completed

Sprint-34 adds portable setup and demo scripts, repository hygiene checks, safe artifact policy documentation, optional Docker demo files, release bundle generation, GitHub/portfolio preparation documents, a demo video script, and reviewer checklist.

Sprint-34 is completed because the project now has a portable review package under `release_bundle/`, release packaging reports under `reports/release_packaging/`, setup/run scripts under `scripts/`, and reviewer-facing documentation for GitHub, portfolio, demo video, artifact policy, and checklist workflows.

Sprint-34 preserves caution language. It does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, or automated response.

## Sprint-34 Generated Files

- `scripts/setup_dev.ps1`
- `scripts/setup_dev.sh`
- `scripts/run_demo.ps1`
- `scripts/run_demo.sh`
- `scripts/run_tests.ps1`
- `scripts/run_tests.sh`
- `scripts/open_dashboard.ps1`
- `scripts/open_dashboard.sh`
- `src/release_audit/repository_hygiene.py`
- `src/release_audit/release_bundle.py`
- `src/run_sprint34_release_packaging.py`
- `docs/github_release_guide.md`
- `docs/portfolio_project_page.md`
- `docs/demo_video_script.md`
- `docs/reviewer_checklist.md`
- `docs/artifact_policy.md`
- `docs/docker_demo_guide.md`
- `Dockerfile.demo`
- `docker-compose.demo.yml`
- `.dockerignore`
- `.gitignore`
- `tests/test_release_packaging.py`

## Sprint-34 Generated Outputs

- `release_bundle/`
- `reports/release_packaging/`

## Sprint-34 Runner Summary

- `repository_hygiene_status=pass_with_warnings`
- `critical_findings=0`
- `warning_findings=1`
- `release_bundle_created=True`
- `release_file_count=8`
- `docker_status=not_validated`
- `portfolio_page_created=True`
- `demo_video_script_created=True`
- `reviewer_checklist_created=True`

## Sprint-34 Note

The single repository hygiene warning is a local large archive warning for `archive.zip`. It is intentionally excluded by `.gitignore` and should not be included in a public release bundle.

## Sprint-35 Writing Package Status

Status: completed

Sprint-35 creates claim-safe writing assets for application reports, technical whitepapers, academic paper preparation, pitch/portfolio material, contribution and novelty framing, limitation statements, and future roadmap planning.

Sprint-35 is completed because the project now has Turkish and English writing-package documents generated from existing project facts under `docs/`, plus fact collection and claim-safe writing reports under `reports/writing_package/`.

Sprint-35 uses project facts from existing reports, does not invent external citations, preserves non-claims and limitations, and prepares the project for application/report/paper writing without adding new detection functionality.

## Sprint-35 Generated Files

- `src/writing_package/__init__.py`
- `src/writing_package/project_fact_collector.py`
- `src/writing_package/claim_safe_writer.py`
- `src/writing_package/report_assembler.py`
- `src/writing_package/table_builder.py`
- `src/run_sprint35_writing_package.py`
- `docs/application_report_tr.md`
- `docs/technical_whitepaper_en.md`
- `docs/academic_paper_outline_en.md`
- `docs/academic_paper_outline_tr.md`
- `docs/project_abstracts.md`
- `docs/pitch_narrative_tr.md`
- `docs/portfolio_case_study.md`
- `docs/contribution_and_novelty.md`
- `docs/limitations_and_non_claims_master.md`
- `docs/future_work_roadmap.md`
- `tests/test_writing_package.py`

## Sprint-35 Generated Outputs

- `reports/writing_package/`

## Sprint-35 Runner Summary

- `documents_generated=10`
- `facts_collected=16`
- `missing_facts=[]`
- `claim_safe_status=pass`
- `output_dir=docs`

## Sprint-36 Evidence Traceability and Writing Polish Status

Status: completed

Sprint-36 adds claim-to-evidence traceability, metric traceability, a literature review search plan without fabricated citations, citation placeholders, related-work structure, polished methodology/results/discussion sections, figure/table planning, submission-readiness planning, and reviewer Q&A.

Sprint-36 is completed because the project now has evidence-traceable writing artifacts under `docs/` and writing-polish reports under `reports/writing_package/`, making the Sprint-35 writing package easier to turn into an application report, technical whitepaper, academic paper draft, portfolio case study, or demo/pitch package.

Sprint-36 preserves cautious non-claim language. It does not invent external citations, does not claim production readiness, does not claim APT detection, does not claim confirmed compromise, does not claim actor attribution, does not claim complete neural TGN/TGAT capability, and does not claim SIEM/SOAR replacement.

## Sprint-36 Generated Files

- `src/writing_package/evidence_traceability.py`
- `src/writing_package/literature_plan.py`
- `src/writing_package/academic_polisher.py`
- `src/writing_package/figure_table_planner.py`
- `src/writing_package/submission_checklist.py`
- `src/run_sprint36_writing_polish.py`
- `docs/claim_to_evidence_matrix.md`
- `docs/metric_traceability_table.md`
- `docs/literature_review_plan.md`
- `docs/citation_placeholder_matrix.md`
- `docs/related_work_structure.md`
- `docs/polished_methodology_section_en.md`
- `docs/polished_results_section_en.md`
- `docs/polished_discussion_section_en.md`
- `docs/figure_and_table_plan.md`
- `docs/submission_readiness_checklist.md`
- `docs/reviewer_questions_and_answers.md`
- `tests/test_writing_polish.py`

## Sprint-36 Generated Outputs

- `reports/writing_package/sprint36_summary.json`
- `reports/writing_package/claim_traceability_summary.json`
- `reports/writing_package/metric_traceability_table.csv`
- `reports/writing_package/literature_review_plan.json`
- `reports/writing_package/figure_table_plan.json`
- `reports/writing_package/submission_readiness_checklist.json`

## Sprint-36 Runner Summary

- `claim_count=12`
- `supported_claim_count=11`
- `high_risk_claim_count=3`
- `metrics_traced=16`
- `literature_topics=15`
- `polished_sections_generated=3`
- `technical_whitepaper=ready_with_minor_polish`
- `academic_paper_submission=not_ready_until_literature_review_and_real_pilot_validation`
- `grant_application_report=ready_with_tailoring`
- `portfolio_case_study=ready`

## Sprint-37 Deep Research Literature Ingestion Status

Status: completed

Sprint-37 ingests the downloaded Deep Research markdown report and converts available K-numbered literature entries into structured CSV and BibTeX reference files for the writing and academic packaging workflow.

Deep Research markdown reports were ingested from `references/deep-research-report-k1-k27.md` and `deep-research-report.md` / `references/deep-research-report.md`.

K1-K27 literature recovery report was parsed and merged with the existing K28-K39 references without overwriting the K28-K39 records. The full K1-K39 literature backbone is now present in `references/manual_references.csv`, `references/manual_references.bib`, and `reports/literature_integration/full_reference_inventory_after_merge.csv`.

K3 NoDoze and K24 DeepLog remain flagged for manual verification, and open-PDF/source uncertainty notes are preserved. Academic submission remains not ready: `academic_submission_ready=False` until all references are human-verified and real pilot validation exists.

Sprint-37 does not invent citations, does not fabricate DOI/authors/venues/URLs/BibTeX, preserves access uncertainty notes such as unverified open PDF status, and does not add production, APT detection, confirmed compromise, actor attribution, full TGN/TGAT, or SIEM/SOAR replacement claims.

## Sprint-37 Generated Files

- `src/run_sprint37_literature_integration.py`
- `tests/test_literature_integration.py`
- `references/deep-research-report-k1-k27.md`
- `references/deep-research-report.md`
- `references/manual_references.csv`
- `references/manual_references.bib`
- `reports/literature_integration/deep_research_ingestion_summary.json`
- `reports/literature_integration/deep_research_ingestion_warnings.csv`
- `reports/literature_integration/k1_k27_ingestion_summary.json`
- `reports/literature_integration/k1_k27_ingestion_warnings.csv`
- `reports/literature_integration/full_reference_inventory_after_merge.csv`
- `reports/literature_integration/literature_integration_summary.json`

## Sprint-37 Runner Summary

- `records_parsed=39`
- `bibtex_entries_extracted=39`
- `found_ref_ids=['K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8', 'K9', 'K10', 'K11', 'K12', 'K13', 'K14', 'K15', 'K16', 'K17', 'K18', 'K19', 'K20', 'K21', 'K22', 'K23', 'K24', 'K25', 'K26', 'K27', 'K28', 'K29', 'K30', 'K31', 'K32', 'K33', 'K34', 'K35', 'K36', 'K37', 'K38', 'K39']`
- `missing_ref_ids=[]`
- `matched_placeholder_count=11`
- `missing_placeholder_count_after_manual_refs=4`
- `warning_count=34`
- `human_verification_required=True`
- `k1_k27_ingestion_status=parsed`
- `k1_k27_records_parsed=27`
- `manual_verification_required_ref_ids=['K3', 'K24']`
- `academic_submission_ready=False`

## Sprint-38 Citation-Aware Academic Paper Draft v1 Status

Status: completed

Sprint-38 creates citation-integrated Introduction and Related Work sections using the merged K1-K39 literature backbone, then assembles an academic paper draft v1 for manual review.

It maps claim groups C1-C9 to citations, generates claim-to-citation traceability, creates a citation quality audit, and produces a manual verification checklist. K3 NoDoze and K24 DeepLog remain flagged for manual verification, and open-PDF/source uncertainty notes are preserved.

Sprint-38 keeps `academic_submission_ready=False`. The paper draft is citation-integrated but not submission-ready until all references are human-verified and real pilot validation is completed.

Sprint-38 does not invent citations, fabricate DOI/authors/venues/URLs/BibTeX, claim production readiness, claim APT detection, claim confirmed compromise, claim actor attribution, claim full TGN/TGAT, or claim SIEM/SOAR replacement.

## Sprint-38 Generated Files

- `src/writing_package/citation_injector.py`
- `src/writing_package/related_work_writer.py`
- `src/writing_package/introduction_writer.py`
- `src/writing_package/paper_v1_assembler.py`
- `src/writing_package/citation_quality_audit.py`
- `src/run_sprint38_citation_aware_paper_v1.py`
- `docs/paper_v1_citation_integrated_en.md`
- `docs/introduction_citation_integrated_en.md`
- `docs/related_work_citation_integrated_en.md`
- `docs/citation_coverage_audit.md`
- `docs/manual_reference_verification_checklist.md`
- `docs/paper_v1_limitations_note.md`
- `reports/literature_integration/sprint38_summary.json`
- `reports/literature_integration/claim_to_citation_traceability.csv`
- `reports/literature_integration/citation_quality_audit.json`
- `tests/test_citation_aware_paper_v1.py`

## Sprint-38 Runner Summary

- `references_loaded=39`
- `citation_keys_loaded=39`
- `claim_groups_supported=9`
- `citations_inserted=120`
- `manual_verification_required_count=2`
- `citation_placeholders_remaining=3`
- `paper_v1_created=True`
- `related_work_created=True`
- `introduction_created=True`
- `citation_quality_audit_created=True`
- `academic_submission_ready=False`
- `recommended_next_step=Manually verify K3, K24, all arXiv/final-venue metadata, and conduct real pilot validation before academic submission.`

## Sprint-39 Q1-Style Manuscript Master Draft Status

Status: completed

Sprint-39 creates a full Q1-style academic manuscript master draft package for Cyber TGNN AI using existing project documentation, reports, metrics, and the merged K1-K39 literature backbone.

The package includes Markdown, Word DOCX, and a PDF review copy generated from Markdown. It also includes figure plans, editable SVG figure sources, table plans, appendices, copied BibTeX references, a manuscript summary report, and a manuscript quality check.

Sprint-39 preserves claim-safe language: the manuscript remains a master draft, not a submission-ready final paper. `academic_submission_ready=False` remains in force because K3 NoDoze and K24 DeepLog still require manual verification and real pilot validation is still required.

Sprint-39 does not invent citations, does not invent metrics, does not fabricate DOI/authors/venues/URLs/results/validation outputs, and does not claim production readiness, APT detection, confirmed compromise, actor attribution, full TGN/TGAT, or SIEM/SOAR replacement.

## Sprint-39 Generated Files

- `src/run_sprint39_manuscript_package.py`
- `manuscript/Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.docx`
- `manuscript/Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.md`
- `manuscript/Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.pdf`
- `manuscript/figures/figure_plan.md`
- `manuscript/figures/figure_01_pipeline.svg`
- `manuscript/figures/figure_02_architecture.svg`
- `manuscript/figures/figure_03_intake_anonymization.svg`
- `manuscript/figures/figure_04_graph_schema.svg`
- `manuscript/figures/figure_05_candidate_chain.svg`
- `manuscript/figures/figure_06_neural_temporal_eval.svg`
- `manuscript/figures/figure_07_decision_router.svg`
- `manuscript/figures/figure_08_soc_card.svg`
- `manuscript/figures/figure_09_claim_evidence.svg`
- `manuscript/tables/table_plan.md`
- `manuscript/appendices/appendix_claim_to_evidence.md`
- `manuscript/appendices/appendix_metric_traceability.md`
- `manuscript/appendices/appendix_limitations_non_claims.md`
- `manuscript/references/references.bib`
- `reports/manuscript/sprint39_manuscript_summary.json`
- `reports/manuscript/manuscript_quality_check.json`

## Sprint-39 Manuscript Quality Summary

- `section_count=17`
- `figure_count=9`
- `table_count=8`
- `equation_count=6`
- `algorithm_count=4`
- `citation_count=36`
- `missing_citation_count=0`
- `unverified_reference_count=2`
- `manual_verification_required_references=['K3', 'K24']`
- `prohibited_claims_detected=[]`
- `metrics_traceable=True`
- `academic_submission_ready=False`
- `manual_verification_required=True`
- `real_pilot_validation_required=True`

## Live Cloudflare Context Calibration Status

Status: completed

Real Cloudflare Security Analytics sampled telemetry from 19 June 2026 was processed in a namespaced read-only shadow-mode run without overwriting earlier Cloudflare outputs or retraining models.

The run parsed 100 sampled HTTP events, produced 142 graph nodes, 400 temporal edges, and 100 TGNN-style temporal memory rows. The raw graph-temporal layer produced 42 high/critical signals. Context calibration retained the raw scores for audit while adding session, path-family, static-asset, verified-bot, mitigation, and incomplete-sample context.

Allowed high/critical signals changed from 23 before calibration to 0 after calibration, while all 20 Cloudflare-mitigated probe events remain explicitly routed to priority review. This is a contextual triage change on one sampled telemetry set, not a measured false-positive reduction, detection accuracy claim, or production benchmark.

The workflow does not confirm attacks, compromise, or actor attribution; does not execute response actions; and does not replace SIEM/SOAR. Cloudflare sampled logs are not a complete request ledger, and abbreviated rows retain `unknown` mitigation status rather than inferred labels.

Generated/updated files:

- `src/anomaly/cloudflare_context_calibration.py`
- `src/anomaly/graph_temporal_anomaly.py`
- `src/run_cloudflare_security_analytics_text.py`
- `tests/test_cloudflare_context_calibration.py`
- `tests/test_cloudflare_security_analytics_text.py`
- `data/raw/cloudflare_security_analytics_20260619.txt`
- `data/graph/cloudflare_live_20260619/`
- `reports/cloudflare_live_20260619/`

A second abbreviated 100-row Cloudflare sample was processed under `cloudflare_live_20260619_2251`. Because the copied rows did not contain mitigation details, all actions remained `unknown`. Context calibration identified 60 static-asset-heavy page-load-like rows, 22 unresolved probe-like rows, and routed 19 elevated unresolved probe rows to priority review without inferring blocked/allowed status.

- `data/raw/cloudflare_security_analytics_20260619_2251.txt`
- `data/graph/cloudflare_live_20260619_2251/`
- `reports/cloudflare_live_20260619_2251/`

## Local Windows Firewall Telemetry Status

Status: completed and collecting blocked packet telemetry

Windows Defender Firewall blocked-packet logging is enabled for Domain, Private, and Public profiles with `LogBlocked=True`, `LogAllowed=False`, and a 32 MB maximum log size. Firewall rules were not changed.

The initial private export contains 1,091 Windows Firewall management events. The management pipeline produced 1,097 nodes, 4,364 temporal edges, and 1,091 TGNN-style memory rows. Public outputs use deterministic aliases for the local host, user SID, interface, and rule identifiers.

The first packet export contains 44 DROP records and produced 50 nodes, 176 temporal edges, and 44 TGNN-style memory rows. Initial scoring exposed a constant-feature normalization defect that assigned a non-zero anomaly baseline to a feature with no variation. After correction, raw and calibrated high/critical counts are both 0. Protocol-aware context identifies 42 routine SSDP multicast drops and 2 routine DHCP broadcast drops.

Temporal ablation shows an average TGNN/temporal contribution of 8.849 score points, one unique temporal-burst value, and no operationally useful high/critical separation on this short single-pattern sample. The current Windows packet sample therefore does not demonstrate meaningful TGNN benefit. Longer multi-window and mixed-pattern collection is required. This is an honest ablation result, not a detection-performance claim.

Generated files and outputs:

- `scripts/enable_windows_firewall_logging.ps1`
- `scripts/export_windows_firewall_events.ps1`
- `scripts/export_windows_firewall_packet_log.ps1`
- `src/dataset_adapters/windows_firewall_adapter.py`
- `src/anomaly/windows_firewall_context_calibration.py`
- `src/run_windows_firewall_local_pipeline.py`
- `tests/test_windows_firewall_local_pipeline.py`
- `reports/windows_firewall_local/`
- `data/graph/windows_firewall_local/`
- private raw exports under git-ignored `data/pilot/raw/private/`

Windows Firewall management events, packet drops, anomaly scores, and context adjustments do not confirm attacks, compromise, malicious intent, or actor attribution. No automated response action is executed.

## Selective Splunk Attack Data Graph-Temporal Benchmark Status

Status: completed

Ten official Splunk Attack Data XML logs were selectively extracted and verified with SHA-256 values. The expanded package covers discovery, PowerShell execution, RDP hijacking, WMI lateral movement, defense evasion, proxy/Tor execution, multi-host access, and malicious macro scenario telemetry without extracting the full 11.6 GB archive.

The pipeline parsed 49,042 XML events with zero parse warnings, produced 54,503 nodes and 266,294 process-aware/temporal edges across ten scenario graphs, and retained MITRE identifiers as scenario-level context while keeping individual event labels `unknown`.

Process-aware graph expansion adds Binary, Process, File, Domain, IP, User, Host, and Event nodes plus parent-child, process-access, file-create, DNS-query, network-destination, user-process, and process-host relationships.

Temporal ablation reports average temporal contributions ranging from 5.759 to 24.896 points across the larger scenarios. Temporal features materially change event scores, alert volume, and ordering; for example, the macro scenario falls from 3,599 static-only high/critical rows to 539 full graph-temporal rows. The scenario files do not provide event-level ground truth, so these changes demonstrate operational differentiation rather than improved detection accuracy.

Real-data compatibility fixes from the expanded run include mixed UTC/local timestamp parsing, multiline Windows Security XML reassembly, and hash-verified resume support. The multiline parser recovered 408 events that the earlier line-oriented parser would have skipped.

Generated files and outputs:

- `data/raw/splunk_attack_data/dataset_manifest.json`
- optional git-ignored `.log` files under `data/raw/splunk_attack_data/`
- `src/dataset_adapters/splunk_xml_event_adapter.py`
- `src/gnn/windows_process_graph.py`
- `src/anomaly/temporal_ablation.py`
- `src/run_splunk_attack_data_pipeline.py`
- `tests/test_splunk_attack_data_pipeline.py`
- `data/processed/splunk_attack_data/`
- `data/graph/splunk_attack_data/`
- `reports/splunk_attack_data/pipeline_summary.json`
- `reports/splunk_attack_data/analysis_summary.md`

Splunk Attack Data is realistic Attack Range laboratory telemetry, not natural production traffic. Scenario MITRE labels are not automatically assigned to every event. No production-readiness, confirmed compromise, actor attribution, full neural TGN/TGAT, or automated response claim is made.

## Explicit Entity-Aware Temporal Event Chain Status

Status: completed

The project now converts graph entity continuity into explicit directional `event -> event` links. Links require discriminating Process, File, Domain, User, IP, or Binary evidence, use a bounded temporal window, discount frequently repeated entities, and reject common-host-only proximity.

The real ten-scenario Splunk Attack Data run produced:

- total_events=49042
- total_temporal_event_links=52592
- total_linked_events=23646
- total_candidate_chains=577
- meaningful_behavior_transition_links=13111
- repeated_behavior_links=37917
- max_window_minutes=30

Generated files and outputs:

- `src/correlation/temporal_event_linker.py`
- `src/run_splunk_temporal_event_chains.py`
- `tests/test_temporal_event_linker.py`
- `reports/splunk_temporal_event_chains/`
- `data/graph/splunk_temporal_event_chains/`

The output includes `POSSIBLY_PRECEDES` event edges, shared entity evidence, time deltas, behavior transitions, candidate chain memberships, chain summaries, and analyst timelines. A real-data namespace collision between Windows numeric event IDs and graph event IDs was found and fixed by retaining `source_log_id` as the stable graph event identity.

These outputs demonstrate explicit temporal and entity continuity, not improved detection accuracy. They are candidate analyst-triage chains and do not confirm attacks, compromise, common actors, APT activity, or production readiness. Event-level ground truth remains unavailable for the selected Attack Range files.

## Web Demo Temporal Chain Integration Status

Status: completed

The portfolio web demo now exports and renders the real ten-scenario Splunk temporal-chain summary, scenario coverage, strongest multi-step event links, candidate chain summaries, and explicit `POSSIBLY_PRECEDES` evidence.

The primary visual language remains dark navy with cyan/blue neon. Controlled red neon is reserved for attack-related candidate-chain evidence and elevated SOC risk, preserving color as an operational signal rather than page-wide decoration.

Generated/updated web files and outputs:

- `src/run_web_demo_export.py`
- `web_demo/index.html`
- `web_demo/app.js`
- `web_demo/styles.css`
- `web_demo/README_WEB_DEMO.md`
- `web_demo/demo_data/splunk_temporal_chain_summary.json`
- `web_demo/demo_data/splunk_temporal_top_links.json`
- `web_demo/demo_data/splunk_temporal_top_chains.json`
- `tests/test_web_demo_export.py`

The web section remains read-only and does not present candidate chains as confirmed attacks, compromise evidence, actor attribution, APT detection, or production readiness.

The web demo navigation now uses focused URL views for Home, Telemetry, Anomaly, Chains, Alerts, Research, and Scope instead of stacking every section on one long page. Legacy hash links such as `index.html#chains` remain supported.

## Taxi Site Cloudflare JSON Shadow Analysis Status

Status: completed

Seven downloaded Cloudflare Firewall Events files were inspected. Their SHA-256 values were identical, so one unique 296-row export was processed and six duplicate copies were ignored. The namespaced read-only run produced 386 nodes, 1,184 graph edges, 1,184 temporal edges, and 296 TGNN-style memory rows without overwriting earlier Cloudflare outputs or training a model.

The export contains 153 blocked and 143 managed-challenge records. Heuristic path context identified 80 WordPress scans, 49 web scans, 40 sensitive-file probes, one XSS probe, and 126 other Cloudflare firewall events. Context calibration routed 16 records to priority-1 review and 133 to priority-2 review.

Entity-aware temporal linking connected 256 events through 634 explicit `POSSIBLY_PRECEDES` links and formed 21 candidate chains; the largest contains 19 events. Because every adapted record has the generic `connect` event type, these chains primarily represent repeated source-IP, destination-host, request-path, and time continuity rather than rich behavior-transition sequences.

Generated files and outputs:

- `src/run_cloudflare_json_shadow.py`
- `tests/test_cloudflare_json_shadow.py`
- `data/graph/cloudflare_taxi_20260620_21/`
- `reports/cloudflare_taxi_20260620_21/analysis_summary.json`
- `reports/cloudflare_taxi_20260620_21/analyst_report.md`
- `reports/cloudflare_taxi_20260620_21/temporal_event_links.csv`
- `reports/cloudflare_taxi_20260620_21/candidate_chain_summary.csv`

This is single-class Cloudflare-mitigated telemetry, not a balanced detection benchmark. Labels and candidate chains are defensive triage signals; they do not confirm compromise, successful origin access, malicious intent, actor attribution, APT activity, or production readiness.

## Sprint-40 Advertising Traffic Quality MVP Status

Status: completed

Sprint-40 adds a post-click advertising traffic quality decision-support layer. It correlates advertising click IDs, campaign IDs, source IPs, sessions, privacy-preserving device IDs, request paths, challenge outcomes, and observed conversions to produce explainable traffic-quality scores, temporal click links, candidate click sequences, and cautious routing recommendations.

The deterministic synthetic laboratory run produced:

- total_events=46
- observed_conversions=6
- high_or_critical_events=10
- temporal_click_links=126
- candidate_click_chains=3
- largest_candidate_chain=12
- automatic_blocking_performed=False
- confirmed_click_fraud=False
- model_training_performed=False

The current taxi-site Cloudflare firewall export was assessed separately and returned `partial_ad_context`. One advertising click marker and campaign identifier were recovered from the raw query string and retained only as a truncated SHA-256 click-ID hash in processed output. The export still lacks persistent `session_id`, `device_id`, verified `conversion`, and explicit `challenge_outcome`, so firewall telemetry alone is not treated as evidence of invalid advertising clicks or billing status.

Generated files and outputs:

- `src/ad_traffic/__init__.py`
- `src/ad_traffic/schema.py`
- `src/ad_traffic/traffic_quality.py`
- `src/run_sprint40_ad_traffic_quality.py`
- `tests/test_ad_traffic_quality.py`
- `docs/ad_traffic_quality_mvp.md`
- `data/raw/ad_traffic_lab_sample.csv`
- `reports/ad_traffic_quality_lab/`
- `web_demo/demo_data/ad_traffic_quality_summary.json`
- `web_demo/demo_data/ad_traffic_cloudflare_readiness.json`
- `web_demo/demo_data/ad_traffic_quality_events.json`
- `web_demo/demo_data/ad_traffic_candidate_chains.json`

The web demo now includes a focused `Ad Quality` view. Sprint-40 is a synthetic-data, post-click shadow-mode MVP. It cannot prevent an advertising platform from recording a click, guarantee billing prevention, reverse charges, confirm click fraud, or automatically block visitors, IP addresses, or campaigns. Real effectiveness requires privacy-reviewed instrumentation, verified conversions, false-positive analysis, and a controlled real pilot.

## Sprint-41 Local Live Graph-Temporal Pipeline Status

Status: completed

Sprint-41 adds the first continuously runnable local pipeline foundation without changing the existing batch pipelines. It watches append-only JSONL telemetry, stores byte checkpoints, waits for incomplete lines, suppresses duplicate events with deterministic identities, persists pending/processed state in SQLite, updates event/entity graph structures incrementally, creates bounded entity-aware temporal links, and maintains decayed entity memory.

The deterministic local laboratory run produced:

- events=18
- processed_events=18
- nodes=46
- graph_edges=99
- temporal_links=30
- entity_memories=28
- contextual_events=3
- elevated_context_events=3
- high_context_events=12
- ingestion_errors=0
- automatic_response=False
- confirmed_attack_detection=False

A localhost-only read-only API is available while watch mode runs:

- `GET http://127.0.0.1:8765/health`
- `GET http://127.0.0.1:8765/summary`
- `GET http://127.0.0.1:8765/events`
- `GET http://127.0.0.1:8765/links`

The event API omits raw IP, user, and entity values and rejects write requests. The portfolio web demo now includes a focused `Live` view that uses static snapshots when the API is unavailable and shows a connected state when the local API is running.

Generated files and outputs:

- `src/live_pipeline/__init__.py`
- `src/live_pipeline/store.py`
- `src/live_pipeline/file_ingest.py`
- `src/live_pipeline/engine.py`
- `src/live_pipeline/api.py`
- `src/run_sprint41_live_pipeline.py`
- `src/run_live_api.py`
- `tests/test_live_pipeline.py`
- `docs/live_pipeline_mvp.md`
- `data/live/live_lab_events.jsonl`
- local git-ignored `data/live/cyber_tgnn_live.db`
- `reports/live_pipeline/`
- `web_demo/demo_data/live_pipeline_summary.json`
- `web_demo/demo_data/live_pipeline_recent_events.json`
- `web_demo/demo_data/live_pipeline_recent_links.json`

Sprint-41 is a local shadow-mode streaming foundation, not production monitoring, confirmed attack detection, compromise evidence, actor attribution, APT detection, automated response, or SIEM/SOAR replacement. Live Cloudflare, Wazuh, Windows, or server integration still requires source-specific collectors and authorized local credentials.

## Sprint-42 Live Source Collector Status

Status: completed

Sprint-42 connects authorized Windows Firewall packet exports and Cloudflare Firewall Events JSON drop-folder files to the Sprint-41 persistent live queue. Collectors maintain independent source health, byte/file checkpoints, duplicate suppression, and cautious failure states without bypassing operating-system permissions or requiring external credentials.

The first combined real-data collection pass produced:

- windows_system_status=permission_denied
- windows_export_status=collected
- windows_export_events_enqueued=44
- cloudflare_drop_status=collected
- cloudflare_files_seen=1
- cloudflare_events_enqueued=296
- collector_errors=0
- newly_processed_events=340
- total_live_events=358
- total_live_nodes=984
- total_live_graph_edges=1756
- total_live_temporal_links=1081
- total_entity_memories=626
- automatic_response=False
- confirmed_attack_detection=False

The protected Windows system firewall file exists but denied direct access to the non-elevated process. Sprint-42 records this as collector health and safely uses the authorized git-ignored private export fallback; it does not bypass Windows ACLs. The Cloudflare collector consumes authorized JSON files from the git-ignored `data/live/inbox/cloudflare/` directory and deduplicates complete exports by SHA-256.

Generated files and outputs:

- `src/live_pipeline/collectors/__init__.py`
- `src/live_pipeline/collectors/windows_firewall.py`
- `src/live_pipeline/collectors/cloudflare_drop.py`
- `src/run_sprint42_live_collectors.py`
- `tests/test_live_collectors.py`
- `docs/live_collectors.md`
- git-ignored `data/live/inbox/cloudflare/`
- `reports/live_collectors/collector_summary.json`
- updated `reports/live_pipeline/`
- collector health in `web_demo/demo_data/live_pipeline_summary.json`

The web demo `Live` view now displays source collector health. Permission or source-availability failures are operational warnings, not attack indicators. Sprint-42 does not implement Cloudflare API/Logpush access, change firewall rules, use credentials, confirm attacks, execute automated response, claim production readiness, or replace SIEM/SOAR platforms.

## Sprint-43 Environment Isolation Status

Status: completed

Sprint-43 separates unrelated telemetry into explicit environment namespaces. Taxi-site Cloudflare events, local Windows Firewall events, and laboratory events may share one SQLite database for storage, but they no longer share graph nodes, temporal links, or entity memory solely because an IP, user, session, host, or other entity value happens to match.

The existing 358 events were migrated without discarding raw event records, marked pending, and deterministically reprocessed under the new environment-aware graph schema. The rebuilt live state produced:

- environments=3
- lab_environment_events=18
- local_windows_events=44
- taxi_site_events=296
- nodes=985
- graph_edges=1756
- temporal_links=1081
- entity_memories=627
- contextual_events=91
- elevated_context_events=19
- high_context_events=248
- automatic_response=False
- confirmed_attack_detection=False

The isolation audit produced:

- valid=True
- cross_environment_links=0
- graph_environment_mismatches=0
- unassigned_events=0
- cross_environment_node_ids=0
- lab_environment_temporal_links=30
- local_windows_temporal_links=196
- taxi_site_temporal_links=855

Generated files and outputs:

- `src/live_pipeline/environment_isolation.py`
- `src/run_sprint43_environment_isolation.py`
- `tests/test_environment_isolation.py`
- `docs/environment_isolation.md`
- `reports/environment_isolation/`
- `web_demo/demo_data/environment_isolation_summary.json`

Co-location in one database is a storage decision only and does not establish an operational relationship, common actor, attribution, or shared compromise between environments. Sprint-43 remains a local decision-support prototype; it does not confirm attacks, perform automated response, claim production readiness, detect APT activity, attribute actors, or replace SIEM/SOAR platforms.

## Sprint-44 Analyst Feedback and Evidence Review Status

Status: completed

Sprint-44 adds a local analyst feedback and evidence-review layer on top of the live graph-temporal pipeline. Analysts can open sanitized event evidence packages from the Live web demo, inspect temporal-link and memory context, and save local review labels for usefulness and false-positive analysis.

Generated files and outputs:

- `src/live_pipeline/analyst_feedback.py`
- `tests/test_analyst_feedback.py`
- `docs/analyst_feedback_loop.md`
- updated `src/live_pipeline/api.py`
- updated `src/run_web_demo_export.py`
- updated `web_demo/index.html`
- updated `web_demo/app.js`
- updated `web_demo/styles.css`
- `reports/analyst_feedback/feedback_events.jsonl`
- `reports/analyst_feedback/feedback_events.csv`
- `reports/analyst_feedback/feedback_summary.json`
- `web_demo/demo_data/analyst_feedback_summary.json`

Sprint-44 completion note:

Sprint-44 is completed because the project now supports sanitized event-level evidence review and local analyst feedback capture for the live graph-temporal pipeline without changing model outputs or executing response actions.

Sprint-44 caution note:

Analyst feedback labels are local review annotations only. They do not confirm attacks, change model outputs, retrain models, attribute actors, execute blocking, claim production readiness, or replace SIEM/SOAR workflows.

## Sprint-45 Full Project Review And Gap Analysis Status

Status: completed

Sprint-45 performs a full project technical review after the live pipeline, environment isolation, analyst feedback, and web-demo work. It documents current strengths, claim boundaries, missing validation, academic readiness gaps, productization gaps, and the next development priorities.

Generated files and outputs:

- `docs/sprint45_project_review_and_gap_analysis.md`
- `reports/project_review/sprint45_gap_analysis_summary.json`
- `reports/project_review/claim_readiness_matrix.csv`
- `reports/project_review/sprint45_priority_backlog.csv`
- `tests/test_project_review.py`

Sprint-45 completion note:

Sprint-45 is completed because the project now has a structured technical self-review, claim-readiness matrix, gap analysis, and prioritized backlog for moving from MVP/demo toward controlled pilot validation.

Sprint-45 caution note:

The review confirms that Cyber TGNN AI remains a defensive research MVP and analyst-support prototype. It does not confirm attacks, detect APT activity, attribute actors, prove production SOC readiness, replace SIEM/SOAR platforms, execute automated response, or guarantee advertising billing prevention.

## Sprint-46 Feedback-Driven Evaluation And False-Positive Analysis Status

Status: completed

Sprint-46 evaluates local analyst feedback from the Sprint-44 evidence-review layer. It joins feedback labels with live event triage scores, summarizes usefulness and false-positive signals, and exports cautious tuning recommendations without retraining models or changing outputs.

Current runner summary:

- feedback_count=0
- false_positive_rate=0.0
- useful_signal_rate=0.0
- needs_more_evidence_rate=0.0
- model_training_performed=False
- response_action_performed=False
- confirmed_attack_claim=False

Generated files and outputs:

- `src/live_pipeline/feedback_evaluation.py`
- `src/run_sprint46_feedback_evaluation.py`
- `tests/test_feedback_evaluation.py`
- `docs/sprint46_feedback_driven_evaluation.md`
- `reports/feedback_evaluation/feedback_evaluation_summary.json`
- `reports/feedback_evaluation/reviewed_event_feedback.csv`
- `reports/feedback_evaluation/feedback_tuning_recommendations.csv`
- `reports/feedback_evaluation/sprint46_runner_summary.json`

Sprint-46 completion note:

Sprint-46 is completed because the project now converts analyst feedback records into usefulness, false-positive, evidence-gap, and tuning recommendation reports for the live graph-temporal decision-support workflow.

Sprint-46 caution note:

The current real project feedback count is zero, so Sprint-46 correctly recommends collecting analyst feedback before changing thresholds. Feedback evaluation does not confirm attacks, retrain models, execute response actions, attribute actors, or prove production readiness.

## Sprint-47 Feedback Readiness Dashboard Status

Status: completed

Sprint-47 adds a human-in-the-loop feedback readiness gate on top of Sprint-46. It converts the feedback evaluation summary into a clear tuning-readiness status and exports that status into the Live web demo so the project can show whether analyst feedback is sufficient before any threshold discussion.

Current runner summary:

- feedback_count=0
- readiness_status=needs_feedback
- tuning_allowed_automatically=False
- model_training_performed=False
- response_action_performed=False
- confirmed_attack_claim=False

Generated files and outputs:

- `src/live_pipeline/feedback_readiness.py`
- `src/run_sprint47_feedback_readiness.py`
- `tests/test_feedback_readiness.py`
- `docs/sprint47_feedback_readiness.md`
- updated `src/run_web_demo_export.py`
- updated `web_demo/index.html`
- updated `web_demo/app.js`
- updated `web_demo/styles.css`
- `reports/feedback_evaluation/feedback_readiness_summary.json`
- `web_demo/demo_data/feedback_evaluation_summary.json`
- `web_demo/demo_data/feedback_readiness_summary.json`

Sprint-47 completion note:

Sprint-47 is completed because the project now exposes feedback-driven tuning readiness as a cautious human-review gate in both reports and the web demo, showing when more analyst feedback is required before threshold tuning is discussed.

Sprint-47 caution note:

Feedback readiness does not tune thresholds automatically, retrain models, change model outputs, confirm attacks, attribute actors, execute response actions, prove production readiness, or replace SIEM/SOAR workflows.

## Sprint-48 GitHub Reviewer Release Package Status

Status: completed

Sprint-48 prepares Cyber TGNN AI for private GitHub review and future public-release cleanup. It adds reviewer-facing documentation, a one-page summary, release-readiness reports, a reviewer navigation map, and tests that preserve the project boundary between private review readiness and public release readiness.

Current runner summary:

- private_review_ready=True
- public_release_ready=False
- validation_result=334 passed
- automated_response_claim=False
- confirmed_attack_claim=False
- production_readiness_claim=False

Generated files and outputs:

- `docs/sprint48_github_reviewer_release.md`
- `docs/reviewer_one_page_summary.md`
- `reports/release_review/sprint48_reviewer_release_summary.json`
- `reports/release_review/public_release_checklist.csv`
- `reports/release_review/reviewer_navigation_map.csv`
- `tests/test_sprint48_reviewer_release.py`
- updated `README.md`
- updated `src/run_web_demo_export.py`
- updated web demo status expectations

Sprint-48 completion note:

Sprint-48 is completed because the repository now has a private-review-ready GitHub presentation package with clear reviewer entry points, release-readiness boundaries, public-release blockers, and preserved defensive non-claim language.

Sprint-48 caution note:

Sprint-48 does not make the project public-release ready by itself. Public release still requires a final artifact audit, human review of included telemetry-derived outputs, and confirmation that no sensitive raw data, credentials, private mappings, or over-strong claims are present.

## Sprint-49 Scope Tightening and Real-Data Evidence Boundaries Status

Status: completed

Sprint-49 responds to external review feedback by tightening the project scope around graph-temporal cybersecurity triage, documenting evidence boundaries by data source, and separating optional side-cases from the core claim.

Current runner summary:

- core_focus=graph-temporal cybersecurity triage and detection support
- core_claim=graph-temporal analyst-support MVP, not validated production detector
- ad_traffic_position=optional_side_case
- cicids2017_flow_only_position=benchmark_plumbing_not_main_evidence
- real_pilot_validation_status=not_completed
- production_detector_claim=False

Generated files and outputs:

- `docs/sprint49_scope_tightening.md`
- `docs/real_data_validation_boundaries.md`
- `reports/scope_tightening/sprint49_scope_tightening_summary.json`
- `reports/scope_tightening/data_source_evidence_matrix.csv`
- `reports/scope_tightening/claim_boundary_matrix.csv`
- `tests/test_scope_tightening.py`
- updated `README.md`
- updated `PROJECT_STATUS.md`
- updated `src/run_web_demo_export.py`
- updated web demo status expectations

Sprint-49 completion note:

Sprint-49 is completed because the project now explicitly narrows its main identity to graph-temporal cybersecurity analyst support, documents real-data and pseudo-metadata evidence boundaries, and marks advertising traffic quality as an optional side-case rather than the core research claim.

Sprint-49 caution note:

CICIDS2017 flow-feature-only outputs that use deterministic pseudo metadata remain benchmark plumbing artifacts. They do not prove real network topology, real chronology, confirmed compromise, actor attribution, APT detection, SIEM/SOAR replacement, production readiness, or validated real-world detection performance.

## Validation Result

Command:

```bash
python -m pytest
```

Result:

```text
334 passed
```

## Sprint 50A Scientific ML/TGNN Audit

Status: completed as a read-only audit. No model corrections, new benchmark training, or changes to existing experiment results were made. The development milestone remains Sprint 49; the Sprint 51 remediation plan has not been implemented.

The review identified target-derived Sprint 27 evaluation scores, incorrect temporal delta inputs, disconnected memory-module gradients in specific optimized training paths, and a checkpoint selection mismatch. Sprint 27 metrics must not be cited as learned performance. The local CICIDS2017 pseudo-temporal representation does not establish performance on real chronology.

See the [audit and follow-up plan](docs/sprint50/scientific_ml_audit.md) and [isolated test evidence](reports/sprint50/pytest_summary.json). The audit run recorded 338 passed and 47 warnings; the 334-pass result above records Sprint 49.

## Technical Note

Sprint-1 uses an event-centered graph schema. Future sprints may add direct entity-to-entity edges such as user→host and src_ip→dst_ip for GNN/TGNN modeling.
