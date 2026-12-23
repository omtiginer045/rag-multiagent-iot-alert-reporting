# Aşama 06 — Dört deep learning modeli: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin tam veri koşusundan sonra doldurulur. Aşama henüz tamamlanmadı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | — |
| Git commit | — |
| Ön işleme | `preprocess_20261223T001444Z` |
| Cihaz | — |
| Süre | — |
| Ayrıntılı çıktı | `results/06_models/` |

## Modeller

| Model | Yapı | Girdi |
|---|---|---|
| DNN | Dense katmanları → Dropout → 8 çıktı | (N, 39) |
| 1D-CNN | Conv1D blokları → global average pooling → Dense → Dropout → 8 çıktı | (N, 39, 1) |
| LSTM | LSTM katmanları (son adım) → Dense → Dropout → 8 çıktı | (N, 39, 1) |
| GRU | GRU katmanları (son adım) → Dense → Dropout → 8 çıktı | (N, 39, 1) |

- **Softmax ve loss:** Modeller logit döner; `CrossEntropyLoss` softmax'ı kendi içinde uygular. Etiketler tam sayı koddur,
  loss ağırlıksızdır.
- **Optimizer:** Adam, gradyan normu kırpma. L2, Adam `weight_decay` ile uygulanır; bias ve batch normalization'a uygulanmaz.
- **Dropout** protokol şablonundaki gibi yalnız çıktı katmanından öncedir; recurrent dropout yoktur.
- Denemedeki ayarlar `configs/protocol.yaml` → `smoke_test` bölümündedir ve elle seçilmiştir. Kesin ayarları Aşama 07 seçer.

## Deneme sonuçları

| Model | Parametre | Validation loss (önce → sonra) | Checkpoint eşitliği | Uç değerli satırlarda loss |
|---|---:|---|---|---|
| DNN | — | — | — | — |
| 1D-CNN | — | — | — | — |
| LSTM | — | — | — | — |
| GRU | — | — | — | — |

Pilot veri: train'den 100.000, validation'dan 20.000 satır; doğal sınıf dağılımı korunur. Pilot Macro-F1 değerleri sonuç
değildir ve modeller bunlara göre karşılaştırılmaz.

## Majority baseline (bütün validation)

| Sınıf | Accuracy | Macro-F1 |
|---|---:|---:|
| — | — | — |

## Donanım ölçümü

| Model | Ayar | Batch | Tahmini epoch süresi (dk) | 4 saate sığan epoch | En yüksek GPU belleği (MB) |
|---|---|---:|---:|---:|---:|
| — | — | — | — | — | — |

Bu ölçüm Aşama 07 Random Search bütçesi için danışmana sunulacak.

## Kısıtlar

- (N, F, 1) girdide F zaman adımı değildir; 1D-CNN, LSTM ve GRU **feature-axis baseline**'dır (`docs/limitations.md` L3).
- Epoch süreleri kısa ölçümden tahmindir.

## Kontrol listesi

- ☐ Dört model çalışıyor; model summary dosyaları hazır.
- ☐ Softmax ve loss uyumlu.
- ☐ Gerçek zaman serisi bulunmuyorsa sınırlama açık.
