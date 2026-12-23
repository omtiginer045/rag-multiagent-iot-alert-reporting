# Aşama 07 — Random Search ve hiperparametre seçimi: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin tam arama koşusundan sonra doldurulur. Aşama henüz tamamlanmadı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | — |
| Git commit | — |
| Ön işleme (v2) | `preprocess_20261223T150846Z` |
| Cihaz | — |
| Toplam deneme süresi | — |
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
| DNN | — | — | — | — | — | — |
| 1D-CNN | — | — | — | — | — | — |
| LSTM | — | — | — | — | — | — |
| GRU | — | — | — | — | — | — |

## Seçilen ayarlar

| Model | trial_id | Parametre | Validation Macro-F1 (ortalama ± SS) | Ayarlar |
|---|---:|---:|---:|---|
| DNN | — | — | — | — |
| 1D-CNN | — | — | — | — |
| LSTM | — | — | — | — |
| GRU | — | — | — | — |

Bunlar seçimde kullanılan validation skorlarıdır; test başarımı değildir. Figür: `figures/F3_random_search.png`.

## Kontrol listesi

- ☐ Her mimari eşit arama bütçesi aldı; tüm değerler sonlu ve sınırlandırılmış.
- ☐ Tuning sadece train/validation kullandı.
- ☐ Best params, trial tablosu, search grafik ve seçim kuralı kayıtlı.
