from __future__ import annotations

import json
from pathlib import Path

from .claim_safe_writer import audit_claim_safe_text, safe_blocks
from .project_fact_collector import collect_project_facts
from .table_builder import experiment_summary_table


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def assemble_writing_package(
    project_root: str | Path = PROJECT_ROOT,
    output_dir: str | Path = "docs",
    report_dir: str | Path = "reports/writing_package",
    language: str = "both",
) -> dict[str, object]:
    root = Path(project_root)
    docs = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    reports = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    facts_payload = collect_project_facts(root, reports)
    facts = facts_payload["facts"]
    blocks = safe_blocks()
    table = experiment_summary_table(facts)
    documents = _documents(blocks, facts, table)
    written = []
    for name, content in documents.items():
        path = docs / name
        path.write_text(content, encoding="utf-8")
        written.append(str(path.relative_to(root)) if path.is_relative_to(root) else str(path))
    audit = audit_claim_safe_text(documents)
    manifest = {"documents": written, "documents_generated": len(written), "language": language}
    summary = {
        "documents_generated": len(written),
        "facts_collected": len(facts),
        "missing_facts": facts_payload["missing_facts"],
        "claim_safe_status": audit["status"],
        "output_dir": str(docs),
        "report_dir": str(reports),
    }
    _write_json(reports / "generated_documents_manifest.json", manifest)
    _write_json(reports / "claim_safe_writing_audit.json", audit)
    _write_json(reports / "sprint35_summary.json", summary)
    return summary


def _metric(facts: dict[str, object], path: tuple[str, ...], default: str = "unknown") -> object:
    value: object = facts
    for key in path:
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    return value


def _documents(blocks: dict[str, str], facts: dict[str, object], table: str) -> dict[str, str]:
    validation = facts.get("validation_count", "unknown")
    router_f1 = _metric(facts, ("decision_router_metrics", "router_f1"))
    best_f1 = _metric(facts, ("decision_router_metrics", "best_single_model_f1"))
    high_precision = _metric(facts, ("decision_router_metrics", "high_confidence_precision"))
    pilot_status = _metric(facts, ("pilot_intake_outputs", "pilot_sample_e2e_status"))
    release_created = _metric(facts, ("release_packaging_outputs", "release_bundle_created"))
    pilot_files = _metric(facts, ("pilot_intake_outputs", "sample_files_generated"))
    docs: dict[str, str] = {}
    docs["application_report_tr.md"] = f"""# Cyber TGNN AI Başvuru Raporu

## 1. Proje Özeti

{blocks['one_sentence_summary_tr']} Proje, tamamlanan MVP çıktılarından ölçülebilir bir yazılım ve demo paketi üretir. Güncel doğrulama sonucu `{validation} passed` olarak kaydedilmiştir.

## 2. Problem Tanımı

{blocks['problem_statement_tr']} Özellikle çok kaynaklı telemetride IP, kullanıcı, host, süreç ve olay ilişkilerini zaman boyutuyla birlikte incelemek manuel olarak zorlaşır.

## 3. Çözüm Yaklaşımı

{blocks['solution_summary_tr']} Sistem veri adaptasyonu, preprocessing, graph üretimi, temporal edge üretimi, kontrollü benchmark, karar yönlendirme ve dashboard/handoff katmanlarını bir araya getirir.

## 4. Hedef Kullanıcılar

Hedef kullanıcılar; SOC analistleri, siber güvenlik araştırmacıları, teknik yöneticiler, akademik değerlendiriciler ve demo/pilot incelemesi yapacak paydaşlardır.

## 5. Sistem Mimarisi

Mimari; dataset adapter katmanı, standart olay şeması, graph builder, temporal builder, baseline ve graph-temporal feature katmanı, anomaly/decision katmanı, SOC karar kartları, dashboard ve release/handoff araçlarından oluşur.

## 6. Teknik Bileşenler

- Çok kaynaklı adapter altyapısı
- Event-centered ve entity-expanded graph çıktıları
- Temporal edge ve TGNN-style memory MVP özellikleri
- Graph-temporal anomaly triage
- Evidence-aware decision router
- Read-only dashboard ve SOC decision card çıktıları
- Pilot intake, anonimleştirme ve release/handoff paketleri

## 7. Yapay Zeka ve Graph-Temporal Yaklaşım

Proje, güvenlik olaylarını düğüm/kenar ilişkileri ve zaman pencereleriyle temsil eder. TGNN-style katman, tam bir TGN/TGAT iddiası taşımadan temporal memory özellikleri üretir.

## 8. Deneysel Çalışmalar ve Bulgular

{table}

Karar yönlendirici tarafında router F1 `{router_f1}`, en iyi tekil model F1 `{best_f1}`, high-confidence precision `{high_precision}` olarak raporlanmıştır. Bu bulgular kontrollü değerlendirme çıktılarıdır.

## 9. Decision Router ve SOC Karar Kartları

Decision router, model sinyallerini ve belirsizliği birlikte değerlendirerek analist destekli SOC karar kartları üretir. Kartlar doğrulanmış olay iddiası değil, inceleme önceliklendirme çıktısıdır.

## 10. Pilot Intake ve Anonimleştirme Altyapısı

Pilot sample E2E durumu `{pilot_status}` olarak raporlanmıştır. Örnek pakette `{pilot_files}` sentetik dosya üretilmiş, schema detection ve anonimleştirme akışı test edilmiştir.

## 11. Demo ve Release Durumu

Release bundle oluşturma durumu `{release_created}` olarak raporlanmıştır. Sprint-34 ile portable demo, scriptler, repository hygiene audit ve reviewer dokümantasyonu eklenmiştir.

## 12. Yenilikçi Yönler

Yenilik, tek bir algoritma iddiasından ziyade uçtan uca, claim-safe ve graph-temporal SOC analyst-support akışının bir MVP içinde birleştirilmesidir.

## 13. Sınırlılıklar

{blocks['non_claims_tr']} {blocks['limitations_tr']}

## 14. Gelecek Çalışmalar

{blocks['future_work_tr']}

## 15. Sonuç

Cyber TGNN AI, güvenlik telemetrisini ilişki ve zaman bağlamında incelemek için güçlü bir MVP/demo paketi sunar. Sonuçlar karar destek niteliğindedir ve saha doğrulaması gerektirir.
"""
    docs["technical_whitepaper_en.md"] = f"""# Cyber TGNN AI: A Graph-Temporal Analyst-Support MVP for Security Telemetry Intelligence

## Abstract

{blocks['one_sentence_summary_en']} It combines file-based telemetry intake, anonymization, graph construction, temporal processing, controlled benchmark outputs, evidence-aware routing, and read-only dashboard packaging. Current validation is `{validation} passed`.

## 1. Introduction

Security telemetry is fragmented across tools and formats. Cyber TGNN AI explores how graph-temporal representations can support cautious analyst review.

## 2. Problem Context

{blocks['problem_statement_en']}

## 3. System Overview

{blocks['solution_summary_en']}

## 4. Data Intake and Anonymization

The system supports sample, CICIDS-style, CICIDS2017-prepared, Cloudflare, Splunk, Wazuh, Nginx, Linux auth, and Windows Security-style exports. Missing facts are marked unknown rather than fabricated.

## 5. Graph and Temporal Representation

Logs are converted into standard event schema records, graph tables, temporal edges, and optional entity-expanded graph outputs.

## 6. Anomaly, Correlation, and Candidate Chain Analysis

The project includes graph-temporal anomaly triage, multi-source correlation, and APT-like candidate behavior sequence analysis. These are candidate review artifacts, not confirmed compromise or actor attribution.

## 7. Neural Temporal Baselines

The neural temporal work is a controlled baseline and readiness path. It should not be presented as a complete TGN/TGAT benchmark.

## 8. Hard-Negative and Cold-Start Evaluation

Controlled hard-negative and cold-start evaluations examine identity memorization, generalization, and temporal memory behavior under synthetic benchmark settings.

## 9. Evidence-Aware Decision Router

Router F1 is `{router_f1}`, best single model F1 is `{best_f1}`, and high-confidence precision is `{high_precision}` in existing local reports.

## 10. Dashboard and SOC Decision Cards

The dashboard is read-only and demo-oriented. SOC decision cards expose candidate evidence, confidence, risk, and limitations.

## 11. Release Candidate and Handoff Package

Sprint-33 and Sprint-34 add one-command handoff, repository hygiene checks, release bundle generation, and reviewer-friendly installation.

## 12. Limitations

{blocks['non_claims_en']} {blocks['limitations_en']}

## 13. Future Work

{blocks['future_work_en']}

## 14. Conclusion

Cyber TGNN AI is a traceable, defensive, graph-temporal MVP for analyst-support research and portfolio review.

## External Literature Review Required Before Academic Submission

This whitepaper does not include invented citations. A proper academic submission requires an external literature review covering graph neural networks, temporal graph learning, intrusion detection, SIEM/SOAR workflows, and SOC analyst decision support.
"""
    outline = f"""# Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support

## Abstract

Placeholder draft. Requires external literature review before academic submission.

## Keywords

graph-temporal telemetry, analyst-support, decision router, SOC decision cards, cybersecurity MVP

## Research Questions

- RQ1: Can graph-temporal telemetry representation support multi-source security event correlation?
- RQ2: Under which evaluation protocols does temporal memory provide value beyond static embeddings?
- RQ3: Does identity memorization affect static embedding performance?
- RQ4: Can an evidence-aware decision router improve over the best single model?
- RQ5: How can uncertainty and abstention be exposed to SOC analysts?

## Introduction

Motivation, scope, and non-claims.

## Related Work Placeholder

Requires external literature review.

## Methodology

Telemetry adaptation, anonymization, graph construction, temporal modeling, candidate chain analysis, decision routing.

## System Architecture

Adapter -> event schema -> graph/temporal outputs -> model signals -> router -> dashboard.

## Experimental Setup

Controlled local datasets, synthetic lab benchmarks, hard-negative protocols, cold-start protocols, pilot sample pack.

## Results

{table}

## Discussion

Interpret results as prototype evidence, not production detection.

## Threats to Validity

Synthetic data, pseudo metadata, limited pilot samples, local environment, no live SOC feedback.

## Limitations

{blocks['non_claims_en']}

## Future Work

{blocks['future_work_en']}

## Conclusion

Cyber TGNN AI is a defensive analyst-support MVP for graph-temporal telemetry intelligence.
"""
    docs["academic_paper_outline_en.md"] = outline
    docs["academic_paper_outline_tr.md"] = outline.replace("# Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support", "# Cyber TGNN AI: SOC Analist Desteği İçin Graph-Temporal Güvenlik Telemetrisi Korelasyonu ve Kanıt Odaklı Karar Yönlendirme").replace("Requires external literature review.", "Harici literatür taraması gereklidir.").replace("## Research Questions", "## Araştırma Soruları")
    docs["project_abstracts.md"] = f"""# Project Abstracts

## Türkçe Kısa Özet

Cyber TGNN AI, güvenlik log exportlarını standartlaştıran, anonimleştiren ve graph-temporal ilişkilere dönüştüren savunma odaklı bir MVP/demo projesidir. Sistem, çok kaynaklı telemetriyi olay şemasına indirger, graph ve temporal edge çıktıları üretir, kontrollü benchmarklar üzerinde model sinyallerini karşılaştırır ve SOC analistleri için karar destek kartları sunar. Mevcut çalışma üretim hazır bir tespit sistemi değildir; APT tespiti, doğrulanmış ihlal veya aktör atfı iddiası taşımaz.

## Türkçe Genişletilmiş Özet

Cyber TGNN AI, parçalı güvenlik telemetrisini daha anlaşılır ve incelenebilir hale getirmek için geliştirilmiş bir savunma odaklı araştırma MVP'sidir. Proje; Cloudflare, Wazuh, Splunk, Nginx, Linux auth, Windows Security ve CICIDS tarzı kaynaklardan gelen export dosyalarını standart bir olay şemasına dönüştürür. Ardından anonimleştirme, preprocessing, graph construction, temporal edge generation, anomaly triage, candidate chain analysis ve evidence-aware decision router katmanlarını çalıştırır. Dashboard ve SOC decision card çıktıları, analistin inceleme yapmasına yardımcı olacak şekilde tasarlanmıştır. Güncel doğrulama sonucu `{validation} passed` seviyesindedir. Proje üretim hazır değildir; doğrulanmış saldırı, APT tespiti, aktör atfı veya otomatik response iddiası yoktur. Gelecek çalışmada gerçek pilot exportlar, daha büyük benchmarklar ve analist geri bildirimi hedeflenmektedir.

## English Short Abstract

Cyber TGNN AI is a defensive MVP/demo that standardizes exported security logs, anonymizes sensitive values, and converts telemetry into graph-temporal analyst-support outputs. It combines adapters, graph construction, temporal processing, controlled benchmarks, decision routing, and read-only SOC-style cards. It is not production-ready and does not claim APT detection, confirmed compromise, or actor attribution.

## English Extended Abstract

Cyber TGNN AI is a defensive research MVP for transforming fragmented security telemetry into graph-temporal evidence for analyst review. The project supports multiple exported telemetry formats, including Cloudflare-like firewall events, Wazuh-like alerts, Splunk-like CSV exports, Nginx-like web access logs, Linux authentication logs, Windows Security events, and CICIDS-style datasets. It standardizes records into a common event schema, anonymizes sensitive entities, builds graph and temporal edge outputs, evaluates controlled baseline and graph-temporal signals, and routes evidence into cautious SOC decision cards. Current validation is `{validation} passed`, and the pilot sample workflow generated, detected, and anonymized multiple synthetic sources. The system is designed for shadow-mode review and portfolio/research demonstration. It is not a production SOC platform, does not confirm compromise, does not perform actor attribution, and does not replace SIEM/SOAR workflows. Future work should focus on real pilot exports, external literature review, larger benchmark evaluation, analyst feedback, and privacy-preserving telemetry learning.

## Türkçe Anahtar Kelimeler

graph-temporal güvenlik, karar destek, SOC karar kartları, telemetri anonimleştirme, siber güvenlik MVP

## English Keywords

graph-temporal security, analyst support, SOC decision cards, telemetry anonymization, cybersecurity MVP
"""
    docs["pitch_narrative_tr.md"] = f"""# Cyber TGNN AI Pitch Narrative

## 30 Saniyelik Anlatım

Cyber TGNN AI, güvenlik loglarını graph-temporal ilişkilere dönüştüren ve analistler için gölge modda karar destek kartları üreten savunma odaklı bir MVP'dir.

## 1 Dakikalık Anlatım

Güvenlik ekipleri farklı araçlardan gelen logları birlikte yorumlamakta zorlanır. Cyber TGNN AI bu exportları standartlaştırır, anonimleştirir, ilişki grafı ve zaman pencereleri üretir, model sinyallerini karşılaştırır ve SOC analisti için aday inceleme kartları oluşturur.

## 3 Dakikalık Anlatım

Proje uçtan uca bir MVP olarak veri adaptasyonu, graph construction, temporal processing, anomaly triage, candidate chain analysis, decision router, dashboard ve handoff paketini birleştirir. Amaç üretim tespiti iddiası değil; araştırma, portfolyo, pilot hazırlık ve analist destekli review akışı sunmaktır.

## Problem

Telemetri parçalı, formatlar farklı, ilişki ve zaman bağlamı dağınıktır.

## Çözüm

Graph-temporal temsil ve karar yönlendirici ile aday olayları daha incelenebilir hale getirmek.

## Neden Şimdi?

SOC ekipleri daha fazla veriyle çalışıyor; açıklanabilir, kontrollü ve claim-safe karar destek katmanlarına ihtiyaç artıyor.

## Kim Kullanır?

Araştırmacılar, SOC analistleri, teknik yöneticiler, akademik değerlendiriciler ve pilot/demo inceleyicileri.

## Teknik Fark

Uçtan uca adapter, graph-temporal pipeline, candidate chain, hard-negative/cold-start değerlendirme, decision router ve claim-control release audit birlikte sunulur.

## Demo Akışı

Tek komut handoff, dashboard, SOC decision cards, pilot sample E2E ve release bundle.

## Sınırlılıklar

{blocks['non_claims_tr']}

## Pilot Planı

Gerçek exportlar anonimleştirilerek `data/pilot/raw/` içine yerleştirilir ve gölge modda değerlendirilir.
"""
    docs["portfolio_case_study.md"] = f"""# Cyber TGNN AI Portfolio Case Study

## Project Title

Cyber TGNN AI: Defensive Graph-Temporal Security Intelligence MVP

## Short Summary

{blocks['one_sentence_summary_en']}

## My Role

I designed and implemented the end-to-end MVP pipeline, adapters, graph/temporal outputs, benchmark workflows, decision router, dashboard exports, pilot intake, release package, and writing package.

## Problem

Security telemetry is fragmented across sources and difficult to review as connected behavior.

## Technical Architecture

Adapters -> schema normalization -> preprocessing -> graph/temporal outputs -> baseline/temporal signals -> decision router -> dashboard/handoff.

## Key Modules

Dataset adapters, preprocessing, graph builders, temporal builders, GNN-ready exports, TGNN-style memory MVP, anomaly scoring, candidate chain analysis, decision router, dashboard, pilot intake, release audit.

## Experiments

Controlled baseline comparisons, graph-enriched features, static graph prototype, neural temporal baselines, hard-negative benchmark, cold-start evaluation, pilot sample E2E.

## Results

{table}

## Dashboard

Read-only dashboard and decision router page show analyst-support outputs and caution language.

## What I Learned

The project shows the importance of evaluation protocols, identity memorization checks, uncertainty handling, claim control, and reviewer-friendly packaging.

## Limitations

{blocks['non_claims_en']} {blocks['limitations_en']}

## Future Work

{blocks['future_work_en']}
"""
    docs["contribution_and_novelty.md"] = f"""# Contribution And Novelty

## Honest Contribution Statement

Cyber TGNN AI contributes an end-to-end graph-temporal SOC analyst-support MVP that combines multi-source telemetry intake, temporal graph construction, candidate chain analysis, hard-negative benchmark workflows, cold-start evaluation, evidence-aware decision routing, SOC decision cards, claim-control auditing, and release handoff packaging.

## What Is Potentially Distinctive

- End-to-end integration from exported telemetry to reviewer-facing SOC decision cards
- Claim-safe release and writing package as part of the engineering workflow
- Explicit hard-negative and cold-start evaluation focus
- Pilot intake and anonymization workflow before real export validation

## What Is Not Novel

Graph construction, baseline ML, static graph features, temporal memory ideas, dashboarding, and MITRE-style possible mapping concepts are established areas. This project does not claim invention of those fields.

## What Needs Literature Comparison

External literature review is required before academic submission, especially around graph neural networks, temporal graph learning, intrusion detection, SOC decision support, and SIEM/SOAR workflows.

## What Needs Real Pilot Validation

Real anonymized pilot exports, analyst feedback, false-positive analysis, larger benchmark coverage, Docker validation, and deployment-hardening work remain future tasks.
"""
    docs["limitations_and_non_claims_master.md"] = f"""# Limitations And Non-Claims Master

- The system is not production-ready.
- The system does not claim APT detection.
- The system does not claim confirmed compromise detection.
- The system does not perform actor attribution.
- The system does not replace SIEM/SOAR platforms.
- The system does not execute automated response.
- Synthetic benchmark results are limited and controlled.
- CICIDS-derived graph outputs may use deterministic pseudo metadata and should not be treated as real topology.
- The pilot sample pack is synthetic.
- Real-world validation is still needed.
- Optional Docker support exists but Docker validation is not required and may be not validated.
- External literature review is required before academic submission.
"""
    docs["future_work_roadmap.md"] = """# Future Work Roadmap

## Short-Term

- Real pilot export validation
- Larger lab benchmark
- Better dashboard screenshots
- Demo video

## Medium-Term

- Real Wazuh/Splunk pilot
- Analyst feedback loop
- False-positive review
- Docker validation
- Model calibration expansion

## Long-Term

- Canonical TGN/TGAT experiments only if justified
- Larger real telemetry
- Production hardening
- SOC workflow integration
- Privacy-preserving telemetry learning
"""
    return docs


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

