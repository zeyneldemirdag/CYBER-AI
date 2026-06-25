# Sprint-45 Project Review And Gap Analysis

## Executive Summary

Cyber TGNN AI has reached a broad research MVP/demo stage. The strongest contribution is not a single new detector, but a claim-controlled end-to-end workflow that normalizes multiple security telemetry sources, builds graph-temporal representations, produces cautious triage artifacts, exposes read-only analyst views, and now captures analyst feedback for later false-positive and usefulness analysis.

The project is strongest as a defensive graph-temporal analyst decision-support prototype. It is not ready to be described as a production SOC system, confirmed attack detector, APT detector, actor attribution system, automated response system, SIEM/SOAR replacement, or full neural TGN/TGAT implementation.

## What Is Strong Today

- Multi-source onboarding exists for sample logs, CICIDS-style data, CICIDS2017 preparation/subsets, Cloudflare exports, Splunk/Wazuh-style exports, Windows Firewall exports, and controlled lab telemetry.
- The pipeline consistently converts telemetry into standard events, cleaned logs, graph outputs, temporal links, anomaly reports, SOC-style outputs, and web-demo data.
- Temporal work has matured from fixed windows into event-to-event candidate chains, live temporal memory, environment-scoped graph links, and analyst-review evidence packages.
- Claim-control language is unusually strong for an MVP: the project repeatedly avoids confirmed compromise, APT, actor attribution, production readiness, automated response, and SIEM/SOAR replacement claims.
- Real and semi-real telemetry has been exercised, including Cloudflare firewall data, Windows Firewall exports, Splunk Attack Range data, and CICIDS2017 archive plumbing.
- The web demo now presents focused views instead of one long page and includes Cloudflare, anomaly, chains, ad-quality, live pipeline, alerts, research outputs, safety scope, and analyst feedback.

## Main Gaps

- Real pilot validation is still missing. The system needs multi-day or multi-week anonymized telemetry from a controlled environment and analyst-reviewed outcomes.
- False-positive measurement is not mature yet. Sprint-44 created the feedback mechanism, but there are not enough real review labels to measure usefulness or tune thresholds.
- Neural temporal claims must remain cautious. The project includes temporal-memory baselines and TGNN-style MVPs, but not a full production-grade neural TGN/TGAT benchmark.
- CICIDS2017 results are constrained by flow-feature-only pseudo metadata. These runs validate benchmark plumbing, not real topology or attribution.
- Cloudflare taxi-site telemetry is valuable for triage demonstration, but single-class blocked events cannot support balanced detection accuracy claims.
- Windows Firewall samples are short and routine-pattern heavy. They are not enough to prove temporal discrimination without longer mixed-pattern collection.
- Advertising traffic quality is promising but currently lacks verified conversion, stable session/device, challenge outcome, and billing-status context.
- Literature and paper readiness still require human verification of references and a more formal evaluation protocol.

## Claim Readiness

| Claim Area | Current Readiness | Safe Wording |
| --- | --- | --- |
| End-to-end graph-temporal pipeline | Strong MVP evidence | The project demonstrates an end-to-end graph-temporal analyst-support workflow. |
| Multi-source telemetry adaptation | Strong MVP evidence | The project supports multiple exported telemetry formats and controlled lab sources. |
| Temporal event-chain evidence | Moderate to strong prototype evidence | The project produces candidate event-to-event continuity for analyst review. |
| Analyst feedback loop | Early prototype evidence | The project can collect local feedback labels for later usefulness and false-positive analysis. |
| Neural TGNN/TGN/TGAT | Not ready for strong claims | The project includes TGNN-style and temporal-memory MVPs, not full neural TGN/TGAT production training. |
| Production SOC detection | Not ready | Do not claim production readiness or detection certainty. |
| APT detection or actor attribution | Not allowed | Do not claim APT detection, actor attribution, or confirmed compromise. |
| SIEM/SOAR replacement | Not allowed | Position as a decision-support layer on top of SIEM/SOAR/firewall/log telemetry. |

## Top Development Priorities

1. Run a controlled real pilot with anonymized multi-day telemetry.
2. Use Sprint-44 feedback to collect analyst labels and measure false positives.
3. Improve temporal-chain explanations so each link clearly answers why it was connected.
4. Add threshold calibration reports that separate sensitivity, precision, and analyst workload.
5. Expand benign lookalike scenarios and routine crawler/bot allowlist logic.
6. Strengthen ad-quality telemetry with verified conversion and session/device context before making usefulness claims.
7. Add a privacy and governance checklist for any external pilot.
8. Create a paper-ready experiment table separating synthetic, benchmark, lab, and real export evidence.
9. Verify all manual references before academic submission.
10. Keep automatic response out of scope until false-positive behavior is measured.

## Recommended Next Sprint

Sprint-46 should focus on feedback-driven evaluation. It should consume the analyst feedback records from `reports/analyst_feedback/`, summarize review labels, identify repeated false-positive patterns, and produce threshold/tuning recommendations without retraining models or executing response actions.

## Non-Claims To Preserve

Cyber TGNN AI remains a defensive research MVP and analyst-support prototype. It does not confirm attacks, detect APT activity, attribute actors, prove production SOC readiness, replace SIEM/SOAR platforms, execute automated response, or guarantee advertising billing prevention.
