# Reviewer Questions And Answers

## 1. Is this a SIEM replacement?

No. It is an analyst-support layer for exported telemetry and shadow-mode review. It does not replace SIEM or SOAR platforms.

## 2. Is this APT detection?

No. It may produce APT-like candidate behavior sequences for review, but it does not claim APT detection.

## 3. Does this confirm compromise?

No. Outputs are candidate triage signals and decision-support cards, not confirmed compromise.

## 4. Why did temporal memory not always beat static embedding?

Static embeddings can remain strong when identity and structure are stable. Temporal memory can be conditional and protocol-dependent, especially under cold-start or unseen-entity settings.

## 5. Why use synthetic benchmarks?

Synthetic and controlled benchmarks allow reproducible engineering tests, stress cases, and protocol comparisons before real pilot telemetry is available.

## 6. What is the difference between candidate chain and confirmed attack chain?

A candidate chain is a hypothesis for analyst review. A confirmed attack chain requires independent evidence, investigation, and validation outside this MVP.

## 7. Why is the decision router useful?

It exposes agreement, disagreement, confidence, and abstention rather than forcing a single model narrative.

## 8. What prevents label leakage?

Tests and feature design avoid using labels as anomaly features where specified, and benchmark protocols include hard-negative and cold-start checks.

## 9. How are private logs anonymized?

Pilot intake uses deterministic anonymization for sensitive fields before shadow-mode processing. Private mappings should not be included in release artifacts.

## 10. What is needed before production?

Real pilot validation, analyst feedback, broader benchmarks, operational hardening, privacy review, security review, monitoring, and governance.

## 11. What is genuinely novel?

The honest contribution is integration: end-to-end graph-temporal telemetry intake, candidate chain review, decision routing, SOC decision cards, claim-control, and handoff packaging in one MVP.

## 12. What are the biggest weaknesses?

Limited real-world validation, synthetic/pseudo metadata constraints, missing external literature review, optional Docker not validated, and no production SOC deployment evidence.
