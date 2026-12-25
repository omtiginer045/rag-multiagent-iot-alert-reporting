# Aşama 07 — Random Search ve hiperparametre seçimi: aşama raporu

> AI yardımıyla yazıldı; sayılar öğrencinin çalıştırdığı arama koşusundan alındı. Aşama **tamamlandı**;
> G2 onaylandı (öğrenci aktarımı, 2026-12-25).

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `search_20261223T161434Z` |
| Git commit | `253c536` (commit edilmemiş değişiklik yok) |
| Ön işleme (v2) | `preprocess_20261223T150846Z` |
| Cihaz | NVIDIA GeForce RTX 3050 Laptop GPU, PyTorch 2.16.0+cu132; tek oturum |
| Arama verisi | train 520.065, validation 557.212 satır |
| Toplam deneme süresi | 21,47 saat (120 eğitim) |
| Ayrıntılı çıktı | `results/07_search/` |

## Yöntem

- **Arama verisi:** v2 train'in %20'si (sınıf oranları korunan alt örnek, seed 123, dört modelde aynı) ve validation'ın tamamı.
  Onaylı sapma (`docs/deviation_log.csv`, `docs/limitations.md` L10). Test okunmaz.
- **Arama uzayı:** `configs/search_space.yaml` (protokol Bölüm 07 tablosu; batch size yalnız 512 ve 1024). Aday listesi sonuç görülmeden üretilir
  (`candidates.json`).
- **Bütçe:** mimari başına 20 geçerli konfigürasyon (protokol: 100), en çok 150 çekim, arama seed'i 123.
- **Eğitim:** en çok 30 epoch, patience 5 (protokol: 100 ve 12), deneme başına 4 saat; ölçüt validation'ın tamamından Macro-F1.
- **Başarısız denemeler:** NaN/Inf, bellek hatası ve süre aşımı skorsuz kaydedilir, gizlenmez.
- **Seçim:** en iyi 5 aday 124 ve 125 seed'leriyle yeniden eğitilir. Üç eğitimin ortalama validation Macro-F1'i
  esas alınır; eşitlikte az parametre, sonra küçük trial_id. Üç eğitiminden biri başarısız olan aday seçilemez.

Protokolde yazmayan ve sonuç görülmeden belirlenen kurallar: katman/blok boyutları ayrı ayrı seçilir; 1D-CNN'de kernel bütün
bloklarda, LSTM/GRU'da units bütün katmanlarda aynıdır; süre sınırına epoch sonunda bakılır.

## Bütçe ve başarısız denemeler

| Model | Çekilen | Geçerli | NaN/Inf | Bellek | Süre aşımı | Süre (saat) |
|---|---:|---:|---:|---:|---:|---:|
| DNN | 20 | 20 | 0 | 0 | 0 | 0,64 |
| 1D-CNN | 20 | 20 | 0 | 0 | 0 | 9,51 |
| LSTM | 20 | 20 | 0 | 0 | 0 | 5,78 |
| GRU | 20 | 20 | 0 | 0 | 0 | 5,55 |

## Seçilen ayarlar

| Model | trial_id | Parametre | Validation Macro-F1 (ortalama ± SS) | Ayarlar |
|---|---:|---:|---:|---|
| DNN | 7 | 79.176 | 0,6943 ± 0,0030 | 512-64-128-128 birim, GELU, BN yok, dropout 0,2, lr 9,38e-4, batch 1024, L2 1e-5, clipnorm 1 |
| 1D-CNN | 15 | 184.520 | 0,6662 ± 0,0083 | 64-256-64 filtre, kernel 5, dense 256, GELU, BN var, dropout 0,5, lr 1,63e-4, batch 512, L2 1e-6, clipnorm 5 |
| LSTM | 13 | 808.520 | 0,7000 ± 0,0058 | 2 katman × 256, dense 64, ReLU, BN yok, dropout 0,1, lr 2,07e-3, batch 512, L2 1e-6, clipnorm 2 |
| GRU | 2 | 216.008 | 0,6998 ± 0,0019 | 1 katman × 256, dense 64, ELU, BN var, dropout 0,1, lr 3,13e-3, batch 512, L2 1e-6, clipnorm 5 |

Kesin değerler `configs/best_params.json` içindedir. Bunlar seçimde kullanılan validation skorlarıdır; test başarımı değildir.
Figür: `figures/F3_random_search.png`. Karşılaştırma için majority baseline Macro-F1: 0,0551.

## Yorum

- **Modeller sıralanmaz:** LSTM ile GRU arasındaki fark 0,0002'dir ve seed'ler arası sapmadan küçüktür. DNN de yakındır. Model
  ailesi Aşama 08'de, train'in tamamıyla ve beş seed ile yapılacak eğitimlerin validation ortalamasıyla seçilir.
- **Epoch sınırı etkili oldu:** 120 eğitimin 60'ı early stopping olmadan 30 epoch'ta bitti (DNN 19, 1D-CNN 8, LSTM 14, GRU 19).
  Daha uzun eğitimle skorlar ve aday sırası değişebilirdi.
- **Arama uzayının sınırı:** Seçilen LSTM ve GRU, listedeki en büyük birim sayısını (256) kullanır. Daha büyük modeller denenmedi.
- **Yavaş aday:** 1D-CNN 4. aday her eğitimde 2,5–2,7 saat sürdü (GPU belleği dolmuştu; nedeni doğrulanmadı). Süre sınırına
  takılmadı ve seçilmedi.

## Final eğitimler için karar

Final eğitimler protokoldeki gibi en çok 100 epoch ve patience 12 ile yapılacak (danışman onayı, öğrenci aktarımı, 2026-12-25). Aramadaki hızlara göre 20 final
eğitim, eğitimler 30 epoch sürerse yaklaşık 16 saat, hepsi 100 epoch sürerse en çok yaklaşık 53 saat alır (kaba tahmin).

## Kontrol listesi

- ☑ Her mimari eşit arama bütçesi aldı; tüm değerler sonlu ve sınırlandırılmış.
- ☑ Tuning sadece train/validation kullandı.
- ☑ Best params, trial tablosu, search grafik ve seçim kuralı kayıtlı.
