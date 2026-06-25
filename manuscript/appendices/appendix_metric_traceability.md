# Metric Traceability Table

| Metric | Value | Sprint | Source | Interpretation | Limitation | Safe Wording |
| --- | --- | --- | --- | --- | --- | --- |
| validation_count | 233 passed | Sprint-35/36 | `PROJECT_STATUS.md` | Full local pytest validation count. | Local test coverage is not production validation. | The current local validation suite reports 233 passed tests. |
| router_f1 | 0.9157 | Sprint-28 | `reports/decision_router/router_summary.json` | Evidence-aware router F1 in local controlled reports. | Depends on existing benchmark setup. | Router F1 was 0.9157 in the local Sprint-28 report. |
| best_single_model_f1 | 0.8969 | Sprint-28 | `reports/decision_router/router_summary.json` | Best single-model F1 baseline. | Not a real-world SOC benchmark. | Best single model F1 was 0.8969 in the same local report. |
| router_gain_over_best_single_f1 | 0.0188 | Sprint-28 | `reports/decision_router/router_summary.json` | Router gain over best single model. | Small controlled gain; requires more validation. | Router improved over best single model by 0.0188 F1 in local evaluation. |
| high_confidence_precision | 0.9383 | Sprint-28 | `reports/decision_router/router_summary.json` | Precision for high-confidence routed cases. | Calibration and dataset scope limit interpretation. | High-confidence precision was 0.9383 in local reports. |
| abstention_rate | 0.1754 | Sprint-28 | `reports/decision_router/router_summary.json` | Share of cases routed to abstention/uncertainty. | Abstention policy is prototype logic. | The router abstention rate was 0.1754 in local reports. |
| release_candidate_ready | True | Sprint-30 | `reports/release_candidate/release_candidate_audit_summary.json` | Release-candidate audit readiness flag. | Review readiness is not production readiness. | Release candidate audit reported ready=True. |
| artifact_count | 100 | Sprint-30 | `reports/release_candidate/release_candidate_audit_summary.json` | Audited artifact count. | Artifact count changes as project evolves. | Sprint-30 audited 100 artifacts. |
| missing_expected_artifacts | 0 | Sprint-30 | `reports/release_candidate/release_candidate_audit_summary.json` | Expected artifact completeness. | Only covers expected local artifact list. | Missing expected artifacts were 0 in Sprint-30. |
| claim_critical_count | 0 | Sprint-30 | `reports/release_candidate/claim_audit.json` | Claim audit critical findings. | Audit is pattern-based and still needs human review. | Claim audit critical count was 0. |
| sample_files_generated | 6 | Sprint-32 | `reports/pilot_sample_e2e/sample_pilot_e2e_summary.json` | Synthetic pilot sample files generated. | Synthetic samples are not real pilot validation. | Sprint-32 generated 6 synthetic sample files. |
| files_detected | 6 | Sprint-32 | `reports/pilot_sample_e2e/sample_pilot_e2e_summary.json` | Sample files detected by intake workflow. | Only sample pack scope. | Sprint-32 detected 6 sample files. |
| files_anonymized | 6 | Sprint-32 | `reports/pilot_sample_e2e/sample_pilot_e2e_summary.json` | Sample files anonymized. | Synthetic values only. | Sprint-32 anonymized 6 sample files. |
| shadow_pipeline_status | completed | Sprint-32 | `reports/pilot_sample_e2e/sample_pilot_e2e_summary.json` | Shadow-mode sample pipeline status. | Not live SIEM/SOAR integration. | Sprint-32 shadow-mode pipeline completed. |
| release_bundle_created | True | Sprint-34 | `reports/release_packaging/sprint34_summary.json` | Portable release bundle generated. | Packaging readiness only. | Sprint-34 release bundle was created. |
| claim_safe_status | pass | Sprint-35 | `reports/writing_package/sprint35_summary.json` | Writing package claim-safety audit result. | Pattern audit does not replace expert review. | Sprint-35 claim-safe writing audit passed. |