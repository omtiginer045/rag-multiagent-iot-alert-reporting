# CLAUDE.md — Proje kuralları ve bağlam

Bu dosya, bu depoda çalışan AI asistanı (Claude) için bağlayıcı kurallardır.

**Proje:** RAG-Enhanced Multi-Agent Architectures for Evidence-Grounded IoT Intrusion Alert Reporting
**Kurum:** Balıkesir Üniversitesi, Bilgisayar Mühendisliği — bitirme projesi
**Öğrenci:** Ömer Coşkun · **Danışman:** Prof. Dr. Ayhan İstanbullu
**Protokol:** `docs/Omer_Deney_Protokolu_FINAL_v2_1.docx` (Deney Protokolü v2.1) — metinsel karşılığı `docs/protocol.md`
**Yol haritası:** `docs/ROADMAP.md` · **AI kullanım beyanı:** `docs/AI_USAGE.md`

---

## 1. EN ÖNEMLİ KURAL — Deneyleri öğrenci çalıştırır (danışman talimatı)

Danışman talimatı: *"Deneyleri sen yap, Claude yapmasın asla."*

- Deney betiklerini **ASLA çalıştırma**: veri denetimi, split, preprocessing, model eğitimi,
  Random Search, test, alert üretimi, RAG indeksleme/sorgu, ajan koşuları, değerlendirme, istatistik.
  Kodu yaz, açıkla, çalıştırma komutunu ver; **çalıştıran öğrencidir.**
  **Tek istisna (2026-12-30, öğrenci aktarımı):** Aşama 14'te raporları rubriğe göre Claude puanlar; puanlar AI puanı olarak etiketlenir.
- Gerçek veri dosyalarını (ham CSV, Parquet, split dosyaları, tahmin/olasılık dosyaları, gold dosyaları)
  **okuma/açma**. Etiket listesi vb. bilgiler yalnız öğrencinin sohbette paylaştığı çıktılardan alınır.
- Sonuç, sayı, metrik **UYDURMA**. Yalnız öğrencinin paylaştığı çıktıları yorumla.
  Şablon tablolarda boş hücreler `—` / `…` kalır.
- Dosya oluşturma/düzenleme yapılabilir. **Commit, push ve PR işlemlerini öğrenci yapar**;
  Claude `git commit`, `git push`, PR açma/merge komutlarını çalıştırmaz.
  Claude'un görevi: değişen dosya listesi + **commit başlığı ve açıklaması**, aşama sonunda da
  **PR başlığı ve açıklaması** yazmak. Okuma amaçlı git komutları (`status`, `diff`, `log`) serbesttir.
- **Dalı Claude açar:** Her aşamanın/işin başında, ilk dosya değişikliğinden **önce**, güncel `main`'den
  `asama-NN-<konu>` dalı açılır (`git switch -c`) ve bütün değişiklikler orada yapılır. `main` üzerinde
  dosya değiştirilmez. Önceki PR birleşmeden yeni dal açılacaksa önce öğrenciye sorulur.
- Her AI katkısı `docs/AI_USAGE.md` günlüğüne tarihli olarak eklenir.

## 2. Veri ve bütünlük kuralları

- `data/raw/` **salt okunur**. Ham CSV repoya kopyalanmaz, Git'e girmez; yolu yalnız `configs/protocol.yaml` içinde tutulur.
- **Test seti ve gold dosyaları G3 onayına kadar açılmaz** (kod içinde de okunmaz).
- Preprocessing (imputer, scaler, feature selection, label encoder) **yalnız train üzerinde fit edilir**; val/test yalnız transform.
- `binary_label` hedefi ifşa eder → **asla model girdisi değildir** (`excluded_cols`).
- Class weight, SMOTE, oversampling/undersampling, dengeli batch **YASAK** (protokol Bölüm 05). Ana metrik **Macro-F1**.
  **Tek istisna (danışman onaylı, 2026-12-23):** veri sürümü v2'de DDoS, DoS ve Mirai **split'ten önce** 500.000'er satıra
  indirilir (`src/reduce_data.py`, `docs/limitations.md` L11). Split'ten sonra hiçbir yeniden örnekleme yapılmaz.
- **Geçerli veri sürümü v2'dir** (`docs/dataset_versions.md`). v1 dosyaları silinmez, taşınmaz, değiştirilmez; v1 testi hiç açılmaz.
- Seed'ler ve sabitler **`configs/protocol.yaml`'dan okunur**, koda elle yazılmaz.
- Protokolden her sapma **`docs/deviation_log.csv`'ye önerilir** (tarih, bölüm, değişiklik, gerekçe, test verisine erişim, onaylayan). Onaylayan sütununu Claude doldurmaz.
- Sonuç görüldükten sonra başarı kriteri değiştirilmez; başarısız koşular gizlenmez.

## 3. Aşama disiplini

- **Kontrol listesi bitmeden sonraki aşamaya geçilmez** (bkz. `docs/ROADMAP.md`).
- Onay kapıları: G1 (protokol, audit, split) · G2 (model araması, final konfig) · G3 (checkpoint kilidi, test, alert manifesti) · G4 (RAG snapshot, prompt, rubrik, pilot) · G5 (final sonuç, kod, figür, rapor).
- Her aşama sonunda **`results/<aşama>/stage_report.md` taslağı** hazırlanır (sayısal alanlar öğrencinin çıktısıyla doldurulur).
- Commit mesajı formatı: **`Aşama NN: <açıklama>`** (örn. `Aşama 02: ortam ve depo dokümanları`);
  başlığın altına madde madde açıklama. Claude yazar, öğrenci commit/push eder.
- Aşama sonunda Claude **PR başlığı ve açıklaması** hazırlar (özet, değişen dosyalar, kontrol listesi durumu,
  açık konular/sapmalar); PR'ı öğrenci açar ve birleştirir.

## 4. Danışman cevapları (öğrenci aktarımı; cevap beklenen konu kalmadı)

| Konu | Etkilediği aşama | Cevap |
|---|---|---|
| GPU sunucusu erişimi | 08 | Gerek kalmadı; eğitimler laptop'ta yapıldı (2026-12-25) |
| İkinci kör değerlendirici | 14 | Yok; danışman puanlamadan çekildi (2026-12-29). Süre yetmediği için raporları yapay zekâ (Claude) puanlar, öğrenci gerekçeleri inceler (2026-12-30, öğrenci aktarımı) |
| Gemini ücretsiz API kullanımı (veri gönderimi/anonimleştirme) | 12–13 | Kullanılabilir; yalnız anonimleştirilmiş alert gönderilir (2026-12-26) |
| Etik kurul gerekliliği | 15 (ve 12'de dış API) | Gerekmiyor (2026-12-26) |

## 5. Veri bağlamı

- Ham dosya (v1 kaynağı, salt okunur): `C:/Users/ocosk/Downloads/CIC2023_FULL_MERGED.csv` — 9,48 GB, ≈45 milyon satır, 41 sütun.
- Geçerli dosya (v2): `data/reduced/CIC2023_REDUCED_V2.csv` — 3.714.761 satır, aynı sütunlar, Git dışında.
- Sütunlar: 39 feature + `multiclass_label` (34 alt tür, **BÜYÜK HARF**: `DDOS-UDP_FLOOD`, `BENIGN`, `MITM-ARPSPOOFING` …) + `binary_label`.
- Orijinal 46-feature CICIoT2023'ten farklı sürüm: `flow_duration`, `Duration`, `Srate`, `Drate`, `urg_count`,
  `Magnitue`, `Radius`, `Covariance`, `Weight` **YOK**; `Time_To_Live` ve `IGMP` **VAR**.
- Zaman/session/cihaz/pcap sütunu yok → split **feature-hash gruplu stratified** olacak;
  session/temporal leakage dışlanamaz → `docs/limitations.md`.
- `CIC2023_DOS_DDOS_BENIGN_CLEAN.csv` yalnız 3 ana sınıf içerir → bu protokolde **KULLANILMAZ**.
- `Downloads` altındaki diğer CICIoT klasörlerine/dosyalarına **dokunulmaz**.
- Etiket eşlemesi: `configs/label_mapping.csv` (34 alt tür → 8 ana sınıf; danışman onaylı, 2026-12-22).
  Etiket eşlemesi büyük/küçük harf duyarsız yapılmalı.

## 6. Donanım ve teknik kısıtlar

- Windows 11, Python 3.12.6, Intel i7 12. nesil (20 thread), **16 GB RAM**, RTX 3050 Laptop **4 GB VRAM**.
- Framework: **PyTorch** (TensorFlow Windows'ta native GPU desteklemiyor). Dört modelde aynı çatı.
- 16 GB RAM → büyük veri **chunk'lı okunur**, **float32** kullanılır, ara veri **Parquet** (pyarrow) olarak saklanır.
- Sınıf dengesizliği yüksek (v1'de Brute Force ve Web-Based ≈ %0,03–0,05; v2'de ≈ %0,34–0,64) → stratified işlemler ve
  "her sınıf her sette" kontrolleri kritik.
- CNN/LSTM/GRU girdisi (N,F,1) → **feature-axis baselines**; zaman serisi iddiası yapılmaz.

## 7. Kod yazım notları

- Betikler `src/` altında, CLI argümanlı, `--help` açıklamalı; config yolu argümanla verilir.
- Her betik çıktısına run_id, tarih, git commit, config hash, seed, (varsa) split hash ve donanım bilgisini yazar.
- Betikler ham veriyi değiştirmez/silmez; beklenmeyen durumda (eşlenemeyen etiket, eksik sınıf) **durur**.
- Kod verildiğinde öğrenciye çalıştırma komutu `powershell` bloğu olarak verilir.
