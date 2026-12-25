# Aşama 08 — Beş bağımsız eğitim ve model kilidi: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin 20 final eğitiminden sonra doldurulur. Aşama henüz tamamlanmadı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | — |
| Git commit | — |
| Ön işleme (v2) | `preprocess_20261223T150846Z` |
| Arama | `search_20261223T161434Z` (`configs/best_params.json`) |
| Cihaz | — |
| Toplam eğitim süresi | — |
| Ayrıntılı çıktı | `results/08_final/final_report.md` |

## Yöntem

- **Eğitimler:** 4 model × 5 seed (11, 22, 33, 44, 55) = 20 eğitim. Her eğitim yeni model, yeni optimizer ve sıfırdan başlangıç
  ağırlıklarıyla başlar; ön işleme ve dondurulan ayarlar aynıdır.
- **Veri:** v2 train ve validation'ın tamamı. Test okunmaz.
- **Süre:** en çok 100 epoch, patience 12 (protokol değerleri; danışman onayı, öğrenci aktarımı, 2026-12-25).
- **Checkpoint:** validation Macro-F1'i en yüksek epoch. Dosya kaydedildikten sonra yeni modele yüklenir ve skor doğrulanır.
- **Train metrikleri:** eğitimden sonra checkpoint ile, train'in tamamında, inference modunda ve validation ile aynı yöntemle hesaplanır.
  Eğitim sırasındaki loss ayrıca kaydedilir.
- **Model ailesi:** beş validation Macro-F1'in ortalaması; eşitlikte az parametre, sonra alfabetik ad.
- **Ajan checkpoint'i:** seçilen ailenin validation Macro-F1 medyanındaki seed; eşitlikte küçük seed.
- **Kalibrasyon yapılmaz:** alert'lerde "confidence" yerine "max softmax score" kullanılır (protokol Bölüm 08).
- **Tekrarlanabilirlik:** Python, NumPy ve PyTorch seed'leri ayarlanır, deterministik GPU işlemleri istenir. Deterministik karşılığı
  olmayan işlem varsa PyTorch uyarı verir; başka donanımda aynı sayılar garanti edilmez.

Protokolde yazmayan ve sonuç görülmeden belirlenen kurallar: öğrenme eğrisindeki train değerleri her epoch sonunda train'in sabit
%10'luk alt örneğinde (seed 42) ölçülür ve seçimi etkilemez; duraklatılan eğitim, kaydedilen optimizer ve rastgelelik durumuyla son
biten epoch'tan sürer; NaN/Inf çıkan eğitimde seed değiştirilmez, betik durur ve danışman kararı istenir.

## Model aileleri (validation)

| Model | Macro-F1 (ortalama ± SS, 5 seed) | En düşük | En yüksek |
|---|---:|---:|---:|
| DNN | — | — | — |
| 1D-CNN | — | — | — |
| LSTM | — | — | — |
| GRU | — | — | — |

Validation hem early stopping hem seçim için kullanıldığından bu skorlar iyimserdir; test başarımı değildir.

## Kilit

| Alan | Değer |
|---|---|
| Seçilen aile | — |
| Ajan checkpoint'i (seed) | — |
| Ajan checkpoint'i SHA-256 | — |
| Manifest | `artifacts/checkpoint_manifest.json` |

## Kontrol listesi (protokol Bölüm 08)

- ☐ 20 model checkpoint'i ve eğitim logları hazır.
- ☐ Seçim yalnız validation ile yapıldı.
- ☐ Agent checkpoint ID ve SHA-256 donduruldu.
- ☐ Test açılma kaydı oluşturuldu.
