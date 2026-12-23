# Aşama 05 — Ön işleme ve sınıf dengesizliği: aşama raporu

> **ESKİ SÜRÜM (v1):** Azaltılmamış veriyle yapıldı. Geçerli sürüm v2'dir (`docs/dataset_versions.md`).

> AI yardımıyla yazıldı; sayılar öğrencinin çalıştırdığı tam veri koşusunun raporundan alındı. Aşama **tamamlandı**.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `preprocess_20261223T001444Z` |
| Git commit | `7d617ec` (commit edilmemiş değişiklik yok) |
| Split | `split_20261221T221344Z` (seed 42) |
| Parametre SHA-256 | `c5cbc41183ce834781042f0cb2bff88ef765f000b41d8104550cafb307c556c0` |
| Süre | 712,7 s |
| Ayrıntılı çıktı | `results/05_preprocess/` |

## Yöntem

| İşlem | Train | Validation | Test |
|---|---|---|---|
| Inf ve negatif IAT → eksik değer | uygulanır | uygulanır | G3'ten sonra |
| Median imputation | fit + transform | transform | G3'ten sonra, transform |
| StandardScaler | fit + transform | transform | G3'ten sonra, transform |
| Feature selection | yok | yok | yok |
| Sınıf ağırlığı, yeniden örnekleme | yok | yok | yok |

- Median ve ölçekleme değerleri train'in bütün satırlarından hesaplanır; örnekleme yapılmaz.
- Etiket kodları `configs/protocol.yaml` sınıf sırasıdır (Benign 0 … Brute Force 7). Bilinmeyen etikette betik durur.
- Uç değerler kırpılmaz; protokolde böyle bir işlem yoktur. En büyük ölçekli değerler `feature_stats.csv` içindedir.
- Ham CSV test etiketlerini de içerir. Test satırları okunur okunmaz atılır; etiketleri eşlenmez, sayılmaz ve yazılmaz.

## Sonuçlar

| Alan | Train | Validation |
|---|---:|---:|
| Satır | 31.513.461 | 6.752.887 |
| Inf/NaN'lı satır | 730 | 177 |
| Doldurulan `Rate` / `Std` / `Variance` / `IAT` hücresi | 730 / 479 / 479 / 1 | 177 / 131 / 131 / 1 |
| Negatif IAT | 1 | 1 |
| En büyük mutlak ölçekli değer (feature) | 3.639,62 (`IAT`) | 799,87 (`SMTP`) |

- Satır ve sınıf sayıları Aşama 04 ile aynı. Train'de sabit feature yok.
- Tensor şekilleri (256 satırlık örnek): DNN (256, 39) · CNN/LSTM/GRU (256, 39, 1); X float32, y int64.

## Bulgular

- **`IAT` ölçeği tek tük uç değerlerle belirleniyor.** Train medyanı 0,00004, ölçek (standart sapma) 21,6, en büyük değer
  yaklaşık 78.600'dür. Bu tek değer varyansın yaklaşık %42'sini oluşturur. Ölçekleme sonrası olağan `IAT` değerleri 0'a çok
  yakın, dar bir aralığa sıkışır; validation sapması 1 yerine 0,05'tir. Modeller `IAT`'tan çok az yararlanabilir.
- **Seyrek feature'larda büyük değerler var.** `SMTP`, `IRC`, `Telnet`, `IGMP`, `cwr_flag_number`, `Rate` ve `ece_flag_number`
  train'de 495–1.200 ölçekli değere ulaşır. Eğitim kararlılığı Aşama 06'daki denemede izlenecek.
- **Tekrarlı görünen feature'lar:** `AVG` ile `Tot size` ve `IPv` ile `LLC` raporda aynı istatistikleri verir; `ARP` ile `IPv`
  ortalamalarının toplamı 1, ölçekleri aynıdır. Satır bazında eşitlik ayrıca denetlenmedi. Feature selection yapılmaz.
- Bu bulgulara göre hiçbir işlem değiştirilmedi. Danışman, `IAT` için protokole uyulmasını ve
  durumun sınırlılık olarak yazılmasını onayladı (öğrenci aktarımı, 2026-12-23; `docs/limitations.md` L9).

## Kısıtlar

- (N,F,1) girdide F zaman adımı değildir; CNN, LSTM ve GRU **feature-axis baseline**'dır, zamansal öğrenme iddiası yapılmaz.
- Sınıf dengesizliği korunur (Brute Force %0,028, Web-Based %0,053); etkisi Macro-F1 ve sınıf bazlı metriklerle izlenir.

## Kontrol listesi

- ☑ Scaler/imputer yalnız train üzerinde fit edildi.
- ☑ Ön işleme nesneleri ve feature sırası saklandı (`artifacts/preprocess/`).
- ☑ Validation/test dağılımı değiştirilmedi. *(Test dönüştürülmedi; G3'ten sonra aynı nesnelerle dönüştürülür.)*
- ☑ Tensor şekilleri ve etiket kodları doğrulandı.
