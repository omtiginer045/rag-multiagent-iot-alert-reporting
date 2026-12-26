# Aşama 09 — IDS metrikleri ve sonuç tabloları: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin çalıştırdığı değerlendirmelerden sonra doldurulur.
> Test seti açılmadı.

## Koşu bilgisi

| Alan | Train ve validation | Test |
|---|---|---|
| Run ID | — | — |
| Git commit | — | — |
| Cihaz | — | — |
| Rapor | `evaluation_report_trainval.md` | `evaluation_report_test.md` |

## Yöntem

- **Modeller:** Aşama 08'de kilitlenen 20 checkpoint (4 model × 5 seed). Bu aşamada eğitim, seçim ya da ayar yapılmaz.
- **Ortak yöntem:** Train, validation ve test aynı kodla ölçülür. Macro-F1, Aşama 08'de kaydedilen değerlerle karşılaştırılır.
- **Test verisi:** G3 onayından sonra ham CSV'den okunur, kilitli imputer ve scaler ile dönüştürülür. Aynı kod önce validation'da
  denenir; sonuç Aşama 05 dosyasıyla birebir aynı olmalıdır.
- **Olasılık:** Ham softmax. Kalibrasyon yapılmadı; ECE (15 aralık), Brier ve güvenilirlik diyagramı verilir.
- **AP:** Basamaklı average precision; trapez PR alanı değildir.
- **FAR ve attack TPR:** Sekiz sınıflı tahminde saldırılar birleştirilerek hesaplanır; ayrı bir ikili model yoktur.
- **Süre:** Batch 1 ve 256, 5 ısınma + 10 ölçüm. CPU-GPU veri aktarımı dahil, ön işleme hariç.
- **Duyarlılık analizi (test, ana sonuca ek):** çelişkisiz alt küme ve 3 anlamlı basamakta train'de eşi olmayan alt küme.
  Kurallar test görülmeden yazıldı.
- **Dosya biçimi:** Satır bazındaki tahmin ve olasılıklar boyutları nedeniyle CSV yerine Parquet olarak, Git dışında saklanır.
  Train için satır bazında dosya yazılmaz; bütün metrikleri yazılır.

## Sonuçlar

| Model | Accuracy | Macro-F1 | Macro AP | FAR | MCC |
|---|---|---|---|---|---|
| DNN | — | — | — | — | — |
| 1D-CNN | — | — | — | — | — |
| LSTM | — | — | — | — | — |
| GRU | — | — | — | — | — |

T1 (test, ortalama ± SS). Train ve validation kopyaları değerlendirme raporlarındadır.

## Kontrol listesi (protokol Bölüm 09)

- ☐ Üç split için metrikler ve 20 koşunun ham skorları var.
- ☐ Her sınıfın skorları, confusion matrix ve PR/ROC grafikleri hazır.
