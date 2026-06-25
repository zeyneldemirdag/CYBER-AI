# Claim-To-Evidence Matrix

| Claim ID | Type | Claim | Evidence | Status | Risk | Safer Wording |
| --- | --- | --- | --- | --- | --- | --- |
| C001 | architecture | Cyber TGNN AI provides an end-to-end graph-temporal analyst-support MVP. | `docs/technical_whitepaper_en.md` | supported | low | Describe it as a defensive MVP/demo, not a production platform. |
| C002 | architecture | The project supports multiple exported telemetry formats through adapters. | `src/dataset_adapters/` | supported | low | Keep wording tied to exported-file adapters. |
| C003 | architecture | The system generates graph and temporal edge outputs. | `data/graph/ and data/pilot/graph/sample_pack/` | supported | low | Use graph/temporal output wording. |
| C004 | metric | The decision router improved over the best single model in local controlled evaluation. | `reports/decision_router/router_summary.json` | supported | medium | State exact local metric and benchmark scope. |
| C005 | experiment | The pilot sample workflow generated and anonymized six synthetic files. | `reports/pilot_sample_e2e/sample_pilot_e2e_summary.json` | supported | low | Call it synthetic sample validation. |
| C006 | release | The release bundle is ready for portable review. | `reports/release_packaging/sprint34_summary.json` | supported | low | Use portable review readiness, not product readiness. |
| C007 | limitation | The project is not production-ready. | `docs/limitations_and_non_claims_master.md` | supported | high | Keep as explicit non-claim. |
| C008 | limitation | The project does not perform APT detection or actor attribution. | `docs/limitations_and_non_claims_master.md` | supported | high | Keep as non-claim; avoid phrasing that implies detection. |
| C009 | future_work | External literature review is required before academic submission. | `docs/technical_whitepaper_en.md` | supported | low | Use citation placeholders until external review is done. |
| C010 | future_work | Canonical TGN/TGAT experiments are future work only if justified. | `docs/future_work_roadmap.md` | supported | medium | Avoid claiming complete TGN/TGAT implementation. |
| C011 | limitation | Production-ready detection is not claimed. | `PROJECT_STATUS.md` | supported | high | Keep as non-claim and avoid positive production wording. |
| C012 | release | Literature positioning requires external citations. | `docs/literature_review_plan.md` | needs_external_literature | medium | Add real citations after external literature review. |

High-risk rows are not removed automatically; they require cautious wording review.