# Sprint 50A: Veri Bütünlüğü ve Araştırma Uygunluğu

Sayım tarihi: 28 Kasım 2026. Temizlenmiş dosyalar yeniden üretilmeden okundu. Ham büyük arşivin 2.830.743 satır sayısı mevcut profil raporundan alındı; bu sprintte milyonlarca ham satır yeniden profillenmedi. Aşağıda "ölçülen" mevcut dosyadan sayılanı, "kayıtlı" eski raporda yazanı belirtir.

## Mevcut Veri Envanteri

| Kaynak / dosya | Mevcut temiz olay | Etiket dağılımı | Köken ve kullanım sınırı |
|---|---:|---|---|
| `data/processed/clean_logs.csv` | 34 | normal 30, attack 4 | Sentetik Sprint-1 örneği; işlevsel sanity check |
| `data/processed/cicids_clean_logs.csv` | 22 | normal 8, attack 14 | CICIDS-benzeri küçük örnek; gerçek benchmark değil |
| `data/processed/cicids2017_clean_logs.csv` | 200.000 | normal 71.973, attack 128.027 | Gerçek benchmark akış özellikleri; ilk işlenen bölüm, yalnız DDoS/normal; yapay IP/zaman |
| `data/processed/cicids2017_stratified_clean_logs.csv` | 139.616 | normal 40.000, attack 99.616 | Gerçek benchmark etiketleri; farklı ailelerden örnekleme; graf/zaman metadatası yapay |
| `data/processed/cloudflare_clean_logs.csv` | 49 | attack 49 | Gerçek firewall export'u; adapter/path/engelleme sezgisinden etiket, doğrulanmış saldırı değil |
| `data/processed/cloudflare_live_20260619_clean_logs.csv` | 100 | normal 76, attack 20, unknown 4 | Gerçek HTTP güvenlik telemetrisi; sezgisel etiketler |
| `data/processed/cloudflare_live_20260619_2251_clean_logs.csv` | 100 | unknown 100 | Gerçek zaman/istek bağlamı; gözetimli değerlendirme için etiket yok |
| `data/processed/cloudflare_taxi_20260620_21_clean_logs.csv` | 296 | attack 296 | Gerçek firewall telemetrisi, tek sınıflı/seçim yanlı |
| `data/processed/lab_clean_logs.csv` | 28 | normal 13, attack 15 | Kontrollü küçük laboratuvar fixture'ı; kurumsal pilot değil |
| `data/processed/lab_benchmark_clean_logs.csv` | 142 | normal 70, attack 72 | Sentetik senaryo üretimi; senaryo etiketi bağımsız saha gerçeği değil |
| `data/processed/splunk_clean_logs.csv` | 18 | normal 4, attack 14 | SIEM export biçimini sınayan örnek; heuristic adapter etiketi |
| `data/processed/wazuh_clean_logs.csv` | 16 | normal 4, attack 12 | JSON alert örneği; tüm IP/user/host alanları unknown |

Ölçüm kanıtı: `reports/sprint50/dataset_inventory.csv`, `raw_inventory.csv`. Dağılımlar kodun mevcut etiketlerini sayar; etiketlerin doğruluğunu bağımsız olarak kanıtlamaz. Bu dosyalar farklı sürüm/altküme olabilir; satırlar toplanıp bağımsız eğitim hacmi olarak sunulmamalıdır.

## CICIDS2017: Gerçek Akış Özellikleri, Yapay Topoloji ve Zaman

Kayıtlı profil: 8 CSV, 2.830.743 satır; 2.273.097 BENIGN ve 557.646 diğer benchmark etiketi. Sekiz dosyanın tamamı `flow_feature_only`. Kanıt: `reports/cicids2017_full/dataset_profile.json`, `label_distribution.csv`, `file_summary.csv`.

`src/dataset_adapters/cicids2017_full_adapter.py::add_pseudo_metadata:70` gerçek IP/zaman yoksa 2017-07-03 başlangıcından satır sayısına dayalı saniyeler, dosya/satır hash'inden kaynak kimliği ve porttan türetilmiş hedef kimliği üretir. Kullanıcı `unknown_user`; host hedefin temsili olur. Deterministik olması gerçek ağ kimliği veya kronoloji olduğu anlamına gelmez. `src/build_cicids2017_stratified_subset.py::_collect_subset_rows:202` örnekleri karıştırdıktan sonra bu metadata üretilir; zaman sırası tarihsel saldırı sırası değildir.

Stratified kümenin aileleri: normal 40.000; DoS Hulk, PortScan, DDoS ayrı ayrı 20.000; DoS GoldenEye 10.293; FTP Patator 7.938; SSH Patator 5.897; Slowloris 5.796; SlowHTTPTest 5.499; Bot 1.966; Web Brute Force 1.507; XSS 652; Infiltration 36; SQL Injection 21; Heartbleed 11. Çok az örnekli ailelerde güvenilir aile bazlı performans iddiası kurulamaz. Kanıt: `reports/sprint50/dataset_inventory.csv`, `reports/cicids2017_full/stratified_attack_type_distribution.csv`.

Mevcut sinirsel export 139.616 olay, 97.731/20.942/20.943 train/validation/test içerir. Sınıf sayıları sırasıyla attack/normal: 69.875/27.856, 14.835/6.107, 14.906/6.037. Eski sınırlı baseline bunun yalnız 2.048/512/512 satırını kullanır; train ve validation/test başlangıcı arasında büyük olay boşlukları vardır. `reports/sprint50/temporal_dataset_inventory.csv`, `cicids_baseline_data_checks.json`.

**Önemli iki artifact sorunu:** `temporal_events.csv` sayısal zamanları gerçek saniye hesabından 1.000 kat küçük; metin sütununda 139.616 farklı zaman varken numeric sütunda 140. Export kaynağı `src/neural_temporal/tensor_export.py:108` çözünürlük varsayar; bugünkü pandas tanısı doğru sonuç verdiğinden tarihsel neden kesinleştirilmedi. Ayrıca sinirsel tablo tek Event→Host kenarı seçer; 139.616 kaynak tekil olduğundan kaynak geçmişi yoktur. `reports/sprint50/timestamp_units_evidence.json`, `src/neural_temporal/chronological_split.py:14`.

**Uygunluk kararı:** adapter/graf/export ölçek testi ve benchmark işlem hattı için uygulanmış; gerçek zamansal güvenlik katkısını ölçmek için uygunluğu yok. Gerçek timestamp/IP içeren başka resmi dağıtım edinilmeden mevcut alanlar düzeltilerek gerçek kronoloji geri kazanılamaz. Eski sonuçlar "pseudo-temporal" olarak korunmalı; real-time üstünlük kanıtı yapılmamalıdır.

## Splunk Attack Data ve Windows Kayıtları

`data/processed/splunk_attack_data/<scenario>/clean_events.csv`: 10 kontrollü saldırı senaryosu, toplam 49.042 olay. Mevcut dosyalarda tüm etiketler unknown; geçersiz zaman/eksik hücre/business duplicate sayısı sıfır. Kayıtlı toplam düğüm 54.503, kenar 266.294; bunlar senaryolar arası toplam, tek birleşik graf düğüm sayısı değildir. İndirilen senaryo dosyalarının SHA doğrulaması raporda başarılı, parse warning 0. Kanıt: `reports/sprint50/source_and_protocol_evidence.json`, `data/processed/splunk_attack_data/`.

Ham senaryo olay zamanları ve process/file/domain/user/host gibi kimlikler bağlam kurmak için kullanılabilir. Fakat senaryonun saldırı içerdiğinin bilinmesi her olayın saldırı olduğu anlamına gelmez. Olay düzeyinde ground truth mevcut değildir. 52.592 aday ilişki, 23.646 bağlı olay, 577 aday zincir mevcut raporların çıktısıdır; precision/recall değildir. Kaynak kod: `src/correlation/temporal_event_linker.py:115`, `:239`. Lisans kaynağı: [Splunk Attack Data deposu, Apache-2.0](https://github.com/splunk/attack_data).

Yerel Windows raporunda management 1.091 olay/1.097 düğüm/4.364 kenar; packet 44 olay/50 düğüm/176 kenar. İzin verilen paket kaydı kapalı, blocked-only kayıt açık. Management akışı firewall yönetim değişiklikleridir; paket trafiği değildir. `src/dataset_adapters/windows_firewall_adapter.py` yönetim için bilinmeyen ağ uçları kullanır; izinli paketi normal saymak da doğrulanmış benign ground truth değildir. Kanıt: `reports/sprint50/source_and_protocol_evidence.json`. Gerçek zaman/yerel host bağlamı var; dengeli gözetimli tespit benchmark'ı yok.

## Cloudflare: Gerçek Telemetri, Güvenilir Saldırı Etiketi Değil

İlk export/adapted kayıt sayısı 157, temiz 49; temizleyici 108 tekrarı kaldırmış. Mevcut dört temiz export toplamı bağımsız kullanıcı/olay sayısı diye yorumlanmamalı. Kaynaklar arasında tekrar ve örtüşme ayrıca kontrol edilmelidir. Gerçek istek zamanı, kaynak IP, hedef host/path alanları vardır; kullanıcı çoğunlukla bilinmez, dst_ip çoğu zaman origin sunucu kimliği yerine hedef bağlam temsili olabilir. `src/dataset_adapters/cloudflare_adapter.py`, `data/raw/adapted_cloudflare_logs.csv`, `reports/sprint50/raw_inventory.csv`.

Engellenmiş trafik veya şüpheli path, saldırının gerçekleştiği/başarılı olduğu ya da reklam tıklamasının ücretlendirildiği kanıtı değildir. Tek sınıfın F1/AUC'si dengeli detection sonucu olarak kullanılamaz. Bu kaynaklar görsel triage, hacim ve bağlantı analizi için işe yarar; doğrulanmış normal/saldırı anotasyonu olmadan dış genelleme ölçemez.

## Eksiklikler, Kopyalar ve Etiket Kapısı

- İncelenen 12 temiz dosyada geçersiz zaman, aynı `source_log_id` tekrarı ve ID hariç tam business duplicate 0. Bu, aynı kampanya/oturumun farklı ID'lerle bölümlere sızmadığını ispatlamaz. `dataset_inventory.csv`.
- Cloudflare 20260619'da 142 eksik hücre: verified_bot_category 83, cache_status 48, user_agent 11. Taxi export'unda 320: user_agent 35, referrer_host 285. Bunlar temel şema alanları değil; opsiyonel zenginleştirme eksikleridir. Eksik alanı sıfırla doldurmak "bot olmadığı" anlamına gelmez.
- Wazuh sample'ın 16 kaydının IP/user/host alanları sentinel; toplu unknown düğüm farklı gerçek varlıkları yapay bağlayabilir. CICIDS'te tüm user'lar unknown; nötr unknown düğümlerini araştırma ilişkisinin kanıtı saymamak gerekir.
- `src/neural_temporal/tensor_export.py:112` attack dışını 0; `src/lab_benchmark/lab_neural_exporter.py:91` normal dışını 1; `src/gnn/graph_exporter.py:179` normal dışını 1 yapar. **Unknown etiket bazı yollarda normal, bazılarında attack olabilir.** Mevcut sinirsel benchmark dosyalarında sadece 0/1 olması bu gelecekteki riski çözmez. Gözetimli eğitim için unknown quarantine ve etiket kökeni kapısı planlanmalıdır.
- `reports/feedback_evaluation/feedback_readiness_summary.json` gerçek feedback_count=0, needs_feedback. Oradaki 0 yanlış alarm benzeri sentinel değerler ölçülmüş sıfır FPR değildir.
- `hard_negative_shared_entity_chronological_small` ile `hard_negative_hard_negative_focus_small` temporal tabloları aynı. Benzer isimli kopyalar bağımsız doğrulama seti sayılamaz. Kanıt: `reports/sprint50/source_and_protocol_evidence.json`.

## Sonraki Sprint İçin Resmi Veri Seçenekleri

Bu sprintte veri indirilmedi. Aşağıdaki kaynaklar resmi sayfalardan kontrol edildi; lisans hükümleri kullanım anında yeniden okunmalı, kimliksizleştirilmiş güvenlik verisi yine kontrollü saklanmalıdır.

| Veri | Zaman / etiket / bağlam | Erişim ve sınır | Önerilen sınırlı kullanım |
|---|---|---|---|
| LANL Comprehensive, Multi-Source Cyber-Security Events | 58 ardışık gün; saniye çözünürlüklü relatif zaman; kaynaklar arası tutarlı anonim kimlikler; auth/proc/dns/flows ve red-team kayıtları | Resmi sayfa kullanım/iletişim formu ve atıf bilgisi içerir; telif mümkün olduğu ölçüde feragat açıklaması var. Red-team dışı kayıtlar kesin benign sayılmaz; tam veri çok büyük | Aynı gerçek zaman aralığından auth + red-team ve bir bağlam akışı; gzip'i akış halinde okuyarak sınırlı subset |
| DARPA OpTC | Kontrollü Windows endpoint ECAR JSON, ms zaman, host/actor/object/principal bağları, red-team ground-truth belgesi | Resmi depo public-domain/as-is yayımlar; yaklaşık TB ölçeği; kontrollü lab, gerçek kurum ihlali değil; errata mevcut | Tek host/zaman shard'ı ve olay eşleştirilebilir ground-truth; duplicate process ve missing ID kontrolleri |
| CICIDS2017'nin metadata içeren resmi sürümü | PCAP ve etiketli akış dağıtımları; doğru payload seçilirse gerçek flow zamanı/IP | Resmi sayfa araştırmacılara kullanım ve atıf koşulu bildirir; özel bir CC/OSI lisansı varsayılmamalı. Her ZIP aynı sütunları içermez | Önce sütun/örnek doğrulama; gerçek uç kimliği/zaman yoksa temporal benchmark olarak reddet |

Kaynaklar: [LANL resmi veri sayfası](https://csr.lanl.gov/data/cyber1/), [OpTC resmi deposu](https://github.com/FiveDirections/OpTC-data), [ECAR şeması](https://github.com/FiveDirections/OpTC-data/blob/master/ecar.md), [OpTC errata](https://github.com/FiveDirections/OpTC-data/blob/master/errata.md), [UNB CICIDS2017 resmi sayfası](https://www.unb.ca/cic/datasets/ids-2017.html). LANL DOI/atıf kaydı resmi sayfada `10.17021/1179829`; kaynak uydurulmadı.

**Gerçek temporal katkı ölçütü:** gerçek kronoloji, tekrar eden gerçek/anonim tutarlı varlıklar, açık etiket belirsizliği, aynı olay/test penceresi, etiketsiz geçmiş replay ve güçlü statik/MLP baseline. Başarı garantisi değil; deney için önkoşuldur.
