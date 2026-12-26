# Aşama 08 — Beş bağımsız eğitim ve model kilidi: aşama raporu

> AI yardımıyla yazıldı. Sayılar öğrencinin çalıştırdığı final eğitimlerin kayıtlarından alındı. Test okunmadı.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `final_20261225T004729Z` |
| Git commit | `88c63d0` (iki oturumda aynı, commit edilmemiş değişiklik yok) |
| Ön işleme (v2) | `preprocess_20261223T150846Z` |
| Arama | `search_20261223T161434Z` (`configs/best_params.json`) |
| Cihaz | NVIDIA GeForce RTX 3050 Laptop GPU, PyTorch 2.16.0+cu132 (laptop kullanımı danışman onaylı; öğrenci onayı 2026-12-25'te, eğitim başladıktan sonra bildirdi) |
| Toplam eğitim süresi | 29,61 saat (DNN 0,55 · 1D-CNN 10,36 · LSTM 13,08 · GRU 5,62) |
| Oturum | 2; başarısız eğitim yok |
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
| GRU | 0,7305 ± 0,0040 | 0,7236 | 0,7330 |
| LSTM | 0,7291 ± 0,0022 | 0,7264 | 0,7317 |
| DNN | 0,7214 ± 0,0017 | 0,7190 | 0,7235 |
| 1D-CNN | 0,7049 ± 0,0021 | 0,7013 | 0,7066 |

Validation hem early stopping hem seçim için kullanıldığından bu skorlar iyimserdir; test başarımı değildir.

**Yorum**
- GRU ile LSTM arasındaki fark 0,0013'tür ve seed'ler arası sapmadan küçüktür. GRU önceden yazılan kurala göre seçildi;
  LSTM'den üstün olduğu iddia edilmez.
- Dört modelde de en zayıf sınıflar Web-Based (ortalama F1 0,19–0,28) ve Brute Force'tur (0,39–0,44).
- Train ile validation arasındaki ortalama Macro-F1 farkı LSTM'de 0,012, diğer modellerde 0,002–0,004'tür.

**Eğitimin seyri**
- 18 eğitim early stopping ile durdu. 1D-CNN seed 22 ve 33, 100 epoch sınırında durdu.
- 1D-CNN'in beş seed'inde de tek epoch'luk ani düşüşler görüldü (en düşük Macro-F1 0,468; seed 44, epoch 100). Nedeni
  araştırılmadı. Checkpoint en iyi epoch'tan alındığı için kaydedilen skorlar bu epoch'lardan gelmez.
- Eğitim 2026-12-25 sabahı terminal kapandığı için durdu ve yaklaşık 4 saat sonra aynı komutla sürdürüldü. Kesintiden yalnız 1D-CNN
  seed 33 etkilendi; epoch 71'den devam etti. Kesit denemesinde duraklatılan eğitim, kesintisiz eğitimle aynı sonucu vermişti.

Şekil: `figures/F4_learning_curves.png` (ve PDF). Ayrıntılı sınırlılıklar: `docs/limitations.md` L12.

## Kilit

| Alan | Değer |
|---|---|
| Seçilen aile | GRU (216.008 parametre) |
| Ajan checkpoint'i (seed) | `artifacts/checkpoints/GRU_seed11.pt` (seed 11, validation Macro-F1 0,7325) |
| Ajan checkpoint'i SHA-256 | `7de65e08a02bcd31da05f593603e869f6df2d3206fac92e60ec83501ba009369` |
| Manifest | `artifacts/checkpoint_manifest.json` (kilit: 2026-12-26 13.32) |
| Manifest SHA-256 | `22fb0a192fa9b106792b9875fd5cc0fed4585ab7ccf346b188d32a95c94efd3a` |

20 checkpoint dosyasının SHA-256 değeri manifestle karşılaştırıldı; hepsi aynı.

## Kontrol listesi (protokol Bölüm 08)

- ☑ 20 model checkpoint'i ve eğitim logları hazır.
- ☑ Seçim yalnız validation ile yapıldı.
- ☑ Agent checkpoint ID ve SHA-256 donduruldu.
- ☐ Test açılma kaydı oluşturuldu. *(Şablon hazır: `test_opening_record.md`. Danışmanın yazılı G3 onayından sonra, test açılırken doldurulur.)*
