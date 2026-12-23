# Aşama 06 — Dört deep learning modeli: aşama raporu

> **ESKİ SÜRÜM (v1):** Azaltılmamış veriyle yapıldı. Geçerli sürüm v2'dir (`docs/dataset_versions.md`).

> AI yardımıyla yazıldı. Betiği öğrenci çalıştırdı; sayılar `results/06_models/` altındaki koşu çıktılarından alındı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `smoke_20261223T123108Z` |
| Git commit | `6d73bee` (commit edilmemiş değişiklik yok) |
| Ön işleme | `preprocess_20261223T001444Z` |
| Cihaz | NVIDIA GeForce RTX 3050 Laptop GPU, PyTorch 2.16.0+cu132 |
| Süre | 142,4 s |
| Test verisi | Okunmadı |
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

Bütün iç kontroller geçti: tensor şekilleri, olasılık toplamı, softmax-loss uyumu, sonlu loss ve gradyan, checkpoint eşitliği.

| Model | Parametre | Validation loss (önce → sonra) | Checkpoint farkı | Uç değerli satırlarda loss | Aynı satırlarda gradyan normu (kırpmadan önce) |
|---|---:|---|---:|---:|---:|
| DNN | 13.896 | 2,1693 → 0,3532 | 0 | 13,3777 | 264,50 |
| 1D-CNN | 17.288 | 2,1561 → 0,5292 | 0 | 17,6134 | 318,26 |
| LSTM | 21.832 | 2,0495 → 0,4055 | 0 | 1,5059 | 5,89 |
| GRU | 17.544 | 2,1175 → 0,4067 | 0 | 1,3425 | 4,02 |

**Uç değerler:** Train'in en uç değerli 256 satırında (en büyük ölçekli değer 3.639,62) loss ve gradyan sonlu kaldı. DNN ve
1D-CNN'de ikisi de LSTM ve GRU'dan çok daha büyük çıktı. Bu nedenle gradyan kırpma her eğitimde açık kalır (protokol arama
uzayında zaten zorunlu). Ayrıntı: `docs/limitations.md` L9.

Pilot veri: train'den 100.000, validation'dan 20.000 satır; doğal sınıf dağılımı korunur. Pilot Macro-F1 değerleri sonuç
değildir ve modeller bunlara göre karşılaştırılmaz.

## Majority baseline (bütün validation)

| Sınıf | Accuracy | Macro-F1 |
|---|---:|---:|
| DDoS (train'in en kalabalık sınıfı) | 0,722717 | 0,104880 |

6.752.887 satır. Hiçbir şey öğrenmeyen bu kural bile %72 accuracy verir; ana metrik bu yüzden Macro-F1'dir.

## Donanım ölçümü

Tam veri için tahmin (31.513.461 train, 6.752.887 validation satırı). Tablonun tamamı: `benchmark.csv`.

| Model | Ayar | Bir epoch, batch 64 (dk) | Bir epoch, batch 1024 (dk) | 4 saate sığan epoch (64 / 1024) | En yüksek GPU belleği (MB) |
|---|---|---:|---:|---:|---:|
| DNN | küçük | 47,36 | 2,67 | 5,1 / 90,0 | 36 |
| DNN | en büyük | 107,58 | 6,35 | 2,2 / 37,8 | 90 |
| 1D-CNN | küçük | 60,60 | 2,29 | 4,0 / 105,0 | 76 |
| 1D-CNN | en büyük | 46,09 | 29,49 | 5,2 / 8,1 | 472 |
| LSTM | küçük | 47,55 | 3,51 | 5,0 / 68,4 | 194 |
| LSTM | en büyük | 193,99 | 44,98 | 1,2 / 5,3 | 1.206 |
| GRU | küçük | 22,41 | 3,28 | 10,7 / 73,1 | 184 |
| GRU | en büyük | 74,02 | 38,15 | 3,2 / 6,3 | 1.212 |

- GPU belleği yeterlidir (en fazla 1,2 GB); darboğaz süredir.
- Patience 12 olduğu için early stopping en erken 13. epoch'ta devreye girer. Ölçülen 40 ayarın **25'inde 4 saate 13 epoch
  sığmaz**. Protokole göre süresi dolan deneme başarısız sayılır; tam veriyle arama büyük modelleri ve küçük batch'leri
  baştan eler.

## Random Search bütçesi

**Karar:** Danışman C seçeneğini onayladı (öğrenci aktarımı, 2026-12-23).

Tahmin, mimari başına 110 eğitim (100 konfigürasyon + en iyi 5'in iki ek seed'i) içindir. Ölçülen 10 ayarın ortalama süresi
kullanıldı, her eğitim 4 saatle sınırlandı. Kaç epoch gerekeceği bilinmediği için 13 ve 30 epoch varsayıldı.

| Seçenek | Arama verisi | Mimari başına konfigürasyon | Tahmini toplam süre |
|---|---|---:|---|
| A (protokol) | Tam train, tam validation | 100 | 1.339–1.556 saat (56–65 gün) |
| B | Train %10, validation %10 | 100 | 326–668 saat (14–28 gün) |
| **C (öneri)** | Train %5, validation %10 | 100 | 169–380 saat (7–16 gün) |
| D | Train %5, validation %10 | 50 | 92–207 saat (4–9 gün) |

- Önerilen C'de alt örnek bir kez, sınıf oranları korunarak seçilir ve dört modelde aynıdır. %5 train'de yaklaşık 440 Brute
  Force ve 830 Web-Based satırı kalır. En iyi 5 aday bütün validation'da değerlendirilir; 20 final eğitim tam train ile yapılır.
- Epoch sayısı 30'u aşarsa C de uzar: ortalama 60 epoch'ta yaklaşık 29 gün, 100 epoch'ta 42 gün. Gerçek süre aramanın ilk
  denemelerinden izlenir.
- A dışındaki seçenekler protokolden sapmadır; seçilen C `docs/deviation_log.csv`'ye yazıldı.
- 20 final eğitim (Aşama 08) bu sürelere dahil değildir. Seçilecek ayara göre 30 epoch'ta yaklaşık 170–520 saat sürebilir.

## Kısıtlar

- (N, F, 1) girdide F zaman adımı değildir; 1D-CNN, LSTM ve GRU **feature-axis baseline**'dır (`docs/limitations.md` L3).
- Epoch süreleri 100 adımlık ölçümden tahmindir. Aynı ayarın hızı kesit ve tam veri koşusu arasında 3,4 kata kadar değişti;
  süreler büyüklük mertebesi olarak okunmalıdır. Uzun eğitimde ısınma ve veri okuma süreyi artırabilir.

## Kontrol listesi

- ☑ Dört model çalışıyor; model summary dosyaları hazır.
- ☑ Softmax ve loss uyumlu.
- ☑ Gerçek zaman serisi bulunmuyorsa sınırlama açık (`docs/limitations.md` L3).
