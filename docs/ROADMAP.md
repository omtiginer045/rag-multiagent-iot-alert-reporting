# ROADMAP — Deney Protokolü v2.1 aşamaları

Kaynak: `docs/protocol.md` (Deney Protokolü v2.1). Kontrol listesi maddeleri protokoldeki
"Aşama kontrol listesi / teslim koşulu" metinleridir. **Bir aşamanın kontrol listesi bitmeden sonraki aşamaya geçilmez.**
Deneyleri öğrenci çalıştırır (bkz. `CLAUDE.md`). Her aşama sonunda `results/<aşama>/stage_report.md` taslağı hazırlanır.

Durum değerleri: **Bekliyor** · **Devam ediyor** · **Tamamlandı**

> **Veri sürümü v2 (2026-12-23):** DDoS, DoS ve Mirai 500.000'er satıra indirilir; Aşama 03–05 yeni veriyle yeniden yapılır.
> v1 sonuçları saklanır (`docs/dataset_versions.md`). Aşağıdaki v1 işaretleri v2 için geçerli değildir.

## Özet tablo

| Aşama | Başlık | Durum | Onay kapısı |
|---|---|---|---|
| 01 | Araştırma soruları ve protokol kaydı | **Tamamlandı** | G1 |
| 02 | Çalışma ortamı ve dosya yapısı | **Tamamlandı** | — |
| 03 | Veri denetimi ve sınıflar | **Tamamlandı** (v1 ve v2) | G1 |
| 04 | %70 / %15 / %15 bölme ve leakage | **Tamamlandı** (v1 ve v2) | **G1** |
| 05 | Ön işleme ve sınıf dengesizliği | **Tamamlandı** (v1 ve v2) | — |
| 06 | Dört deep learning modeli | **Tamamlandı** (v1 ve v2) | G2 |
| 07 | Random Search ve hiperparametre seçimi | **Tamamlandı** | **G2** |
| 08 | Beş bağımsız eğitim ve model kilidi | **Tamamlandı** | G3 |
| 09 | IDS metrikleri ve sonuç tabloları | **Tamamlandı** · test G3 onayından sonra bir kez ölçüldü | G3 |
| 10 | Test örnekleri ve JSON alert üretimi | **Tamamlandı** · final batch kilitli | **G3** |
| 11 | RAG bilgi tabanı ve güncellik | **Tamamlandı** · retrieval ayarı pilotla seçildi; snapshot onayı G4'te | G4 |
| 12 | Karşılaştırılacak ajan mimarileri | **Tamamlandı** · pilot `pilot_v6`; G4 onayı verildi (2026-12-30) | G4 |
| 13 | Agent deney yürütümü ve değerlendirme | **Tamamlandı** · 16 final koşu, hepsi geçerli | **G4** (pilot) / G5 (final) |
| 14 | Ground truth ve istatistiksel analiz | **Devam ediyor** · sonuçlar onaylandı (G5, 2026-12-31); öğrencinin gerekçe incelemesi kaldı | G5 |
| 15 | Figürler, etik ve nihai teslim | **Devam ediyor** · sonuç, figür ve kod onaylandı (G5, 2026-12-31); akademik rapor bekliyor | **G5** |

## Onay kapıları (protokol Bölüm 16)

| Kapı | Onaylanacak çıktı | Kapsadığı aşamalar | Durum |
|---|---|---|---|
| G1 | Protokol, veri audit ve split | 01–04 | **Onaylandı** (v1 ve v2: 2026-12-23, öğrenci aktarımı) |
| G2 | Model araması ve final konfigürasyon | 05–07 | **Onaylandı** (2026-12-25, öğrenci aktarımı) |
| G3 | Checkpoint kilidi, test ve alert manifesti | 08–10 | **Onaylandı** (öğrenci aktarımı): checkpoint kilidi, testin açılması, alert seçim kuralı (2026-12-26); alert manifesti (2026-12-27) |
| G4 | RAG snapshot, prompt, rubrik ve pilot | 11–13 (pilot) | **Onaylandı** (2026-12-30, öğrenci aktarımı) |
| G5 | Final sonuç, kod, figür ve akademik rapor | 13 (final)–15 | Sonuç, figür ve kod onaylandı (2026-12-31, öğrenci aktarımı); akademik rapor yazılınca ayrıca onaylanacak |

> Test G3 onayından sonra bir kez ölçüldü (2026-12-26). Gold dosyası Aşama 10'da üretilir; yalnız offline değerlendirici okur.

## Danışman cevabı beklenen konular

| Konu | Etkilediği aşama | Durum |
|---|---|---|
| Random Search bütçesi, v1 verisi için (`results/06_models/stage_report.md`, seçenek C) | 07 | Onaylanmıştı (2026-12-23); v2 bütçesi yerine geçti, hiç uygulanmadı |
| Veri azaltma: DDoS, DoS ve Mirai 500.000'er satır (veri sürümü v2) | 03–05 | Onaylandı (2026-12-23, öğrenci aktarımı) |
| v2 arama bütçesi: train'in %20'si, validation'ın tamamı, model başına 20 geçerli deneme, batch 512/1024, en çok 30 epoch, patience 5 | 07 | Onaylandı (2026-12-23, öğrenci aktarımı): Furkan Hoca onayladı; Prof. Dr. İstanbullu, Furkan Hoca'nın kararlarını onayladığını belirtti |
| Final eğitimlerin epoch sınırı ve patience değeri | 08 | Onaylandı (2026-12-25, öğrenci aktarımı): protokoldeki gibi en çok 100 epoch, patience 12 |
| GPU sunucusu erişimi (20 final eğitim) | 08 | Gerek kalmadı: danışman eğitimlerin laptop'ta yapılmasını onayladı (2026-12-25, öğrenci aktarımı) |
| İkinci kör değerlendirici | 14 | Değişti (2026-12-29, öğrenci aktarımı): danışman puanlamayacak. 2026-12-30: süre yetmediği için tek değerlendirici yapay zekâ (Claude); öğrenci gerekçeleri inceler. Sapma önerisi yazıldı |
| Gemini ücretsiz API kullanımı | 12–13 | Onaylandı (2026-12-26, öğrenci aktarımı); yalnız anonimleştirilmiş alert gönderilir |
| Etik kurul gerekliliği | 12, 15 | Gerekmiyor (2026-12-26, öğrenci aktarımı) |
| Etiket eşlemesi onayı (`configs/label_mapping.csv`) | 03 | Onaylandı (2026-12-22) |
| Çelişkili gruplar, duplicate, boş etiket, Inf/NaN, negatif IAT (`results/03_audit/stage_report.md`) | 03–05 | Öneriler onaylandı (2026-12-22) |
| `IAT` uç değerleri (`docs/limitations.md` L9) | 05 | Protokole uyulur, sınırlılık olarak yazılır; onaylandı (2026-12-23) |
| Protokol tutarsızlıkları (a)–(c) (`docs/protocol.md` sonu) | 01 | Öneriler onaylandı (2026-12-22) |
| Test erişim koşulları (`docs/test_access_policy.md`) | 01, 05, 08 | Temel kurallar onaylandı (2026-12-22) |
| Near-duplicate oranı yüksek: eşi olmayan test alt kümesinde ek duyarlılık analizi (`results/04_split/stage_report.md`) | 09 | Onaylandı (2026-12-22) |

---

## 01 — Araştırma soruları ve protokol kaydı · **Tamamlandı**

- ☑ Araştırma soruları ve literatür matrisi hazır. *(26 yayın okundu)*
- ☑ Protokol danışman onayından geçti ve sürümlendi. *(v2.1, 2026-12-22)*
- ☑ Test erişim yetkisi ve açılma koşulları belirlendi. *(`docs/test_access_policy.md`)*

**Üretilecek dosyalar:** `docs/protocol.md`, `docs/literature_matrix.csv` (≥15 yayın), `docs/literature_search.md` (sorgu, tarih, dahil/dışlama ölçütleri), `docs/test_access_policy.md`, `docs/deviation_log.csv`, `results/01_plan/stage_report.md`, `results/01_plan/g1_summary.md`

**Durum (2026-12-23):** matris 48 aday yayın içerir; 26 yayının analiz sütunları AI okumasıyla dolduruldu (2026-12-23). Scopus taraması yapıldı (2026-12-23), AI'ın eleme önerilerini öğrenci onayladı. Danışman yalnız Scopus taramasını yeterli buldu (2026-12-23, öğrenci aktarımı). Öğrenci 26 yayını okuduğunu bildirdi (2026-12-23).

## 02 — Çalışma ortamı ve dosya yapısı · **Tamamlandı**

- ☑ Ortam yeniden kurulabiliyor.
- ☑ Gizli anahtarlar ve veri Git dışında.
- ☑ Notebook veya script baştan sona yeniden çalışabiliyor. *(Audit ve split, 100k kesit; `results/02_env/stage_report.md`)*

**Üretilecek dosyalar:** `requirements.txt`, `requirements-lock.txt`, `README.md`, `CLAUDE.md`, `.gitignore`, `configs/protocol.yaml`, `results/env_info.json` (`src/env_info.py`), `docs/AI_USAGE.md`, `docs/ethics.md`, `docs/limitations.md`, `results/02_env/stage_report.md`

**data_audit.py güncellemesi (2026-12-21, kod yazıldı — öğrenci çalıştıracak):**
- ☑ `src/data_audit.py`: chunk'lı okuma, büyük/küçük harf duyarsız eşleme, `binary_label` dışlama, ayarlar `protocol.yaml`'dan; satır-grup dosyası `data/interim/` altında Parquet.
- ☑ Öğrenci 100 bin satırlık kesitte çalıştırdı (`results/audit_sample100k/`, run `audit_20261221T211002Z`).
- ☑ Öğrenci full veride çalıştırdı (`results/audit/`, run `audit_20261221T211852Z`).

## 03 — Veri denetimi ve sınıflar · **Tamamlandı**

- ☑ CSV, 8 ana sınıf ve alt tür eşlemesi doğrulandı.
- ☑ Feature sözlüğü ve audit raporu var.
- ☑ Dışlanan kayıtların gerekçesi ve sayısı kayıtlı.

**Üretilecek dosyalar:** `results/audit/dataset_manifest.json` (SHA-256, satır/sütun, boyut), `raw_label_inventory.csv`, `feature_dictionary.csv`, `class_table.csv` (Ham N / Geçerli N / Duplicate N / Çelişki N), `conflict_groups.csv`, `row_feature_hash` (Parquet), `audit_report.md`; `configs/label_mapping.csv` (danışman onaylı), `results/03_audit/stage_report.md`

### Veri sürümü v2 — Aşama 03–05'in tekrarı

- ☑ `src/reduce_data.py` 100k kesitte ve tam veride çalıştı; diğer sınıflar değişmedi (run `reduce_20261223T143548Z`).
- ☑ v2 audit'i yapıldı; CSV SHA-256 değeri azaltma raporuyla aynı (run `audit_20261223T145217Z`).
- ☑ v2 split'i yapıldı: üç set arasında ID ve feature hash kesişimi sıfır, her sınıf her sette var (run `split_20261223T150055Z`).
- ☑ v2 near-duplicate denetimi yapıldı (run `neardup_20261223T150340Z`; Aşama 09'daki ek analiz buna dayanır).
- ☑ v2 ön işlemesi yalnız train'de fit edildi; test dönüştürülmedi (run `preprocess_20261223T150846Z`).
- ☑ v2 majority baseline'ı hesaplandı: accuracy 0,2830, Macro-F1 0,0551 (run `smoke_20261223T152718Z`).
- ☑ v2 audit'i ve split'i danışmana sunuldu; G1 onaylandı (2026-12-23, öğrenci aktarımı).
- ☑ L1, L9 ve L11 v2 sayılarıyla güncellendi.

**Üretilecek dosyalar:** `docs/dataset_versions.md` tablosundaki v2 klasörleri, `results/03_reduction_v2/stage_report.md`

## 04 — %70 / %15 / %15 bölme ve leakage · **Tamamlandı**

Öğrenci `src/split_data.py`'yi tam veride çalıştırdı (2026-12-22, run `split_20261221T221344Z`). Split sabittir.

- ☑ Split manifestleri ve SHA-256 kayıtlı.
- ☑ Üç set arasında ID ve exact feature hash overlap sıfır.
- ☑ Sınıf dağılımları ve oranlar raporlandı.
- ☑ Kısıtlar ve doğrulanamayan leakage türleri açıkça yazıldı.

**Near-duplicate denetimi (2026-12-22; yalnız ölçüm, split'i değiştirmez):**
- ☑ Yöntem ve seviyeler sonuç görülmeden `configs/protocol.yaml`'da sabitlendi (6, 4, 3, 2 anlamlı basamak; ana seviye 3).
- ☑ `src/near_duplicate.py` yazıldı (yalnız sözdizimi kontrolü yapıldı).
- ☑ Öğrenci 100 bin satırlık kesitte çalıştırdı (iç kontroller geçti).
- ☑ Öğrenci tam veride çalıştırdı (run `neardup_20261221T235655Z`); sonuç `docs/limitations.md` (L1) ve aşama raporuna işlendi.

**Üretilecek dosyalar:** `data/splits/train_ids.csv`, `val_ids.csv`, `test_ids.csv` (test etiketleri ayrı dosyada), `results/04_split/split_manifest.json`, `split_class_distribution.csv`, `overlap_checks.json`, `near_duplicate/` (tablolar, manifest, rapor), `docs/limitations.md` güncellemesi, `results/04_split/stage_report.md`

## 05 — Ön işleme ve sınıf dengesizliği · **Tamamlandı**

- ☑ Scaler/imputer yalnız train üzerinde fit edildi (run `preprocess_20261223T001444Z`).
- ☑ Ön işleme nesneleri ve feature sırası saklandı.
- ☑ Validation/test dağılımı değiştirilmedi (test dönüştürülmedi).
- ☑ Tensor şekilleri ve etiket kodları doğrulandı.

**Üretilecek dosyalar:** `artifacts/preprocess/imputer.pkl`, `scaler.pkl`, `label_encoder.json`, `feature_order.json`, işlenmiş Parquet dosyaları (Git dışında), `results/05_preprocess/stage_report.md`

## 06 — Dört deep learning modeli · **Tamamlandı**

- ☑ Dört model çalışıyor; model summary dosyaları hazır (run `smoke_20261223T123108Z`).
- ☑ Softmax ve loss uyumlu.
- ☑ Gerçek zaman serisi bulunmuyorsa sınırlama açık (`docs/limitations.md` L3).

**Üretilecek dosyalar:** `src/models.py` (PyTorch), `results/06_models/model_summaries/*.txt`, `smoke_test.json`, `majority_baseline.json`, `results/06_models/stage_report.md`

## 07 — Random Search ve hiperparametre seçimi · **Tamamlandı**

> v2 bütçesi onaylandı (2026-12-23): train'in %20'si, validation'ın tamamı, model başına 20 geçerli deneme, batch 512/1024, en çok
> 30 epoch, patience 5; en iyi 5 aday iki ek seed ile tekrarlanır. `src/random_search.py` buna göre güncellendi.
> Tam arama bitti (run `search_20261223T161434Z`, 21,47 saat); seçim `configs/best_params.json` ile donduruldu, yeni tuning yapılmaz.

- ☑ Her mimari eşit arama bütçesi aldı; tüm değerler sonlu ve sınırlandırılmış.
- ☑ Tuning sadece train/validation kullandı.
- ☑ Best params, trial tablosu, search grafik ve seçim kuralı kayıtlı.

**Üretilecek dosyalar:** `configs/search_space.yaml`, `results/07_search/` (`search_trials.csv`, `epoch_log.csv`, `candidates.json`, `search_state.json`, `search_report.md`), `configs/best_params.json`, `figures/F3_random_search.*`, `results/07_search/stage_report.md`

## 08 — Beş bağımsız eğitim ve model kilidi · **Tamamlandı**

> 20 eğitim bitti (run `final_20261225T004729Z`, 29,61 saat). Seçilen aile GRU, ajan checkpoint'i GRU seed 11; kilit
> `artifacts/checkpoint_manifest.json`. Test 2026-12-26'da açıldı; kayıt `results/08_final/test_opening_record.md`.

- ☑ 20 model checkpoint'i ve eğitim logları hazır.
- ☑ Seçim yalnız validation ile yapıldı.
- ☑ Agent checkpoint ID ve SHA-256 donduruldu.
- ☑ Test açılma kaydı oluşturuldu.

**Üretilecek dosyalar:** `artifacts/checkpoints/<model>_seed<NN>.pt` (Git dışında), `results/08_final/training_logs/`, `artifacts/checkpoint_manifest.json`, `results/08_final/test_opening_record.md`, `figures/F4_learning_curves.*`, `results/08_final/stage_report.md`

## 09 — IDS metrikleri ve sonuç tabloları · **Tamamlandı**

> Betik: `src/evaluate_ids.py`. Önce train ve validation ölçüldü; test, G3 onayından sonra aynı kodla bir kez ölçüldü
> (run `ids_test_20261226T190721Z`).

- ☑ Üç split için metrikler ve 20 koşunun ham skorları var.
- ☑ Her sınıfın skorları, confusion matrix ve PR/ROC grafikleri hazır.

**Üretilecek dosyalar:** `results/09_ids/<split>/` (`metrics.csv`, `metrics_summary.csv`, `per_class_metrics.csv`, `confusion_matrices.csv`, `reliability.csv`; val ve test için `sensitivity.csv`, `curves.csv`), `latency.csv`, `latency_isolated.csv`, `evaluation_report_*.md` (T1 dahil), `data/predictions_v2/` (tahmin ve olasılıklar, Parquet, Git dışında), `figures/F5–F7.*`, `results/09_ids/stage_report.md`

## 10 — Test örnekleri ve JSON alert üretimi · **Tamamlandı**

> Seçim kuralı test açılmadan yazıldı: `results/10_alerts/selection_rule.md` (2026-12-26). Danışman onayladı (G3, 2026-12-26).
> Betik: `src/make_alerts.py`. Pilot (run `alerts_pilot_20261226T225618Z`) ve final (run `alerts_final_20261226T225742Z`) üretildi.
> Danışman alert manifestini onayladı (2026-12-27, öğrenci aktarımı); G3 tamamlandı.

- ☑ Yedi saldırı ailesinden birer benzersiz test kaydı; toplam 7, Benign yok.
- ☑ Gold label, label kodu ve cevap anahtarı alert'te yok.
- ☑ Aynı yedi kayıt içeren tek JSON batch tüm mimarilere gönderilecek (batch hazır; gönderim Aşama 13'te denetlenir).

**Üretilecek dosyalar:** `results/10_alerts/selection_rule.md` (test açılmadan önce), `alerts_batch.json`, `alert_schema.json`, `alert_manifest.json` (hash), `data/gold/gold.csv` (private, Git dışında), pilot karşılıkları (`pilot_*.json`, `gold_pilot.csv`), `results/10_alerts/stage_report.md`

## 11 — RAG bilgi tabanı ve güncellik · **Tamamlandı**

> Snapshot `rag_snapshot_20261227T005347Z`, indeks `rag_index_20261227T011034Z`; yeniden üretim denetlendi. Kural:
> `results/11_rag/retrieval_rule.md`. Pilotla seçilen ayar: 350 token, `single`, k = 5 (run `rag_choice_20261228T221151Z`).
> Snapshot'ın danışman onayı G4 ile verildi (2026-12-30, öğrenci aktarımı).

- ☑ Kaynak snapshot ve indeks tekrar oluşturulabiliyor.
- ☑ RAG ayarları validation pilotunda sabitlendi.
- ☑ CVE eşleştirme ve kaynak atfı kuralları tanımlandı.

**Üretilecek dosyalar:** `knowledge/source_manifest.csv` (URL, ID, tarih, SHA-256, lisans), `knowledge/index_<boyut>/` (`chunks.jsonl`, `index.faiss`; Git dışında), `configs/rag.yaml`, `results/11_rag/` (`snapshot_manifest.json`, `index_manifest.json`, `index_report.md`, `excluded_chunks.csv`, `retrieval_rule.md`, `pilot/`, `stage_report.md`)

## 12 — Karşılaştırılacak ajan mimarileri · **Tamamlandı**

> Tasarım ve hata kuralları: `results/12_agents/stage_report.md`. Raporlar Türkçe yazılır (öğrenci kararı, 2026-12-28).

- ☑ Altı konfigürasyon aynı giriş ve final schema ile çalışıyor (`pilot_v6`, 6/6).
- ☑ Model ve prompt sürümleri donduruldu. Gemini model ID, SDK, kota, anonimleştirme ve çağrı logları doğrulandı.
- ☑ Gerçek ağda otomatik aksiyon yok.

**Üretilecek dosyalar:** `src/agents.py` (M0–M5), `src/report.py`, `src/run_agents.py`, `configs/agents.yaml`, `configs/m0_templates.yaml`, `prompts/*.md`, `configs/report_schema.json`, `configs/supervisor_schema.json`, `results/12_agents/stage_report.md`, `results/12_agents/g4_package.md`

## 13 — Agent deney yürütümü ve değerlendirme · **Devam ediyor**

- ☑ Pilot ve final alert setleri ayrıldı.
- ☑ Bütün mimarilere aynı batch gönderildi (SHA-256 `alert_manifest.json` ile aynı; Aşama 10'dan devir).
- ☑ Hata ve maliyet kayıtları tutuldu.
- ☑ Tüm mimariler için aynı rubrik uygulandı.

**Üretilecek dosyalar:** `results/13_runs/pilot/`, `results/13_runs/final/reports/*.json|md` (16 rapor), `run_log.csv`, `agent_messages/`, `retrieval_logs/`, `results/13_runs/stage_report.md`

## 14 — Ground truth ve istatistiksel analiz · Sonuçlar hazır, gerekçeleri öğrenci inceliyor

- ☐ Gold, judge ve test sistemleri ayrıldı.
- ☐ İnsan değerlendirme ve agreement raporu hazır. *(Karşılanamayacak: puanları yapay zekâ verdi, uyum N/A; sapma kaydı 2026-12-30)*
- ☐ Pilot için betimleyici analiz; genişletilmiş deneyde eşleşmiş analiz planı hazır. *(Betimleyici analiz hazır; genişletme planı yazılmadı)*

Ek B kontrol listesi:
- ☑ Gold referans, rubrik ve ağırlıklar kilitli.
- ☑ 16 rapor aynı batch ve şema üzerinden üretildi.
- ☐ İki bağımsız kör puanlayıcı ve uyuşmazlık kayıtları hazır. *(Karşılanamayacak: tek değerlendirici yapay zekâ, sapma önerisi 2026-12-30)*
- ☑ Her oran için pay/payda, N/A ve hata sayıları kayıtlı (`results/14_eval/final/report_metrics.csv`).

> Rubrik, referans taslağı ve puanlama formu G4 onayı için önceden hazırlandı (2026-12-29); puanlama Aşama 13'ten sonra yapılır.

**Üretilecek dosyalar:** `configs/rubric.yaml`, `src/make_review_form.py`, `results/14_eval/gold_references/` (private), `claims.csv`, `review_scores.csv`, `report_metrics.csv`, T2–T3 tabloları, `results/14_eval/stage_report.md`

## 15 — Figürler, etik ve nihai teslim · Akademik rapor bekliyor

- ☑ README, ortam, protokol ve değişiklik günlüğü.
- ☑ Audit, split manifesti, preprocessing ve hash dosyaları.
- ☑ Random Search tüm trial'lar, 20 checkpoint, ham skorlar.
- ☑ Dondurulmuş alert manifesti, RAG kaynakları, prompts ve raporlar.
- ☐ Judge rubric, gold referans, insan puanları ve istatistik kodu. *(İnsan puanı yok; diğerleri hazır)*
- ☐ 400 dpi figürler ve vektör kaynaklar, akademik final raporu. *(Figürler hazır; rapor yazılacak)*

Ek F son teslim kontrolü (bkz. tutarsızlık (a): F12 dahil edilmeli):
- ☑ 8 sınıf, sabit %70/%15/%15 split ve leakage audit
- ☑ Sınırlandırılmış Random Search, 4 model × 5 seed, tüm split metrikleri
- ☑ 7 test girdisi, tek batch, 16 konsolide rapor; final prompt ve RAG snapshot kilitli
- ☐ Gold referans, iki kör puanlayıcı, SRQS ve objektif metrikler *(İki kör puanlayıcı yok; diğerleri hazır)*
- ☑ T1–T3 ve Bölüm 09 tam tabloları; F1–F11, 400 DPI ve vektör formatı
- ☑ Tek batch pilot sınırı açık; yayın genişletmesi ayrı, bağımsız batch planı
- ☑ Etik beyan, başarısız deney logu, yeniden çalıştırma komutları ve danışman onayı *(G5, 2026-12-31, öğrenci aktarımı; akademik rapor hariç)*
- ☑ F12 oluşturuldu ve okunabilirliği kontrol edildi (Ek G).

**Üretilecek dosyalar:** `figures/F1–F12.{png,pdf}` (400 dpi + vektör) ve üretim kodu, `docs/ethics.md`, `docs/limitations.md`, `docs/AI_USAGE.md`, final akademik rapor, `results/15_final/stage_report.md`
