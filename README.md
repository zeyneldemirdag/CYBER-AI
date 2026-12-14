# Cyber TGNN AI

Cyber TGNN AI is a defensive cybersecurity research MVP for graph-temporal log analysis, dataset adaptation, temporal event linking, TGNN-style memory features, SOC-style triage outputs, and cautious analyst decision support.

The project is designed as a **read-only research/demo system**. It does not confirm attacks, attribute actors, execute automated response, replace SIEM/SOAR platforms, or claim production readiness.

## Current status

- Sprint 49 validation record: `334 passed`. The later isolated [Sprint 50A validation report](reports/sprint50/pytest_summary.json) records `338 passed`.
- Completed development track: Sprint-1 through Sprint-49
- [Sprint 50A scientific audit](docs/sprint50/scientific_ml_audit.md) is complete as a read-only review. Model corrections are planned, not implemented.
- Repository mode: defensive research MVP and portfolio/demo package
- Live operation mode: local shadow-mode ingestion and read-only localhost API
- Human-in-the-loop layer: analyst review, feedback capture, false-positive/usefulness evaluation, and tuning-readiness gating

The audit found that Sprint 27 evaluation scores were computed from the target labels. Do not treat them as learned-model performance. Separate historical training runs are documented with their data and protocol limitations.

A clean GitHub checkout does not include the local Cloudflare captures, downloaded Splunk telemetry, or live demo snapshots. Integration tests that require those inputs are not expected to pass without them. The small synthetic Nginx and Linux authentication fixtures are included.

## What the project does

- Normalizes CSV/JSON/TXT-style cybersecurity telemetry into a standard event schema.
- Builds event-centered and entity-expanded graph tables.
- Creates temporal edge windows and explicit event-to-event continuity chains.
- Exports GNN-ready and temporal-memory feature datasets.
- Compares classical, graph-enriched, static graph, and TGNN-style MVP baselines.
- Produces cautious SOC-style alert, anomaly, MITRE-mapping, recommendation, and dashboard artifacts.
- Supports local analyst feedback and feedback-readiness review before any threshold tuning.

## Core focus and evidence boundaries

The core project focus is **graph-temporal cybersecurity triage and detection support**: turning exported logs into relationship-aware, time-aware, analyst-reviewable evidence. The strongest current claim is that the repository provides a tested graph-temporal analyst-support MVP, not a validated production detector.

The advertising traffic-quality view is an optional side-case that reuses graph-temporal review signals for post-click telemetry. It is not the core cybersecurity detection claim and does not claim billing prevention or confirmed click fraud.

| Source family | Evidence role | Boundary |
| --- | --- | --- |
| Splunk Attack Data scenarios | Controlled labeled scenario evidence for event-chain construction and reviewer-visible temporal links. | Scenario labels are not real incident attribution. |
| Cloudflare firewall exports | Real blocked-edge telemetry for anomaly and triage visualization. | Single-class/blocked telemetry cannot prove balanced detection performance or confirmed attacks. |
| Windows Firewall and local live logs | Local real telemetry for pipeline/live ingestion checks. | No ground truth labels or production SOC validation. |
| CICIDS2017 flow-feature-only archive | Benchmark plumbing and scale testing through adapters, graphs, and temporal edges. | Deterministic pseudo metadata is not real topology, real chronology, attribution, or production evidence. |
| Synthetic samples and pilot packs | Reproducible demo and regression-test fixtures. | Not real-world detection validation. |

## What the project does not claim

- No confirmed attack attribution.
- No confirmed compromise.
- No APT detection claim.
- No actor attribution.
- No automated blocking or response execution.
- No SIEM/SOAR replacement claim.
- No production SOC readiness claim.
- No full neural TGN/TGAT production implementation claim.

## Architecture overview

```text
Raw telemetry exports
  -> dataset adapters
  -> preprocessing
  -> graph construction
  -> temporal edges and temporal memory
  -> anomaly / triage / model comparison reports
  -> SOC-style outputs and web demo
  -> analyst feedback and readiness review
```

Core folders:

- `src/`: pipeline, adapters, graph/temporal logic, ML/TGNN-style modules, SOC enrichment, live pipeline, release tooling.
- `tests/`: validation suite for adapters, graph logic, temporal memory, SOC outputs, web demo, live pipeline, and writing/release artifacts.
- `docs/`: architecture, safety, benchmark, pilot, handoff, literature, and sprint documentation.
- `web_demo/`: static portfolio demo with cautious SOC-style visualizations.
- `dashboard/`: read-only Streamlit dashboard helpers.
- `data/`: synthetic/sample and selected generated demo artifacts. Large/private raw datasets are ignored.
- `reports/`: review-oriented reports and demo outputs that are safe to share.

## Quickstart

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the validation suite:

```bash
python -m pytest
```

Run the static web demo export:

```bash
python src/run_web_demo_export.py
```

Open the portfolio demo:

```text
web_demo/index.html
```

Or serve locally from `web_demo/`:

```bash
python -m http.server 8080
```

Then open:

```text
http://localhost:8080/index.html
```

## Demo views

- `Home`: project overview and metrics.
- `Telemetry`: Cloudflare-style and lab telemetry summaries.
- `Anomaly`: graph-temporal anomaly intelligence.
- `Chains`: explicit temporal event-chain evidence.
- `Ad Quality`: optional post-click advertising traffic-quality side-case; not the core cybersecurity detection claim.
- `Live`: local graph-temporal pipeline snapshot, environment isolation, analyst review, and feedback-readiness gate.
- `Alerts`: SOC-style alert outputs with cautious explanation language.
- `Research`: architecture, literature, and writing package context.
- `Scope`: safety boundaries and non-claims.

## Data and safety policy

This repository is prepared to avoid committing large/private telemetry by default. The `.gitignore` excludes local archives, large CICIDS2017 CSV files, live database files, raw private Cloudflare/taxi telemetry, local inbox folders, and private mappings.

Use synthetic/sample data for public demonstrations. Real pilot exports should remain local unless they have been explicitly anonymized and reviewed.

See:

- `docs/artifact_policy.md`
- `docs/pilot_data_privacy_and_anonymization.md`
- `docs/github_release_readiness.md`
- `docs/reviewer_one_page_summary.md`

## Detailed sprint history

## Sprint-1 scope

This MVP includes only:

- CSV log cleaning
- Stable node and edge table generation
- Event-centered graph schema creation
- Five-minute temporal edge windows
- Lightweight validation tests

It does not include deep learning, TGNN training, MITRE mapping, dashboards, or real-time SOC features yet.

## Sprint-2 dataset adapters

Sprint-2 adds a dataset adapter layer that converts different raw cybersecurity datasets into the standard Cyber TGNN AI event schema:

```text
timestamp
src_ip
dst_ip
user
host
event_type
action
label
attack_type
```

Dataset adapters make real dataset onboarding safer by normalizing source-specific column names and defaults before the Sprint-1 preprocessing, graph, and temporal steps run.

Supported adapters:

- `sample`: keeps the existing `data/raw/sample_logs.csv` format compatible with Sprint-1.
- `cicids`: maps CICIDS-style flow records into the standard event schema.

Run the sample adapter:

```bash
python src/adapt_dataset.py --adapter sample --input data/raw/sample_logs.csv --output data/raw/adapted_sample_logs.csv
```

Run the CICIDS adapter:

```bash
python src/adapt_dataset.py --adapter cicids --input data/raw/cicids_sample.csv --output data/raw/adapted_cicids_logs.csv
```

After adaptation, the adapted CSV can be passed into the Sprint-1 pipeline:

```bash
python src/preprocessing.py --input data/raw/adapted_cicids_logs.csv --output data/processed/clean_logs.csv
python src/graph_builder.py --input data/processed/clean_logs.csv --outdir data/graph
python src/temporal_builder.py --input data/graph/edge_table.csv --output data/graph/temporal_edges.csv --window-minutes 5
```

The CICIDS adapter supports flexible source columns such as `Timestamp`, `timestamp`, `Source IP`, `Src IP`, `src_ip`, `Destination IP`, `Dst IP`, `dst_ip`, `Label`, and `label`. Benign labels become `normal` / `none`; all other labels become `attack` with a normalized `attack_type`.

### CICIDS end-to-end sample pipeline

Sprint-2B includes a small CICIDS-style sample dataset and a runner that validates the full path from raw CICIDS-style records through the existing Sprint-1 pipeline.

Run:

```bash
python src/run_cicids_pipeline.py
```

Expected output files:

- `data/raw/adapted_cicids_logs.csv`
- `data/processed/cicids_clean_logs.csv`
- `data/graph/cicids/node_table.csv`
- `data/graph/cicids/edge_table.csv`
- `data/graph/cicids/temporal_edges.csv`

The CICIDS graph outputs are written under `data/graph/cicids/` so the Sprint-1 graph outputs in `data/graph/` remain intact.

## Sprint-3 graph entity expansion and visualization

Sprint-3 keeps the event-centered graph as the default behavior. The original graph pattern remains:

```text
src_ip -> event
user -> event
event -> host
event -> dst_ip
```

Optional entity-to-entity edges can be added for future GNN/TGNN modeling experiments. These direct edges make relationships such as user-to-host and source-IP-to-destination-IP easier to inspect before any machine learning is introduced.

Optional Sprint-3 entity edge types:

- `user_to_host`
- `src_ip_to_dst_ip`
- `user_to_dst_ip`
- `host_to_dst_ip`

Build an entity-expanded graph:

```bash
python src/graph_builder.py --input data/processed/clean_logs.csv --outdir data/graph/entity_expanded --include-entity-edges
```

Create a graph summary:

```bash
python src/graph_summary.py --nodes data/graph/entity_expanded/node_table.csv --edges data/graph/entity_expanded/edge_table.csv --output data/graph/entity_expanded/graph_summary.json
```

Create a lightweight PNG visualization:

```bash
python src/visualize_graph.py --nodes data/graph/entity_expanded/node_table.csv --edges data/graph/entity_expanded/edge_table.csv --output reports/sample_entity_expanded_graph.png --max-edges 80
```

Run the full Sprint-3 graph expansion flow for both sample logs and CICIDS logs:

```bash
python src/run_sprint3_graph_expansion.py
```

Sprint-3 expanded graph outputs are written to separate folders:

- `data/graph/entity_expanded/`
- `data/graph/cicids_entity_expanded/`
- `reports/sample_entity_expanded_graph.png`
- `reports/cicids_entity_expanded_graph.png`

## Sprint-4 classical baseline ML models

Sprint-4 adds classical baseline machine learning models before any GNN/TGNN work. These baselines provide a simple reference point for binary attack detection using safe tabular log features and graph aggregation features.

Binary classification target:

- `normal`
- `attack`

The evaluator uses a temporal split by default:

- First 70% of timestamp-sorted rows for training
- Last 30% of timestamp-sorted rows for testing

If the tiny test split contains only one class, the evaluator falls back to a stratified split and records that choice in `split_metadata.json`.

Run a single CICIDS baseline evaluation:

```bash
python src/ml/evaluate_baseline.py --clean-logs data/processed/cicids_clean_logs.csv --edges data/graph/cicids_entity_expanded/edge_table.csv --output-dir reports/baseline_cicids
```

Run all Sprint-4 baseline evaluations:

```bash
python src/run_sprint4_baseline.py
```

Expected outputs:

- `reports/baseline_sample/metrics.json`
- `reports/baseline_sample/predictions.csv`
- `reports/baseline_cicids/metrics.json`
- `reports/baseline_cicids/predictions.csv`
- `reports/baseline_sample/confusion_matrix_logistic_regression.png`
- `reports/baseline_sample/confusion_matrix_random_forest.png`
- `reports/baseline_cicids/confusion_matrix_logistic_regression.png`
- `reports/baseline_cicids/confusion_matrix_random_forest.png`

## Sprint-5 graph feature enrichment and baseline comparison

Sprint-5 adds richer graph-derived and temporal sequence features before any GNN/TGNN model is introduced. The goal is to compare basic tabular baseline features against graph-enriched baseline features and see whether graph context improves classical ML attack detection.

Feature modes:

- `basic`: Sprint-4 safe tabular features plus basic edge aggregation.
- `graph_enriched`: basic features plus entity interaction counts, temporal window activity, node role counts, and suspicious prior-event sequence patterns.

Suspicious sequence pattern features include prior failed logins by user/source IP, successful login after recent failures, and lateral connection after recent login. These features are calculated from prior events only.

Run a graph-enriched CICIDS baseline evaluation:

```bash
python src/ml/evaluate_baseline.py --clean-logs data/processed/cicids_clean_logs.csv --edges data/graph/cicids_entity_expanded/edge_table.csv --temporal-edges data/graph/cicids_entity_expanded/temporal_edges.csv --output-dir reports/baseline_cicids_graph_enriched --feature-mode graph_enriched
```

Run all Sprint-5 graph-enriched evaluations and comparisons:

```bash
python src/run_sprint5_graph_feature_comparison.py
```

Expected outputs:

- `reports/baseline_sample_graph_enriched/`
- `reports/baseline_cicids_graph_enriched/`
- `reports/baseline_sample_comparison.json`
- `reports/baseline_sample_comparison.csv`
- `reports/baseline_cicids_comparison.json`
- `reports/baseline_cicids_comparison.csv`

## Sprint-6 GNN-ready graph export

Sprint-6 does not train a GNN or TGNN. It only exports deterministic graph files that future static GNN models can consume.

Exported files:

- `node_mapping.json`
- `edge_index.csv`
- `node_features.csv`
- `edge_features.csv`
- `labels.csv`
- `graph_metadata.json`

Export the sample entity-expanded graph:

```bash
python src/gnn/graph_exporter.py --nodes data/graph/entity_expanded/node_table.csv --edges data/graph/entity_expanded/edge_table.csv --temporal-edges data/graph/entity_expanded/temporal_edges.csv --output-dir data/gnn/sample --graph-name sample
```

Validate the export:

```bash
python src/gnn/validate_gnn_export.py --input-dir data/gnn/sample
```

Run all Sprint-6 exports and validation:

```bash
python src/run_sprint6_gnn_export.py
```

Expected outputs:

- `data/gnn/sample/`
- `data/gnn/cicids/`

## Sprint-7 static graph learning prototype

Sprint-7 is not TGNN, and it is not a neural GNN yet. It uses the Sprint-6 GNN-ready exports to build event-level static graph feature datasets and train lightweight scikit-learn baselines.

The prototype aggregates graph structure around each `source_log_id`, including edge counts, encoded edge types, node degree exposure, node type exposure, and static window exposure. It compares these static graph baselines against the Sprint-5 graph-enriched classical baselines and prepares the project for future GraphSAGE/GCN work.

Evaluate a static graph baseline:

```bash
python src/gnn/evaluate_static_graph.py --gnn-dir data/gnn/cicids --output-dir reports/static_graph_cicids
```

Run all Sprint-7 static graph evaluations and comparisons:

```bash
python src/run_sprint7_static_graph.py
```

Expected outputs:

- `reports/static_graph_sample/`
- `reports/static_graph_cicids/`
- `reports/static_graph_sample_comparison.json`
- `reports/static_graph_sample_comparison.csv`
- `reports/static_graph_cicids_comparison.json`
- `reports/static_graph_cicids_comparison.csv`

## Sprint-8A neural GNN readiness

Sprint-8A does not train a full GNN or TGNN. PyTorch and PyTorch Geometric are optional, and the project remains usable without them.

This sprint adds dependency checks, NumPy loading for GNN-ready exports, optional conversion into PyTorch Geometric `Data`, and guarded GCN/GraphSAGE model construction only when optional dependencies are available.

Check optional dependency status:

```bash
python src/gnn/dependency_check.py
```

Run optional neural GNN readiness for CICIDS:

```bash
python src/gnn/run_optional_neural_gnn.py --gnn-dir data/gnn/cicids --output-dir reports/neural_gnn_cicids
```

Run all Sprint-8A readiness checks:

```bash
python src/run_sprint8a_gnn_readiness.py
```

Expected outputs:

- `reports/neural_gnn_sample/dependency_status.json`
- `reports/neural_gnn_cicids/dependency_status.json`
- `reports/neural_gnn_sample/skipped_neural_gnn.json` or `reports/neural_gnn_sample/model_config.json`
- `reports/neural_gnn_cicids/skipped_neural_gnn.json` or `reports/neural_gnn_cicids/model_config.json`

## Sprint-8B standardized SOC prediction outputs

Sprint-8B converts model prediction reports into SOC-friendly alert outputs. It adds risk score, confidence score, risk level, reason features, and a cautious human-readable explanation.

This sprint does not perform MITRE ATT&CK mapping and does not perform automatic defense actions.

Run SOC output generation:

```bash
python src/run_sprint8b_prediction_outputs.py
```

Expected outputs:

- `reports/soc_outputs/baseline_sample_graph_enriched/prediction_output.json`
- `reports/soc_outputs/baseline_sample_graph_enriched/prediction_output.csv`
- `reports/soc_outputs/baseline_sample_graph_enriched/prediction_summary.json`
- `reports/soc_outputs/baseline_cicids_graph_enriched/`
- `reports/soc_outputs/static_graph_sample/`
- `reports/soc_outputs/static_graph_cicids/`

## Sprint-9 MITRE ATT&CK mapping and defensive recommendations

Sprint-9 maps SOC-style prediction outputs to possible MITRE ATT&CK techniques using a small rule-based defensive subset. It generates defensive recommendations, investigation steps, containment suggestions, and evidence collection suggestions.

This sprint does not confirm attacks, execute automated response actions, or provide offensive guidance.

Run enrichment for one SOC output:

```bash
python src/soc/soc_enrichment.py --input reports/soc_outputs/static_graph_cicids/prediction_output.json --output-dir reports/soc_outputs/static_graph_cicids_mitre --model-source static_graph_cicids
```

Run all Sprint-9 MITRE/recommendation enrichments:

```bash
python src/run_sprint9_mitre_recommendations.py
```

Expected outputs:

- `reports/soc_outputs/static_graph_cicids_mitre/mitre_enriched_alerts.json`
- `reports/soc_outputs/static_graph_cicids_mitre/mitre_enriched_alerts.csv`
- `reports/soc_outputs/static_graph_cicids_mitre/recommendation_output.json`
- `reports/soc_outputs/static_graph_cicids_mitre/recommendation_output.csv`
- `reports/soc_outputs/static_graph_cicids_mitre/mitre_summary.json`

## Sprint-10 SOC output quality improvement

Sprint-10 improves attack type and event signal propagation into SOC alerts, enriches reason features and human-readable explanations, improves MITRE mapping inputs, and adds quality reports to measure alert enrichment coverage.

This sprint does not confirm attacks and does not perform automated response.

Run SOC quality improvement:

```bash
python src/run_sprint10_soc_quality.py
```

Expected outputs:

- `reports/soc_outputs/baseline_sample_graph_enriched_quality.json`
- `reports/soc_outputs/baseline_cicids_graph_enriched_quality.json`
- `reports/soc_outputs/static_graph_sample_quality.json`
- `reports/soc_outputs/static_graph_cicids_quality.json`

## Sprint-11 lightweight SOC dashboard

Sprint-11 adds a read-only Streamlit dashboard for visualizing SOC alerts, risk scores, MITRE mappings, defensive recommendations, quality reports, and graph images.

The dashboard does not confirm attacks, execute automated response, or train models.

Create the static dashboard bundle:

```bash
python src/run_sprint11_dashboard_export.py
```

Run the dashboard:

```bash
streamlit run dashboard/streamlit_app.py
```

Expected outputs:

- `reports/dashboard_bundle/dashboard_summary.json`
- `reports/dashboard_bundle/available_sources.json`
- `reports/dashboard_bundle/top_alerts.csv`
- `reports/dashboard_bundle/high_risk_alerts.csv`
- `reports/dashboard_bundle/mitre_technique_summary.csv`
- `reports/dashboard_bundle/quality_summary.csv`

## Sprint-12 final demo package and project report export

Sprint-12 generates final documentation and a demo package for project review and submission. It does not modify model behavior and does not retrain models. It collects available metrics, dashboard summaries, SOC quality reports, and sprint summaries.

Run:

```bash
python src/run_sprint12_final_package.py
```

Expected outputs:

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

## Project structure

```text
CYBER-AI/
├── data/
│   ├── raw/
│   ├── processed/
│   └── graph/
├── notebooks/
├── src/
│   ├── preprocessing.py
│   ├── graph_builder.py
│   ├── temporal_builder.py
│   └── utils.py
├── tests/
├── requirements.txt
└── README.md
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Input data

Sample logs are available at:

```text
data/raw/sample_logs.csv
```

The sample file includes normal logins, failed logins, successful login after multiple failures, connection events, and a simple attack chain:

```text
failed_login -> failed_login -> login -> lateral_connection
```

## Run preprocessing

```bash
python src/preprocessing.py --input data/raw/sample_logs.csv --output data/processed/clean_logs.csv
```

This creates:

```text
data/processed/clean_logs.csv
```

The preprocessing step parses timestamps, sorts logs, fills missing users and hosts, normalizes event fields, removes exact duplicates, and adds `source_log_id`.

## Build graph tables

```bash
python src/graph_builder.py --input data/processed/clean_logs.csv --outdir data/graph
```

This creates:

```text
data/graph/node_table.csv
data/graph/edge_table.csv
```

Node types:

- `IP`
- `User`
- `Host`
- `Event`

Stable node ID prefixes:

- `ip:<value>`
- `user:<value>`
- `host:<value>`
- `event:<source_log_id>`

Edge types:

- `failed_login`
- `login`
- `connect`
- `lateral_connection`
- `unknown_event`

Each log row is represented as an event-centered graph pattern that links source IP, user, host, destination IP, and event nodes.

## Build temporal edges

```bash
python src/temporal_builder.py --input data/graph/edge_table.csv --output data/graph/temporal_edges.csv --window-minutes 5
```

This creates:

```text
data/graph/temporal_edges.csv
```

Each edge receives a `window_id` based on five-minute windows from the earliest edge timestamp.

## Run validation

```bash
pytest
```

Validation checks that:

- `clean_logs.csv` exists
- `node_table.csv` exists
- `edge_table.csv` exists
- `temporal_edges.csv` exists
- `edge_table.csv` has no missing `source` or `target`
- timestamps are sorted in `clean_logs.csv`
- every temporal edge has a `window_id`
- at least one attack chain example exists

## Expected output files

```text
data/processed/clean_logs.csv
data/graph/node_table.csv
data/graph/edge_table.csv
data/graph/temporal_edges.csv
```

## Portfolio Web Demo

The project includes a polished static portfolio/demo website under `web_demo/`. It presents the Cyber TGNN AI MVP, pipeline architecture, generated SOC-style alerts, possible MITRE mappings, graph images, dashboard command, final documentation links, safety scope, and future work.

The web demo is read-only. It uses existing generated outputs and does not modify model behavior, retrain models, execute response actions, or replace the Streamlit SOC dashboard.

Generate demo data:

```bash
python src/run_web_demo_export.py
```

Run the static demo locally:

```bash
cd web_demo
python -m http.server 8080
```

Then open:

```text
http://localhost:8080
```

Expected web demo outputs:

```text
web_demo/index.html
web_demo/styles.css
web_demo/app.js
web_demo/README_WEB_DEMO.md
web_demo/demo_data/project_summary.json
web_demo/demo_data/demo_manifest.json
web_demo/demo_data/top_alerts.json
web_demo/demo_data/high_risk_alerts.json
web_demo/demo_data/mitre_technique_summary.json
web_demo/demo_data/quality_summary.json
web_demo/demo_data/recommendations.json
web_demo/demo_data/graph_images.json
web_demo/demo_data/images/
```

## Cloudflare Firewall Events Pipeline

The project can adapt Cloudflare Firewall Events JSON exports into the standard Cyber TGNN AI event schema and run them through the existing preprocessing, graph, and temporal-edge pipeline.

The Cloudflare flow is defensive and read-only. It analyzes existing firewall event exports only; it does not run scans, confirm attacks, execute response actions, or retrain models.

Run the Cloudflare pipeline:

```bash
python src/run_cloudflare_pipeline.py
```

Expected outputs:

```text
data/raw/cloudflare_firewall_events.json
data/raw/adapted_cloudflare_logs.csv
data/processed/cloudflare_clean_logs.csv
data/graph/cloudflare/node_table.csv
data/graph/cloudflare/edge_table.csv
data/graph/cloudflare/temporal_edges.csv
```

Adapter mapping summary:

- `datetime` -> `timestamp`
- `clientIP` -> `src_ip`
- `clientRequestHTTPHost` -> `dst_ip` and `host`
- `user` -> `unknown_user`
- `event_type` -> `connect`
- `action` -> normalized Cloudflare action such as `block`
- blocking/challenge actions -> `label=attack`
- allow/log-style actions -> `label=normal`

## Sprint-13 TGNN Prototype

Sprint-13 adds a lightweight temporal graph neural network style prototype. It uses temporal edge streams to maintain node memory over time, builds event-level temporal graph embeddings, and evaluates simple classifiers on those TGNN memory features.

This is an MVP TGNN prototype, not a full TGN/TGAT production model. It does not require PyTorch or PyTorch Geometric, does not retrain previous models, does not execute response actions, and keeps the project defensive and reproducible.

Run the TGNN prototype:

```bash
python src/run_sprint13_tgnn_prototype.py
```

Expected outputs:

```text
reports/tgnn_sample/
reports/tgnn_cicids/
reports/tgnn_cloudflare/
```

Cloudflare TGNN evaluation may be skipped when the available Cloudflare export contains only one class, such as only blocked firewall events.

## Cloudflare TGNN-style Temporal Triage

The Cloudflare TGNN-style temporal triage flow uses real Cloudflare blocked firewall events and the existing temporal graph memory pipeline to produce deterministic triage/risk outputs.

This flow does not train a binary classifier because the current Cloudflare export is single-class blocked-event telemetry. It does not confirm attacks, does not execute response actions, and does not claim full neural TGN/TGAT training.

Run:

```bash
python src/run_cloudflare_tgnn_triage.py
```

Expected outputs:

```text
reports/tgnn_cloudflare/tgnn_memory_features.csv
reports/tgnn_cloudflare/cloudflare_tgnn_triage_output.csv
reports/tgnn_cloudflare/cloudflare_tgnn_triage_output.json
reports/tgnn_cloudflare/cloudflare_tgnn_summary.json
reports/tgnn_cloudflare/top_risky_sources.csv
reports/tgnn_cloudflare/top_risky_paths.csv
reports/tgnn_cloudflare/temporal_bursts.csv
```

Risk scores are deterministic triage scores from repeated source activity, repeated path probing, attack type signals, temporal burst density, edge count, TGNN-style memory intensity, and sensitive path indicators.

## Sprint-15 -- Cloudflare TGNN Triage Web Demo Integration

Sprint-15 exports Cloudflare TGNN-style temporal triage results into the portfolio web demo. The demo now includes a real firewall telemetry section with summary metrics, risk distribution, top risky sources, top risky paths, temporal bursts, and example triage alerts.

The section uses cautious defensive language. It does not claim confirmed attacks, production readiness, full neural TGN/TGAT training, or balanced ML benchmark results.

Run:

```bash
python src/run_web_demo_export.py
```

Expected outputs:

```text
web_demo/demo_data/cloudflare_tgnn_summary.json
web_demo/demo_data/cloudflare_top_risky_sources.json
web_demo/demo_data/cloudflare_top_risky_paths.json
web_demo/demo_data/cloudflare_temporal_bursts.json
web_demo/demo_data/cloudflare_tgnn_triage_output.json
```

## Sprint-16 -- Graph-Temporal Anomaly Detection Layer

Sprint-16 adds an interpretable graph-temporal anomaly scoring layer over existing log, graph, temporal-edge, and TGNN-style memory outputs. It does not replace SIEM/SOAR; it is a defensive analyst decision-support layer that helps surface unusual relationship, temporal, and behavior patterns.

The scoring is deterministic and uses interpretable components:

- entity frequency anomaly
- path rarity
- temporal burst
- graph novelty
- sequence anomaly
- TGNN-style memory intensity

Cloudflare is handled as single-class blocked telemetry and not as a balanced benchmark. Results are anomalous-looking triage signals for analyst review, not confirmed attacks, APT detection, or production SOC readiness.

Run:

```bash
python src/run_sprint16_anomaly_detection.py
```

Expected outputs:

```text
reports/anomaly_cloudflare/anomaly_summary.json
reports/anomaly_cloudflare/anomaly_events.csv
reports/anomaly_cloudflare/top_anomalous_entities.csv
reports/anomaly_cloudflare/top_anomalous_paths.csv
reports/anomaly_cloudflare/temporal_anomaly_windows.csv
reports/anomaly_sample/
reports/anomaly_cicids/
```

## Sprint-17 -- Web Demo Graph-Temporal Anomaly Intelligence

Sprint-17 exports Sprint-16 anomaly scoring outputs into the portfolio web demo. The demo now includes a Graph-Temporal Anomaly Intelligence section with anomaly summaries, top anomalous entities, top anomalous paths, temporal anomaly windows, and example anomaly events.

This section positions Cyber TGNN AI as a graph-temporal decision-support layer on top of SIEM/SOAR/firewall/log outputs. It does not replace SIEM/SOAR, confirm attacks, claim APT detection, or claim production readiness.

Run:

```bash
python src/run_web_demo_export.py
```

Expected outputs:

```text
web_demo/demo_data/anomaly_cloudflare_summary.json
web_demo/demo_data/anomaly_cloudflare_events.json
web_demo/demo_data/anomaly_cloudflare_top_entities.json
web_demo/demo_data/anomaly_cloudflare_top_paths.json
web_demo/demo_data/anomaly_cloudflare_temporal_windows.json
web_demo/demo_data/anomaly_sample_summary.json
web_demo/demo_data/anomaly_sample_events.json
web_demo/demo_data/anomaly_cicids_summary.json
web_demo/demo_data/anomaly_cicids_events.json
```

## Sprint-18 -- Portfolio Integration Package

Sprint-18 generates reusable project card content, full-page copy, highlights, tech tags, disclaimers, an asset manifest, embed instructions, and a reusable HTML/CSS snippet for personal website integration.

This sprint does not change model behavior and does not retrain models. It is intended for portfolio/demo presentation and helps present Cyber TGNN AI as a graph-temporal anomaly/triage intelligence MVP on top of SIEM/SOAR/firewall/log telemetry, not as a SIEM/SOAR replacement.

Run:

```bash
python src/run_sprint18_portfolio_package.py
```

Expected outputs:

```text
portfolio_package/README_PORTFOLIO.md
portfolio_package/project_card.json
portfolio_package/project_page_content.md
portfolio_package/project_highlights.md
portfolio_package/tech_stack_tags.json
portfolio_package/demo_disclaimer.md
portfolio_package/asset_manifest.json
portfolio_package/embed_instructions.md
portfolio_package/portfolio_snippet.html
portfolio_package/portfolio_snippet.css
```

## Sprint-19 -- Splunk/Wazuh Export Adapter Planning

Sprint-19 adds sample Splunk CSV and Wazuh JSON export adapters. These adapters convert SIEM-style export files into the standard Cyber TGNN AI event schema and run them through preprocessing, graph construction, and temporal edge generation.

This is not live SIEM integration yet. It does not connect to Splunk or Wazuh APIs, does not require credentials, and does not replace SIEM/SOAR. It prepares the project for multi-source telemetry by documenting field mappings and validating sample export-file flows.

Run:

```bash
python src/run_splunk_sample_pipeline.py
python src/run_wazuh_sample_pipeline.py
```

Expected outputs:

```text
data/raw/adapted_splunk_logs.csv
data/raw/adapted_wazuh_logs.csv
data/graph/splunk/
data/graph/wazuh/
docs/siem_adapter_mapping.md
```

## Sprint-20 -- Full CICIDS2017 Integration Preparation

Sprint-20 prepares full CICIDS2017 integration without including or downloading the real dataset files. Place CICIDS2017 CSV files under `data/raw/cicids2017/` when they are available locally.

The runner discovers CSV files and processes them if available. If files are missing, it skips safely and writes a status file. This does not download datasets and does not claim production detection.

Run:

```bash
python src/run_cicids2017_full_pipeline.py
```

Expected missing-file output:

```text
reports/cicids2017_full/skipped_missing_files.json
```

Expected full-data outputs when CSV files are present:

```text
data/raw/adapted_cicids2017_logs.csv
data/processed/cicids2017_clean_logs.csv
data/graph/cicids2017/
reports/cicids2017_full/pipeline_summary.json
```

## Sprint-20B -- Full CICIDS2017 Archive Integration

Sprint-20B adds local archive extraction, dataset profiling, and flow-feature-only CSV support for CICIDS2017-style files. It does not download CICIDS2017 and does not include large benchmark files in the repository.

If a local archive exists at the project root, extract CSV files with:

```bash
python src/extract_cicids2017_archive.py --archive archive.zip --output-dir data/raw/cicids2017
```

Profile available files:

```bash
python src/profile_cicids2017_dataset.py
```

Run the limited benchmark-preparation pipeline:

```bash
python src/run_cicids2017_full_pipeline.py --max-rows 200000
```

Run all available rows only when memory and runtime are acceptable:

```bash
python src/run_cicids2017_full_pipeline.py --full
```

Some CICIDS2017 CSV exports may contain flow features and labels but omit source IP, destination IP, timestamp, or flow ID. In that case, the adapter generates deterministic pseudo metadata so the existing preprocessing, graph construction, and temporal edge pipeline can still run. Pseudo metadata is only for benchmark plumbing and should not be interpreted as real network attribution.

## Sprint-20C -- CICIDS2017 Stratified Benchmark Subset

Sprint-20C creates a more representative CICIDS2017 subset across labels and files. This avoids the DDoS/benign dominance that can happen when the first limited run reads only the first processed archive portion.

The builder supports flow-feature-only CICIDS2017 archives with deterministic pseudo metadata, produces subset distribution reports, and can optionally run the subset through adaptation, preprocessing, graph construction, and temporal edge generation. It does not train models yet.

Profile available files and labels:

```bash
python src/build_cicids2017_stratified_subset.py --profile-only
```

Build the subset and run the graph/temporal pipeline:

```bash
python src/build_cicids2017_stratified_subset.py --max-per-label 20000 --max-benign 40000 --max-total 250000 --run-pipeline
```

Expected outputs:

```text
data/raw/cicids2017_stratified_subset.csv
data/raw/adapted_cicids2017_stratified_logs.csv
data/processed/cicids2017_stratified_clean_logs.csv
data/graph/cicids2017_stratified/
reports/cicids2017_full/stratified_subset_summary.json
reports/cicids2017_full/stratified_label_distribution.csv
reports/cicids2017_full/stratified_attack_type_distribution.csv
reports/cicids2017_full/stratified_file_contribution.csv
```

## Sprint-21 -- Lab Telemetry Integration

Sprint-21 adds a controlled lab telemetry flow for realistic SOC-style pipeline validation. It converts sample Nginx access logs, Linux auth logs, and Windows Security Event CSV exports into the standard Cyber TGNN AI event schema, then runs them through preprocessing, graph construction, and temporal edge generation.

This sprint does not train models, does not confirm attacks, and does not claim production readiness. The lab logs are controlled defensive samples for pipeline testing.

Run:

```bash
python src/run_sprint21_lab_telemetry.py
```

Expected outputs:

```text
data/raw/adapted_lab_logs.csv
data/processed/lab_clean_logs.csv
data/graph/lab/
reports/lab_telemetry/lab_pipeline_summary.json
```

## Sprint-22 -- Multi-Source Telemetry Correlation Layer

Sprint-22 correlates Nginx, Linux authentication, and Windows Security events using conservative entity resolution, time-windowed scoring, possible sequence rules, and graph-style correlation outputs.

The layer produces pairwise correlations and incident-like clusters for analyst triage. It adds graph outputs with `POSSIBLY_RELATED_TO` edges. It does not claim common actor identity, APT detection, confirmed incidents, production readiness, or SIEM/SOAR replacement.

Run:

```bash
python src/run_sprint22_multi_source_correlation.py
```

Expected outputs:

```text
reports/lab_correlation/correlation_summary.json
reports/lab_correlation/pairwise_correlations.csv
reports/lab_correlation/correlation_cluster_summary.csv
data/graph/lab_correlation/correlation_edge_table.csv
```

## Sprint-23 -- APT-Like Multi-Stage Behavior Correlation Prototype

Sprint-23 evaluates Sprint-22 correlation clusters for possible multi-stage behavior. It maps events to cautious `_like` stages, builds candidate chains, reports missing evidence and alternative explanations, and produces analyst investigation timelines.

This sprint does not claim APT detection, campaign attribution, common actor identity, confirmed compromise, production readiness, or SIEM/SOAR replacement.

Run:

```bash
python src/run_sprint23_apt_like_correlation.py
```

Expected outputs:

```text
reports/apt_like_correlation/apt_like_summary.json
reports/apt_like_correlation/candidate_chain_summary.csv
reports/apt_like_correlation/analyst_investigation_timelines.md
data/graph/apt_like/apt_like_edge_table.csv
```

## Sprint-24A -- Neural Temporal Graph Readiness

Sprint-24A prepares chronological temporal datasets for future TGN/TGAT experiments. It audits leakage, exports framework-neutral and optional PyTorch/PyG temporal data, reports class imbalance, and runs a tiny smoke test if dependencies are available.

This sprint does not claim full neural TGN/TGAT training, production detection, APT detection, or confirmed attack attribution.

Run:

```bash
python src/run_sprint24a_neural_temporal_readiness.py
```

Expected outputs:

```text
data/neural_temporal/<dataset_name>/
reports/neural_temporal_readiness/readiness_summary.json
reports/neural_temporal_readiness/readiness_report.md
reports/neural_temporal_readiness/dependency_status.json
reports/neural_temporal_readiness/class_distribution_by_split.csv
reports/neural_temporal_readiness/attack_type_distribution_by_split.csv
```

## Sprint-24B -- PyTorch Neural Temporal Memory Baseline

Sprint-24B adds three small PyTorch neural baselines for the Sprint-24A chronological exports:

- MLP event baseline
- Static embedding baseline
- Neural temporal memory baseline

The temporal memory baseline uses pre-event source/destination memory, a neural message function, post-prediction memory updates, chronological splits, multiple seeds, validation-only threshold selection, and a leakage audit. It reports F1 and PR-AUC alongside other metrics.

This sprint does not claim full TGN/TGAT training, production performance, APT detection, confirmed attacks, or real chronological network telemetry performance. The current CICIDS2017 representation still uses deterministic pseudo metadata.

Quick smoke run:

```bash
python src/run_sprint24b_neural_temporal_baseline.py --quick
```

Controlled experiment:

```bash
python src/run_sprint24b_neural_temporal_baseline.py --models mlp,static_embedding,temporal_memory --seeds 42,52,62 --epochs 10 --patience 3
```

For local runtime control, event limits can be added:

```bash
python src/run_sprint24b_neural_temporal_baseline.py --models mlp,static_embedding,temporal_memory --seeds 42,52,62 --epochs 10 --patience 3 --max-train-events 2048 --max-validation-events 512 --max-test-events 512
```

Expected outputs:

```text
reports/neural_temporal_baseline/model_comparison.csv
reports/neural_temporal_baseline/model_comparison.json
reports/neural_temporal_baseline/memory_leakage_audit.json
reports/neural_temporal_baseline/best_model_summary.json
```

## Sprint-24C -- Neural Temporal Robustness and Ablation

Sprint-24C evaluates the Sprint-24B neural temporal baselines across event scales, component ablations, multiple seeds, runtime measurements, efficiency rankings, and pseudo-temporal artifact diagnostics.

The study does not assume temporal memory will outperform static embeddings. Negative or inconclusive temporal results are valid outcomes, especially because the current CICIDS2017 representation uses deterministic pseudo timestamps and pseudo entity identities.

Quick smoke run:

```bash
python src/run_sprint24c_neural_temporal_ablation.py --quick
```

Controlled command example:

```bash
python src/run_sprint24c_neural_temporal_ablation.py --models mlp,static_embedding,temporal_memory --scales tiny,small,medium --seeds 42,52,62 --epochs 10 --patience 3 --max-runtime-minutes 120
```

Expected outputs:

```text
reports/neural_temporal_ablation/robustness_summary.json
reports/neural_temporal_ablation/model_rankings.csv
reports/neural_temporal_ablation/ablation_results.csv
reports/neural_temporal_ablation/artifact_diagnostics.json
reports/neural_temporal_ablation/robustness_report.md
```

## Sprint-24D -- Temporal Memory Optimization, Artifact Mitigation, and Real Lab Benchmark Preparation

Sprint-24D improves temporal memory experimentation without claiming full TGN/TGAT or temporal-memory superiority. It adds conflict-aware microbatching, pseudo-node identity mitigation diagnostics, timestamp/file-order artifact audits, runtime profiling, and a synthetic chronological lab benchmark foundation for Sprint-25.

Run:

```bash
python src/run_sprint24d_temporal_memory_optimization.py --batch-mode both --identity-strategies none,mask_all,hash_bucket,frequency_cap,node_dropout_train_only,identity_free --train-events 5000 --validation-events 1000 --test-events 1000 --epochs 5 --patience 2
```

Expected outputs:

```text
reports/neural_temporal_optimization/optimization_summary.json
reports/neural_temporal_optimization/runtime_profile_comparison.csv
reports/neural_temporal_optimization/identity_mitigation_results.csv
reports/neural_temporal_optimization/timestamp_artifact_audit.json
reports/neural_temporal_optimization/sprint25_readiness_report.md
data/raw/lab_benchmark/lab_benchmark_events.csv
reports/lab_benchmark/lab_benchmark_summary.json
```

The lab benchmark is synthetic and controlled. `scenario_id`, `scenario_type`, and stage hints are evaluation metadata only and must not be used as model features.

## Sprint-25 -- Real Chronological Lab Benchmark Evaluation

Sprint-25 evaluates MLP, static embedding, and neural temporal memory baselines on synthetic but chronological multi-source lab telemetry. It uses scenario-aware chronological splitting, keeps `scenario_id` and stage hints evaluation-only, computes temporal gain over static embedding, and compares lab findings against pseudo-temporal CICIDS findings.

This sprint does not claim production performance, APT detection, confirmed attacks, SIEM/SOAR replacement, or full TGN/TGAT.

Quick run:

```bash
python src/run_sprint25_lab_benchmark_evaluation.py --quick
```

Controlled example:

```bash
python src/run_sprint25_lab_benchmark_evaluation.py --scale small --generate-scale --models mlp,static_embedding,temporal_memory --seeds 42,52,62 --epochs 10 --patience 3
```

Expected outputs:

```text
reports/lab_benchmark_evaluation/<scale_name>/lab_evaluation_summary.json
reports/lab_benchmark_evaluation/<scale_name>/model_comparison.csv
reports/lab_benchmark_evaluation/<scale_name>/temporal_benefit_summary.json
reports/lab_benchmark_evaluation/lab_vs_cicids_comparison.md
reports/lab_benchmark_evaluation/overall_sprint25_summary.json
```

## Sprint-26 -- Scenario Difficulty Expansion and Hard-Negative Benchmark

Sprint-26 builds a harder synthetic chronological benchmark with benign lookalikes, suspicious lookalikes, shared entities, and unseen-entity evaluation. It tests whether static embeddings rely on identity memorization and compares MLP, static embedding, and temporal memory under harder entity-generalization conditions.

This sprint does not claim production detection, APT detection, confirmed compromise, SIEM/SOAR replacement, or full TGN/TGAT.

Quick command:

```bash
python src/run_sprint26_hard_negative_benchmark.py --quick
```

Controlled example:

```bash
python src/run_sprint26_hard_negative_benchmark.py --protocols shared_entity_chronological,unseen_entity_test,hard_negative_focus --scale small --generate --models mlp,static_embedding,temporal_memory --seeds 42,52,62 --epochs 10 --patience 3
```

Expected outputs:

```text
reports/hard_negative_benchmark/overall_sprint26_summary.json
reports/hard_negative_benchmark/protocol_comparison.csv
reports/hard_negative_benchmark/model_comparison_by_protocol.csv
reports/hard_negative_benchmark/entity_generalization_summary.csv
reports/hard_negative_benchmark/lab_vs_hard_negative_comparison.md
```

## Sprint-27 -- Inductive Cold-Start Temporal Generalization

Sprint-27 investigates the unseen-entity failure observed in Sprint-26. It adds cold-start strategies for unseen IP, user, host, and process nodes, evaluates type-aware and feature-based memory initialization, computes first-K-event metrics, and compares results against the Sprint-26 unseen-entity test.

This sprint does not claim production detection, APT detection, confirmed compromise, SIEM/SOAR replacement, or full TGN/TGAT.

Quick command:

```bash
python src/run_sprint27_inductive_cold_start.py --quick
```

Controlled example:

```bash
python src/run_sprint27_inductive_cold_start.py --protocols mixed_unseen_entity_test,shared_plus_unseen_hard_negative --scale small --generate --models mlp,static_embedding,temporal_memory --cold-start-strategies zero_memory,learned_unknown,type_aware,feature_init,hybrid --seeds 42,52,62 --epochs 10 --patience 3
```

Expected outputs:

```text
reports/inductive_cold_start/overall_sprint27_summary.json
reports/inductive_cold_start/cold_start_strategy_comparison.csv
reports/inductive_cold_start/first_k_event_metrics.csv
reports/inductive_cold_start/sprint26_vs_sprint27_comparison.md
```

## Sprint-28 -- Model Decision Router and Confidence Calibration

Sprint-28 combines MLP, static embedding, and temporal memory predictions into an evidence-aware decision layer. It uses validation-only calibration when validation predictions are available, detects model agreement and disagreement, routes events according to observable context, and produces cautious SOC decision cards.

This sprint does not claim production detection, confirmed compromise, APT detection, SIEM/SOAR replacement, or full TGN/TGAT.

Quick command:

```bash
python src/run_sprint28_decision_router.py --quick
```

Controlled command:

```bash
python src/run_sprint28_decision_router.py --report-roots reports/lab_benchmark_evaluation,reports/hard_negative_benchmark,reports/inductive_cold_start --models mlp,static_embedding,temporal_memory --calibration sigmoid --routing-mode both
```

Expected outputs:

```text
reports/decision_router/router_summary.json
reports/decision_router/router_evaluation.csv
reports/decision_router/routed_predictions.csv
reports/decision_router/model_disagreement_cases.csv
reports/decision_router/soc_decision_cards.md
```

## Sprint-29 -- Decision Router SOC Dashboard Integration and Executive Demo Package

Sprint-29 integrates Sprint-28 decision-router outputs into the static web demo/dashboard layer. It shows model agreement, routed risk, confidence, abstention, uncertainty, and SOC decision cards, then packages an executive storyline and demo talking points.

This sprint does not claim production detection, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.

Command:

```bash
python src/run_sprint29_dashboard_integration.py
```

Expected outputs:

```text
web_demo/decision_router.html
web_demo/demo_data/decision_router/router_summary.json
web_demo/demo_data/decision_router/soc_decision_cards.json
demo_package/executive_summary_decision_router.md
docs/executive_demo_storyline.md
reports/sprint29_dashboard_integration/sprint29_summary.json
```

## Sprint-30 -- Release-Candidate Audit and Technical Report Package

Sprint-30 packages Cyber TGNN AI as a reviewable release-candidate MVP/demo. It inventories artifacts, audits claim-control language, validates demo assets, writes a reproducibility runbook, and assembles final technical report documents.

This sprint does not add a new model and does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.

Command:

```bash
python src/run_sprint30_release_candidate_audit.py
```

Expected outputs:

```text
reports/release_candidate/artifact_inventory.json
reports/release_candidate/claim_audit.json
reports/release_candidate/demo_validation.json
reports/release_candidate/reproducibility_audit.json
reports/release_candidate/release_candidate_audit_summary.json
docs/final_technical_report.md
docs/release_candidate_summary.md
docs/demo_verification_checklist.md
docs/claim_control_matrix.md
docs/reproducibility_runbook.md
```

## Sprint-31 -- External Telemetry Validation and Pilot Intake Workflow

Sprint-31 adds file-based pilot telemetry intake for exported SIEM/Wazuh/Splunk/Cloudflare/firewall-style logs. It detects schemas, validates safety, anonymizes sensitive fields, runs shadow-mode analysis where supported, compares telemetry distributions with existing references, and produces pilot readiness reports.

This sprint does not require live SIEM credentials and does not claim production detection, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.

Command:

```bash
python src/run_sprint31_external_telemetry_validation.py --run-shadow-pipeline
```

Expected outputs:

```text
reports/pilot_validation/intake_manifest.json
reports/pilot_validation/schema_detection_summary.json
reports/pilot_validation/anonymization_summary.json
reports/pilot_validation/pilot_validation_report.md
reports/pilot_validation/pilot_readiness_checklist.md
```

## Sprint-32 -- Pilot Sample Pack and End-to-End Shadow-Mode Validation

Sprint-32 generates a deterministic synthetic pilot sample pack and runs the external telemetry intake workflow with actual files. It tests schema detection, anonymization, intake validation, shadow-mode pipeline processing, graph output generation, and drift reporting before real customer or enterprise exports are used.

This sprint does not use live credentials and does not claim production detection, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated response.

Command:

```bash
python src/run_sprint32_pilot_sample_e2e.py --regenerate --run-shadow-pipeline
```

Expected outputs:

```text
data/pilot/raw/sample_pack/
data/pilot/anonymized/sample_pack/
data/pilot/processed/sample_pack/
data/pilot/graph/sample_pack/
reports/pilot_sample_e2e/sample_pilot_e2e_summary.json
reports/pilot_sample_e2e/sample_pilot_e2e_report.md
```

## Sprint-33 -- One-Command Pilot Demo and Handoff Package

Sprint-33 adds one-command demo validation and handoff packaging. It checks the local environment, validates demo artifacts, creates a reviewer handoff package, writes troubleshooting and onboarding materials, and helps another person run or review the MVP with minimal manual steps.

This sprint does not add a new detection model and does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, full neural TGN/TGAT capability, or automated response.

Quick command:

```bash
python src/run_sprint33_one_command_handoff.py --mode quick
```

Full validation:

```bash
python src/run_sprint33_one_command_handoff.py --mode full_validation --run-pytest
```

Expected outputs:

```text
handoff_package/
reports/handoff/sprint33_summary.json
docs/one_command_demo_guide.md
docs/pilot_handoff_guide.md
docs/non_technical_project_summary.md
docs/troubleshooting_guide.md
```

## Sprint-34 -- Portable Demo Packaging and Release Preparation

Sprint-34 prepares the MVP for portable review, GitHub/private repository handoff, portfolio integration, and demo distribution. It adds setup/run scripts, repository hygiene auditing, safe artifact policy documentation, optional Docker demo files, a release bundle, GitHub/portfolio release docs, demo video script, and reviewer checklist.

This sprint does not add detection functionality and does not claim production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, or automated response.

Commands:

```bash
python src/run_sprint34_release_packaging.py
python -m pytest
```

Expected outputs:

```text
release_bundle/
reports/release_packaging/sprint34_summary.json
docs/github_release_guide.md
docs/portfolio_project_page.md
docs/demo_video_script.md
docs/reviewer_checklist.md
docs/artifact_policy.md
```

## Sprint-35 -- Application Report, Technical Whitepaper, and Academic Writing Package

Sprint-35 generates a claim-safe writing package for application/report/paper preparation. It collects project facts from existing reports, generates a Turkish application report, English technical whitepaper, academic paper outlines, Turkish/English abstracts, pitch narrative, portfolio case study, contribution/novelty statement, limitations master, and future roadmap.

This sprint does not add detection functionality, does not invent external citations, and preserves non-claim wording around production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, and automated response.

Commands:

```bash
python src/run_sprint35_writing_package.py
python -m pytest
```

Expected outputs:

```text
docs/application_report_tr.md
docs/technical_whitepaper_en.md
docs/academic_paper_outline_en.md
docs/project_abstracts.md
docs/pitch_narrative_tr.md
docs/portfolio_case_study.md
reports/writing_package/sprint35_summary.json
```

## Sprint-36 -- Evidence Traceability, Literature Review Plan, and Writing Polish

Sprint-36 improves the Sprint-35 writing package with evidence traceability and academic writing polish. It adds a claim-to-evidence matrix, metric traceability table, literature review search plan without fabricated citations, citation placeholder matrix, related-work structure, polished methodology/results/discussion sections, figure/table plan, submission-readiness checklist, and reviewer Q&A.

This sprint does not add detection functionality, does not invent external references, and preserves cautious non-claim language around production readiness, APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, complete neural TGN/TGAT capability, and automated response.

Commands:

```bash
python src/run_sprint36_writing_polish.py
python -m pytest
```

Expected outputs:

```text
docs/claim_to_evidence_matrix.md
docs/metric_traceability_table.md
docs/literature_review_plan.md
docs/polished_methodology_section_en.md
docs/polished_results_section_en.md
docs/polished_discussion_section_en.md
docs/figure_and_table_plan.md
docs/submission_readiness_checklist.md
docs/reviewer_questions_and_answers.md
```

## Sprint-38 -- Citation-Aware Academic Paper Draft v1

Sprint-38 uses the merged K1-K39 reference backbone to generate a citation-integrated Introduction, Related Work section, and full academic paper draft v1. It also produces claim-to-citation traceability, citation quality auditing, a manual reference verification checklist, and a limitations note.

This sprint preserves K3 NoDoze and K24 DeepLog manual verification warnings and keeps `academic_submission_ready=False`. The draft is not submission-ready until references are manually verified and real pilot validation exists.

Commands:

```bash
python src/run_sprint38_citation_aware_paper_v1.py
python -m pytest
```

Expected outputs:

```text
docs/paper_v1_citation_integrated_en.md
docs/introduction_citation_integrated_en.md
docs/related_work_citation_integrated_en.md
docs/citation_coverage_audit.md
docs/manual_reference_verification_checklist.md
reports/literature_integration/sprint38_summary.json
```

## Live Cloudflare Context Calibration

Copied Cloudflare Security Analytics sampled logs can be processed in a namespaced, read-only shadow-mode run:

```bash
python src/run_cloudflare_security_analytics_text.py --input data/raw/cloudflare_security_analytics_20260619.txt --run-id cloudflare_live_20260619
```

The runner preserves visible mitigation values, keeps abbreviated rows as `unknown`, builds graph and temporal edges, produces TGNN-style node-memory features, and runs graph-temporal anomaly scoring. A separate context calibration layer then distinguishes Cloudflare-mitigated probe clusters from allowed static-asset/page-load bursts and verified-bot activity.

Both raw and calibrated scores are retained for auditability. Context reclassification is analyst prioritization, not measured detection accuracy or confirmed false-positive reduction. The workflow does not confirm attacks or compromise, does not attribute actors, does not execute response actions, and does not claim production readiness or SIEM/SOAR replacement.

Key outputs:

```text
reports/cloudflare_live_20260619/live_run_summary.json
reports/cloudflare_live_20260619/analyst_shadow_report.md
reports/cloudflare_live_20260619/anomaly/anomaly_events.csv
reports/cloudflare_live_20260619/context_calibration/context_calibration_summary.json
reports/cloudflare_live_20260619/context_calibration/context_calibrated_events.csv
reports/cloudflare_live_20260619/context_calibration/top_contextual_review_candidates.csv
```

## Local Windows Firewall Telemetry

The project supports two local Windows Defender Firewall streams:

- management events exported from `Microsoft-Windows-Windows Firewall With Advanced Security/Firewall`
- packet DROP records copied from `%systemroot%\System32\LogFiles\Firewall\pfirewall.log`

Blocked packet logging is enabled for Domain, Private, and Public profiles with a 32 MB limit. Allowed packet logging remains disabled to reduce collection volume and privacy exposure. No firewall rules are added, removed, or modified by the logging setup.

Export and process the local data:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_windows_firewall_events.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_windows_firewall_packet_log.ps1
python src/run_windows_firewall_local_pipeline.py
```

The source exports are stored in the git-ignored `data/pilot/raw/private/` directory. Public management outputs replace computer, user SID, interface, and rule identifiers with deterministic aliases. Packet DROP records are contextualized so routine DHCP broadcast, SSDP multicast, and mDNS multicast noise is not treated as confirmed malicious traffic.

Outputs:

```text
reports/windows_firewall_local/pipeline_summary.json
reports/windows_firewall_local/management/
reports/windows_firewall_local/packet/
reports/windows_firewall_local/packet/temporal_ablation_summary.json
data/graph/windows_firewall_local/
```

The temporal ablation report compares the full graph-temporal score with a static-only alternative. Constant temporal features produce zero anomaly signal. The initial short Windows packet sample contains one dominant routine network pattern, so it is insufficient to demonstrate useful TGNN discrimination; longer multi-window and mixed-pattern collection is required.

Firewall rule changes, packet drops, TGNN-style memory values, and anomaly scores are analyst triage signals only. They do not confirm attacks, compromise, or actor attribution and do not trigger automated response actions.

## Selective Splunk Attack Data Benchmark

Ten SHA-256-verified XML log files are selected from the official Splunk Attack Data archive instead of extracting its full 11.6 GB uncompressed collection. The package covers discovery, PowerShell, RDP hijacking, WMI lateral movement, defense evasion, proxy/Tor execution, multi-host access, and malicious macro scenario telemetry.

```bash
python src/run_splunk_attack_data_pipeline.py
# Reuse complete hash-verified scenario outputs after an interrupted run:
python src/run_splunk_attack_data_pipeline.py --resume
```

The adapter parses single-line and multiline Sysmon/Windows Security XML, normalizes mixed timestamp formats, keeps event labels `unknown`, preserves MITRE identifiers as scenario-level context, and builds process-aware graph edges for binaries, process instances, parent-child relationships, process access, files, DNS queries, and network destinations. Temporal ablation reports compare graph-temporal scoring with a static-only alternative.

```text
data/raw/splunk_attack_data/dataset_manifest.json
data/processed/splunk_attack_data/
data/graph/splunk_attack_data/
reports/splunk_attack_data/pipeline_summary.json
reports/splunk_attack_data/analysis_summary.md
```

The expanded run parses 49,042 events with zero parse warnings and produces 54,503 nodes and 266,294 edges. Splunk Attack Data is realistic Attack Range laboratory telemetry, not natural production traffic. Scenario MITRE labels must not be assigned automatically to every event and the current package does not provide event-level detection ground truth.

### Explicit temporal event chains

The entity-aware temporal linker converts shared graph context into directional `event -> event` evidence. It requires discriminating Process, File, Domain, User, IP, or Binary continuity, applies a 30-minute time bound, discounts common entities, and rejects common-host-only proximity. Explainable transitions include process execution to file, network, DNS, or process-interaction activity.

```bash
python src/run_splunk_temporal_event_chains.py
# Rebuild chain summaries from existing link tables:
python src/run_splunk_temporal_event_chains.py --reuse-links
```

The ten-scenario run produced 52,592 `POSSIBLY_PRECEDES` links connecting 23,646 events into 577 candidate chains. Of these links, 13,111 represent multi-step behavior transitions and 37,917 represent repeated behavior continuity. Outputs are written under:

```text
reports/splunk_temporal_event_chains/
data/graph/splunk_temporal_event_chains/
```

These are analyst triage chains, not confirmed attack chains. Scenario MITRE metadata remains scenario-level context and is not used as event-level ground truth.
# Sprint-40 Advertising Traffic Quality MVP

Cyber TGNN AI now includes a post-click advertising traffic quality layer that correlates click identifiers, campaign IDs, source IPs, sessions, privacy-preserving device IDs, challenge outcomes, and observed conversions. It exports explainable traffic-quality scores, temporal click links, candidate click sequences, and cautious analyst recommendations.

```bash
python src/run_sprint40_ad_traffic_quality.py
```

The default run uses deterministic synthetic laboratory data. The current taxi-site Cloudflare firewall export contains partial hashed advertising click/campaign context but still lacks persistent session, device, verified conversion, and explicit challenge-outcome context. The module runs in shadow mode: it does not confirm click fraud, guarantee advertising billing prevention, reverse charges, or automatically block visitors or campaigns.

## Sprint-41 Local Live Graph-Temporal Pipeline

Sprint-41 adds an append-only JSONL watcher, persistent SQLite event queue, deterministic duplicate suppression, incremental graph updates, entity-aware temporal links, decayed temporal memory, snapshot exports, and a localhost-only read-only API.

```bash
python src/run_sprint41_live_pipeline.py
python src/run_sprint41_live_pipeline.py --watch
```

Watch mode serves read-only status at `http://127.0.0.1:8765`. It performs no automated response and does not expose raw entity values through event API responses. See `docs/live_pipeline_mvp.md` for the schema and operating boundaries.

## Sprint-42 Live Source Collectors

Sprint-42 connects Windows Firewall packet exports and authorized Cloudflare Firewall Events JSON drop-folder files to the same persistent live queue.

```bash
python src/run_sprint42_live_collectors.py
python src/run_sprint42_live_collectors.py --watch
```

Cloudflare files can be placed under the git-ignored `data/live/inbox/cloudflare/` directory. Direct Windows system-log access is never bypassed; when Windows ACLs deny access, the runner reports collector health and uses the authorized private export when available. See `docs/live_collectors.md`.

## Sprint-43 Environment Isolation

Sprint-43 adds mandatory `environment_id` and `source_id` boundaries to the live store. Taxi-site Cloudflare telemetry, local Windows telemetry, and laboratory telemetry may share one local database for operations, but they cannot share graph node identities, temporal links, or entity memory.

```bash
python src/run_sprint43_environment_isolation.py
```

See `docs/environment_isolation.md` for migration and audit details.

## Sprint-44 Analyst Feedback and Evidence Review

Sprint-44 adds a local analyst feedback loop to the live web demo and API. Analysts can open a sanitized evidence package for a processed event, inspect temporal-memory and link evidence, and save a local review label for later false-positive and usefulness analysis.

```bash
python src/run_sprint42_live_collectors.py --watch
```

Then open:

```text
http://localhost:8080/index.html?view=live
```

Feedback outputs are written under:

```text
reports/analyst_feedback/
web_demo/demo_data/analyst_feedback_summary.json
```

Feedback labels are local review annotations only. They do not retrain models, change model outputs, confirm attacks, attribute actors, execute blocking, or replace SIEM/SOAR workflows. See `docs/analyst_feedback_loop.md`.

## Sprint-45 Full Project Review and Gap Analysis

Sprint-45 produces a full project review and gap analysis after the live pipeline, environment isolation, analyst feedback, and web-demo improvements. It does not add model behavior or execute training. It documents what is strong, what is still weak, what can be safely claimed, what must not be claimed, and which follow-up work should come next.

Key outputs:

```text
docs/sprint45_project_review_and_gap_analysis.md
reports/project_review/sprint45_gap_analysis_summary.json
reports/project_review/claim_readiness_matrix.csv
reports/project_review/sprint45_priority_backlog.csv
```

The review positions Cyber TGNN AI as a defensive graph-temporal analyst-support MVP. It explicitly preserves non-claims around production readiness, confirmed attacks, APT detection, actor attribution, automated response, full neural TGN/TGAT implementation, and SIEM/SOAR replacement.

## Sprint-46 Feedback-Driven Evaluation and False-Positive Analysis

Sprint-46 evaluates the local analyst feedback captured by Sprint-44. It joins feedback labels with live event triage scores, summarizes usefulness and false-positive signals, and exports cautious tuning recommendations.

```bash
python src/run_sprint46_feedback_evaluation.py
```

Outputs:

```text
reports/feedback_evaluation/feedback_evaluation_summary.json
reports/feedback_evaluation/reviewed_event_feedback.csv
reports/feedback_evaluation/feedback_tuning_recommendations.csv
reports/feedback_evaluation/sprint46_runner_summary.json
```

The current run is valid with zero feedback records and recommends collecting analyst feedback before threshold changes. Sprint-46 does not retrain models, change model outputs, confirm attacks, or execute response actions.

## Sprint-47 Feedback Readiness Dashboard

Sprint-47 turns the Sprint-46 feedback evaluation into a human-in-the-loop readiness gate. It summarizes whether enough analyst feedback exists to discuss threshold tuning and exports the result into the portfolio web demo Live view.

```bash
python src/run_sprint47_feedback_readiness.py
python src/run_web_demo_export.py
```

Outputs:

```text
reports/feedback_evaluation/feedback_readiness_summary.json
web_demo/demo_data/feedback_evaluation_summary.json
web_demo/demo_data/feedback_readiness_summary.json
```

The current readiness result is expected to be `needs_feedback` because no real analyst feedback has been recorded yet. Sprint-47 does not tune thresholds automatically, retrain models, confirm attacks, attribute actors, execute response actions, or claim production readiness.

## Sprint-48 GitHub Reviewer Release Package

Sprint-48 prepares the repository for private GitHub review and future public-release cleanup. It adds reviewer-facing documentation, a one-page summary, release-readiness reports, and tests that preserve project scope boundaries.

Key files:

```text
docs/sprint48_github_reviewer_release.md
docs/reviewer_one_page_summary.md
reports/release_review/sprint48_reviewer_release_summary.json
reports/release_review/public_release_checklist.csv
reports/release_review/reviewer_navigation_map.csv
```

Sprint-48 marks the repository as private-review ready, not public-release ready. Public release still requires a final artifact audit and human review for raw telemetry, sensitive generated outputs, and claim-safe wording.

## Sprint-49 Scope Tightening and Evidence Boundaries

Sprint-49 responds to external review concerns by tightening the project story around graph-temporal cybersecurity triage, separating optional side-cases from the core claim, and documenting which datasets provide which kind of evidence.

Key files:

```text
docs/sprint49_scope_tightening.md
docs/real_data_validation_boundaries.md
reports/scope_tightening/sprint49_scope_tightening_summary.json
reports/scope_tightening/data_source_evidence_matrix.csv
reports/scope_tightening/claim_boundary_matrix.csv
tests/test_scope_tightening.py
```

Sprint-49 explicitly records that CICIDS2017 flow-feature-only outputs use deterministic pseudo metadata for benchmark plumbing only. They are not evidence of real network topology, real chronology, actor attribution, confirmed compromise, or production detection performance.

Sprint-49 also records that advertising traffic quality remains an optional application side-case. The current main project identity is graph-temporal analyst-support for defensive cybersecurity telemetry.
