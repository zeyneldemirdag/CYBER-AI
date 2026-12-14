# Sprint 50A: Kontrollü Ablation ve Deney Planı

**Durum: yalnız planlandı.** Aşağıdaki eğitimler/ablation'lar bu sprintte çalıştırılmadı. Amaç temporal modeli test setine göre kazandırmak değil, hangi bileşenin ne kattığını bağımsız ölçmektir. Önkoşul: F01–F05 doğruluk kapıları (`scientific_ml_audit.md`, `sprint51_implementation_plan.md`).

## Ortak Protokol

1. Gerçek zaman ve tutarlı anonim entity kimliği içeren sınırlı veri seç. LANL/OpTC önerileri ve etiket sınırlamaları `dataset_integrity_audit.md` içinde. Mevcut pseudo CICIDS yalnız regression/plumbing kontrolü; ana temporal başarı kanıtı değil. Mevcut sentetik lab yalnız mekanizma tanısı.
2. Dosya SHA-256, parser/sürüm, timezone/unit, kaynak lisansı, etiket kökeni, dahil/dışlanan kayıtlar ve exact split event listesi manifestte sabitlensin. Unknown kayıtlar negatif sayılmasın. Train/validation/test gerçek zaman sınırları ve aynı oturum/senaryo gruplarıyla ayrıştırılsın; aynı zaman grubunun sınırı aşma politikası açıklansın.
3. Bütün modeller aynı train/validation/test olaylarına, aynı gözlem anında erişilebilir olay özelliklerine ve aynı warm-up geçmişine sahip olsun. Bir modelin global geçmiş özelliği diğerinin belleğinin görmediği olaylardan gelmesin. Subset seçimi scaler fit'inden önce yapılsın. Validation/test özellikleri train istatistiğiyle dönüştürülsün.
4. Shared-entity chronological ve gerçekten unseen-entity protokolleri ayrı raporlansın. Unseen sözlük train'de dondurulsun; gelecek düğümün ID parametresi train'de öğrenilmiş gibi ele alınmasın. Statik model için açık UNK politikası; temporal için zero/type/feature init davranışı gerçekten forward'a bağlansın.
5. Hedef yalnız loss/evaluation kanalında bulunsun. Inference, label/attack_type/stage/scenario ground-truth sütunları olmadan çalışabilsin. Link-prediction negatif örnekleme bu ikili olay görevinin zorunlu parçası değildir; self-supervised görev eklenirse ayrı sprint/protokol gerektirir.
6. İlk doğruluk smoke koşusu seed42; karşılaştırma için eşleşmiş seed42/52/62, bütçe uygunsa72/82. Aynı seed'ler bütün modellere uygulanır; seed tek başına bağımsız veri tekrarı değildir. Eğitim dışı tek bir kilitli test, son validation seçiminden sonra bir kez değerlendirilir.
7. Checkpoint validation loss ile seçilip gerçekten geri yüklenir. Eşik validation'da, önceden yazılmış FPR/precision kısıtı altında seçilir; kısıt sağlanmazsa NA/başarısız-kısıt raporu, testte eşik gevşetme yok. Kontrolsüz F1 maksimumu ayrıca diagnostic olarak gösterilebilir.
8. AP, F1, precision, recall, FPR, TN/FP/FN/TP, normal/pozitif destek, PR eğrisi, seçilen eşik, seen/unseen altgruplar, seed dağılımı ve güven aralığı raporlansın. Normal sınıf yoksa FPR NA; tek sınıfta AP/AUC karşılaştırması uygulanamaz olarak işaretlensin. Majority/always-normal/always-positive kontrolleri zorunlu olsun.

## Deney Matrisi

Her satır tek faktörün etkisini sınar. Önce aynı veri/boyutta tam baz model, sonra bir bileşen değişsin. Aşağıdaki beklenen çıktı dosyaları **gelecek deney artefact türleridir**, bu sprintte üretildikleri iddia edilmez.

| ID | Deney / hipotez | Veri ve bağımlılık | Beklenen çıktı | Değerlendirme |
|---|---|---|---|---|
| E00 | Majority baseline: yüksek pozitif oranı F1'i şişirebilir | Ortak kilitli etiket/split | Sabit karar CM/AP-support notu | Öğrenilmiş model gerçekten bu tabanı geçiyor mu; FPR |
| E01 | MLP: olay özellikleri tek başına yeterli olabilir | Aynı nedensel özellikler; label hariç; F01/F05 | Config, best checkpoint, val/test prediction, geçmiş | AP/F1/FPR, parametre/süre; null model |
| E02 | Static embedding: entity ID bilgisi artış sağlayabilir | Train-frozen ID/UNK; aynı edge/time bilgisi | E01'e ek mapping/hash | Same-information ve matched-capacity sonuçlarını ayrı ver |
| E03 | Temporal memory: öğrenilen geçmiş mevcut olayı iyileştirir | Gerçek delta, tekrar eden entity; F02/F03/F04 | Checkpoint ve replay policy, memory-gradient denetimi | E01/E02'ye eşleşmiş AP farkı ve FPR-kısıtlı recall |
| E04 | Yalnız time encoder kapalı: öğrenilmiş zaman projeksiyonu katkısı | E03; explicit encoder flag | Aynı özellikler, sıfır time embedding | Gerçek saat farkı feature'larının kaldığını belirt; tüm zaman yok testi değil |
| E05 | Tüm saat/süre girdileri kapalı: sıra belleğinden bağımsız zaman katkısı | E03; delta/hour/time feature'ları da çıkar | Değişmiş feature schema | E04 ile karıştırma; E03'e paired AP/recall farkı |
| E06 | Node memory kapalı: dinamik durumun katkısı | E03; hem okuma hem güncelleme kapalı; aynı edge/time/features | Flag ve etkin parametre envanteri | Belleksiz null ile gerçek bellek katkısı; dummy aynı input boyutu |
| E07 | Edge-type embedding kapalı: ilişki türü katkısı | E03; türle türemiş feature'lar açıklansın | Sıfır edge embedding, aynı split | AP/FPR; label-proxy event türleri için ayrıca risk kontrolü |
| E08 | Gerçek delta vs eski count-delta: hata etkisi | Aynı **gerçek kronolojik** küçük veri; eski yol yalnız diagnostic | İki açık delta sözleşmesi | Validation diagnostic; yanlış yol yayın baseline'ı yapılmaz |
| E09 | Memory16/32/64/128: kapasite vs genelleme/maliyet | Önce F03 kapısı; sabit diğer boyutlar | Parametre/RAM/latency tablosu | AP/FPR-kısıtlı recall ve maliyet Pareto'su; testte boyut seçimi yok |
| E10 | LR/decay: öğrenme bütçesi sonucu etkiliyor | Önceden sınırlanmış validation bütçesi | Trial listesi ve seçilen config | LR {1e-4,3e-4,1e-3}; decay {0,1e-5,1e-4}; tüm modeller benzer tuning bütçesi |
| E11 | Chronological vs unseen: ID ezberleme etkisi | Aynı kaynak, ayrı group/identity split; gerçek unseen | Mapping/overlap/seen-unseen CM | Kimlik dışı genelleme, first-k olay recall/FPR |
| E12 | Gerçek zaman vs kontrollü zaman bozulması | E03; yalnız train/val araştırma diagnostic'inde belirlenmiş bozma | Seed ve bozulma manifesti | Zaman etkisinin gerçekten ölçülmesi; bozuk zamanı gerçek veri diye sunma |
| E13 | Replay vs reset: geçmişe erişim katkısı | Aynı scoring olayları, no-grad geçmiş; F02/F05 | Warm-up event listesi ve ayrı süre | Geçmiş olay/etiket politikası; cold-start ile ayrı rapor |
| E14 | Static ID maskesi / temporal kimliksiz özellik | E02/E03; aynı ortak input, tekilleştirme açık | ID politika ablation'ı | ID faydası ve görünmeyen varlık başarımı; tüm düğümleri tek UNK'ya çökertmenin etkisi |
| E15 | Sequential vs optimize: aynı öğrenme işini yapıyor mu | İlk olarak küçük deterministik tekrar eden düğüm fixture'ı; gerçek eğitimden önce | Logit/update/gradient eşdeğerlik kaydı | Task gradient koparsa hız benchmark'ı iptal; tolerans önceden belirli |

E10 için 9 kombinasyon × bütün boyut/seed/protokollerin kartesyen çarpımı otomatik başlatılmamalı. Önce küçük doğruluk ve validation pilot'u, sonra bütçesi onaylanmış adaylar; her model için seçme fırsatı sayısı kaydedilmeli. AdamW/Optuna bu planda yapılmış iş değildir; eklenirse karşılaştırma kapsamı ve gerekçesi ayrıca onaylanmalıdır.

## Sonuç Ölçütleri

**İşlevsel geçiş:** Etiket değiştirme/çıkarma tahmini etkilemez; geçmiş prefix'i gelecek append'iyle değişmez; zaman birimi ve gerçek delta doğru; best checkpoint reload eşdeğer; mesaj/GRU görev gradyanı var; gerçek unseen politikası uygulanmış; unknown eğitim etiketi olamaz.

**Bilimsel başarı:** Önceden tanımlanan aynı veri/protokolde temporal katkının AP ve kabul edilebilir FPR'de recall açısından tutarlı olup olmadığını ölçmek. Sonuç negatif olabilir. Yalnız F1 artışı yeterli değil. Mutlak "en az %X başarı" mevcut kanıttan türetilmedi; hedef performans güvenlik kullanımının alarm bütçesiyle danışman/analist tarafından belirlenmeli.

**İstatistik:** Seed ortalama/std ve tek tek değerler; eşleşmiş model farkları. Zaman/senaryo blok bootstrap güven aralığı planlanmalı; IID event bootstrap, yüksek olay bağımlılığında iyimser olabilir. Üç seed küçük örneklemdir; anlamlılık garantisi yok. Tek seed sonuçlarına std0 doldurmak yerine NA. Aynı veri kopyaları yeni bağımsız deney değil.

**Maliyet:** Model init, train forward/backward, validation replay, test warm-up, scoring, postprocess ve I/O ayrı. Etkin epoch/event-update sayısı, cihaz/threads, parametre sayısı, CPU/GPU peak ölçülmüşse belirtilsin; ölçülmediyse NA. Hızlanma ancak nedensellik ve öğrenme eşdeğerliği geçerse raporlansın.

## Durdurma Kuralları

- Hedef sızıntısı veya yanlış timestamp birimi → koşu geçersiz; skor karşılaştırılmaz.
- Normal/pozitif sınıf yetersizliği → o görev için safe-skip; random fallback ile temporal iddiası kurtarılmaz.
- Teste bakılarak eşik/feature/seed seçimi → test artık validation olarak kabul edilir; yeni bağımsız test gerekir.
- Yanlış GRU gradyanı veya parametre değişmemesi → optimize hız sonucu yayımlanmaz.
- Veri erişimi/lisans veya özel telemetri izni belirsiz → indirme/paylaşım/eğitim durur.

## Mevcut Kanıtla İlişki

Planın nedeni: `training.py:20` count-delta; `optimized_temporal_training.py:56` detach; `training.py:122` checkpoint; `evaluation.py:19` F1 eşiği; `reports/neural_temporal_ablation/ablation_results.csv` yalnız11/90 tamamlanan koşu; `reports/sprint50/source_and_protocol_evidence.json` yinelenen protokoller. Bunlar düzeltmelerin sonucu değil, deney tasarımının dayanağıdır.
