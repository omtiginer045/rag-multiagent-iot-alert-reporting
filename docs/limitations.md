# Sınırlılıklar (Threats to Validity)

> İskelet. Bilinen sınırlılıklar şimdiden yazılmıştır; yeni sınırlılıklar ilgili aşamada eklenir.
> Sayısal etkiler yalnız öğrencinin çalıştırdığı çıktılardan doldurulur.

## Bilinen sınırlılıklar

### L1 — Hash tabanlı split (Aşama 04)
Kullanılan CSV'de zaman, session, cihaz veya pcap bilgisi yoktur. Bu nedenle split, protokol Bölüm 04 gereği
**feature-hash gruplu stratified holdout** ile yapılmıştır (`results/04_split/stage_report.md`). Bu yöntem yalnızca **birebir aynı feature vektörlerinin**
(exact duplicate) setler arasında paylaşılmasını önler. **Session, cihaz ve zamansal (temporal) leakage dışlanamaz**;
aynı oturumdan gelen benzer akışlar farklı setlere düşebilir ve test performansı iyimser olabilir.

**Near-duplicate denetimi** (run `neardup_20261221T235655Z`, `results/04_split/near_duplicate/`): feature'lar anlamlı
basamağa yuvarlandığında test satırlarının %75,86'sının (benzersiz test vektörlerinin %47,54'ünün) train'de eşi vardır
(3 basamak, önceden sabitlenen ana seviye). Oran 4 basamakta %45,48, 6 basamakta %1,19'dur; validation oranları hemen
hemen aynıdır. Bu nedenle test başarımı büyük ölçüde **train'dekine çok benzeyen akışlar üzerindeki başarımdır**; yeni
ağ, cihaz veya saldırı koşullarına genelleme kanıtı sayılmaz ve iyimser olabilir. Split bu sonuca göre değiştirilmemiştir.
Aşama 09'da ana sonuca ek olarak, 3 basamakta train'de eşi olmayan test alt kümesinde duyarlılık analizi verilecektir
(danışman onaylı, 2026-12-22).

Denetimin sınırları: yuvarlama sınırının iki yanına düşen yakın değerler sayılmaz; göreli ölçü, sıfıra yakın değerlerde
modelin gördüğü benzerlikten katıdır. Eşleşme session sızıntısını kanıtlamaz (tekdüze trafik de benzer vektör üretir),
eşleşme olmaması da sızıntıyı dışlamaz. Etiket okunmadığı için sınıf bazında dağılım bilinmemektedir.

### L2 — 39-feature veri sürümü (Aşama 03)
Kullanılan `CIC2023_FULL_MERGED.csv`, orijinal 46-feature CICIoT2023 yayınından farklıdır:
`flow_duration`, `Duration`, `Srate`, `Drate`, `urg_count`, `Magnitue`, `Radius`, `Covariance`, `Weight` sütunları **yoktur**;
`Time_To_Live` ve `IGMP` sütunları **vardır**. Bu nedenle sonuçlar orijinal 46-feature sürümle yapılan çalışmalarla
**doğrudan karşılaştırılamaz**. Sürümün hazırlanma geçmişi: `[TODO: kaynağı ve hazırlama adımları]`

### L3 — Feature-axis baselines (Aşama 05–06)
1D-CNN, LSTM ve GRU girdisi (N, F, 1) biçimindedir; F ekseni **gerçek zaman adımı değildir**, feature sırasıdır.
Bu modeller *feature-axis baselines* olarak adlandırılır; **zamansal öğrenme iddiası yapılmaz**. Sonuçlar feature
sırasına duyarlı olabilir; feature sırası tüm modellerde sabittir.

### L4 — Tek batch ajan deneyi (Aşama 13–14)
Ajan deneyi her saldırı ailesinden 1 test kaydı içeren **tek 7-alert batch** üzerinde yürütülür (16 konsolide rapor).
Bağımsız senaryo sayısı 1 olduğundan **anlamlılık testi ve genelleme iddiası yapılmaz**; sonuçlar betimleyici/pilot
niteliğindedir. Ayrıca bu 7 kayıt Benign kaynaklı false positive performansını ölçmez ve rastgele örnekler aynı olay
kampanyasına ait değildir.

### L5 — Aynı feature vektörünün farklı etiket taşıması (Aşama 03)
Tam veri denetiminde 450.942 grupta (13.275.481 satır, %29,49) birebir aynı feature vektörü birden fazla ana sınıf
taşımaktadır; grupların %99,74'ü DDoS + DoS'tur. Çelişkili satır payı DDoS'ta %29,47, DoS'ta %47,25'tir. Bu satırlar
yalnız 39 feature ile kesin olarak ayrılamaz; **DDoS ve DoS başarımı ile Macro-F1 için veri kaynaklı bir üst sınır** oluşur.
Bu sınırın değeri henüz hesaplanmamıştır. İşleme kararı (danışman onaylı, 2026-12-22): satırlar silinmez, aynı grup aynı sette
kalır; ana test sonucuna ek olarak çelişkisiz test alt kümesinde duyarlılık analizi verilir.

### L6 — Yüksek duplicate oranı (Aşama 03)
Satırların %54,7'si (24.636.998) fazla kopyadır. Kopyalar silinmezse metrikler sık tekrar eden vektörlere daha çok
ağırlık verir. İşleme kararı (danışman onaylı, 2026-12-22): kopyalar silinmez, aynı split grubuna atanır.

## Eklenecek sınırlılıklar (aşamalara göre)
- Aşama 03: etiketi boş 9 satır dışlandı (danışman onaylı, 2026-12-22)
- Aşama 05: aşırı sınıf dengesizliği (Web-Based %0,053; Brute Force %0,028), yeniden örnekleme yasağı — `[TODO: metriklere etkisi]`
- Aşama 07: Random Search bütçesi / alt örnekle tuning (danışman kararına göre) — `[TODO]`
- Aşama 08: GPU kaynaklı nondeterminism — `[TODO]`
- Aşama 11: 2023 trafiği ile güncel CVE bilgisi arasındaki zaman farkı — `[TODO]`
- Aşama 12: ücretsiz API kota/model erişim değişkenliği; API seed desteği yoksa determinism iddiası yok — `[TODO]`
- Aşama 14: değerlendirici sayısı ve kör puanlama koşulları — `[TODO]`
