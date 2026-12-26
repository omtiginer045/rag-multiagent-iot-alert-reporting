# Aşama 09 — IDS metrikleri ve sonuç tabloları: aşama raporu

> AI yardımıyla yazıldı. Sayılar öğrencinin çalıştırdığı koşulardandır.
> Test, danışmanın G3 onayından sonra bir kez ölçüldü (`results/08_final/test_opening_record.md`).

## Koşu bilgisi

| Alan | Train ve validation | Test |
|---|---|---|
| Run ID | `ids_trainval_20261226T163402Z` | `ids_test_20261226T190721Z` |
| Git commit | `e79bd01` | `a39f84b` |
| Cihaz | RTX 3050 Laptop GPU | RTX 3050 Laptop GPU |
| Süre | 18,9 dk | 6,1 dk |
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

## Validation sonuçları

Ortalama ± SS, 5 seed. Early stopping ve model seçimi validation ile yapıldığı için iyimserdir; test başarımı değildir.

| Model | Accuracy | Macro-F1 | Macro AP | FAR | MCC |
|---|---|---|---|---|---|
| DNN | 0,8422 ± 0,0008 | 0,7214 ± 0,0017 | 0,7682 ± 0,0011 | 0,1205 ± 0,0081 | 0,8073 ± 0,0011 |
| 1D-CNN | 0,8374 ± 0,0011 | 0,7049 ± 0,0021 | 0,7592 ± 0,0012 | 0,1240 ± 0,0057 | 0,8013 ± 0,0013 |
| LSTM | 0,8468 ± 0,0007 | 0,7291 ± 0,0022 | 0,7741 ± 0,0021 | 0,1148 ± 0,0083 | 0,8131 ± 0,0010 |
| GRU | 0,8478 ± 0,0012 | 0,7305 ± 0,0040 | 0,7765 ± 0,0038 | 0,1201 ± 0,0152 | 0,8143 ± 0,0014 |

- **Kontroller geçti:** 20 checkpoint'in train ve validation Macro-F1 değerleri Aşama 08 ile aynı. Validation CSV'den yeniden
  üretildi ve Aşama 05 dosyasıyla birebir aynı çıktı.
- **GRU ve LSTM çok yakın:** Macro-F1 farkı 0,0013; iki modelin seed sapmasından küçük.
- **Zor sınıflar:** Web-Based (F1 en çok 0,28) ve Brute Force (en çok 0,44) bütün modellerde düşük. GRU'da Web-Based satırlarının
  ortalama %48,5'i Recon, %25,8'i Benign olarak tahmin edildi. Etiket kaynaklı sınır için: `docs/limitations.md` L8.
- **DDoS ve DoS karışıyor:** DDoS satırlarının yaklaşık %30'u bütün modellerde DoS olarak tahmin edildi.
- **Yanlış alarm:** Benign satırlarının ortalama %11,5–12,4'ü saldırı sayıldı, çoğu Recon olarak. Ajan checkpoint'i GRU seed 11'in FAR değeri
  0,1439 ile 20 koşunun en yükseğidir. Checkpoint, önceden yazılan kuralla (medyan Macro-F1) seçildi ve değiştirilmez.
- **Kalibrasyon:** Ortalama ECE 0,0045–0,0058. Düşük skorlu aralıklarda çok az satır olduğu için oradaki noktalar güvenilir değildir.
- **Duyarlılık:** Near-duplicate eşi olan satırlar çıkarılınca Macro-F1 düşmedi (GRU 0,7332). Bu satırların skoru yükselttiğine dair
  işaret görülmedi. Çelişkili satırlar çıkarılınca Macro-F1 yaklaşık 0,012 arttı. Alt kümelerin sınıf dağılımı farklıdır.

## Süre ölçümü

Değerlendirme koşusundaki ölçüm (`latency.csv`) kararsız çıktı: aynı modelin 256'lık grubu 5 ile 25 ms arasında değişti, LSTM'de tek kayıt
256 kayıttan uzun sürdü. Ölçüm uzun CPU hesaplarının arasında yapılmıştı; kesin neden doğrulanmadı. Aynı tanımla, GPU'da başka iş yokken
`src/measure_latency.py` ile yinelendi (run `latency_20261226T174841Z`, commit `555d387`). İki ölçüm de saklanır, tezde yalıtılmış ölçüm
kullanılır.

| Model | Parametre | Tek kayıt, p50 (ms) | 256 kayıt, p50 (ms) | Örnek/s (batch 256) |
|---|---|---|---|---|
| DNN | 79.176 | 0,75 | 0,79 | 312.580 |
| 1D-CNN | 184.520 | 1,77 | 2,43 | 107.081 |
| GRU | 216.008 | 2,90 | 3,13 | 85.213 |
| LSTM | 808.520 | 4,66 | 5,89 | 43.985 |

Değerler 5 seed ve 3 turun ortalamasıdır (`latency_isolated_report.md`).

- **Sıralama tutarlı:** Üç turda da, iki batch boyutunda da en hızlıdan yavaşa sıra DNN, 1D-CNN, GRU, LSTM.
- **GRU, LSTM'den hızlı:** Tek kayıtta yaklaşık 1,6 kat, 256 kayıtta yaklaşık 1,9 kat. Macro-F1 değerleri ise çok yakın.
- **Kesin değerler yaklaşıktır:** Tek tek ölçümler hâlâ oynuyor (GRU, tek kayıt: 1,8–6,2 ms). Tezde p50 aralıkla birlikte verilir.
- **DNN'de GPU saat hızı düşüktü:** Ölçümden hemen sonra okunan hız DNN'de medyan 502 MHz, diğer modellerde yaklaşık 1.900 MHz'di.
  DNN tam hızda daha da hızlı çıkabilir; en hızlı model olması bundan etkilenmez.
- Süreler bu laptopa özeldir ve ön işlemeyi içermez; gerçek zamanlı çalışma iddiası için kullanılmaz.

## Test sonuçları

| Model | Accuracy | Macro-F1 | Macro AP | FAR | MCC |
|---|---|---|---|---|---|
| DNN | 0,8419 ± 0,0010 | 0,7225 ± 0,0024 | 0,7698 ± 0,0011 | 0,1220 ± 0,0086 | 0,8068 ± 0,0013 |
| 1D-CNN | 0,8375 ± 0,0011 | 0,7048 ± 0,0022 | 0,7606 ± 0,0012 | 0,1250 ± 0,0060 | 0,8014 ± 0,0014 |
| LSTM | 0,8469 ± 0,0006 | 0,7307 ± 0,0019 | 0,7746 ± 0,0018 | 0,1160 ± 0,0080 | 0,8133 ± 0,0009 |
| GRU | 0,8479 ± 0,0011 | 0,7314 ± 0,0039 | 0,7775 ± 0,0034 | 0,1217 ± 0,0155 | 0,8144 ± 0,0012 |

T1 (test, 557.214 satır, 5 seed, ortalama ± SS). Train tablosu `evaluation_report_trainval.md`, bütün test tabloları
`evaluation_report_test.md` içindedir. Figürler: `figures/F5`, `F6`, `F7` ve `reliability_diagram`.

Test tek denemede tamamlandı (`test_runs.json`). Kod, ayar ve checkpoint kilidi validation koşusuyla aynıdır.

- **Validation ile uyumlu:** Ortalama Macro-F1 farkı en çok 0,0015, FAR farkı en çok 0,0016. Test aynı veri setinden rastgele ayrıldığı için
  bu, başka bir ağda aynı başarımın alınacağını göstermez.
- **GRU ve LSTM ayırt edilemiyor:** Macro-F1 farkı 0,0008; seed sapmasından küçük ve yönü seed'e göre değişiyor. GRU'nun üstün olduğu
  iddia edilmez. 1D-CNN en düşük değerdedir.
- **Saldırı ve normal ayrımı:** GRU saldırıların ortalama %93,0'ını saldırı olarak işaretledi (attack TPR); normal kayıtların %12,2'si yanlış
  alarm oldu. Yanlış alarmların çoğu Recon olarak tahmin edildi.
- **DDoS ve DoS karışıyor:** DDoS satırlarının %30–31'i DoS olarak tahmin edildi. İki sınıf diğerleriyle neredeyse hiç karışmıyor.
- **Zor sınıflar:** GRU, Web-Based satırlarının %17,7'sini (F1 0,284), Brute Force satırlarının %30,2'sini (F1 0,442) buldu. Kaçanların
  çoğu Recon ya da Benign olarak tahmin edildi.
- **Ajan modeli (GRU seed 11):** Test Macro-F1 0,7335; FAR 0,1461 ile yine 20 koşunun en yükseği. Test sonucuna göre değiştirilmez.
- **Olasılıklar:** Ortalama ECE 0,0044–0,0056. Skor 0,27'nin altındayken çok az satır olduğu için diyagramın sol ucu yorumlanmaz.
- **Duyarlılık:** Near-duplicate eşi olan satırlar çıkarılınca Macro-F1 düşmedi (GRU 0,7344); çelişkili satırlar çıkarılınca yaklaşık 0,012
  arttı (GRU 0,7433). Model sıralaması iki alt kümede de aynı. Ana sonuç bütün test setidir.

## Kontrol listesi (protokol Bölüm 09)

- ☑ Üç split için metrikler ve 20 koşunun ham skorları var.
- ☑ Her sınıfın skorları, confusion matrix ve PR/ROC grafikleri hazır.
