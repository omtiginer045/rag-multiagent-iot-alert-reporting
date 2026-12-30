# RAG-Enhanced Multi-Agent Architectures for Evidence-Grounded IoT Intrusion Alert Reporting

Balıkesir Üniversitesi Bilgisayar Mühendisliği bitirme projesi deney deposu.
**Öğrenci:** Ömer Coşkun · **Danışman:** Prof. Dr. Ayhan İstanbullu

> **Deneyler öğrenci tarafından çalıştırılmıştır.** Bu depodaki tüm deney betikleri (veri denetimi, split,
> ön işleme, eğitim, Random Search, test, alert üretimi, RAG/ajan koşuları, değerlendirme) öğrenci tarafından
> çalıştırılmış; sonuçlar öğrenci tarafından üretilmiştir. Yapay zekâ kod ve doküman taslağı yazdı, ayrıca
> **16 raporun kalite puanlarını verdi** (insan puanı yok) — ayrıntılar: [`docs/AI_USAGE.md`](docs/AI_USAGE.md).

## Proje özeti

1. **IDS karşılaştırması:** CICIoT2023 üzerinde dört derin öğrenme modeli (DNN, 1D-CNN, LSTM, GRU) 8 ana sınıfta
   (Benign + 7 saldırı ailesi) Random Search ve beş bağımsız eğitim seed'i ile kontrollü olarak karşılaştırılır.
   Birincil metrik **Macro-F1**; sınıf ağırlığı ve split sonrası yeniden örnekleme kullanılmaz. DDoS, DoS ve Mirai
   split'ten önce 500.000'er satıra indirilir ([veri sürümü v2](docs/dataset_versions.md)).
2. **Raporlama:** Seçilen sabit IDS checkpoint'inin 7 saldırı ailesinden birer test kaydı için ürettiği JSON alert'ler
   tek batch halinde altı mimariye verilir: M0 kural tabanlı, M1 tek LLM, M2 tek LLM + RAG, M3 çok ajan,
   M4 çok ajan + RAG, M5 çok ajan + RAG + Supervisor. 16 konsolide rapor, yapay zekâ puanlaması (insan puanı yok, [sınırlılık](docs/limitations.md)) ve
   iddia bazlı metriklerle (unsupported claim rate, completeness, factual correctness) karşılaştırılır.

Protokol: [`docs/protocol.md`](docs/protocol.md) (Deney Protokolü v2.1; bağlayıcı belge `docs/Omer_Deney_Protokolu_FINAL_v2_1.docx`)
· Yol haritası: [`docs/ROADMAP.md`](docs/ROADMAP.md)

## Sonuçlar

- **IDS (test, 5 seed ortalaması):** Macro-F1 GRU 0,7314 · LSTM 0,7307 · DNN 0,7225 · 1D-CNN 0,7048 ([rapor](results/09_ids/stage_report.md))
- **Raporlama (SRQS, ilk tekrar, AI puanı):** M0 62 · M1 62 · M2 54 · **M3 73** · M4 71 · M5 61. Ajanlara bölmek daha yüksek puanla birlikte
  görüldü; RAG ve Supervisor puanı artırmadı. Tek batch olduğu için sonuç betimleyicidir ([rapor](results/14_eval/stage_report.md)).

## Kurulum

Ortam: Windows 11, Python 3.12.6, NVIDIA RTX 3050 Laptop (4 GB), 16 GB RAM. Framework: **PyTorch**.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cu132
.venv\Scripts\python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
.venv\Scripts\python src/env_info.py   # donanım + sürüm kaydı -> results/env_info.json
```

Bütün alt paketlerin kesin sürümleri `requirements-lock.txt` içindedir (kurulum komutu dosyanın başında).
CUDA seçimi sürücüye bağlıdır: `nvidia-smi` çıktısındaki CUDA sürümü, kurulan paketinkinden (13.2) düşük olmamalıdır.
Aşağıdaki `python` komutları bu ortamda `.venv\Scripts\python` ile çalıştırılır.

## Veri

- Kaynak: `CIC2023_FULL_MERGED.csv` (≈45 milyon satır, 39 feature + `multiclass_label` + `binary_label`); öğrenciye hocası gönderdi.
  Orijinal 46-feature CICIoT2023'ten farklı bir sürümdür (bkz. [`docs/limitations.md`](docs/limitations.md)).
- Ham CSV **repoya kopyalanmaz ve Git'e girmez**; yolu [`configs/protocol.yaml`](configs/protocol.yaml) içindedir.
- `binary_label` hedefi ifşa ettiği için model girdisinden dışlanır.
- Etiket eşlemesi (34 alt tür → 8 ana sınıf): [`configs/label_mapping.csv`](configs/label_mapping.csv) — danışman onaylı.

## Klasör yapısı

| Klasör / dosya | İçerik |
|---|---|
| `CLAUDE.md` | AI asistanı için bağlayıcı proje kuralları |
| `configs/` | `protocol.yaml` (seed ve sabitler), `label_mapping*.csv`, search space, best params |
| `data/raw/` | Orijinal veri (salt okunur, **Git dışında**) |
| `data/reduced/` | v2 CSV'si (**Git dışında**) |
| `data/splits_v2/` | train/val/test ID listeleri |
| `src/` | Betikler (audit, split, preprocess, modeller, ajanlar) |
| `artifacts/` | scaler, label encoder, checkpoint, manifest |
| `results/` | audit, trial, metrik, tahmin, rapor, maliyet çıktıları; `results/<aşama>/stage_report.md` |
| `knowledge/` | RAG kaynak manifesti ve dondurulmuş indeks |
| `figures/` | 400 dpi PNG + PDF/SVG |
| `docs/` | `protocol.md`, `ROADMAP.md`, `deviation_log.csv`, `literature_matrix.csv`, `literature_search.md`, `test_access_policy.md`, `AI_USAGE.md`, `ethics.md`, `limitations.md` |

## Veri sürümü v2 — Çoğunluk sınıflarını azaltma

`src/reduce_data.py` DDoS, DoS ve Mirai'yi 500.000'er satıra indirir; ham CSV'yi değiştirmez. Aşağıdaki bütün betikler v2 ile
çalışır. Eski sonuçlar v1 klasörlerindedir ([`docs/dataset_versions.md`](docs/dataset_versions.md)).

```powershell
# 1) 100k kesit üzerinde deneme
.venv\Scripts\python src/reduce_data.py --allow-partial
# 2) Tam veri
.venv\Scripts\python src/reduce_data.py
```

Çıktılar: `data/reduced/` (yeni CSV, Git dışında) ve `results/03_reduction_v2/` (rapor, tablo, manifest).

## Aşama 03 — Veri denetimi

`src/data_audit.py` CSV yolunu, etiket sütununu ve dışlanan sütunları `configs/protocol.yaml`'dan okur;
satırları chunk'larla işler, etiketleri büyük/küçük harf duyarsız eşler.

```powershell
# 1) 100 bin satırlık kesit
python src/data_audit.py --nrows 100000 --no-sha --out results/audit_v2_sample
# 2) Tam veri
python src/data_audit.py --out results/audit_v2
```

Çıktılar (`results/audit_v2/`): `dataset_manifest.json`, `raw_label_inventory.csv`, `mapping_verification.csv`,
`feature_dictionary.csv`, `class_table.csv`, `subtype_table.csv`, `conflict_groups.csv`, `conflict_class_pairs.csv`,
`audit_report.md`. Satır-grup hash dosyası (split aşamasında kullanılır) Git dışında:
`data/interim/<out klasörü>/row_feature_hash.parquet`.
Betik veriyi değiştirmez ve silmez; eşlenemeyen etiket varsa durur.

## Aşama 04 — Split

`src/split_data.py` ham CSV'yi okumaz; Aşama 03'ün satır-grup dosyasını kullanır. Aynı feature vektörü tek sette kalır.

```powershell
# 1) 100k kesit üzerinde deneme (gerçek split değil)
python src/split_data.py --audit-dir results/audit_v2_sample --allow-partial --out results/04_split_v2_sample --splits-dir data/splits_v2_sample
# 2) Gerçek split
python src/split_data.py
```

Çıktılar: `results/04_split_v2/` (manifest, dağılım, kesişim kontrolleri, rapor) ve Git dışında `data/splits_v2/`
(ID listeleri). `data/splits_v2/private/test_labels.parquet` G3 onayından sonra bir kez açıldı.

### Near-duplicate denetimi

`src/near_duplicate.py` val/test vektörlerinin train'de neredeyse aynısı olma oranını ölçer; split'i değiştirmez,
etiket sütunlarını okumaz. Seviyeler `configs/protocol.yaml` içindeki `near_duplicate` bölümündedir.

```powershell
# 1) 100k kesit üzerinde deneme (oranlar tam veriyi temsil etmez)
python src/near_duplicate.py --audit-dir results/audit_v2_sample --split-dir results/04_split_v2_sample --out results/04_split_v2_sample/near_duplicate --allow-partial
# 2) Tam veri
python src/near_duplicate.py
```

Çıktılar: `results/04_split_v2/near_duplicate/`.

## Aşama 05 — Ön işleme

`src/preprocess.py` median imputer ve StandardScaler'ı yalnız train üzerinde fit eder; validation'a yalnız transform uygular.
Test dönüştürülmez: G3 onayından sonra burada kaydedilen nesnelerle dönüştürülür. Sınıf ağırlığı, yeniden örnekleme ve
feature selection yoktur.

```powershell
# 1) 100k kesit üzerinde deneme (çıktılar *_sample klasörlerine gider)
.venv\Scripts\python src/preprocess.py --audit-dir results/audit_v2_sample --split-dir results/04_split_v2_sample --allow-partial
# 2) Tam veri
.venv\Scripts\python src/preprocess.py
```

Çıktılar: `artifacts/preprocess_v2/` (imputer, scaler, etiket kodları, feature sırası), `results/05_preprocess_v2/` (rapor, manifest)
ve Git dışında `data/processed_v2/` (train/val, float32 Parquet).

## Aşama 06 — Model denemesi

`src/models.py` dört modeli, `src/training.py` ortak eğitim yardımcılarını içerir. `src/smoke_test.py` modelleri küçük bir
pilot veride dener, majority baseline'ı hesaplar, eğitim hızını ve GPU belleğini ölçer. Test seti okunmaz.

```powershell
# 1) 100k kesit üzerinde deneme
.venv\Scripts\python src/smoke_test.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
# 2) Tam veri
.venv\Scripts\python src/smoke_test.py
```

Çıktılar: `results/06_models_v2/` (model özetleri, baseline, hız tablosu, rapor). Pilot Macro-F1 değerleri sonuç değildir.

## Aşama 07 — Random Search

`src/random_search.py` v2 train'in %20'si ve validation'ın tamamıyla her model için 20 geçerli konfigürasyon dener. En iyi 5 adayı
iki ek seed ile yeniden eğitir ve ortalama validation Macro-F1'e göre seçer. Arama uzayı `configs/search_space.yaml`, bütçe `configs/protocol.yaml` içindedir. Test seti okunmaz.

```powershell
# 1) 100k kesit üzerinde deneme (küçültülmüş bütçe)
.venv\Scripts\python src/random_search.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
# 2) Tam arama
.venv\Scripts\python src/random_search.py
```

Arama Ctrl+C ile durdurulabilir; aynı komut kaldığı yerden devam eder. `--hours 10` süre sınırı koyar, `--models DNN` tek modeli
arar. `results/07_search/search_state.json` silinmez: devam kaydı odur. Seçim `configs/best_params.json` ile dondurulur.

## Aşama 08 — Final eğitimler

`src/train_final.py` dört modeli dondurulan ayarlarla, v2 train'in tamamında ve beş seed ile eğitir (20 eğitim; en çok 100
epoch, patience 12). Test seti okunmaz.

```powershell
# 1) 100k kesit üzerinde deneme (2 seed, 3 epoch)
.venv\Scripts\python src/train_final.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
# 2) 20 final eğitim
.venv\Scripts\python src/train_final.py
```

Ctrl+C ile durdurulabilir; aynı komut son biten epoch'tan devam eder. `--hours 10` süre sınırı koyar, `--models DNN` tek modeli
eğitir. `results/08_final/final_state.json`, `data/interim/08_final/` ve `artifacts/checkpoints/` silinmez. Yirmi eğitim bitince
model ailesi ve ajan checkpoint'i validation ile seçilir, `artifacts/checkpoint_manifest.json` ile kilitlenir.

## Aşama 09 — IDS metrikleri

`src/evaluate_ids.py` kilitli 20 checkpoint'i aynı yöntemle ölçer; eğitim ya da seçim yapmaz.

```powershell
# 1) 100k kesit üzerinde deneme
.venv\Scripts\python src/evaluate_ids.py --allow-partial
# 2) Train ve validation (test okunmaz)
.venv\Scripts\python src/evaluate_ids.py
```

Süre ölçümü GPU'da başka iş yokken ayrıca yapılır:

```powershell
.venv\Scripts\python src/measure_latency.py --allow-partial
.venv\Scripts\python src/measure_latency.py
```

Test yalnız danışmanın yazılı G3 onayından sonra, bir kez `--open-test` ile açılır. Koşullar eksikse betik durur
(`docs/test_access_policy.md` Bölüm 4). Çıktılar `results/09_ids/` altındadır; satır bazındaki tahmin ve olasılıklar
`data/predictions_v2/` altında Parquet olarak saklanır (Git dışında).

## Aşama 10 — Alert üretimi

`src/make_alerts.py`, test açılmadan önce yazılan kurala göre (`results/10_alerts/selection_rule.md`) yedi kayıtlık batch üretir.

```powershell
# 1) Pilot: validation'dan P0001-P0007
.venv\Scripts\python src/make_alerts.py --pilot
# 2) Final: testten A0001-A0007 (betik ve şema commit edildikten sonra)
.venv\Scripts\python src/make_alerts.py
```

Ajanlara yalnız `alerts_batch.json` verilir. Gerçek sınıflar `data/gold/` altındadır (Git dışında). Batch bir kez üretilir; betik yeniden
çalıştırılırsa dosyaları değiştirmez, yalnız aynı sonucu verip vermediğini denetler.

## Aşama 11 — RAG bilgi tabanı

Kaynak listesi ve ayarlar `configs/rag.yaml` içindedir. İnternet yalnız ilk iki adımda gerekir (kaynaklar ve embedding modeli).

```powershell
# 1) Kaynakları bir kez indir ve dondur (iki CISA belgesi tarayıcıdan indirilir; betik adresi ve yolu yazar)
.venv\Scripts\python src/fetch_sources.py
# 2) İndeksleri kur (350 ve 450 token)
.venv\Scripts\python src/build_index.py
# 3) Yeniden üretilebilirliği denetle (dosya değiştirmez)
.venv\Scripts\python src/build_index.py --check
# 4) Retrieval pilotu: arama, puanlama (0/1/2), seçim
.venv\Scripts\python src/rag_pilot.py
.venv\Scripts\python src/rag_pilot.py --judge
.venv\Scripts\python src/rag_pilot.py --score
```

Ham belgeler (`knowledge/raw/`) ve indeksler (`knowledge/index_*/`) Git dışındadır; SHA-256 değerleri `knowledge/source_manifest.csv` ve
`results/11_rag/` içindedir. This product uses the NVD API but is not endorsed or certified by the NVD. © 2026 The MITRE Corporation.
This work is reproduced and distributed with the permission of The MITRE Corporation.

## Aşama 12 — Ajan mimarileri

`src/agents.py` M0–M5'i, `src/report.py` ortak rapor denetimini, `src/run_agents.py` koşuları içerir. Ayarlar `configs/agents.yaml`, görev
metinleri `prompts/` altındadır. API anahtarı `.env` dosyasında tutulur (örnek: `.env.example`) ve Git'e girmez.

```powershell
# 1) Plan: sıra, dosya hash'leri ve RAG araması (API çağrısı yok; önce commit gerekir)
.venv\Scripts\python src/run_agents.py --batch pilot --name pilot_v6 --plan
# 2) LLM'siz deneme
.venv\Scripts\python src/run_agents.py --batch pilot --name pilot_v6 --only M0
# 3) Kalan mimariler (yarıda kalırsa aynı komut)
.venv\Scripts\python src/run_agents.py --batch pilot --name pilot_v6
# 4) Final (G4 onayından sonra): plan, ardından 16 koşu
.venv\Scripts\python src/run_agents.py --batch final --plan
.venv\Scripts\python src/run_agents.py --batch final
```

## Aşama 14 — Kör puanlama formu

Rubrik `configs/rubric.yaml`, referans taslağı `results/14_eval/reference_draft.md` dosyasındadır. Betik, biten raporlardan internetsiz açılan tek bir
HTML formu üretir. `blind_key.json` puanlama bitmeden açılmaz.

```powershell
# Deneme formu (pilot raporları)
.venv\Scripts\python src/make_review_form.py --name pilot_v6 --allow-partial
# Final formu (G4 onayından ve 16 koşudan sonra)
.venv\Scripts\python src/make_review_form.py --name final
```

Puanlar commit edildikten sonra kod anahtarı açılır, tablolar (T2, T3) ve figürler (F9–F12) üretilir. Betik puan değiştirmez.

```powershell
.venv\Scripts\python src/evaluate_reports.py
```

## Aşama 15 — Akış, dağılım ve mimari figürleri (F1, F2, F8)

```powershell
.venv\Scripts\python src/make_diagrams.py
```

## Kurallar

- Ham CSV, `.env`, API anahtarları ve gold dosyaları commit edilmez.
- Test G3 onayından sonra bir kez ölçüldü (2026-12-26); yeniden ölçülmez, sonucuna göre model değiştirilmez.
- Gold dosyasını yalnız offline değerlendirici okur; ajanlara verilmez.
- Preprocessing yalnız train üzerinde fit edilir; seed'ler `configs/protocol.yaml`'dan okunur.
- Protokoldeki her değişiklik `docs/deviation_log.csv`'ye yazılır.
- Commit mesajı formatı: `Aşama NN: <açıklama>`.
