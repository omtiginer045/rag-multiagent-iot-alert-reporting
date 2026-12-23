# Veri sürümü v2 — Aşama 03–05 tekrarı: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin koşularından sonra doldurulur.

## Karar

DDoS, DoS ve Mirai split'ten önce bütün veriden 500.000'er satıra indirilir; diğer sınıflar aynen kalır. Furkan Hoca'nın önerisi,
Prof. Dr. Ayhan İstanbullu'nun onayıyla (öğrenci aktarımı, 2026-12-23). Protokol Bölüm 05'ten sapmadır (`docs/deviation_log.csv`).

- Seçim rastgele, tekrarsız ve seed 42 iledir; sınıf içindeki alt tür oranları korunur.
- Satırlar ham CSV'den bayt bayt kopyalanır. Ham CSV değişmez.
- Split ve ön işleme kuralları v1 ile aynıdır. Test etiketleri kapalı kalır.

## Koşular

| Adım | Run ID | Git commit | Süre |
|---|---|---|---:|
| Azaltma | `reduce_20261223T143548Z` | `eed759b` (commit edilmemiş değişiklik yok) | 135,9 s |
| Audit | — | — | — |
| Split | — | — | — |
| Near-duplicate | — | — | — |
| Ön işleme | — | — | — |
| Majority baseline | — | — | — |

## Satır sayıları

"Beklenen" sütunu v1 denetiminden hesaplandı; koşu sonucu değildir.

| Sınıf | v1 | v2 beklenen | v2 ölçülen | Train | Validation | Test |
|---|---:|---:|---:|---:|---:|---:|
| Benign | 1.051.373 | 1.051.373 | 1.051.373 | — | — | — |
| DDoS | 32.536.197 | 500.000 | 500.000 | — | — | — |
| DoS | 7.746.554 | 500.000 | 500.000 | — | — | — |
| Mirai | 2.521.731 | 500.000 | 500.000 | — | — | — |
| Recon | 661.121 | 661.121 | 661.121 | — | — | — |
| Spoofing | 465.937 | 465.937 | 465.937 | — | — | — |
| Web-Based | 23.799 | 23.799 | 23.799 | — | — | — |
| Brute Force | 12.522 | 12.522 | 12.522 | — | — | — |
| Toplam (etiketli) | 45.019.234 | 3.714.752 | 3.714.752 | — | — | — |

Etiketi boş 9 satır yeni CSV'de kalır (toplam 3.714.761 satır) ve v1'deki gibi split'te dışlanır. Ölçülen sayılar beklenenle
aynıdır. Azaltılan sınıflarda alt tür payları en çok 0,0001 yüzde puan değişti (`reduction_table.csv`).

Yeni CSV SHA-256: `ba479b6b15d5072785310839edf5ecab0a5645b52fdd66595a68557e4288717d`

## v1 ile karşılaştırma

| Ölçüm | v1 | v2 |
|---|---:|---:|
| Fazla kopya satır | %54,7 | — |
| Çelişkili gruplardaki satır | %29,49 | — |
| Test satırlarının train'de near-duplicate'i (3 basamak) | %75,86 | — |
| Majority baseline Macro-F1 (validation) | 0,1049 | — |

## Kontrol listesi

- ☑ Diğer sınıflar değişmedi; yeni CSV'nin SHA-256 değeri kayıtlı.
- ☐ Setler arasında ID, grup ve feature hash kesişimi sıfır; her sınıf her sette var.
- ☐ Ön işleme yalnız train'de fit edildi; test dönüştürülmedi ve etiketleri açılmadı.
