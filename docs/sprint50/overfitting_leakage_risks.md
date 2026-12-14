# Sprint 50A: Overfitting ve Veri Sızıntısı Riskleri

"Doğrulandı" kodda veya mevcut dosyada gösterilen olgudur. "Risk" olası etkiyi, "hipotez" deneyle sınanması gereken açıklamayı belirtir. Aşağıdaki kontroller bu sprintte kaynak koda eklenmedi.

## Risk ve Kontrol Matrisi

| ID / önem | Somut kanıt ve durum | Mevcut kontrol | Eksik kontrol / sonraki test |
|---|---|---|---|
| F01 / P0 | **Hedef sızıntısı doğrulandı.** Sprint-27 olasılığı `0.42 * label_binary` içeriyor. `src/neural_temporal/inductive_evaluation.py:138`, `:143` | Validation threshold var; hedefe bağlı tahmini temizleyemez | Etiket değiştirildiğinde model tahmini sabit kalmalı; etiket inference imzasından çıkarılmalı; gerçek fit/predict kökeni zorunlu |
| F06 / P1 | **Downstream kapsamı doğrulandı.** `reports/decision_router/standardized_predictions.csv` içindeki 8.910 satırın 5.748'i `inductive_cold_start` kaynaklı | Router model/protocol gruplarını koruyor (`src/decision_layer/decision_router.py:63`) | Kaynağa güven derecesi ve trained/illustrative alanı; etiket türevi kaynaklar değerlendirmeden dışlanmalı |
| F02 / P1 | **Zaman hataları doğrulandı.** Delta=standartlaştırılmış sayaç; mevcut CICIDS numeric zaman /1000 | Metin zamanına göre ilk sıralama var | Düğüm last_seen ve birim testi; ns/us/s eşdeğerliği; önceki olay tahminini gelecek append'i değiştirmemeli |
| F03 / P1 | **Optimize yolda görev gradyanı kesiliyor.** `optimized_temporal_training.py:56`, `memory_batching.py:26` | Kronoloji/çakışma kontrolü var | Mesaj ve GRU gradyanı/parametre güncellemesi; eşdeğer sequential/microbatch nedensellik testi |
| F04 / P1 | **Best checkpoint kullanılmıyor.** `training.py:122` kaydeder, runner `:176` son ağırlığı değerlendirir | Validation-loss erken durdurma | Reload ve sabit CPU örneklerinde aynı olasılık; seçilen epoch/hash raporu |
| F05 / P1 | **Eski tabular/statik model özelliklerinde toplu gelecek bağlamı var.** `src/ml/feature_builder.py:77`, `src/gnn/graph_exporter.py:118`, `src/gnn/static_graph_dataset.py:16` | Label/attack_type özellik listesinden ayrılıyor | Future-append altında önceki feature sabitliği; train/prefix-only degree/frequency; retrospective ve predictive raporu ayır |
| F07 / P1 | **Bazı eski baseline'larda random fallback var.** `src/ml/evaluate_baseline.py:109`, `src/gnn/evaluate_tgnn.py:80` | Kronolojik ayırma ilk tercih | Sınıf yetersizse safe-skip veya ayrı non-temporal protokol; geçmişle hesaplı özellikleri random split ile performans kanıtı yapma |
| F08 / P1 | **Unknown etiket dönüşümü tutarsız.** `tensor_export.py:112` attack dışını0, `src/gnn/graph_exporter.py:179` normal dışını1 | Sinirsel hazır veri setinde label-like sütun adı kontrolü | Yalnız doğrulanmış normal/attack gözetimli; unknown quarantine; etiket kökeni/kaynak etiket yetkisi; unknown=normal veya attack yapan test reddedilmeli |
| F09 / P2 | **Kimlik kapasitesi ve temsil eşit değil.** Statik iki ID tablosu, temporal sıfır bellek; `models/static_embedding_baseline.py:20` | Transductive overlap belgeleniyor | Aynı bilgi/parametre bütçesi; ID maskesi; gerçekten unseen mapping; entity/scenario split |
| F10 / P2 | **Normalization/cap ve history farkı doğrulandı.** 97.731 train'de fit, 2.048 ile öğrenme; tam geçmiş sayaçları ama parça replay | Ölçek fit'i yalnız train (`experiment_dataset.py:56`) | Önce subset seç; train-only scaler; model/özellik için aynı warm-up akışı; subset hash ve görülen event listesi |
| F11 / P2 | **İki audit'in bazı alanları ölçüm değil sabit.** `memory_leakage_check.py:9`, `leakage_audit.py:62` | Olay ID/edge overlap ve feature-adı kontrolleri gerçek hesaplanıyor | Sabit True yerine fixture/mutasyon sonuçları, kapsam ve NA; başarısız örnekleri gerçekten yakalayan test |
| F12 / P2 | **Tamamlanmamış ablation.** 90 koşudan11 tamam, yalnız seed42; `reports/neural_temporal_ablation/ablation_results.csv` | Skipped durumları dosyada var | Tamamlanmayan koşuya std0/kararlılık yorumu yok; ortak tamamlanan koşullarda çoklu seed |
| F13 / P2 | **F1-only eşik çoğunluk çökmesini gizliyor.** Sprint-24B MLP/temporal tüm test pozitif | Eşik validation'da seçiliyor (`evaluation.py:19`) | Majority baseline, normal FPR, precision/recall, AP; validation'da önceden belirlenmiş FPR/precision kısıtı |
| F14 / P2 | **Kalibrasyon için validation girdisi yok.** Loader yalnız test CSV'leri alıyor (`src/decision_layer/prediction_loader.py:58`) | `calibration.py:40` validation yoksa skip ediyor; testte fit etmiyor | Gerçek validation tahminlerini ayrı güvenli kanaldan yükle; calibration yalnız validation'da fit; test bir kez |
| F15 / P2 | **Zaman/metrik alanı yanlış yoruma açık.** Baseline inference saati prediction'dan sonra; pr_auc=AP | Lab/ablation forward süreleri ayrı ölçüyor | Gerçek forward/replay/I/O ayrı ölçüm; AP adı ve tek sınıfta NA; peak memory ölçülmediyse boş |

## F01: Neden Kesin Bir Sızıntı?

`evaluate_inductive_predictions` `inductive_evaluation.py:31` üzerinden `_deterministic_probabilities` çağırır; bu fonksiyon model ağırlığı veya checkpoint okumaz. `label_binary` girdinin doğrudan bileşenidir. Sabit özellik/seed altında yalnız etiketi 0→1 çevirmek olasılıkları üç örneğin her birinde **+0.42** değiştirdi. Kanıt: `reports/sprint50/in_memory_audit_probes.json::inductive_label_flip`.

Bu sızıntı, "modelin train sırasında etiketi kullanması" gibi normal öğrenme değildir: **değerlendirme olayının gerçek etiketi tahminin kendisinde kullanılıyor.** O yüzden bu raporlardaki cold-start strateji/model sıralaması gerçek öğrenilmiş genelleme sonucu sayılamaz. `src/run_sprint27_inductive_cold_start.py:143` hesaplanan init özelliklerinin varlığı bunu değiştirmez; `:147` aynı formül değerlendiricisine gider. Runner'daki sabit `SPRINT26_UNSEEN_DROP=-0.3407` (`:22`) de yeni bağımsız ölçüm değildir.

Sprint-28'in varsayılan girdileri bu kökü içerir (`src/run_sprint28_decision_router.py:80`). Kanıt sayımı `reports/sprint50/downstream_provenance.json`: 5.748 label-derived, 1.755 hard-negative, 1.407 lab; tümü test. Bütün downstream modüllerin bozuk olduğu söylenemez; standartlaştırma/policy testleri yine anlamlı olabilir. Fakat karışık kaynaktan bilimsel model/kalibrasyon üstünlüğü savunulamaz.

## Gelecek Bilgisi ile Geçmiş Bağlamını Ayırma

`tensor_export.py::build_historical_features:31` sayaç/komşuları mevcut olaydan **önce** okur, sonra günceller; veri kronolojik tutulursa bu nedensel bir özelliktir. Train/val/test'i birleştirip sıralı geçmiş oluşturmak tek başına label leakage değildir. Validation geçmişinin testten önce etiketsiz replay edilmesi online senaryoda geçerli olabilir (`training.py:45`).

Buna karşılık `src/ml/feature_builder.py:77` tüm dosyadaki frequency istatistiklerini split'ten önce hesaplar. `graph_exporter.py:118` tam graf derecesini; `src/anomaly/graph_temporal_anomaly.py:264` tam batch nadirlik/pencere ve normalize skorlarını kullanır. `src/correlation/temporal_event_linker.py:147` de varlık frekansını tüm batch'ten alır. **Retrospektif triage için bu doğrudan hata değildir**; aynı skorlarla geleceği görmeden online detection başarısı ölçüldüğü söylenirse uygunsuzdur. Online versiyonun geçmiş-prefix hesabı ayrı olmalıdır.

Rastgele split, önceden çıkarılmış geçmiş özellikleriyle birlikte kullanılırsa eğitim örnekleri kronolojik olarak testten sonrasını içerebilir. `stratified_fallback` açıkça ayrı etiketlenmeli; aynı sonuç "temporal test" diye sunulmamalıdır. Sonraki split'in validation'ı atlayıp iki parçaya bölündüğü klasik protokoller, üç parçalı sinirsel protokolle doğrudan aynı deney değildir.

## Olay ve Varlık Örtüşmesi

Sprint-24B seçilen train/val/test arasında aynı `source_log_id` örtüşmesi 0. Düğüm örtüşmeleri train–val20, train–test32, val–test14. Kanıt: `reports/sprint50/cicids_baseline_data_checks.json`. Shared entity, transductive değerlendirmede kabul edilebilir; yanlışlıkla otomatik leakage denmemeli. Strict inductive iddiası içinse unseen düğüm/mapping/normalizasyon protokolü gerekir.

Event ID'nin olmaması yakın kopya, aynı oturum, aynı senaryo veya aynı saldırı bölümünün sızmadığını kanıtlamaz. Process/session/campaign bazlı group split ve hash/semantic duplicate kontrolü henüz yeterli kanıtla mevcut değil. Aynı shared/hard-focus veri dosyalarının ayrı isimleri bağımsız validasyon sayılmaz (`reports/sprint50/source_and_protocol_evidence.json`).

## Overfitting Hakkında Söylenebilenler

- 84 eğitim geçmişinin18'inde validation minimumu son epoch'tan öncedir. Örneğin optimize conflict-aware train loss yaklaşık0.342201→0.341297 düşerken validation loss best0.400862'den son0.403363'e yükselir. Bu uyumsuzluk/overfitting belirtisi olabilir; kopuk gradyan, farklı dağılım ve ayarlara da bağlı olabilir. `reports/sprint50/training_history_audit.csv`.
- Temporal baseline'ın her şeye pozitif demesi overfitting kanıtı değildir; underfitting, zayıf ayrıştırma veya eşik/sınıf dağılımı etkileşimi olabilir. AP'nin sıfırdan büyük oluşu da doğru çalışma eşiğinde kullanılabilirlik garantisi vermez.
- ID masking deneyinde statik F1 `0.945813→0.862222`, AP `0.918659→0.746826` düşer (`reports/neural_temporal_ablation/node_identity_ablation.csv`). Bu ID bilgisine bağımlılığın işaretidir; gerçek IP ezberleme veya etiket sızıntısını tek başına kanıtlamaz. Pseudo-host port temsili ölçümü kolaylaştırmış olabilir.
- Sprint-26 unseen temporal F1 seed'ler arasında `0.766667, 0.102564, 0.677419`; AP yine yüksek olabilir. Kalibrasyon/eşik dağılımı ve cold-start genelleme kararsızdır. `reports/hard_negative_benchmark/unseen_entity_test/small/per_seed_metrics.csv`.

Sonuç: **Overfitting'in olmadığı doğrulanmadı; kapsamı ve nedenleri kontrollü deneylerle ayrıştırılmalı.** Mevcut zayıf/olumsuz sonuçlar gizlenmemeli; öngörülen düzeltmelerin F1'i artıracağı vaat edilmemeli.
