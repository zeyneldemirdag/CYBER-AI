# Introduction

Security operations teams often work with fragmented telemetry, high alert volume, and limited time for contextual investigation. Prior analyst-support and triage studies motivate systems that organize evidence, preserve human review, and avoid overconfident automation [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase].

Cyber TGNN AI addresses this setting as a defensive research MVP for graph-temporal security telemetry correlation. Instead of treating alerts as isolated rows, the project converts exported telemetry into event-centered graphs, temporal edge streams, candidate behavior chains, and analyst-facing decision cards. This design is motivated by prior work on security-event correlation, provenance-based investigation, and graph-based security modeling [@oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase; @milajerdi2018holmes; @milajerdi2019poirot] [@hassan2019nodoze; @milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer].

The temporal component is motivated by dynamic graph learning and inductive graph learning: security telemetry changes over time, and new entities can appear during evaluation. The current system includes a lightweight TGNN-style MVP and neural temporal baselines, while full canonical TGN/TGAT training remains future work [@xu2020tgat; @rossi2020tgn; @pareja2019evolvegcn; @trivedi2018dyrep; @kumar2019jodie; @sankar2018dysat; @huang2023tgb] [@wang2021threatrace; @hamilton2017graphsage; @xu2020tgat; @pareja2019evolvegcn; @huang2023tgb].

For analyst-facing use, Cyber TGNN AI emphasizes calibrated confidence, uncertainty, abstention, and cautious routing rather than automatic response. This follows work showing that model uncertainty can degrade under shift and that abstention can be preferable to unsupported decisions [@oesch2020socusability; @vanede2022deepcase; @chen2021logsurvey; @le2022howfar; @guo2017calibration; @lakshminarayanan2017deepensembles; @geifman2019selectivenet; @liu2019deepgamblers; @ovadia2019shiftuncertainty].

Finally, the project treats privacy and pilot intake as first-class constraints. File-based intake, deterministic anonymization, and sensitive-field review are motivated by privacy-preserving log anonymization research [@fan2004prefixpreserving; @slagell2006flaim; @ubik2007realtimeanon; @aghili2025privacylogs; @bargale2025eventloganonymization; @aghili2025sdlog].

This paper draft makes the following claim-safe contributions:

1. A file-based telemetry intake and anonymization workflow.
2. A graph-temporal representation pipeline for security events.
3. Candidate multi-stage behavior chain construction.
4. Neural temporal baseline and robustness evaluation.
5. Evidence-aware decision router producing analyst-facing SOC decision cards.
6. Release, handoff, and claim-control audit package.

The system is not claimed to be production-ready, to identify confirmed compromises, to attribute actors, to replace SIEM/SOAR platforms, or to implement a full neural TGN/TGAT system.
