# Aşama 04 — Split ve leakage: aşama raporu

> **ESKİ SÜRÜM (v1):** Azaltılmamış veriyle yapıldı. Geçerli sürüm v2'dir (`docs/dataset_versions.md`).

> AI yardımıyla yazıldı; tüm sayılar öğrencinin çalıştırdığı split koşusundan alındı.
> Aşama **tamamlandı**; danışman G1'i onayladı (öğrenci aktarımı, 2026-12-23).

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

## Near-duplicate denetimi

Yalnız ölçümdür; split değiştirilmedi, etiket okunmadı. Seviyeler sonuç görülmeden `configs/protocol.yaml`'da sabitlendi.

| Alan | Değer |
|---|---|
| Run ID | `neardup_20261221T235655Z` |
| Git commit | `ab678cb7b6209e7b310878bfd2318653ddc110b1` (commit edilmemiş değişiklik yok) |
| Yöntem | 6, 4, 3, 2 anlamlı basamağa yuvarlama + Aşama 03 ile aynı çift hash |
| Süre | 1.028,5 s |
| Ayrıntılı çıktı | `results/04_split/near_duplicate/` |

Karşı sette yuvarlanmış eşi bulunanların oranı (satır % / benzersiz vektör %):

| Seviye | val → train | test → train | test → val |
|---|---:|---:|---:|
| Yuvarlamasız | 0 / 0 | 0 / 0 | 0 / 0 |
| 6 basamak | 1,20 / 2,41 | 1,19 / 2,38 | 0,47 / 0,88 |
| 4 basamak | 45,83 / 18,72 | 45,48 / 18,72 | 17,06 / 7,39 |
| **3 basamak (ana seviye)** | **75,84 / 47,55** | **75,86 / 47,54** | **68,69 / 36,15** |
| 2 basamak | 84,40 / 65,59 | 84,39 / 65,57 | 80,78 / 57,78 |

- **İç kontroller geçti:** Yuvarlamasız kesişim 0; CSV'den yeniden hesaplanan hash'ler Aşama 03 ile satır satır aynı.
- **Ana sonuç:** 3 basamakta 6.752.886 test satırının 5.122.709'unun train'de eşi var; 1.630.177 satırın (%24,14) yok.
- **Satır oranı vektör oranından yüksek:** Eşi bulunan vektörler ortalamada daha çok tekrar ediyor.
- **Val ve test oranları neredeyse aynı:** İki set train'e benzerlik açısından dengeli.
- **Sonucun anlamı:** Test başarımı, train'e çok benzeyen akışlar üzerindeki başarımı ölçer ve iyimser olabilir (`docs/limitations.md`, L1).

### Danışman kararı

Öneri: split sabit kalsın; Aşama 09'da ana test sonucuna ek olarak, 3 basamakta train'de eşi **olmayan** test alt
kümesinde duyarlılık analizi verilsin. Karar test açılmadan önce alınmalı. Alt kümenin sınıf dağılımı bilinmiyor;
küçük sınıflarda örnek sayısı yetersiz kalabilir. **Karar: onaylandı** (öğrenci aktarımı, 2026-12-22).

## Kısıtlar

- Yalnız birebir aynı feature vektörlerinin setler arasında paylaşılması önlendi.
- Session, cihaz ve zaman sızıntısı kaynak bilgisi olmadığı için denetlenemedi ve dışlanamaz.
- Near-duplicate vektörler setler arasında yaygın (yukarıdaki tablo); split bunları ayırmıyor.
- Test etiketleri `data/splits/private/test_labels.parquet` içinde ayrı tutulur. Ham CSV ve Aşama 03'ün
  `row_feature_hash.parquet` dosyası da etiket içerir; test satırlarının etiketleri G3 onayına kadar kullanılmaz.

## Kontrol listesi

- ☑ Split manifestleri ve SHA-256 kayıtlı.
- ☑ Üç set arasında ID ve exact feature hash overlap sıfır.
- ☑ Sınıf dağılımları ve oranlar raporlandı.
- ☑ Kısıtlar ve doğrulanamayan leakage türleri açıkça yazıldı.
