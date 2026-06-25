# Related Work

## SOC Alert Fatigue and Analyst-Support Systems

Prior work on SOC usability, large-scale alert triage, provenance triage, and contextual security-event analysis shows that analyst-facing systems must reduce overload while keeping human review in the loop. [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase]


> Manual verification note: K3 NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage require final venue, DOI, and open-PDF/source verification before submission.

## Security Telemetry Correlation and Provenance-Based Investigation

Security telemetry correlation and provenance-based investigation systems motivate moving beyond isolated alerts toward connected evidence chains, causal context, and candidate multi-stage behavior summaries. [@milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer; @ghosh2023ostinato; @wilkens2021kcsm; @ying2024sparse; @li2024marlin]

## Graph-Based and Heterogeneous Security Event Modeling

Graph-based intrusion detection and heterogeneous graph learning provide a foundation for representing entities, events, and relationships in security telemetry without treating logs as independent rows. [@li2024marlin; @dong2016gid; @lv2021heterogeneouscyber; @wang2021threatrace; @hamilton2017graphsage]

## Temporal Graph Learning and Inductive Generalization

Temporal graph learning work motivates modeling event streams as time-ordered interactions and highlights the importance of inductive generalization when new entities appear during evaluation. [@xu2020tgat; @rossi2020tgn; @pareja2019evolvegcn; @trivedi2018dyrep; @kumar2019jodie; @sankar2018dysat; @huang2023tgb]

## Log Anomaly Detection and Evaluation Pitfalls

Deep log anomaly detection research provides useful sequence-modeling baselines, while evaluation studies warn that benchmark design, leakage, and log preprocessing choices can materially affect conclusions. [@du2017deeplog; @meng2019loganomaly; @chen2021logsurvey; @le2022howfar; @guo2021logbert]


> Manual verification note: K24 DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning require final venue, DOI, and open-PDF/source verification before submission.

## Calibration, Uncertainty, and Abstention for Analyst-Facing Systems

Calibration, predictive uncertainty, and abstention research supports evidence-aware routing: a defensive system should communicate uncertainty and escalate ambiguous cases instead of forcing overconfident conclusions. [@guo2017calibration; @lakshminarayanan2017deepensembles; @geifman2019selectivenet; @liu2019deepgamblers; @ovadia2019shiftuncertainty]

## Privacy-Preserving Log Anonymization

Privacy-preserving log anonymization work motivates deterministic anonymization, sensitive-field review, and utility-preserving transformations before external pilot analysis or academic sharing. [@fan2004prefixpreserving; @slagell2006flaim; @ubik2007realtimeanon; @aghili2025privacylogs; @bargale2025eventloganonymization; @aghili2025sdlog]

Cyber TGNN AI is therefore positioned as a defensive analyst-support MVP that combines graph-temporal telemetry representation, cautious evidence routing, and documentation for later validation. It is not presented as a production SOC platform, a confirmed-compromise detector, an attribution system, or a replacement for SIEM/SOAR tooling.
