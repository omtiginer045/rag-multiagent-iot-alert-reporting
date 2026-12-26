# Alert seçim kuralı (Aşama 10)

> Test açılmadan önce yazıldı (2026-12-26). Dayanak: protokol Bölüm 10 ve 13. Danışman onayladı
> (G3, 2026-12-26, öğrenci aktarımı).
> Test açıldıktan sonra değiştirilmez.

## 1. Final alert'ler (test)

1. **Aday kayıtlar:** Test setinde gerçek ana sınıfı yedi saldırı ailesinden biri olan bütün satırlar. Benign seçilmez.
   Çelişkili ya da near-duplicate eşi olan satırlar çıkarılmaz; bu bilgi yalnız gold dosyasına yazılır.
2. **Aile sırası:** DDoS, DoS, Mirai, Recon, Spoofing, Web-Based, Brute Force (`configs/protocol.yaml` → `dataset.classes`).
3. **Seçim:** Tek üreteç kullanılır: `rng = numpy.random.default_rng(2026)`. Her aile için sırayla, adaylar `row_id`'ye göre küçükten
   büyüğe dizilir ve `rng.integers(n)` numaralı satır alınır. Aile başına 1, toplam 7 kayıt.
4. **Karıştırma:** Yedi kaydın dosyadaki sırası aynı üreteçle belirlenir: `rng.permutation(7)`. Kimlikler (`A0001`–`A0007`) bu sıraya göre
   verilir. Böylece sıra, gerçek aileyi ele vermez. Sıra bütün mimarilerde aynıdır.
5. **Eksik aile:** Bir ailede kayıt yoksa işlem durur.
6. **Yeniden seçim yok:** Seçim tahmine bakmadan yapılır. Model kaydı yanlış sınıflandırsa da, olasılık düşük olsa da, kayıt
   değiştirilmez. Yalnız teknik hata düzeltilir; aynı kural ve seed yeniden kullanılır.

## 2. Tahmin

- Model: kilitli ajan checkpoint'i `artifacts/checkpoints/GRU_seed11.pt` (SHA-256 `artifacts/checkpoint_manifest.json` içinde).
- Tahmin ve olasılıklar Aşama 09 test koşusunun dosyasından alınır; model yeniden çalıştırılmaz.
- Olasılıklar kalibre edilmemiş softmax skorudur (`score_type: raw_softmax`), dört ondalıkla yazılır.
- **Benign tahmini:** Kayıt yine batch'te kalır, ama alarm sayılmaz; `record_type: offline_detector_observation` ile işaretlenir.
  Diğerleri `detector_alert` olur.

## 3. Alert içeriği

- 39 feature'ın tamamı, CSV'deki adları ve ham değerleriyle verilir. Feature seçilmez, ölçekli değer ve SHAP kullanılmaz.
  Sonsuz ya da boş değer `null` yazılır ve sınırlılık olarak belirtilir.
- Cihaz, ürün, sürüm, adres ve zaman bilgisi veri setinde yoktur; `null` yazılır.
- **Alert'te bulunmayacaklar:** gerçek sınıf, alt tür, `row_id`, çelişki ve near-duplicate bilgisi, tahminin doğru olup olmadığı.
- **Ajanlara söylenmeyecekler:** her aileden bir kayıt seçildiği, bütün kayıtların gerçekte saldırı olduğu ve bu dosya.
  Aksi durumda ajan, gerçek sınıfı seçim kuralından tahmin edebilir.

## 4. Gold dosyası

`gold.csv` (private, Git dışında): `alert_id`, `row_id`, gerçek ana sınıf ve alt tür, çelişki ve near-duplicate işaretleri. Yalnız offline değerlendirici
okur. Alert dosyasının ve gold dosyasının SHA-256 değerleri `alert_manifest.json`'a yazılır.

## 5. Pilot alert'ler (validation)

Prompt, RAG ve rubrik denemeleri ayrı bir batch ile yapılır: aynı kural, aynı seed, validation satırları; kimlikler `P0001`–`P0007`.
Final alert'ler pilotta kullanılmaz.

## 6. Bilinen sınırlar

- Yanlış tahminler beklenir. Seçilen model validation'da Web-Based kayıtlarının %18'ini, Brute Force kayıtlarının %30'unu doğru
  sınıflandırdı (run `ids_trainval_20261226T163402Z`).
- Yedi kayıt, model başarımını ya da Benign kaynaklı yanlış alarmı ölçmez.
- Kayıtlar rastgeledir; aynı olaya ait oldukları varsayılmaz.
- Etiketler kayıt dosyasından gelir; seçilen bir kayıt gerçekte normal trafik olabilir (`docs/limitations.md` L8).
