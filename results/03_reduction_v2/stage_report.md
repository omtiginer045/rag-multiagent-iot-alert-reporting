# Veri sürümü v2 — Aşama 03–05 tekrarı: aşama raporu

> AI yardımıyla yazıldı; ölçülen sayılar öğrencinin çalıştırdığı koşulardan alındı.

## Karar

DDoS, DoS ve Mirai split'ten önce bütün veriden 500.000'er satıra indirilir; diğer sınıflar aynen kalır. Furkan Hoca'nın önerisi,
Prof. Dr. Ayhan İstanbullu'nun onayıyla (öğrenci aktarımı, 2026-12-23). v2 audit'i ve split'i için G1 de onaylandı (öğrenci
aktarımı, 2026-12-23). Protokol Bölüm 05'ten sapmadır (`docs/deviation_log.csv`).

- Seçim rastgele, tekrarsız ve seed 42 iledir; sınıf içindeki alt tür oranları korunur.
- Satırlar ham CSV'den bayt bayt kopyalanır. Ham CSV değişmez.
- Split ve ön işleme kuralları v1 ile aynıdır. Test etiketleri kapalı kalır.

## Koşular

| Adım | Run ID | Git commit | Süre |
|---|---|---|---:|
| Azaltma | `reduce_20261223T143548Z` | `eed759b` (commit edilmemiş değişiklik yok) | 135,9 s |
| Audit | `audit_20261223T145217Z` | `10a6533` | 49,9 s |
| Split | `split_20261223T150055Z` | `8567c51` (commit edilmemiş değişiklik yok) | 15,0 s |
| Near-duplicate | `neardup_20261223T150340Z` | `8567c51` (commit edilmemiş değişiklik yok) | 105,5 s |
| Ön işleme | `preprocess_20261223T150846Z` | `4ab82a8` (commit edilmemiş değişiklik yok) | 42,8 s |
| Model denemesi ve majority baseline | `smoke_20261223T152718Z` | `fbf39e3` (commit edilmemiş değişiklik yok) | 99,9 s |

## Satır sayıları

"Beklenen" sütunu v1 denetiminden hesaplandı; koşu sonucu değildir.

| Sınıf | v1 | v2 beklenen | v2 ölçülen | Train | Validation | Test |
|---|---:|---:|---:|---:|---:|---:|
| Benign | 1.051.373 | 1.051.373 | 1.051.373 | 735.960 | 157.706 | 157.707 |
| DDoS | 32.536.197 | 500.000 | 500.000 | 350.000 | 75.000 | 75.000 |
| DoS | 7.746.554 | 500.000 | 500.000 | 350.001 | 75.000 | 74.999 |
| Mirai | 2.521.731 | 500.000 | 500.000 | 350.000 | 75.000 | 75.000 |
| Recon | 661.121 | 661.121 | 661.121 | 462.785 | 99.168 | 99.168 |
| Spoofing | 465.937 | 465.937 | 465.937 | 326.155 | 69.890 | 69.892 |
| Web-Based | 23.799 | 23.799 | 23.799 | 16.659 | 3.570 | 3.570 |
| Brute Force | 12.522 | 12.522 | 12.522 | 8.766 | 1.878 | 1.878 |
| Toplam (etiketli) | 45.019.234 | 3.714.752 | 3.714.752 | 2.600.326 | 557.212 | 557.214 |

Etiketi boş 9 satır yeni CSV'de kalır (toplam 3.714.761 satır) ve v1'deki gibi split'te dışlanır. Ölçülen sayılar beklenenle
aynıdır. Azaltılan sınıflarda alt tür payları en çok 0,0001 yüzde puan değişti (`reduction_table.csv`).

Yeni CSV SHA-256: `ba479b6b15d5072785310839edf5ecab0a5645b52fdd66595a68557e4288717d`

Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67`. Hedef orandan en büyük sapma 0,0048 yüzde puandır
(Brute Force, train). Çelişkili satır payı üç sette de yaklaşık %7,06'dır.

Ön işleme: median ve StandardScaler 2.600.326 train satırında fit edildi. `Rate` 111 train ve 27 validation satırında, `Std` ve
`Variance` 103 ve 24 satırda train medyanıyla dolduruldu. Train'de sabit feature yok. Uç değerler: `docs/limitations.md` L9.

## v1 ile karşılaştırma

| Ölçüm | v1 | v2 |
|---|---:|---:|
| Fazla kopya satır | %54,7 | %10,26 (381.171) |
| Çelişkili gruplardaki satır | %29,49 | %7,06 (262.220) |
| Çelişkili satır, DDoS içinde | %29,47 | %18,61 |
| Çelişkili satır, DoS içinde | %47,25 | %28,38 |
| Sonlu olmayan değer içeren satır (etiketli) | 991 | 157 |
| Test satırlarının train'de near-duplicate'i (3 basamak) | %75,86 | %24,78 (138.074) |
| Aynı ölçüm, 4 basamak | %45,48 | %9,72 |
| Train'de eşi olmayan test satırı (3 basamak) | %24,14 | %75,22 (419.140) |
| Majority baseline Macro-F1 (validation) | 0,1049 | 0,0551 |
| Majority baseline accuracy (validation) | 0,7227 (hep DDoS) | 0,2830 (hep Benign) |

Audit'in okuduğu CSV'nin SHA-256 değeri azaltma raporundakiyle aynıdır. Çelişkili grupların %96,91'i (36.836) DDoS + DoS'tur.
Duplicate ve çelişki oranları, satırlar seyreltildiği için düştü: bir grubun kopyalarının çoğu seçilmedi. Bu, DDoS ile DoS'un
kaynak veride daha iyi ayrıldığını göstermez.

v1'de onaylanan kurallar (çelişkili ve aynı etiketli duplicate'leri silmeden aynı gruba atama, median imputation) aynen uygulanır.

## Model denemesi ve arama süresi

Dört model v2 verisinde bütün teknik kontrollerden geçti; bellek kullanımı en çok 1.212 MB. Pilot Macro-F1 değerleri sonuç
değildir. Baseline v1'den farklıdır, çünkü en kalabalık sınıf artık Benign'dir.

Random Search için tahmini toplam süre (dört model, model başına 20 deneme + 10 tekrar eğitim, batch 512/1024 hızlarının
ortalaması): eğitimler ortalama 15 epoch sürerse yaklaşık 11 saat, hepsi 30 epoch sürerse yaklaşık 22 saat. Bütün adaylar en büyük
model olursa üst sınır yaklaşık 38 saattir. Kısa hız ölçümünden hesaplandı.

## Kontrol listesi

- ☑ Diğer sınıflar değişmedi; yeni CSV'nin SHA-256 değeri kayıtlı.
- ☑ Setler arasında ID, grup ve feature hash kesişimi sıfır; her sınıf her sette var.
- ☑ Ön işleme yalnız train'de fit edildi; test dönüştürülmedi ve etiketleri açılmadı.
