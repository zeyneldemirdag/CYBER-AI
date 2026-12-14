# Sprint 50A: Model Karşılaştırma Kanıtları

Yeni model eğitilmedi. Aşağıdaki sayılar eski metrik/prediction dosyalarından alındı veya confusion matrix'ten hesaplandı. FPR = FP/(FP+TN). `pr_auc` alanı bu sinirsel yollarda **average precision (AP)** anlamındadır (`src/neural_temporal/evaluation.py:36`). Ortalama/standart sapma seed'ler arasındadır; güven aralığı veya bağımsız veri seti tekrarı değildir.

Makinece okunabilir: `reports/sprint50/model_comparison_evidence.csv` (81 kayıt; protokol, ölçek, seed, kaynak, confusion matrix, FPR, runtime geçerliliği). Sprint-27 label-derived sayıları bu öğrenilmiş model tablosuna **alınmadı**.

## 1. Sprint-24B: Asıl 0,94 / 0,85 Karşılaştırması

Kaynak: `reports/neural_temporal_baseline/model_comparison.csv`, `per_seed_metrics.csv`, `<model>/seed_<seed>/test_metrics.json`, `experiment_config.json`. Seçili 2.048/512/512 train/validation/test; seed42/52/62; CPU. Mevcut predictions dosyalarında aynı event ID ve gerçek etiketler kullanılıyor (`reports/sprint50/source_and_protocol_evidence.json`). Veri/scaler/checkpoint hash manifesti tarihsel koşuya bağlanmadığından bütün üretim koşullarının byte düzeyinde aynı olduğu kanıtlanmış değil.

| Model | Precision ort. | Recall ort. | F1 ort. ± std | AP ort. ± std | Parametre | Eğitim sn ort. |
|---|---:|---:|---:|---:|---:|---:|
| MLP | 0.740234 | 1.000000 | 0.850730 ± 0.000000 | 0.857080 ± 0.005804 | 4.801 | 0.737 |
| Static embedding | 0.889947 | 0.995602 | 0.939809 ± 0.001909 | 0.938969 ± 0.012336 | 240.033 | 1.151 |
| Neural temporal memory | 0.740234 | 1.000000 | 0.850730 ± 0.000000 | 0.856920 ± 0.007456 | 55.073 | 136.556 |

Bu tek protokolde statik-temporal ortalama F1 farkı `0.0890791`, yani **8,91 yüzde puanı**. Fark evrensel değil. Eğitim süresi gerçek ölçümdür fakat farklı epoch sayısı/iş yükü içerir; eşit öğrenme işine normalize edilmiş hız deneyi değildir. Raporlanan inference süresi yanlış yerde başlatılan saat nedeniyle model latency'si değildir (`src/run_sprint24b_neural_temporal_baseline.py:189`, `:190`).

### Sınıf Dağılımı ve Confusion Matrix

Testte normal133, attack379 (pozitif oran0.740234). Üç temporal ve üç MLP koşusu **tüm test kayıtlarını attack** seçmiştir.

| Model / seed | TN | FP | FN | TP | FPR | Seçilen validation eşiği |
|---|---:|---:|---:|---:|---:|---:|
| MLP /42,52,62 (her biri) | 0 | 133 | 0 | 379 | 1.000000 | 0.10 |
| Temporal /42,52,62 (her biri) | 0 | 133 | 0 | 379 | 1.000000 | 0.10 |
| Static /42 | 88 | 45 | 3 | 376 | 0.338346 | 0.15 |
| Static /52 | 86 | 47 | 0 | 379 | 0.353383 | 0.10 |
| Static /62 | 85 | 48 | 2 | 377 | 0.360902 | 0.15 |

Her-şeye-pozitif F1 `2*379/(2*379+133) = 0.8507295` ile birebir eşleşir. Temporal F1 std=0, kararlı iyi öğrenme değil aynı karara çökme göstergesidir. AP'lerin seed'e göre değişmesi farklı sıralama üretilebildiğini gösterir; seçilen eşikte kullanılabilir düşük yanlış alarm performansı yoktur. Statik model daha iyi ayrıştırır ancak yaklaşık %34–36 normal yanlış alarmı da iyi SOC performansı sayılamaz.

### Karşılaştırılabilirliğin Sınırı

- Aynı test olayları var; fakat statik model daha büyük ve ID embedding'leri kullanıyor. Temporal model aynı ID'lere doğrudan parametre tablosuyla erişmiyor (`models/static_embedding_baseline.py:20`, `models/neural_temporal_memory.py:66`).
- Statik modelde de zaman encoder'ı ve sekiz geçmiş özellik var: zaman bilgisi olmayan gerçek bir null model değildir.
- CICIDS metadata'sı yapay; kaynak Event düğümleri tekil; model tam heterojen grafı işlemiyor. Gerçek kronolojiye öğrenilmiş üstünlük çıkarılamaz.
- Yanlış delta ve mevcut numeric zaman artifact'ı, checkpoint geri yükleme eksikliği sonuç güvenini sınırlar. Artifact ile tarihsel koşu arasında veri hash bağlantısı yok; belirli geçmiş F1'in kaç puanını hangi hata açıkladığı bilinmiyor.

## 2. Sprint-25: Sentetik Lab Small

Veri1.000 olay, train700/validation150/test150. Test attack119/normal31. Kaynak: `data/neural_temporal/lab_benchmark_small/`, `reports/lab_benchmark_evaluation/small/model_comparison.csv`, `per_seed_metrics.csv`. Seed42/52/62. Mimari boyutlar Sprint-24B'den farklıdır.

| Model | Precision ort. | Recall ort. | F1 ort. ± std | AP ort. | Eğitim sn ort. |
|---|---:|---:|---:|---:|---:|
| MLP | 0.792381 | 0.899160 | 0.836863 ± 0.082958 | 0.871503 | 0.392 |
| Static embedding | 0.871955 | 0.935574 | 0.901970 ± 0.027230 | 0.971346 | 0.479 |
| Temporal memory | 0.841840 | 0.966387 | 0.899050 ± 0.034592 | 0.951562 | 28.909 |

Statik-temporal fark yaklaşık0,29 puan, 8,91 puan değil. Temporal seed42 FPR1.0 iken recall0.94958; tüm normalleri yanlış alarm yapması ciddidir. Küçük testte birkaç olay metriği çok değiştirebilir. Mevcut seed/CM/FPR ayrıntıları denetim CSV'sinde tutuldu; yalnız ortalama F1'e bakılmamalıdır.

## 3. Sprint-26: Shared ve Unseen Ayrı Protokoller

Her small veri420 olay, train294/validation63/test63; test attack37/normal26. Kaynaklar `reports/hard_negative_benchmark/<protocol>/small/model_comparison.csv` ve `per_seed_metrics.csv`.

| Protokol | Model | F1 ort. ± std | AP ort. |
|---|---|---:|---:|
| shared_entity_chronological | MLP | 0.770833 ± 0.000000 | 0.754520 |
| shared_entity_chronological | Static | 0.916278 ± 0.007001 | 0.974504 |
| shared_entity_chronological | Temporal | 0.954200 ± 0.039842 | 0.980400 |
| unseen_entity_test | MLP | 0.770833 ± 0.000000 | 0.766164 |
| unseen_entity_test | Static | 0.856250 ± 0.063431 | 0.956859 |
| unseen_entity_test | Temporal | 0.515550 ± 0.360429 | 0.944638 |

Shared protokol temporal lehine sinyal verir, fakat sentetik ve küçük; unseen protokol kararsızdır. Unseen temporal seed42/52/62 F1 `0.766667/0.102564/0.677419`. Validation'da seçilen eşik dağılım değişiminde recall'u düşürebiliyor; yüksek AP bunu tek başına çözmüyor. Bu sonuç "TGNN işe yaramıyor" veya "TGNN üstün" genellemesini desteklemez.

`hard_negative_focus` ile shared temporal veri çerçevesi aynı olduğundan bu iki raporu iki bağımsız doğrulama diye saymak doğru değil (`reports/sprint50/source_and_protocol_evidence.json`). Tiny koşullar yalnız tek seed ve çok küçük test içerir; small karşılaştırmasına seed tekrarı olarak katılmadı.

## 4. Sprint-24C Ablation: Tamamlanan Kısım

`reports/neural_temporal_ablation/ablation_results.csv`:90 satır,11 tamamlandı,79 atlandı. Tamamlananların tümü seed42. Temporal small/medium tamamlanmadı. Std0 yazılması çoklu seed kararlılığı değildir.

| Tiny temporal ablation | F1 | AP | Anlam |
|---|---:|---:|---|
| full_temporal_memory | 0.850730 | 0.866114 | Her olay pozitif |
| no_time_encoding | 0.850730 | 0.865572 | Öğrenilmiş time projeksiyonu kapalı; bütün zaman/sayaç bilgisi çıkarılmış değil |
| no_edge_type_embedding | 0.850730 | 0.751943 | Tür bilgisi sıralamayı etkiliyor olabilir |
| no_structural_features | 0.850730 | 0.713309 | Özellikler sıralamayı etkiliyor olabilir |
| reset_memory_per_split | 0.850730 | 0.865076 | Geçmiş replay farkı bu küçük koşulda AP'de az |

F1'in aynı kalması bellek/zamanın hiçbir koşulda işe yaramadığını kanıtlamaz; eşik çökmesi etkileri saklıyor. Tiny temporal ile medium statik `0.928851` eşleşmiş karşılaştırma değildir. Node identity ablation ayrı diagnostic'tir: statik F1 `0.945813→0.862222`, AP `0.918659→0.746826`; aynı 24B koşusu gibi sunulmamalı.

## 5. Eski Klasik / Statik / NumPy MVP Sonuçları

`reports/baseline_sample/`, `baseline_cicids/`, `static_graph_sample/`, `static_graph_cicids/`, `tgnn_sample/`, `tgnn_cicids/` küçük örneklerdir. Sample34 olayın yalnız4'ü attack; CICIDS-style22 olay. Bazı sample sonuçları perfect olsa da test11 veya7 olay ölçeğindedir ve bazı yollar random stratified fallback kullanır. Model family, protokol ve veri kaynağı ayrı tutulmuştur (`reports/sprint50/model_comparison_evidence.csv`, `src/ml/evaluate_baseline.py:95`, `src/gnn/evaluate_tgnn.py:80`).

Cloudflare tek sınıflı verisinde gözetimli eğitim/evaluation skip edilmesi doğru bir sınırdır; sezgisel triage skoru detection metriği değildir. Sprint-27 sonuçları ise tek sınıf sorunu nedeniyle değil doğrudan label-conditioned formül nedeniyle bilimsel değerlendirmeden çıkarılmalıdır.

## 6. Alternatif Açıklamalar ve Kanıt Düzeyi

| Hipotez | Mevcut destek | Kesinleştirmek için |
|---|---|---|
| Temporal, F1 eşiği yüzünden çoğunluk kararına sıkıştı | 24B tüm pozitif CM, threshold0.1; kesin gözlem | Validation FPR/precision kısıtlı eşik; PR eğrisi ve majority baseline |
| Gerçek kronoloji yokluğu temporal avantajı engelledi | Pseudo metadata kodu kesin; etki büyüklüğü bilinmiyor | Gerçek zaman/kimlikli aynı görev ve zaman bozulmuş kontrol |
| Statik ID/kapasite üstünlüğü | 240.033 vs55.073 parametre, ID maskesi düşüşü | Ortak bilgi/capacity bütçesi, frozen mapping, unseen değerlendirme |
| Tekil Event kaynakları temporal belleği zayıflattı | Kaynakların tümü tekil, kaynak geçmişi sıfır | Gerçek tekrar eden entity akışı veya tüm olay ilişkileri |
| Yanlış delta/birim temsili | Kod ve artifact tanısı kesin | Düzeltilmiş sürümle yalnız bu faktörü değiştir; eski test üzerinde tuning yapma |
| Optimize detach temporal öğrenmeyi kopardı | İki optimize yolda gradyan tanısı kesin | Sequential kontrolle nedensel gradyan eşdeğerliği; 24B'nin standart yolu bundan farklı |
| Kısa eğitim/erken durdurma/son ağırlık etkisi | 18 geçmişte best<last, reload yok | Reload eşdeğerliği ve validation-only sabit bütçe |

**Ana yanıt:** Bazı sentetik shared senaryolarda eğitilmiş temporal model olumlu sinyal verir; mevcut veri ve kontrollerle gerçek kronolojiden bağımsız katkı öğrendiği kanıtlanmış değildir. CICIDS pseudo-temporal koşulunda güçlü katkı gösterilmedi; bazı ablation'larda edge/structural temel özelliklerin sıralamaya katkısı bellek/time projeksiyonundan daha belirgin. Bu bir neden-sonuç sonucu değil, sonraki deneyin hipotezidir.

## 7. Maliyet ve Raporlanamayanlar

Parametre sayısı ve mevcut eğitim süreleri kanıtlı; peak CPU RAM, ayrıştırılmış bellek güncelleme maliyeti, gerçek online event latency ve güvenilir model reload inference paketi eksik. Sayısal bellek tablosu boyutu yalnız teorik alt sınır olarak verilebilir (`temporal_architecture_review.md`). Yeni deneyde replay warm-up, forward, postprocess ve disk I/O ayrı ölçülmeli. Bu denetim, metrik iyileşmesi veya üretim hazırlığı sonucu üretmedi.
