# Sprint 50A: Bilimsel ML/TGNN Denetimi

Denetim tarihi: 28 Kasım 2026. Kapsam: kaynak kodu, mevcut veri ve deney çıktılarının incelenmesi; optimizasyon uygulaması değil.

## Karar

**Denetim tamamlandı; performans optimizasyonuna geçiş için doğruluk kapıları henüz sağlanmıyor.** İşleyen veri hattı ile bilimsel olarak geçerli model başarımı farklı konulardır. Mevcut sonuçlar tam TGN/TGAT, gerçek kronolojide üstünlük, APT tespiti, doğrulanmış ihlal, aktör atfı, üretim hazırlığı veya SIEM/SOAR yerine geçme iddiasını desteklemiyor.

En kritik bulgu, Sprint-27 cold-start değerlendiricisinin gerçek etiketi doğrudan tahmin formülünde kullanmasıdır. Bu çıktılar eğitilmiş model kanıtı olarak kullanılamaz. Sprint-24B/25/26 içinde gerçek PyTorch eğitim kodu ve eğitim geçmişleri mevcuttur; bunlar Sprint-27 ile aynı kefeye konulmamalıdır.

## Denetim Dayanağı ve Koruma

GitHub paylaşımında toplu ölçümler ve bulgu tabloları yer alır. Bu belgede adı geçen yerel dosya bütünlük manifesti, çalışma kopyası, ham test günlükleri, bazı kaynak veri dosyaları ve makineye özgü kayıtlar kamuya açık pakete dahil değildir. Bağlantısı bulunmayan bu kayıtlar yerel denetim izidir.

- README ve PROJECT_STATUS kayıtlarında son tamamlanan sprint 49; Git HEAD `cf59371f9bedff9d406ac2fa445afa8a98f5df79`, son commit `Add Sprint 49 scope tightening`. Belgede tamamlandı denmesi bağımsız bilimsel doğrulama değildir. Kanıt: `README.md`, `PROJECT_STATUS.md`, Git HEAD; denetim başlangıcı `reports/sprint50/baseline_git_status.txt`.
- Proje ve incelenen üst klasörlerde AGENTS.md bulunmadı. Başlangıçta mevcut yerel değişiklikler korundu; bunların yazarlığı veya doğruluğu üstlenilmedi.
- Kaynak, veri, checkpoint ve eski raporlar değiştirilmedi. 2.787 mevcut dosya kontrol edildi; 2.550 dosya SHA-256 ile karşılaştırıldı; değişen veya kayıp dosya yok. Kanıt: `reports/sprint50/protected_file_manifest.json`, `integrity_verification.json`.
- Bazı testler doğrudan proje kökündeki raporları ve örnek verileri yeniden üretiyor. Bu nedenle 2.642 dosyalık bağımsız yerel kopyada, aynı kaynak ve testlerle tam paket çalıştırıldı. Kanıt: `tests/test_pipeline_validation.py::test_sprint_1_pipeline_outputs_and_validation_rules`, `tests/test_release_candidate_audit.py::test_real_release_candidate_outputs_exist`, `reports/sprint50/validation_copy_summary.json`.
- Sonuç: **338 passed, 47 warnings, 0 failed, 0 skipped; yaklaşık 250,47 saniye.** Komut: `python -m pytest -p no:cacheprovider --basetemp=../pytest_tmp --junitxml=../pytest_results.xml`; `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Konum geçici `reports/sprint50/validation_workspace/`. Testlerin küçük eğitim fixture'ları bu kopyada çalıştı; yeni bilimsel benchmark eğitimi yapılmadı. Kanıt: `pytest.log`, `pytest_results.xml`, `pytest_summary.json`.
- Geçici kopyanın temizlenmesi için mutlak hedef/altklasör kontrolleri içeren komut araç politikası tarafından çalıştırılmadan reddedildi. Alternatif silme yöntemi denenmedi; yaklaşık 2,07 GB kopya proje içindeki bu denetim klasöründe kaldı. Bu, yeni ürün projesi veya yeni benchmark değildir. Durum: `reports/sprint50/validation_cleanup_summary.json`.
- 47 uyarı PyTorch/Python 3.14 ve PyG/Python 3.15 uyumluluk bildirimleridir; başarısız test değildir. Ortam sürümleri `reports/sprint50/audit_environment.json` içinde. Bağımlılık kurulmadı, veri indirilmedi, özel telemetri harici servise gönderilmedi.
- Küçük bellek içi ileri/geri yayılım tanıları uygulandı; optimizer adımı ve checkpoint yazımı yapılmadı. Bunlar performans deneyi değil, işlevsel karşı örnektir: `reports/sprint50/in_memory_audit_probes.json`.

## Öncelikli Beş Düzeltme

| Öncelik | Bulgu ve kanıt | Etki | Sonraki sprint işi |
|---|---|---|---|
| F01 / P0 | `src/neural_temporal/inductive_evaluation.py:137`, `_deterministic_probabilities`: `0.42 * label` | Sprint-27 cold-start başarıları hedef bilgisiyle üretiliyor; downstream karar raporlarına da giriyor | Sonuçları bilimsel karşılaştırmadan ayır; gerçek eğitim/çıkarımla değiştir; hedef değiştirme testi ekle |
| F02 / P1 | `src/neural_temporal/training.py:20`; `tensor_export.py:108`; `models/time_encoding.py:18` | Delta diye standartlaştırılmış olay sayısı kullanılıyor; mevcut CICIDS sayısal zamanında ayrıca 1.000 kat birim hatası var | Açık zaman birimi, düğüm başına gerçek süre farkı, çözünürlük ve eşzamanlılık testleri |
| F03 / P1 | `optimized_temporal_training.py:56`, `memory_batching.py:26` | Tek olaylık ve düğüm çakışmasız detach yollarında mesaj/GRU görev gradyanı yok | Nedensel tahmin sırasını bozmadan öğrenilebilir bellek güncellemesi; gradyan ve güncelleme eşdeğerliği testleri |
| F04 / P1 | `training.py:122`, `run_sprint24b_neural_temporal_baseline.py:176` | En iyi ağırlık kaydediliyor ancak değerlendirmeden önce geri yüklenmiyor | En iyi checkpoint'i yükle; aynı tahminleri yeniden üret; veri/ayar/split kimliğini kaydet |
| F05 / P1 | `src/ml/feature_builder.py:77`, `src/ml/evaluate_baseline.py:109`; `chronological_split.py:14` | Eski modellerde tüm-veri özetleri ve rastgele split fallback'i; sinirsel karşılaştırmada tek kenar indirgeme, farklı bilgi ve kapasite | Nedensel özellik ve ortak olay protokolünü sabitle; belirsiz etiketleri dışla; aynı bilgi bütçeli karşılaştırma kur |

P0 bilimsel yorumlamayı durduran hedef sızıntısını, P1 sonuç güvenilirliğini veya öğrenmeyi etkileyen hatayı, P2 deney kalitesi/yorumlama eksikliğini belirtir. Bu sprint bulguları giderilmiş saymaz.

## Uygulama Durumu

| Bileşen / iddia | Durum | Kanıt / sınır |
|---|---|---|
| Adapter, temizleme, graf ve zaman penceresi | Uygulandı | `src/preprocessing.py:28`, `src/graph_builder.py:118`, `src/temporal_builder.py:39`; ara dosya ve test mevcut |
| NumPy TGNN-style bellek + klasik sınıflandırıcı | Uygulandı, araştırma MVP'si | `src/gnn/tgnn_dataset.py:16`, `src/gnn/tgnn_model.py:5`; bellek ağırlıkları öğrenilmez |
| PyTorch temporal bellek eğitimi | Kısmen bilimsel olarak doğrulandı | Gerçek backward/optimizer/checkpoint var; F02/F03/F04 ve veri protokol sorunları sınırlıyor |
| Öğrenilmiş cold-start stratejilerinin üstünlüğü | Uygulanmış sonuç olarak doğrulanmadı | F01: Sprint-27 evaluator gerçek etiketten olasılık üretiyor; constructor bayrağı tek başına implementasyon değil |
| Açıklanabilir aday olay zincirleri | Uygulandı, doğruluk değerlendirmesi eksik | `src/correlation/temporal_event_linker.py:115`; olay düzeyinde bağımsız ground truth yok |
| Gerçek kronolojide temporal üstünlük / tam TGN/TGAT | Gösterilmedi; gelecek araştırma | Mevcut pseudo CICIDS ve küçük sentetik deneyler yeterli değil |
| Sprint-51 düzeltmeleri ve yeni ablation | Planlandı | `sprint51_implementation_plan.md`, `ablation_experiment_plan.md`; bu sprintte uygulanmadı |

## On Temel Sorunun Yanıtı

1. **En güçlü bileşen nedir?** Ara dosyalarla izlenebilen adapter → temizleme → graf → zaman penceresi hattı ve açıklanabilir olay bağlama altyapısıdır. `preprocessing.py::preprocess_logs:28`, `graph_builder.py::build_graph_tables:118`, `temporal_builder.py::build_temporal_edges:39`, `src/correlation/temporal_event_linker.py::build_temporal_event_links:115`. İşlevsellik testlerle destekleniyor; zincir doğruluğu veya saldırı tespit üstünlüğü ölçülmüş değil.
2. **Temporal neden geride?** Sprint-24B'de çoğunluk sınıfına çökme doğrudan gözlendi. Yapay kronoloji, tek Event→Host kenarına indirgeme, yanlış delta, farklı parametre bütçeleri ve kimlik bilgisi alternatif nedenlerdir. Nedensellik, kontrollü düzeltme/ablation olmadan kanıtlanamaz. `reports/neural_temporal_baseline/model_comparison.csv`, `reports/sprint50/cicids_baseline_data_checks.json`, `model_comparison_evidence.md`.
3. **Zaman hatası var mı?** Evet. Delta girdileri süre değil standartlaştırılmış olay sayısıdır. Ayrıca mevcut CICIDS artifact'ında 139.616 ayrı metin zamanı yalnız 140 sayısal zamana düşmüştür. Mevcut pandas 2.3.3 ile dönüşüm doğru saniye verebildiğinden tarihsel artifact hatasının kesin üretim ortamı bilinmiyor. Kavramsal delta hatası ve artifact birim hatası ayrı bulgulardır. `training.py:20`, `tensor_export.py:108`, `reports/sprint50/timestamp_units_evidence.json`.
4. **Sızıntı ve overfitting kanıtı?** Sprint-27 hedef sızıntısı kesindir. Eski tabular/statik özetlerde gelecek veri kullanımına uygun olmayan toplu hesaplar var. Kimlik ezberleme ve overfitting riski mevcut; bütün modellerin overfit olduğu veya olmadığı kanıtlanamaz. 84 geçmişin 18'inde en iyi validation epoch'u sondan önce. Eğitim/validation farkı tek başına tanı değildir. `overfitting_leakage_risks.md`, `reports/sprint50/training_history_audit.csv`.
5. **Eğitim yeterli mi?** Gerçek Adam + ağırlıklı BCE, dropout, clipping, validation eşiği ve çoklu seed mevcut. Ancak yanlış zaman, eksik checkpoint geri yükleme, bozuk optimize gradyan yolu, kısmi ablation ve kilitlenmemiş deney kökeni nedeniyle akademik üstünlük için yeterli değil. `training_optimization_audit.md`.
6. **En kritik beş düzeltme?** F01–F05 yukarıdaki tabloda. Önce doğruluk, sonra hız ve F1 optimizasyonu.
7. **Küçük düzeltme ve mimari geliştirme ayrımı?** Checkpoint geri yükleme, zaman birimi kontrolü, doğru sayaç adlandırma, eşik/FPR raporu ve ölçüm saati dar kapsamlıdır. Gerçek düğüm delta takibi durum yönetimi değişikliğidir. Bellek gradyanı, gerçek cold-start öğrenimi ve tüm heterojen ilişkileri işleyen model daha geniş eğitim/mimari değişikliğidir. `sprint51_implementation_plan.md`.
8. **Sıra?** Hedef sızıntılı çıktıları ayır → zaman/birim sözleşmesi → checkpoint tekrar üretimi → bellek gradyan kapısı → nedensel veri ve ortak değerlendirme → gerçek cold-start → küçük kontrollü ablation. P0/P1 kapıları geçmeden büyük benchmark başlatılmamalı.
9. **Hangi veri?** Gerçek zaman ve tutarlı varlık bağları için LANL'nin eşzamanlı auth/red-team bağlamı veya OpTC'nin sınırlı host/zaman shard'ı; mevcut Splunk senaryoları bağlama doğruluğu tanısı için kullanılabilir fakat olay düzeyinde etiket eksiktir. Yerel flow-feature-only CICIDS gerçek zamansal üstünlük kanıtı olamaz. Lisans/erişim ve etiket sınırları `dataset_integrity_audit.md` içinde.
10. **Akademik anlatım?** "Çok kaynaklı güvenlik olaylarının graf/zaman temsillerine dönüştürülmesini ve açıklanabilir aday ilişkiler üretilmesini sağlayan araştırma prototipi; bazı deneylerde gerçekten eğitilmiş sinirsel bellek baseline'ları var, fakat gerçek kronolojide ek katkı henüz gösterilmedi." Sprint-27 sonuçları eğitilmiş model bulgusu olarak kullanılmamalı. Başarı oranı, veri ve protokol açıklaması olmadan genellenmemeli.

## Statik 0,94 / Temporal 0,85 Bulgusunun Sınırı

Sprint-24B'nin aynı 512 test olayı ve 42/52/62 seed'lerinde statik ortalama F1 `0.939809`, temporal `0.850730`. Fark yaklaşık **8,91 yüzde puanı**. Testte 379 pozitif, 133 normal örnek var. Temporal üç seed'de de her olayı pozitif seçiyor; FPR `1.0`. Bu nedenle 0,85 değeri işe yarayan ayrıştırma kanıtı değil. Statik seed 42 FPR `45/133 = 0.338346`; onun da SOC kullanımı için düşük yanlış alarm gösterdiği söylenemez.

Sprint-25 sentetik small protokolünde fark yaklaşık 0,29 puana iner. Sprint-26 shared-entity protokolünde temporal daha yüksek, unseen-entity protokolünde ise temporal F1 standart sapması yaklaşık 0,36'dır. Bunlar aynı deney değildir. Detaylar ve kaynak satırları `model_comparison_evidence.md`; makinece okunabilir 81 ölçüm satırı `reports/sprint50/model_comparison_evidence.csv`.

## Rapor Dizini

- [Veri bütünlüğü](dataset_integrity_audit.md): kaynaklar, sayımlar, etiket güveni ve gerçek zaman uygunluğu.
- [Temporal mimari](temporal_architecture_review.md): iki ayrı bellek yaklaşımı, mesaj, GRU, zaman ve gradyan.
- [Eğitim denetimi](training_optimization_audit.md): fiilî/varsayılan ayarlar, checkpoint ve ölçümler.
- [Sızıntı ve overfitting riskleri](overfitting_leakage_risks.md): mevcut kontrol, eksik kontrol, önerilen test.
- [Karşılaştırma kanıtı](model_comparison_evidence.md): protokol bazında ölçümler ve alternatif açıklamalar.
- [Ablation tasarımı](ablation_experiment_plan.md): yalnız plan; yeni sonuç değildir.
- [Sprint-51 uygulama planı](sprint51_implementation_plan.md): onay sonrası sıralı kapılar.

Ham güvenlik kimlikleri burada yayımlanmadı. Denetim sırasında mevcut model çıktıları düzeltilmedi veya yeniden üretilmedi; problemli tarihsel raporlar kanıt olarak korunuyor. PROJECT_STATUS/README bu sprintte değiştirilmedi.
