# Polished Results Section

The project has grown into a tested MVP with local validation reaching 233 passed tests after Sprint-35. This validation count reflects implementation and regression tests across preprocessing, adapters, graph construction, temporal processing, machine-learning baselines, neural readiness, anomaly triage, decision routing, dashboard packaging, pilot intake, release packaging, and writing-package generation. It should not be interpreted as production validation.

The evidence-aware decision router improved over the best single model in local controlled reports. Sprint-28 reports router_f1=0.9157, best_single_model_f1=0.8969, router_gain_over_best_single_f1=0.0188, high_confidence_precision=0.9383, and abstention_rate=0.1754. These results support the value of routing and uncertainty exposure within the tested environment.

Temporal memory results were mixed and conditional across the project. Static embeddings remained strong in several controlled settings, while temporal memory and cold-start experiments helped reveal when identity memorization, unseen entities, or evaluation protocol design influence results. This is useful for research diagnosis rather than a claim of temporal model superiority.

Pilot sample E2E validation completed with six synthetic source files generated, detected, and anonymized. Shadow-mode processing completed and graph outputs were created. Release packaging also completed with a portable release bundle and repository hygiene status of pass_with_warnings, where the warning relates to a local archive excluded from release by policy.

[CITATION_NEEDED: benchmark limitations in intrusion detection and SOC decision support evaluation]
