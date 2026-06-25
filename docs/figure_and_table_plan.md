# Figure And Table Plan

## Figures

| Title | Purpose | Inputs | Status | Location |
| --- | --- | --- | --- | --- |
| Overall architecture pipeline | Show end-to-end MVP flow. | `README.md, docs/architecture_overview.md` | generated_or_planned | Methodology |
| Telemetry intake and anonymization workflow | Explain pilot file safety workflow. | `docs/pilot_data_privacy_and_anonymization.md` | planned | Data Intake |
| Graph-temporal representation schema | Show event/entity/temporal edge concepts. | `data/graph/, docs/final_technical_report.md` | planned | Methodology |
| Multi-source correlation flow | Explain correlation layer. | `reports/lab_correlation/` | planned | Methodology |
| APT-like candidate chain logic | Clarify candidate chain vs confirmed chain. | `reports/apt_like_correlation/` | planned | Methodology |
| Neural baseline comparison protocol | Show controlled baseline setup. | `reports/neural_temporal_baseline/` | planned | Experiments |
| Decision router workflow | Show model agreement/routing. | `reports/decision_router/` | planned | Decision Router |
| SOC decision card dashboard | Show dashboard UI. | `web_demo/decision_router.html` | generated | Dashboard |
| Pilot intake shadow-mode workflow | Show sample E2E flow. | `reports/pilot_sample_e2e/` | generated_or_planned | Pilot Validation |
| Release/handoff package flow | Show review packaging. | `reports/handoff/, reports/release_packaging/` | generated_or_planned | Release |

## Tables

| Title | Purpose | Inputs | Status | Location |
| --- | --- | --- | --- | --- |
| Supported telemetry sources | List source adapters. | `src/dataset_adapters/` | generated_or_planned | System Overview |
| Sprint/module summary | Summarize project scope. | `PROJECT_STATUS.md` | planned | Overview |
| Model comparison summary | Summarize local model reports. | `reports/*/metrics.json` | planned | Results |
| Decision router metrics | Trace router metrics. | `reports/decision_router/router_summary.json` | generated | Results |
| Benchmark protocol comparison | Compare hard-negative/cold-start protocols. | `reports/hard_negative_benchmark/, reports/inductive_cold_start/` | planned | Experiments |
| Claim/non-claim matrix | Preserve claim safety. | `docs/claim_to_evidence_matrix.md` | generated | Limitations |
| Limitations and mitigation | Show known risks. | `docs/limitations_and_non_claims_master.md` | generated | Discussion |
| Future work roadmap | Show next steps. | `docs/future_work_roadmap.md` | generated | Future Work |