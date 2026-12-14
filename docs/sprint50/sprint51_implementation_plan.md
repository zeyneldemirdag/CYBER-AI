# Sprint-51: Doğruluk Öncelikli Uygulama Planı

**Durum: planlandı, onay sonrası uygulanacak.** Sprint50A kaynak kodunu/veriyi/ağırlıkları/eski raporları değiştirmedi. Bu plan bütün geliştirmelerin aynı anda veya büyük eğitim başlatarak yapılmasını önermez.

## Aşama ve Kabul Kapıları

| Sıra | İş ve kapsam | Boyut | Kabul / durdurma kapısı | Dayanak |
|---|---|---|---|---|
| G0 | Sprint-27 label-derived ve ondan türeyen bilimsel performans iddialarını ayır; mevcut dosyaları silmeden provenance/trust işareti ekle | Dar mantık değişikliği; downstream incelemesi gerekli | Etiket/ground-truth inference'a ulaşmıyor; eski illustrative çıktılar trained-model kıyasına alınmıyor | `inductive_evaluation.py:143`, `src/run_sprint28_decision_router.py:80`, F01/F06 |
| G1 | Timestamp birimini açık sözleşme yap; çözünürlükten bağımsız Unix dönüşümü; entity last_seen'den gerçek delta; raw delta normalizasyon dışı | Birim düzeltmesi küçük, durumlu delta orta | ns/us/s/timezone/eşzamanlı/ilk-event testleri; float32'ye geçişten önce fark/mod; eski artifact korunup yeni sürüm dizini | `tensor_export.py:108`, `training.py:20`, `time_encoding.py:20`, F02 |
| G2 | Best checkpoint'i değerlendirme öncesi geri yükle; model+veri+mapping+scaler+threshold manifesti | Dar/orta | İn-memory best ile reload tahminleri CPU toleransında aynı; epoch/hash rapora girer; resume iddiası yoksa optimizer state zorunlu değil | `training.py:122`, runner :176, F04 |
| G3 | Gerçek mesaj/GRU görev gradyanı koruyan nedensel eğitim tasarla; sequential referans önce | Daha geniş eğitim/mimari işi | Sonraki olay kaybından önceki mesaj/GRU'ya gradyan; no-self-label/future; parametre güncelleme testi; optimize yol ancak eşdeğerse açılır | `optimized_temporal_training.py:56`, `memory_batching.py:26`, F03 |
| G4 | Unknown label gate; causal train/prefix feature; random fallback'i ayrı protokol/skip yap; subset/warm-up/scaler sırasını düzelt | Orta veri/evaluation değişikliği | Future-append invariance; unknown hiçbir yolda 0/1 olmaz; bütün modeller aynı scoring ve observation event listesi | `feature_builder.py:77`, `evaluate_baseline.py:109`, `experiment_dataset.py:56`, F05/F07/F08/F10 |
| G5 | Gerçek cold-start constructor davranışını forward'a bağla; train-frozen mapping ve learned/type/feature init'i gerçekten eğit/değerlendir | Mimari/öğrenme işi | Label'sız inference, unseen ID politikası, ilk-k event sonuçları; aynı modeli sadece isimle değiştirme yok | `neural_temporal_memory.py:43`, `:66`; Sprint-27 runner :147 |
| G6 | Ortak bilgi/kapasite bütçesi, FPR/precision kısıtlı validation threshold, AP/CM, geçerli runtime ölçümü, deney manifesti | Evaluation ve ölçüm işi | Test bir kez; majority kontrolleri; single-class NA; forward/replay/I/O ayrık; tüm başarısız koşular görünür | `evaluation.py:19`, runner :190, F09/F12/F13/F15 |
| G7 | Gerçek kronolojili küçük kaynak ve önceden sabit ablation pilot'u | Yeni deney, ayrıca onay/bütçe gerektirir | G0–G6 geçmeden yok; veri erişimi/lisans/etiket incelemesi tamam; her seed/model aynı test | `ablation_experiment_plan.md`, `dataset_integrity_audit.md` |

G0 sonuç güveni için ilk sıradadır. G1/G2 küçük kontrollerle paralel geliştirilebilir, fakat G3 çözülmeden hız optimizasyonu veya yeni temporal üstünlük iddiası çıkarılamaz. G5'in bütün stratejileri aynı sprintte yetişmezse kapsam daraltılıp yalnız gerçekten çalışan zero-memory baseline bırakılabilir; yapılmamış stratejiler applied olarak işaretlenmemelidir.

## Kapsam ve Geriye Uyumluluk

- Mevcut Sprint-1 dosya şeması ve eski çıktılar regression referansı olarak korunsun. Yeni export/experiment sürümü ayrı dizine yazılsın; örneğin onay sonrası `data/neural_temporal/<dataset>_v2/`, `reports/sprint51/<protocol>/<config>/<seed>/`. Bu dizinler Sprint50A'da üretilmedi.
- `src/gnn/tgnn_dataset.py` NumPy MVP ile `src/neural_temporal/` PyTorch modelinin isim ve rapor kökeni ayrıştırılsın. NumPy builder'ın deterministik belleği neural training olarak yeniden adlandırılmasın.
- Tam heterojen komşuluk/attention/temporal neighbor sampling tasarımı G1–G6 düzeltmelerinden ayrı mimari çalışmadır. Önce dürüst ve doğru bir baseline; sonra gerekçeli TGN/TGAT genişletmesi.
- SOC/UI salt okunur karar destek konumu korunsun. Bu plan otomatik response, Cloudflare/SIEM kural uygulama veya reklam tıklaması engelleme kapsamı açmaz.
- Gerçek veri için LANL/OpTC seçimi otomatik indirme izni sayılmaz. Özel loglar dış servise aktarılmasın; ham IP/user/host yerine denetim metrikleri yayımlansın.

## Önerilen Yeni Testler

1. `test_prediction_independent_of_ground_truth`: sabit X/checkpoint ile y/attack_type/stage değiştirildiğinde inference aynı.
2. `test_datetime_unit_invariance`: saniye/us/ns/timezone temsilinin aynı Unix saniye ve delta üretmesi.
3. `test_per_node_elapsed_time`: düğüm A/B tekrarları, farklı gerçek süreler, ilk olay ve tie örnekleri.
4. `test_future_append_prefix_invariance`: gelecekteki kayıtlar önceki feature/tahmin/bellek snapshot'ını değiştirmiyor.
5. `test_memory_message_gradient`: tekrar eden entity dizisinde görev loss'u mesaj/GRU parametrelerini gerçekten güncelliyor; sınıflandırıcı gradyanı tek başına yeterli değil.
6. `test_sequential_microbatch_equivalence`: aynı semantik ve kronolojiyle update/logit/gradient karşılaştırması; eşdeğer olmayan algoritma ayrı baseline.
7. `test_best_checkpoint_reload`: en iyi epoch ve reload tahmini, mapping/scaler/hash doğrulaması.
8. `test_unknown_label_quarantine`: unknown/empty/etiket dışı değer supervised hedefe dönüşmez.
9. `test_locked_splits_and_train_only_scaler`: subset önce seçilir; validation/test mutation scaler'ı değiştirmez; session/group sınırı korunur.
10. `test_actual_cold_start_strategy`: constructor seçimi gerçek init ve forward davranışını değiştirir; ground truth yok.
11. `test_threshold_uses_validation_only`: test label değişimi threshold'u değiştirmez; kısıt sağlanamazsa açık NA.
12. `test_runtime_scope_and_single_class_metrics`: ileri yayılım saat aralığı içinde, replay/I/O ayrı, tek sınıf metrikleri uygulanamaz.

Bunlar önerilen adlardır; bu sprintte dosya veya test eklenmedi. Mevcut 338 testin geçmesi bu davranışların tamamını test ettiği anlamına gelmez (`memory_leakage_check.py:9` çoğu alanı sabit True yazar).

## Deney ve Yayın Kararı

G0–G6 doğruluk testleri geçip kayıt altına alındıktan sonra G7 için sınırlı bütçe onayı istenmeli. Başarı tanımı F1'i yükseltmek değil, tekrar üretilebilir doğru karşılaştırma kurmaktır. Yeni sonuç eski sonucu doğrulamayabilir; negatif bulgu raporlanmalıdır.

Akademik submission-ready, production-ready veya full TGN/TGAT statüsü bu planla verilmez. Kaynakların insan doğrulaması, gerçek kronoloji/etiket değerlendirmesi, bağımsız pilot ve analist feedback'i halen ayrı kanıt gerektirir. `reports/feedback_evaluation/feedback_readiness_summary.json` feedback_count0; mevcut local real logs kurumsal pilot doğrulaması yerine geçmez.

## Beklenen Sprint-51 Teslimi

Onaylanan kod düzeltmeleri + odaklı testler; versioned veri/ayar/mapping/checkpoint manifesti; eski raporlara dokunmadan yeniden üretim kanıtı; yalnız izin verilen küçük pilot'un tamam/skip/invalid kayıtları; değişikliklerin bilimsel yorumlamaya etkisini anlatan fark raporu. Büyük veri, dashboard yenilemesi, otomatik müdahale veya bütün hyperparameter çarpımının eğitimi bu planın varsayılan teslimi değildir.
