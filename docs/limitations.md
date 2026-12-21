# Sınırlılıklar (Threats to Validity)

> İskelet. Bilinen sınırlılıklar şimdiden yazılmıştır; yeni sınırlılıklar ilgili aşamada eklenir.
> Sayısal etkiler yalnız öğrencinin çalıştırdığı çıktılardan doldurulur.

## Bilinen sınırlılıklar

### L1 — Hash tabanlı split (Aşama 04)
Kullanılan CSV'de zaman, session, cihaz veya pcap bilgisi yoktur. Bu nedenle split, protokol Bölüm 04 gereği
**feature-hash gruplu stratified holdout** ile yapılacaktır. Bu yöntem yalnızca **birebir aynı feature vektörlerinin**
(exact duplicate) setler arasında paylaşılmasını önler. **Session, cihaz ve zamansal (temporal) leakage dışlanamaz**;
aynı oturumdan gelen benzer akışlar farklı setlere düşebilir ve test performansı iyimser olabilir.
Near-duplicate denetimi: `[TODO: Aşama 04]`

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

## Eklenecek sınırlılıklar (aşamalara göre)
- Aşama 03: dışlanan / çelişkili kayıtlar ve sınıf etkisi — `[TODO]`
- Aşama 05: aşırı sınıf dengesizliği (Brute Force, Web-Based ≈ %0,03–0,05), yeniden örnekleme yasağı — `[TODO: sayılar]`
- Aşama 07: Random Search bütçesi / alt örnekle tuning (danışman kararına göre) — `[TODO]`
- Aşama 08: GPU kaynaklı nondeterminism — `[TODO]`
- Aşama 11: 2023 trafiği ile güncel CVE bilgisi arasındaki zaman farkı — `[TODO]`
- Aşama 12: ücretsiz API kota/model erişim değişkenliği; API seed desteği yoksa determinism iddiası yok — `[TODO]`
- Aşama 14: değerlendirici sayısı ve kör puanlama koşulları — `[TODO]`
