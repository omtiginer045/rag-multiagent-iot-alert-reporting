# Test erişim yetkisi ve açılma koşulları

> Dayanak: protokol Bölüm 01, 04, 08, 10 ve 16.
> Danışman iki temel kuralı onayladı (öğrenci aktarımı, 2026-12-22): test yalnız yazılı G3 onayıyla açılır; test verisinin
> ön işlemesi açılıştan sonra kilitli nesnelerle yapılır. Bölüm 4'teki ayrıntılı koşul listesi G1 özetiyle onaylandı (öğrenci aktarımı, 2026-12-23).

## 1. Kapalı dosyalar

| Dosya | İçerik | Durum |
|---|---|---|
| `data/splits_v2/private/test_labels.parquet` | Geçerli split'in (v2) test etiketleri | G3 onayından sonra bir kez açıldı (2026-12-26) |
| `data/splits/private/test_labels.parquet` | Eski split'in (v1) test etiketleri | Hiç açılmadı, açılmayacak |
| `data/interim/audit/row_feature_hash.parquet` | Bütün satırların sınıfını içerir | Test satırlarının `main_class` değeri kullanılmaz |
| Ham CSV | Bütün etiketleri içerir | Test satırlarının etiketi okunmaz |
| `gold.csv` (Aşama 10) | Alert'lerin gerçek sınıfı | Yalnız offline değerlendirici okur; ajanlara verilmez |

## 2. Yetki
- Test yalnız **danışmanın yazılı G3 onayıyla** açılır.
- Açma ve değerlendirme komutunu yalnız öğrenci çalıştırır.
- AI asistanı test ve gold dosyalarını açmaz; yalnız öğrencinin paylaştığı çıktıyı yorumlar.

## 3. Açılmadan önce izin verilen kullanım

| İşlem | Kapsam | Durum |
|---|---|---|
| Veri denetimi (Aşama 03) | Split'ten önce bütün veri | Yapıldı (v1: 2026-12-22, v2: 2026-12-23) |
| Veri azaltma (v2) | Etiketler split'ten önce, yalnız satır seçimi için ham CSV'den okundu | Yapıldı (2026-12-23) |
| Split üretimi ve sınıf dağılımı (Aşama 04) | Etiketler yalnız katmanlama ve sayım için | Yapıldı |
| Near-duplicate denetimi (Aşama 04) | Test feature'ları; etiket okunmadı | Yapıldı |
| Ön işleme (Aşama 05) | Test dönüştürülmez; kilitli imputer/scaler ile test açıldıktan sonra dönüştürülür | Onaylandı (2026-12-22) |

Bu denetimlerin sonuçları model, feature veya hiperparametre seçiminde kullanılmaz.

## 4. Açılma koşulları (hepsi sağlanmalı)
- ☑ `best_params.json` donduruldu; Random Search bitti.
- ☑ 20 checkpoint'in (4 model × 5 seed) SHA-256 değerleri `artifacts/checkpoint_manifest.json` içinde.
- ☑ Model ailesi ve ajan checkpoint'i yalnız validation ile seçildi.
- ☑ Ön işleme nesneleri ve feature sırası kilitli.
- ☑ Değerlendirme betiği commit edildi ve validation üzerinde denendi (run `ids_trainval_20261226T163402Z`).
- ☑ Ek duyarlılık analizlerinin kuralları yazılı: çelişkisiz alt küme; near-duplicate eşi olmayan alt küme (3 anlamlı basamak).
- ☑ Alert seçim kuralı (`results/10_alerts/selection_rule.md`, seed 2026) commit edildi (`555d387`).
- ☑ `docs/deviation_log.csv` içinde onaysız kayıt yok (10 kayıt, 2026-12-26).
- ☑ Danışmanın G3 onayı kayıtlı (2026-12-26, yazılı mesaj, öğrenci aktarımı; `results/09_ids/g3_summary.md`).

`src/evaluate_ids.py --open-test` bu koşulları denetler ve eksik varsa durur. Onay `configs/protocol.yaml` → `test_access`
bölümüne yazılır; onay gelmeden bu bölüm değiştirilmez. Açılma kaydını (Bölüm 6) betik, test okunmadan hemen önce doldurur.

## 5. Açıldıktan sonra
- Bütün modeller tek otomatik protokolle bir kez değerlendirilir.
- Test sonucuna göre yeniden tuning, model/checkpoint değişikliği veya metrik değişikliği yapılmaz.
- Yalnız teknik hata (çökme, bozuk dosya) nedeniyle tekrar çalıştırılır; neden ve iki koşunun run_id değeri kaydedilir.
- Kural ihlali olursa silinmez; `docs/deviation_log.csv`'ye `test_data_accessed = evet` olarak yazılır ve danışmana bildirilir.

## 6. Açılma kaydı şablonu (`results/08_final/test_opening_record.md`)

Test 2026-12-26'da açıldı ve tek denemede ölçüldü (run `ids_test_20261226T190721Z`). Doldurulmuş kayıt yukarıdaki dosyadadır.

| Alan | Değer |
|---|---|
| Tarih ve saat | … |
| Açan | … |
| G3 onayı (tarih, belge) | … |
| Git commit | … |
| Split hash | … |
| Checkpoint manifesti SHA-256 | … |
| Değerlendirme komutu | … |
| run_id | … |
