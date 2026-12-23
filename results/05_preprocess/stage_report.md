# Aşama 05 — Ön işleme ve sınıf dengesizliği: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin tam veri koşusundan sonra doldurulur. Aşama henüz tamamlanmadı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | — |
| Git commit | — |
| Split | `split_20261221T221344Z` (seed 42) |
| Parametre SHA-256 | — |
| Süre | — |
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
| Satır | — | — |
| Inf/NaN'lı satır | — | — |
| Negatif IAT | — | — |
| En büyük mutlak ölçekli değer (feature) | — | — |

Tensor şekilleri: DNN — · CNN/LSTM/GRU —

## Kısıtlar

- (N,F,1) girdide F zaman adımı değildir; CNN, LSTM ve GRU **feature-axis baseline**'dır, zamansal öğrenme iddiası yapılmaz.
- Sınıf dengesizliği korunur (Brute Force %0,028, Web-Based %0,053); etkisi Macro-F1 ve sınıf bazlı metriklerle izlenir.

## Kontrol listesi

- ☐ Scaler/imputer yalnız train üzerinde fit edildi.
- ☐ Ön işleme nesneleri ve feature sırası saklandı.
- ☐ Validation/test dağılımı değiştirilmedi.
- ☐ Tensor şekilleri ve etiket kodları doğrulandı.
