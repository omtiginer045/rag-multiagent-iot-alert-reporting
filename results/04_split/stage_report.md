# Aşama 04 — Split ve leakage: aşama raporu

> AI yardımıyla yazıldı; tüm sayılar öğrencinin çalıştırdığı split koşusundan alındı.
> Aşama kontrol listesi tamam; **G1 danışman onayı bekleniyor**.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `split_20261221T221344Z` |
| Git commit | `4d25a0fb80aabab9e689a40fa78b4fc66817ab81` (commit edilmemiş değişiklik yok) |
| Audit | `audit_20261221T211852Z` |
| Seed / yöntem / grup | 42 / stratified_group_holdout / feature_hash |
| Split hash | `d4e919bae7db4870c0b72c41febbc40538dc977af040fd32fc90b003596f37ab` |
| Süre | 337,7 s |
| Dosya SHA-256, donanım, sürümler | `split_manifest.json` |

## Set özeti

| Set | Satır | Gerçek oran % | Grup | En büyük grup | Çelişkili satır | Çelişki % | Inf/NaN satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| Train | 31.513.461 | 70,000 | 14.267.593 | 1.110 | 9.292.834 | 29,49 | 730 |
| Validation | 6.752.887 | 15,000 | 3.057.320 | 1.156 | 1.991.324 | 29,49 | 177 |
| Test | 6.752.886 | 15,000 | 3.057.323 | 1.024 | 1.991.323 | 29,49 | 84 |
| Toplam | 45.019.234 | 100 | 20.382.236 | — | 13.275.481 | 29,49 | 991 |

## Sınıf dağılımı (satır)

| Sınıf | Train | Validation | Test |
|---|---:|---:|---:|
| Benign | 735.961 | 157.706 | 157.706 |
| DDoS | 22.775.338 | 4.880.429 | 4.880.430 |
| DoS | 5.422.588 | 1.161.983 | 1.161.983 |
| Mirai | 1.765.211 | 378.260 | 378.260 |
| Recon | 462.785 | 99.168 | 99.168 |
| Spoofing | 326.153 | 69.893 | 69.891 |
| Web-Based | 16.659 | 3.570 | 3.570 |
| Brute Force | 8.766 | 1.878 | 1.878 |

Hedef orandan en büyük sapma 0,0048 yüzde puan (Brute Force, train).

## Kontroller

- row_id, feature hash ve grup kesişimi: train–val, train–test ve val–test için **0**.
- Sekiz sınıfın tamamı her sette var.
- Sınıf, grup, çelişkili satır ve Inf/NaN toplamları Aşama 03 denetimiyle aynı.
- Etiketi boş 9 satır dışlandı (`excluded_rows.csv`).

## Kısıtlar

- Yalnız birebir aynı feature vektörlerinin setler arasında paylaşılması önlendi.
- Session, cihaz ve zaman sızıntısı kaynak bilgisi olmadığı için denetlenemedi ve dışlanamaz.
- Near-duplicate denetimi yapılmadı.
- Test etiketleri `data/splits/private/test_labels.parquet` içinde ayrı tutulur. Ham CSV ve Aşama 03'ün
  `row_feature_hash.parquet` dosyası da etiket içerir; test satırlarının etiketleri G3 onayına kadar kullanılmaz.

## Kontrol listesi

- ☑ Split manifestleri ve SHA-256 kayıtlı.
- ☑ Üç set arasında ID ve exact feature hash overlap sıfır.
- ☑ Sınıf dağılımları ve oranlar raporlandı.
- ☑ Kısıtlar ve doğrulanamayan leakage türleri açıkça yazıldı.
