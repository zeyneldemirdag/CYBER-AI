# Sprint 50A: Eğitim ve Optimizasyon Denetimi

Bu sprint yeni benchmark eğitimi yapmadı. Aşağıdaki "fiilî" değerler mevcut config/CSV/geçmiş dosyalarından; "varsayılan" değerler fonksiyon imzasındandır. Test kopyasındaki küçük fixture eğitimleri yeni deney sonucu sayılmadı.

## Gerçek Eğitim ve Çıkarım Yolları

| Yol | Gerçek işlem | Kanıt |
|---|---|---|
| Klasik ML | Logistic Regression / Random Forest fit, değerlendirme ve rapor | `src/ml/baseline_models.py`, `src/ml/evaluate_baseline.py:31` |
| NumPy temporal MVP | Önceden çıkarılmış temporal bellek özellikleri üzerinde sklearn fit | `src/gnn/tgnn_model.py:5`, `src/gnn/evaluate_tgnn.py` |
| Sinirsel baseline / lab / ablation | PyTorch forward, loss.backward, Adam.step; checkpoint/geçmiş | `src/neural_temporal/training.py:54`, `src/lab_benchmark/lab_model_comparison.py:51`, `src/neural_temporal/ablation_runner.py:103` |
| Optimize temporal | Gerçek optimizer döngüsü var; mesaj/GRU görev gradyanı kopuk | `src/neural_temporal/optimized_temporal_training.py:53`; `reports/sprint50/in_memory_audit_probes.json` |
| Sprint-27 inductive | Etiket koşullu sayısal formül, öğrenilmiş model inference'ı değil | `src/neural_temporal/inductive_evaluation.py:137` |

85 `.pt` checkpoint ve 84 eğitim geçmişi dosyası envanterlendi. Dosya sayısı 85 bağımsız veri veya geçerli benchmark anlamına gelmez. Checkpoint'ler bu denetimde deserialize edilmedi. Kanıt: `reports/sprint50/checkpoint_inventory.csv`, `training_history_audit.csv`.

## Ortak Sinirsel Eğitim Ayarları

`src/neural_temporal/training.py::train_model:54`:

| Parametre | Fonksiyon varsayılanı | Sprint-24B fiilî | Kanıt / yorum |
|---|---|---|---|
| Optimizer | Adam | Adam | `:74`; betas/eps torch varsayılanı; AdamW değil |
| Learning rate | 0.001 | 0.001 | `:64`; `reports/neural_temporal_baseline/experiment_config.json` |
| Weight decay | 0.0001 | 0.0001 | `:65`; Adam L2 tipi, AdamW diye yazılmamalı |
| Loss | BCEWithLogitsLoss | Aynı | `:73`; tek ikili logit |
| Pozitif ağırlık | train negatif / pozitif | 595/1453 ≈ 0.409498 | `pos_weight_from_train:26`; yalnız kullanılan train'den |
| Batch | 256 olay | 256 | `:66`; kronolojik, shuffle yok |
| Epoch üst sınırı | 10 | 10 | Gerçek epochs modele/seed'e göre değişir |
| Patience | 3 | 3 | Validation loss iyileşmesi; min_delta yok |
| Gradient clipping | norm 1.0 | norm 1.0 | `:92`, `:102` |
| Dropout | Trainer belirlemez | 0.2 | Model constructor / experiment config |
| Seed | Trainer belirlemez | 42, 52, 62 | Runner :155; reproducibility.py:9 |
| Cihaz | Argüman | CPU | Config `device=auto`, `device_resolved=cpu` |
| Bellek/embedding/hidden | Model varsayılanı 64/32/64 | 64/32/64 | Model ve config |
| Train/val/test | Trainer ayırmaz | 2048/512/512 | Config ve dataset_summary; tam export 139.616 |

Fiilî epoch sayıları, seed 42/52/62 sırasıyla: MLP **10/10/6**, statik **10/10/10**, temporal **5/10/10**. `reports/neural_temporal_baseline/per_seed_metrics.csv`; tüm geçmişlerin satır sayıları `reports/sprint50/training_history_audit.csv`. Bazı fonksiyon varsayılanlarının config'de kaydı olmadan kullanılması özellikle lab deneylerinde tam ayar izlenebilirliğini azaltır.

Lab small ve hard-negative karşılaştırma aynı `run_lab_model_comparison` yolunu kullanır: batch=128; MLP hidden32/dropout0.1; statik embedding16/hidden32/dropout0.1; temporal memory16/embedding8/hidden16/dropout0.1. LR/decay verilmediğinden ortak trainer'ın 0.001/0.0001 varsayılanı geçer (`src/lab_benchmark/lab_model_comparison.py:51`, `:111`). Epoch/patience runner argümanıdır; her koşunun gerçek epoch sayısı geçmiş CSV'den okunmalıdır. Bunlara Sprint-24B'nin memory64 veya batch256 ayarı taşınmamalıdır.

Optimize trainer varsayılanları epochs5, patience2, max_batch256, LR0.001, decay0.0001'dir (`optimized_temporal_training.py:25`). Mevcut iki runtime geçmişinde 3 epoch vardır; varsayılan5'in çalıştığı iddia edilmez. Eski summary istenen 5000/1000/1000 yerine etkin 1024/256/256 olayı kaydeder (`reports/neural_temporal_optimization/optimization_summary.json`).

## Çıkış, Sigmoid, BCE ve Negatifler

Sınıflandırıcı tek ham logit üretir (`models/neural_temporal_memory.py:99`); BCEWithLogitsLoss iç sigmoid'i işler. Prediction'da sigmoid bir kez uygulanır (`training.py:51`). Softmax ve iki sınıflı CrossEntropy bu yolda yoktur; bunun eksiklik olduğu söylenemez. Validation loss için olasılık clip edilip logit'e çevrilir (`training.py:109`): sayısal olarak çalışır, doğrudan validation logit'iyle loss hesaplamak daha sade ve tutarlı olacaktır.

Negatifler veri setindeki `label_binary=0` olaylardır. **Link prediction için negatif kenar örnekleme uygulanmamıştır.** Negatif örneklemenin yokluğu ikili olay sınıflandırması için otomatik hata değildir; gelecekte self-supervised link objective eklenirse protokolü ve false-negative riski ayrı tanımlanmalıdır. Unknown kayıtların 0/1'e farklı dönüşümü ise gerçek label gate sorunudur (`tensor_export.py:112`, `src/gnn/graph_exporter.py:179`).

## F04: Checkpoint Seçimi ve Tekrar Üretim

Trainer validation loss düştüğünde `best_checkpoint.pt` kaydeder (`training.py:118`). Fakat eğitim sonunda `load_state_dict` ile en iyi ağırlığı geri yüklemez; runner doğrudan son in-memory modelden validation/test tahmini alır (`run_sprint24b_neural_temporal_baseline.py:176`, `:189`). Aynı sorun lab ve ablation yollarında var. Optimize trainer da kaydedip son modeli değerlendirir (`optimized_temporal_training.py:77`, `:85`).

84 geçmişin 18'inde best_epoch < last_epoch. Örnek: Sprint-24B temporal seed42 best=2, son=5; en iyi validation loss yaklaşık 0.3990072, son yaklaşık 0.3990192. Fark küçük olsa da "rapor en iyi checkpoint'in sonucudur" iddiası doğru değildir. Bu, her koşunun metriğinin çok değişeceğini kanıtlamaz. Kanıt: `reports/sprint50/training_history_audit.csv`.

Checkpoint yalnız model state_dict'idir; model constructor, split/data SHA, node-ID mapping, normalizasyon ve eşik hash'i, optimizer/RNG/resume durumu tek doğrulanabilir pakette yoktur. İleride yüklenen ağırlığın aynı olayı aynı şekilde puanladığı test edilmelidir. Eski sklearn yollarında kalıcı joblib model paketi kanıtlanmadı; fit edilen model ile rapor üretimi, kalıcı servis inference'ı değildir.

## Validation, Eşik ve Test Disiplini

`evaluation.py::select_threshold_from_validation:19` 0.1–0.9 arasında 17 adaydan validation F1'i en yüksek olanı seçer. Eşitlikte ilk/düşük eşik kalır. Kodda test etiketinden eşik seçimi burada yok; bu iyi bir kontroldür. Ancak F1 tek başına yüksek pozitif oranında her-şeye-pozitif davranışı seçebilir: Sprint-24B MLP ve temporal tüm seed'lerde eşik0.1, FPR1.0.

`evaluation.py:36` alanı `pr_auc` adlandırsa da **sklearn average_precision_score**, yani average precision (AP) hesaplar; trapez PR alanı değildir. Tek sınıfta 0.0 sentinel döndürülür; "AP sıfır ölçüldü" yerine "iki sınıflı değerlendirme tanımsız/uygulanamaz" raporlanmalıdır. FPR=FP/(FP+TN); normal örnek yoksa NA olmalı.

Validation üzerinden threshold/early stop uygundur. Test sonuçlarına bakarak sonraki modeli seçme, dokümanda best-by-test ilan etme ve çoklu deneylerden en iyi testi pazarlama seçilim yanlılığı yaratabilir (`run_sprint24b_neural_temporal_baseline.py:239`). Gelecekte test kilitlenmeli; tüm konfigürasyonlar ve başarısız koşular raporlanmalıdır.

## Normalizasyon, Seed ve Donanım

`experiment_dataset.py:56` ölçeklemeyi train'de fit eder, val/test'e uygular: validation/test istatistiğiyle fit edildiğine dair kanıt yok. Ancak sınırlandırma daha sonra yapılır (`run_sprint24b_neural_temporal_baseline.py:125`); 2.048 eğitim olayı kullanılırken istatistik 97.731 train olayı kaynaklıdır. Bu protokol tutarsızlığıdır; tek başına test sızıntısı denemez.

`reproducibility.py:9` Python, NumPy, torch ve CUDA seed'lerini ayarlar fakat deterministik algoritmaları açıkça False yapar (`:19`), PYTHONHASHSEED yalnız raporlar. Seed kaydı tam deterministik tekrar üretim garantisi değildir. Gereksinimler sürüm sabitlemiyor; torch/PyG opsiyonel ortamın dışında listelenmiyor. Denetim ortamı `reports/sprint50/audit_environment.json`; tarihsel eğitim ortamıyla eşit olduğu varsayılamaz.

## Runtime Ölçüm Hataları ve Maliyet

- Sprint-24B'de `predict_probabilities` :189'da biter, `inference_started` :190'da başlar. Raporlanan yaklaşık 0.036–0.039 saniye **çıkarım değil metrik/dosya yazma süresidir**. Bu alandan temporal/statik hız sonucu çıkarılamaz.
- Lab `lab_model_comparison.py:57` ve ablation `ablation_runner.py:129` saatleri forward öncesinde başlatır; temporal maliyet geçmiş replay'ini de içerir. Yalnız testte bir olayın online gecikmesiyle aynı metrik değildir.
- `ablation_runner.py:141` throughput'u train olay sayısı / toplam eğitim süresi yapar; epoch sayısını çarpmadığı için gerçek işlenen event-update/s değildir. Optimize profiler'da mesaj/bellek/prediction ayrı süreleri None (`optimized_temporal_training.py:105`). CPU RAM peak ve tam altmodül profil ölçümü yoktur.
- Mevcut optimization summary'deki 1.224x zaman oranı iki sorunlu öğrenme yolu arasında ölçümdür; eşdeğer doğru öğrenmeye hızlanma kanıtı değildir. `reports/neural_temporal_optimization/optimization_summary.json`.

## Yeterlilik Kararı

Uygulananlar: Adam, class-weighted BCE, dropout, clipping, kronolojik döngü, validation early stop/eşik, çoklu seed, dosya tabanlı deney çıktısı. Yeterince uygulanmayanlar: en iyi checkpoint'in gerçek değerlendirmesi, veri hash/provenance paketi, görev gradyan kapısı, gerçek zaman delta'sı, ortak bilgi/kapasite bütçesi, tamamlanmış ablation, FPR-kısıtlı seçim ve bağımsız gerçek kronoloji.

Bu yollarda Optuna/Grid Search/AdamW kullandığına dair kanıt yok; bu sprintte eklenmedi. Mixed precision, scheduler veya dağıtık eğitim olmaması ana sorundan önce çözülmesi gereken eksiklik değildir. Önce doğru öğrenme ve ölçüm; sonra küçük, validation-only hyperparameter bütçesi. Deney planı `ablation_experiment_plan.md` içindedir.
