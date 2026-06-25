# Cyber TGNN AI Başvuru Raporu

## 1. Proje Özeti

Cyber TGNN AI, güvenlik telemetrisini graph-temporal ilişkilere dönüştüren ve SOC analistleri için karar destek çıktıları üreten savunma odaklı bir MVP/demo projesidir. Proje, tamamlanan MVP çıktılarından ölçülebilir bir yazılım ve demo paketi üretir. Güncel doğrulama sonucu `227 passed` olarak kaydedilmiştir.

## 2. Problem Tanımı

Güvenlik kayıtları farklı araçlardan parçalı biçimde gelir; ilişkileri, zamanlamayı ve belirsizliği birlikte değerlendirmek zordur. Özellikle çok kaynaklı telemetride IP, kullanıcı, host, süreç ve olay ilişkilerini zaman boyutuyla birlikte incelemek manuel olarak zorlaşır.

## 3. Çözüm Yaklaşımı

Proje, logları standartlaştırır, anonimleştirir, graph-temporal yapılar üretir ve sonuçları gölge modda incelenebilir karar kartlarına dönüştürür. Sistem veri adaptasyonu, preprocessing, graph üretimi, temporal edge üretimi, kontrollü benchmark, karar yönlendirme ve dashboard/handoff katmanlarını bir araya getirir.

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

| Area | Result |
| --- | --- |
| Validation | 227 passed |
| Decision router F1 | 0.915702479338843 |
| Best single model F1 | 0.896904288554388 |
| High-confidence precision | 0.9382716049382716 |
| Pilot sample E2E | completed |
| Release bundle created | True |


Karar yönlendirici tarafında router F1 `0.915702479338843`, en iyi tekil model F1 `0.896904288554388`, high-confidence precision `0.9382716049382716` olarak raporlanmıştır. Bu bulgular kontrollü değerlendirme çıktılarıdır.

## 9. Decision Router ve SOC Karar Kartları

Decision router, model sinyallerini ve belirsizliği birlikte değerlendirerek analist destekli SOC karar kartları üretir. Kartlar doğrulanmış olay iddiası değil, inceleme önceliklendirme çıktısıdır.

## 10. Pilot Intake ve Anonimleştirme Altyapısı

Pilot sample E2E durumu `completed` olarak raporlanmıştır. Örnek pakette `6` sentetik dosya üretilmiş, schema detection ve anonimleştirme akışı test edilmiştir.

## 11. Demo ve Release Durumu

Release bundle oluşturma durumu `True` olarak raporlanmıştır. Sprint-34 ile portable demo, scriptler, repository hygiene audit ve reviewer dokümantasyonu eklenmiştir.

## 12. Yenilikçi Yönler

Yenilik, tek bir algoritma iddiasından ziyade uçtan uca, claim-safe ve graph-temporal SOC analyst-support akışının bir MVP içinde birleştirilmesidir.

## 13. Sınırlılıklar

Sistem üretim hazır değildir; APT tespiti, doğrulanmış ihlal, aktör atfı, SIEM/SOAR yerine geçme veya otomatik engelleme iddiası taşımaz. Mevcut sonuçlar kontrollü/sentetik örnekler, sınırlı pilot paketleri ve yerel benchmark çıktılarıyla sınırlıdır; gerçek saha doğrulaması gereklidir.

## 14. Gelecek Çalışmalar

Gelecek çalışma; gerçek pilot export doğrulaması, daha geniş benchmarklar, analist geri bildirimi, Docker doğrulaması ve gerekçeli ise kanonik TGN/TGAT deneylerini kapsar.

## 15. Sonuç

Cyber TGNN AI, güvenlik telemetrisini ilişki ve zaman bağlamında incelemek için güçlü bir MVP/demo paketi sunar. Sonuçlar karar destek niteliğindedir ve saha doğrulaması gerektirir.
