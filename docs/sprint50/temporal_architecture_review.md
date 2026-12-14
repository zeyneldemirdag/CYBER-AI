# Sprint 50A: Temporal Mimari İncelemesi

Bu belge mevcut kodun durumunu anlatır. Önerilen değişiklikler uygulanmadı. Ana değerlendirme ve önem dereceleri `scientific_ml_audit.md` içindedir.

## Birbirinden Ayrı İki Temporal Yaklaşım

| Bileşen | Gerçek işlem | Öğrenilen parça | Kanıt |
|---|---|---|---|
| Sprint-13 `TemporalGraphEventDatasetBuilder` | NumPy düğüm belleği, geçen süreye göre sönümleme, olay öncesi vektör özetleri | Bellek güncellemesi eğitilmez; sonraki Logistic Regression/Random Forest eğitilir | `src/gnn/tgnn_dataset.py:16`, `:119`; `src/gnn/tgnn_model.py:5` |
| Sonraki `NeuralTemporalMemoryBaseline` | PyTorch mesaj ağı + GRUCell + ikili sınıflandırıcı | Mesaj/GRU/sınıflandırıcı öğrenilebilir parametreler; fiilî gradyan eğitim yoluna bağlı | `src/neural_temporal/models/neural_temporal_memory.py:11`; `training.py:54` |
| Sprint-27 cold-start değerlendiricisi | Gerçek etiketten ve birkaç özellikten formül tabanlı olasılık | Öğrenilmiş çıkarım yok | `src/neural_temporal/inductive_evaluation.py:137` |

Bu üç çıktının hepsine "eğitilmiş TGNN" denilemez. Sprint-8A'daki opsiyonel GCN/GraphSAGE hazırlığı da sinirsel temporal model eğitiminin kendisi değildir (`src/gnn/neural_static_gnn.py`).

## Graf ve Olay Temsili

Standart temiz olay; `timestamp, src_ip, dst_ip, user, host, event_type, action, label, attack_type` alanları ve `source_log_id` içerir. `src/preprocessing.py:9`, `:28` şema ve dönüşümü tanımlar.

`src/graph_builder.py::build_edges:45` her olay için IP→Event, User→Event, Event→Host ve Event→IP kurar. IP, User, Host, Event düğüm türleri vardır (`build_nodes:21`). `build_entity_edges:78` isteğe bağlı entity→entity ilişkilerini ekler. Bu tablo şeması heterojendir; bütün eğitim modellerinin heterojen grafın tüm kenarlarını kullandığı anlamına gelmez.

`src/neural_temporal/chronological_split.py::prepare_temporal_event_table:14` olay başına sıralanmış **ilk kenarı** seçer. Mevcut CICIDS temporal tablosunda 139.616 kaynak düğüm Event, 139.616 hedef Host; kaynakların tümü tekil, hedef sayısı 7.755'tir. Dolayısıyla mevcut sinirsel deney, tam IP/User/Host ilişki ağı yerine çoğunlukla tekil Event→Host akışı kullanır. Kaynak sayaç/degree özellikleri eğitimde sabit sıfırdır. Kanıt: `reports/sprint50/cicids_baseline_data_checks.json`; `data/neural_temporal/cicids2017_stratified/node_index.csv`, `temporal_events.csv`.

## Sinirsel Model Girdileri ve Boyutlar

`tensor_export.py:10` sekiz özellik üretir:

1. Önceki global olaya süre farkı.
2. Kaynak olay sayısı, hedef olay sayısı.
3. Kenar türü sıklığı.
4. Kaynak ve hedef geçmiş komşu sayısı.
5. Saatin sinüs/kosinüs gösterimi.

Sayaçlar mevcut olay eklenmeden okunur, sonra artırılır (`build_historical_features:49`, `:61`). Bunlar orijinal CICIDS akışının 80 civarındaki ölçüm sütunlarının modele verilmesi değildir.

`training.py::frame_to_tensors:13` özellikleri float32, düğüm/kenar indekslerini long, etiketi float32 üretir. Etiket loss içindir; normal sinirsel model mesaj girdisine dahil edilmez. Standart baseline'da giriş boyutu 8, bellek 64, edge/time embedding 32, hidden 64'tür. Bir olayın sınıflandırıcı/mesaj girdisi `8 + 2*64 + 2*32 = 200` boyutlu olur. `models/neural_temporal_memory.py:55`, `:58`.

## Tahmin ve Bellek Güncelleme Sırası

```text
Kronolojik olay (u, v, kenar türü, x, zaman)
  -> m_u ve m_v olay öncesi belleğini oku
  -> x || m_u || m_v || edge_embedding || time_embedding
  -> sınıflandırıcı -> tek logit -> değerlendirmede sigmoid
  -> MessageFunction(Linear, ReLU, Linear, Tanh)
  -> GRUCell(message, eski bellek)
  -> u ve v belleğini güncelle
  -> sonraki olay
```

Kanıt: `NeuralTemporalMemoryBaseline.forward_sequence:119`, `predict_from_memory:80`, `update_memory_after_prediction:103`; `models/message_function.py:7`; `models/memory_updater.py:7`. Aynı mesaj iki role de verilir; ayrı yönsel mesaj veya komşu-attention modülü bu sınıfta yoktur. Tahminin güncellemeden önce olması, mevcut olayın kendi mesajından yararlanmasını önleyen doğru bir tasarım unsurudur; diğer sızıntıları tek başına önlemez.

NumPy builder da snapshot'ı güncellemeden önce yazar (`src/gnn/tgnn_dataset.py:104`). Belleği `tanh(decay * memory + 0.35 * deterministic_edge_vector)` ile günceller (`:133`); decay `exp(-elapsed_minutes/60)` varsayılanıdır (`:155`). Gerçek süre hesaplaması burada vardır; sinirsel modeldeki yanlış delta ile karıştırılmamalıdır.

## F02: Zamanın Temsilindeki İki Ayrı Sorun

**Kavramsal hata:** `training.py:20` delta_src ve delta_dst'yi süre yerine önceki olay sayılarından alır. `experiment_dataset.py:56` normalizasyonu bu sütunlara da uygular. Mevcut normalize kaynak sayacı hep 0; hedef sayacı yaklaşık `[-0.880, 2.364]`. `SimpleTimeEncoding.forward:18` negatifleri sıfıra kırpar, log1p uygular ve 3.600'e böler. Bu düğüm başına geçen saniye değildir. Global `time_delta_from_previous_event` özelliğinin varlığı doğru düğüm delta'sının yerine geçmez.

**Mevcut artifact birim hatası:** CICIDS `temporal_events.csv` ilk zaman metni `2017-07-03 00:00:00`; numeric `1499040`, beklenen Unix saniyesi `1499040000`. Tüm satırlarda numeric değer `floor(beklenen_saniye/1000)` ile eşittir; 139.616 metin zamanı 140 numeric değere düşer. `tensor_export.py:108` int64 datetime değerini doğrudan 10^9'a böler; bu işlem datetime çözünürlüğüne bağımlıdır. Güncel pandas 2.3.3/ns tanısı doğru saniye verdi: tarihsel üretim sürümü kesin bilinmediği için "bugün her ortamda aynı hatayı üretir" denemez. Ölçüm `reports/sprint50/timestamp_units_evidence.json` içinde; geçmiş model koşularının aynı veri byte'larını kullandığı hash'le kanıtlanmış değil.

**Ek çözünürlük kaybı:** `timestamp_numeric.float()` epoch ölçeğinde saniye çözünürlüğünü kaybeder (`models/time_encoding.py:20`). Doğru Unix epoch'unda float32 aralığı yaklaşık 128 saniyedir; +1 saniyelik iki giriş tanıda aynı olmuştur. Önce int64/float64 fark/mod işlemi, sonra küçük ölçekli float dönüşümü planlanmalıdır. Bu kod statik embedding modelinde de kullanılır; tek başına statik-temporal performans farkının nedeni sayılamaz.

## F03: Gradient Akışı ve Detach

`training.py:89` her 256 olaylık parça başında belleği detach eder. Aynı parçada bir düğüm tekrar kullanılırsa sonraki kayıp önceki mesaj/GRU'ya ulaşabilir; parçalar arası gradyan kesilir. Bu sınırlı geri yayılım bir tasarım tercihidir, tüm modelin gradyansız olduğu anlamına gelmez.

`optimized_temporal_training.py:38` iki yol sunar:

- `event_by_event`: tek olay → tahmin → güncelleme; sonraki olaydan önce detach. Güncellemeyi öğrenmesi gereken sonraki kayıp kesilir.
- `conflict_aware_microbatch`: `memory_batching.py:26` aynı düğüm tekrarında parçayı kapatır. Bir parçada güncellenen düğüm yeniden okunmaz; sonraki parçada detach edilir. Mesaj/GRU için görev kaybına bağlı öğrenme yolu yine kalmaz.

Optimizer adımı yapılmadan, aynı küçük tekrarlı düğüm akışında yapılan tanı:

| Yol | Mesaj parametre gradyanı L1 | GRU parametre gradyanı L1 | Yorum |
|---|---:|---:|---|
| Aynı parçada ardışık olaylar | 0.00735183 | 0.01662356 | En az bu örnekte görev gradyanı var |
| Olay başına detach | 0; 4/4 grad=None | 0; 4/4 grad=None | Güncelleme öğrenilmiyor |
| Çakışmasız parça + detach | 0 | 0 | Görev gradyanı sıfır; sıfır grad ile weight decay etkisi ayrı konu |

Kanıt: `reports/sprint50/in_memory_audit_probes.json`. Bu değerler eğitim sonucu veya gradyanların tüm gerçek koşullardaki büyüklüğü değildir; sorun için çalıştırılabilir karşı örnek kanıtıdır. Hız karşılaştırmasında aynı matematiksel öğrenme işi yapılmıyorsa "daha hızlı eşdeğer eğitim" denilemez.

## Reset, Replay ve Cold-Start

- Her epoch başlangıcında sıfır bellek (`training.py:85`); tahminde de sıfırdan başlar (`:44`). Validation için train, test için train+validation **etiket kullanmadan** replay edilir (`:45`, `run_sprint24b_neural_temporal_baseline.py:188`). Gerçek kronoloji ve geçmişe özel özellikler sağlanırsa bu geçerli online protokoldür; validation etiketlerinin belleğe verildiğine dair kanıt yoktur.
- Sonraki test olayları yalnız kendi tahminlerinden sonra belleği günceller. Bunun prefix invariance testi mevcut sabit True audit'inden daha güçlü olmalıdır (`memory_leakage_check.py:9`).
- Sınırlı deneyde olaylar büyük boşluklar içerir: train 0–2047, validation 97731–98242, test 118673–119184. Özellik sayaçları tam geçmişten, bellek yalnız seçilen kayıtlardan gelir; aynı gözlem geçmişi değildir. `reports/sprint50/cicids_baseline_data_checks.json`.
- `initial_memory:66` daima sıfırdır. Constructor'daki type/feature/unknown/cold-start bayraklarının saklanması gerçek öğrenilmiş başlangıç davranışını kanıtlamaz.
- Sprint-27 runner'ı başlangıç özelliklerini hesaplıyor ancak trained network'e bağlamıyor (`src/run_sprint27_inductive_cold_start.py:143`, `:147`). Değerlendirici gerçek etiketi kullanıyor (`inductive_evaluation.py:143`); buradan cold-start stratejisi üstünlüğü çıkarılamaz.

## TGN/TGAT ile Benzerlik ve Sınırlar

Bellek, mesaj, GRU ve olay sıralı tahmin TGN ailesiyle kavramsal benzerlik taşır. Bu sınıf tam TGN veya TGAT olarak adlandırılmamalıdır: gerçek düğüm delta'sı eksik, komşu örnekleme/temporal attention bu modelde yok, gecikmeli raw-message öğrenme yolu yok, soğuk başlangıç kabiliyeti henüz doğrulanmış değil. TGN'nin bütün varyantlarında attention zorunlu değildir; yalnız attention yok diye TGN benzerliği reddedilmez. [Rossi ve diğerleri, Temporal Graph Networks, 2020, Bölüm 3.1–3.2](https://arxiv.org/abs/2006.10637), mesaj güncellemesinin gradyan ve sızıntı sorununu açıkça tartışır.

## Bilgi Eşitliği ve Kaynak Maliyeti

Statik model iki ayrı öğrenilebilir düğüm ID tablosu, edge embedding, **aynı zaman encoder'ı** ve aynı olay özelliklerini kullanır (`models/static_embedding_baseline.py:20`). "Statik" burada bellek güncellemesiz demektir; zaman bilgisiz demek değildir. Temporal modelde öğrenilebilir ID tablosu yoktur; sıfır başlangıç ve tekrar eden düğümlerden öğrenir. Dolayısıyla aynı test olayları kullanılsa da bilgi ve kapasite eşit değildir.

Bellek tablosu için alt sınır `N * memory_dim * 4 byte` (float32). Bu sadece tensördür; gradient graph, model, optimizer, kopyalar dahil değildir. Baseline'ın sıkıştırılmış 3.610 düğümü ve 64 boyutu yaklaşık 0,88 MiB eder. `update_memory_after_prediction:112` her olayda tüm tabloyu clone eder; potansiyel O(E*N*d) kopyalama yükü koddan çıkarılabilir, fakat gerçek peak RAM/GPU profili ölçülmedi. Olaylar Python döngüsünde işlenir (`forward_sequence:122`). Hız optimizasyonu ancak gradyan/doğruluk kapılarından sonra yapılmalıdır.
