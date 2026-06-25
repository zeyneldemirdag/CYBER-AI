# Project Abstracts

## Türkçe Kısa Özet

Cyber TGNN AI, güvenlik log exportlarını standartlaştıran, anonimleştiren ve graph-temporal ilişkilere dönüştüren savunma odaklı bir MVP/demo projesidir. Sistem, çok kaynaklı telemetriyi olay şemasına indirger, graph ve temporal edge çıktıları üretir, kontrollü benchmarklar üzerinde model sinyallerini karşılaştırır ve SOC analistleri için karar destek kartları sunar. Mevcut çalışma üretim hazır bir tespit sistemi değildir; APT tespiti, doğrulanmış ihlal veya aktör atfı iddiası taşımaz.

## Türkçe Genişletilmiş Özet

Cyber TGNN AI, parçalı güvenlik telemetrisini daha anlaşılır ve incelenebilir hale getirmek için geliştirilmiş bir savunma odaklı araştırma MVP'sidir. Proje; Cloudflare, Wazuh, Splunk, Nginx, Linux auth, Windows Security ve CICIDS tarzı kaynaklardan gelen export dosyalarını standart bir olay şemasına dönüştürür. Ardından anonimleştirme, preprocessing, graph construction, temporal edge generation, anomaly triage, candidate chain analysis ve evidence-aware decision router katmanlarını çalıştırır. Dashboard ve SOC decision card çıktıları, analistin inceleme yapmasına yardımcı olacak şekilde tasarlanmıştır. Güncel doğrulama sonucu `227 passed` seviyesindedir. Proje üretim hazır değildir; doğrulanmış saldırı, APT tespiti, aktör atfı veya otomatik response iddiası yoktur. Gelecek çalışmada gerçek pilot exportlar, daha büyük benchmarklar ve analist geri bildirimi hedeflenmektedir.

## English Short Abstract

Cyber TGNN AI is a defensive MVP/demo that standardizes exported security logs, anonymizes sensitive values, and converts telemetry into graph-temporal analyst-support outputs. It combines adapters, graph construction, temporal processing, controlled benchmarks, decision routing, and read-only SOC-style cards. It is not production-ready and does not claim APT detection, confirmed compromise, or actor attribution.

## English Extended Abstract

Cyber TGNN AI is a defensive research MVP for transforming fragmented security telemetry into graph-temporal evidence for analyst review. The project supports multiple exported telemetry formats, including Cloudflare-like firewall events, Wazuh-like alerts, Splunk-like CSV exports, Nginx-like web access logs, Linux authentication logs, Windows Security events, and CICIDS-style datasets. It standardizes records into a common event schema, anonymizes sensitive entities, builds graph and temporal edge outputs, evaluates controlled baseline and graph-temporal signals, and routes evidence into cautious SOC decision cards. Current validation is `227 passed`, and the pilot sample workflow generated, detected, and anonymized multiple synthetic sources. The system is designed for shadow-mode review and portfolio/research demonstration. It is not a production SOC platform, does not confirm compromise, does not perform actor attribution, and does not replace SIEM/SOAR workflows. Future work should focus on real pilot exports, external literature review, larger benchmark evaluation, analyst feedback, and privacy-preserving telemetry learning.

## Türkçe Anahtar Kelimeler

graph-temporal güvenlik, karar destek, SOC karar kartları, telemetri anonimleştirme, siber güvenlik MVP

## English Keywords

graph-temporal security, analyst support, SOC decision cards, telemetry anonymization, cybersecurity MVP
