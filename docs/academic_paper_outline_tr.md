# Cyber TGNN AI: SOC Analist Desteği İçin Graph-Temporal Güvenlik Telemetrisi Korelasyonu ve Kanıt Odaklı Karar Yönlendirme

## Abstract

Placeholder draft. Requires external literature review before academic submission.

## Keywords

graph-temporal telemetry, analyst-support, decision router, SOC decision cards, cybersecurity MVP

## Araştırma Soruları

- RQ1: Can graph-temporal telemetry representation support multi-source security event correlation?
- RQ2: Under which evaluation protocols does temporal memory provide value beyond static embeddings?
- RQ3: Does identity memorization affect static embedding performance?
- RQ4: Can an evidence-aware decision router improve over the best single model?
- RQ5: How can uncertainty and abstention be exposed to SOC analysts?

## Introduction

Motivation, scope, and non-claims.

## Related Work Placeholder

Harici literatür taraması gereklidir.

## Methodology

Telemetry adaptation, anonymization, graph construction, temporal modeling, candidate chain analysis, decision routing.

## System Architecture

Adapter -> event schema -> graph/temporal outputs -> model signals -> router -> dashboard.

## Experimental Setup

Controlled local datasets, synthetic lab benchmarks, hard-negative protocols, cold-start protocols, pilot sample pack.

## Results

| Area | Result |
| --- | --- |
| Validation | 227 passed |
| Decision router F1 | 0.915702479338843 |
| Best single model F1 | 0.896904288554388 |
| High-confidence precision | 0.9382716049382716 |
| Pilot sample E2E | completed |
| Release bundle created | True |


## Discussion

Interpret results as prototype evidence, not production detection.

## Threats to Validity

Synthetic data, pseudo metadata, limited pilot samples, local environment, no live SOC feedback.

## Limitations

The system is not production-ready and does not claim APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated blocking.

## Future Work

Future work includes real pilot-export validation, larger benchmarks, analyst feedback, Docker validation, and canonical TGN/TGAT experiments only if justified.

## Conclusion

Cyber TGNN AI is a defensive analyst-support MVP for graph-temporal telemetry intelligence.
