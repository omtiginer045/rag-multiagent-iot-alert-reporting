# Sınırlılıklar (Threats to Validity)

> İskelet. Bilinen sınırlılıklar şimdiden yazılmıştır; yeni sınırlılıklar ilgili aşamada eklenir.
> Sayısal etkiler yalnız öğrencinin çalıştırdığı çıktılardan doldurulur.

> **Veri sürümü:** Aksi yazılmadıkça sayılar v2'ye aittir (`docs/dataset_versions.md`, L11).

## Bilinen sınırlılıklar

### L1 — Hash tabanlı split (Aşama 04)
Kullanılan CSV'de zaman, session, cihaz veya pcap bilgisi yoktur. Bu nedenle split, protokol Bölüm 04 gereği
**feature-hash gruplu stratified holdout** ile yapılmıştır (`results/04_split_v2/split_report.md`). Bu yöntem yalnızca **birebir aynı feature vektörlerinin**
(exact duplicate) setler arasında paylaşılmasını önler. **Session, cihaz ve zamansal (temporal) leakage dışlanamaz**;
aynı oturumdan gelen benzer akışlar farklı setlere düşebilir ve test performansı iyimser olabilir.

**Near-duplicate denetimi** (v2, run `neardup_20261223T150340Z`, `results/04_split_v2/near_duplicate/`): feature'lar anlamlı
basamağa yuvarlandığında test satırlarının %24,78'inin (benzersiz test vektörlerinin %17,56'sının) train'de eşi vardır
(3 basamak, önceden sabitlenen ana seviye). Oran 4 basamakta %9,72, 6 basamakta %0,12'dir; validation oranları hemen hemen
aynıdır. Test başarımının bir bölümü **train'dekine çok benzeyen akışlar üzerindeki başarımdır**; yeni ağ, cihaz veya saldırı
koşullarına genelleme kanıtı sayılmaz ve iyimser olabilir. Split bu sonuca göre değiştirilmemiştir.
Azaltılmamış veride (v1) aynı oran %75,86 idi. Düşüş, session sızıntısının giderildiğini göstermez: v2'de sınıf dağılımı farklıdır
ve train'de eş olabilecek satır daha azdır.
Aşama 09'da ana sonuca ek olarak, 3 basamakta train'de eşi olmayan test alt kümesinde (419.140 satır, testin %75,22'si)
duyarlılık analizi verilecektir (danışman onaylı, 2026-12-22).

Denetimin sınırları: yuvarlama sınırının iki yanına düşen yakın değerler sayılmaz; göreli ölçü, sıfıra yakın değerlerde
modelin gördüğü benzerlikten katıdır. Eşleşme session sızıntısını kanıtlamaz (tekdüze trafik de benzer vektör üretir),
eşleşme olmaması da sızıntıyı dışlamaz. Etiket okunmadığı için sınıf bazında dağılım bilinmemektedir.

### L2 — 39-feature veri sürümü (Aşama 03)
Kaynak dosya `CIC2023_FULL_MERGED.csv` ve ondan seçilen v2, orijinal 46-feature CICIoT2023 yayınından farklıdır:
`flow_duration`, `Duration`, `Srate`, `Drate`, `urg_count`, `Magnitue`, `Radius`, `Covariance`, `Weight` sütunları **yoktur**;
`Time_To_Live` ve `IGMP` sütunları **vardır**. Bu nedenle sonuçlar orijinal 46-feature sürümle yapılan çalışmalarla
**doğrudan karşılaştırılamaz**. Dosyayı öğrenciye hocası gönderdi
(öğrenci aktarımı, 2026-12-31); hangi kaynak dosyalardan, hangi adımlarla birleştirildiği bilinmiyor ve orijinal yayınla karşılaştırılıp
doğrulanmadı.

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
v2'de 38.011 grupta (262.220 satır, %7,06) birebir aynı feature vektörü birden fazla ana sınıf taşımaktadır; grupların
%96,91'i DDoS + DoS'tur. Çelişkili satır payı DDoS'ta %18,61, DoS'ta %28,38'dir. Azaltılmamış veride (v1) bu paylar %29,47 ve
%47,25 idi: v2'de karşı etiketli kopyası seçilmeyen satırlar çelişkili sayılmaz, yani belirsizlik ölçülenden fazladır. Bu satırlar
yalnız 39 feature ile kesin olarak ayrılamaz; **DDoS ve DoS başarımı ile Macro-F1 için veri kaynaklı bir üst sınır** oluşur.
Bu sınırın değeri henüz hesaplanmamıştır. İşleme kararı (danışman onaylı, 2026-12-22): satırlar silinmez, aynı grup aynı sette
kalır; ana test sonucuna ek olarak çelişkisiz test alt kümesinde duyarlılık analizi verilir.

### L6 — Yüksek duplicate oranı (Aşama 03)
v2'de satırların %10,26'sı (381.171) fazla kopyadır (v1'de %54,7). Kopyaların %86'sı DDoS ve DoS'tadır. Kopyalar silinmezse metrikler sık tekrar eden vektörlere daha çok
ağırlık verir. İşleme kararı (danışman onaylı, 2026-12-22): kopyalar silinmez, aynı split grubuna atanır.

### L7 — `Number` sütunu pencere uzunluğunu gösterir (Aşama 01, literatür)
`Number`, feature'ların hesaplandığı penceredeki paket sayısıdır; tek bir akışın paket sayısı değildir. CICIoT2023'te pencere
DDoS, DoS ve Mirai için 100, diğer sınıflar için 10 paket seçilmiştir (matris: L01, L06, L28). Bu değer trafiğin davranışından
değil, verinin hazırlanışından gelir ve bu üç sınıfı diğerlerinden neredeyse tek başına ayırır.
- **Sonuçların yorumu:** Bu iki grup arasındaki yüksek ayrım, saldırı davranışının öğrenildiğine tek başına kanıt sayılmaz.
  Farklı pencere uzunluğu kullanan bir veri veya ağa genelleme iddiası yapılmaz.
- **Sütunu çıkarmak sorunu çözmez:** L28'de `Number` tek başına çıkarılınca LightGBM macro-F1'i en çok 0,0004 değişmiştir;
  aynı bilgi diğer pencere istatistiklerinde de vardır. CNN, LSTM ve GRU için bu etki bilinmemektedir.
- **Karar:** Protokol değişmez, `Number` 39 feature içinde kalır.
- Bu bilgi yayınlardan alınmıştır; kullanılan CSV'de sınıf bazında ayrıca denetlenmemiştir.

### L8 — Etiketler kayıt dosyasından gelir, bir kısmı normal trafiktir (Aşama 01, literatür)
CICIoT2023'te her saldırı ayrı kaydedilmiş ve kayıttaki **bütün trafik** o saldırının adıyla etiketlenmiştir (L01). Saldırı
sürerken diğer cihazların normal trafiği de kayda girmiştir. L06 (ön baskı, hakemli değil) paketleri yeniden etiketlemiş ve
saldırı kayıtlarındaki 10 paketlik pencerelerin şu kadarını normal trafik bulmuştur: **Web %94, Spoofing %93, Recon %79,
Brute Force %77**. Flood kayıtlarında oran yaklaşık %1 veya daha azdır.
- **Sonuçların yorumu:** Bu dört sınıfta düşük başarım ve Benign ile karışma yalnız modelden değil, etiketten de kaynaklanabilir.
  Yüksek başarım da saldırının tanındığını tek başına kanıtlamaz; model kaydın genel trafiğini öğrenmiş olabilir.
- **Alert raporları (Aşama 10–14):** Bu sınıflardan seçilen bir test kaydı gerçekte normal trafik olabilir. Raporlar veri setinin
  etiketine göre değerlendirilir; etiketin o kayıt için doğru olduğu ayrıca iddia edilmez.
- **Düzeltilemez:** Kullanılan CSV'de cihaz, adres veya kayıt dosyası bilgisi olmadığından satırlar yeniden etiketlenemez.
- **Karar:** Protokol ve etiket eşlemesi değişmez.
- Oranlar L06'nın kendi pencereleri için hesaplanmıştır; kullanılan CSV'de ölçülmemiştir.

### L9 — Uç değerler ve tekrarlı feature'lar (Aşama 05)
StandardScaler uç değerlere duyarlıdır (v2, run `preprocess_20261223T150846Z`, `results/05_preprocess_v2/feature_stats.csv`).
- **`IAT`:** Train medyanı 0,00085 iken ölçek 10,3'tür, çünkü en büyük değer yaklaşık 9.478'dir (ölçekli değeri 919). Olağan değerler
  ölçeklemeden sonra 0'a çok yakın, dar bir aralığa sıkışır. Modeller bu feature'dan çok az yararlanabilir; `IAT`'ın önemsiz
  olduğu sonucu çıkarılmaz.
- **Seyrek feature'lar:** `SMTP`, `IRC`, `Telnet` gibi sütunlarda ölçekli değerler 230–355'e çıkar; eğitimi etkileyebilir.
- **Modellere etkisi (Aşama 06, v2, run `smoke_20261223T152718Z`):** Bir epoch'luk pilot eğitimden sonra train'in en uç değerli
  256 satırında loss 1D-CNN'de 7,68, DNN'de 2,67, GRU'da 1,26, LSTM'de 1,08 çıktı. Hepsi sonludur. Uç değerler dört modeli
  eşit etkilemeyebilir. Bu satırlar uç değerleri için seçildi, veriyi temsil etmez; tek pilot koşudur.
- **Tekrarlı feature'lar:** `AVG`–`Tot size` ve `IPv`–`LLC` aynı istatistikleri verir, `ARP` `IPv`'nin tümleyeni görünür. Satır
  bazında denetlenmedi. 39 feature'ın bilgi içeriği 39 bağımsız ölçümden az olabilir.
- **Durum:** Değerler kırpılmadı, dönüştürülmedi ve feature çıkarılmadı (protokol Bölüm 05). Dört model aynı girdiyi kullandığı
  için karşılaştırma ortak koşullarda yapılır. Danışman, `IAT` için protokole uyulmasını ve durumun
  sınırlılık olarak yazılmasını onayladı (öğrenci aktarımı, 2026-12-23).

### L10 — Hiperparametre araması daraltılmış bütçeyle yapılır (Aşama 07)
Donanım nedeniyle arama v2 train'in %20'si ve validation'ın tamamıyla yapılır; model başına 20 geçerli deneme, batch 512/1024,
en çok 30 epoch, patience 5 (onaylı sapma, öğrenci aktarımı, 2026-12-23). Alt örnek sınıf oranlarını korur, bir kez seçilir ve dört
modelde aynıdır. Bütçe dört modelde eşittir ve arama başlamadan belirlenmiştir.
- **Az deneme:** Protokoldeki 100 yerine 20 konfigürasyon denenir. Bulunan ayar arama uzayının en iyisi sayılmaz; modeller
  arasındaki küçük farklar (örneğin LSTM 0,7000 ve GRU 0,6998) aramanın veya seed'in şansından kaynaklanabilir. "En iyi ayar" yerine "bu bütçede seçilen ayar" denir.
- **Batch size:** 64, 128 ve 256 denenmez; bu değerlerin daha iyi sonuç verip vermeyeceği bilinmez.
- **Kısa eğitim:** Düşük learning rate'li denemeler 30 epoch'ta tamamlanmayabilir ve olduğundan zayıf görünebilir. 120 eğitimin
  60'ı early stopping olmadan 30 epoch sınırına ulaştı (run `search_20261223T161434Z`).
- **Uzayın sınırı:** Seçilen LSTM ve GRU listedeki en büyük birim sayısını (256) kullanır; daha büyükleri denenmedi.
- **Alt örnek:** %20 veride seçilen ayar, train'in tamamında en iyi olmayabilir. Alt örnekte 1.753 Brute Force ve 3.332
  Web-Based satırı vardır.
- **Validation'ın yeniden kullanımı:** Early stopping ve seçim aynı validation'da yapılır; seçilen ayarların validation skoru iyimserdir.
  Başarım yalnız G3'ten sonra açılacak test ile raporlanır.

### L11 — Çoğunluk sınıfları azaltıldı, dağılım doğal değildir (veri sürümü v2)
DDoS (32.536.197), DoS (7.746.554) ve Mirai (2.521.731) split'ten önce 500.000'er satıra indirilir. Diğer sınıflar aynen kalır.
Danışman onaylı protokol sapmasıdır (öğrenci aktarımı, 2026-12-23).
- **Test dağılımı da değişir:** Bu üç sınıfın toplam payı yaklaşık %95'ten %40'a iner, Benign'in payı %2,3'ten %28,3'e çıkar.
  Accuracy, precision ve Macro-F1 sınıf oranlarına bağlıdır. Sonuçlar v2 dağılımı için geçerlidir; ham veri setindeki veya gerçek
  ağdaki başarım olarak sunulmaz ve azaltılmamış CICIoT2023 kullanan yayınlarla doğrudan karşılaştırılmaz.
- **Bilgi kaybı:** DDoS satırlarının %98,5'i, DoS'un %93,5'i, Mirai'nin %80,2'si kullanılmaz. Alt tür oranları korunduğu için küçük
  alt türler iyice azalır: DDOS-SLOWLORIS 22.400'den 344'e, DDOS-HTTP_FLOOD 27.597'den 424 satıra indi.
- **Duplicate ve çelişki oranları değişir:** Fazla kopya satır oranı %54,7'den %10,26'ya, çelişkili gruplardaki satır oranı
  %29,49'dan %7,06'ya indi (run `audit_20261223T145217Z`). Neden seyreltmedir: seçim satır bazında ve rastgele olduğu için bir
  grubun kopyalarının çoğu seçilmedi. Aynı vektörün hem DDoS hem DoS etiketi taşıyabildiği belirsizlik sürer, ancak v2'de daha az
  görünür. Near-duplicate oranı için bkz. L1.
- **Dengesizlik sürer:** Web-Based (23.799) ve Brute Force (12.522) hâlâ küçüktür. Split'ten sonra yeniden örnekleme ve sınıf
  ağırlığı kullanılmaz.
- Kaynak: run `reduce_20261223T143548Z`, `results/03_reduction_v2/reduction_report.md`.

### L12 — Final eğitimler ve model seçimi (Aşama 08)
Dört modelin beş seed ile eğitimi v2 train'in tamamında yapıldı (run `final_20261225T004729Z`, `results/08_final/final_report.md`).
- **GRU ve LSTM birbirine çok yakın:** Validation Macro-F1 ortalamaları 0,7305 ± 0,0040 ve 0,7291 ± 0,0022'dir. GRU önceden yazılan
  kurala göre seçildi; LSTM'den üstün olduğu iddia edilmez. Sapma yalnız aynı split'teki seed farkını gösterir.
- **Validation skorları iyimserdir:** Early stopping, checkpoint ve model seçimi aynı validation'da yapıldı. Başarım test ile raporlanır.
- **Epoch sınırı:** 1D-CNN seed 22 ve 33, early stopping olmadan 100 epoch sınırında durdu; daha uzun eğitimde skorları biraz
  yükselebilirdi. Sınır sonuç görülmeden belirlendi, değiştirilmedi.
- **1D-CNN'de kararsızlık:** Beş seed'de de validation Macro-F1 tek epoch'luk ani düşüşler gösterdi (en düşük 0,468). Nedeni
  araştırılmadı. Checkpoint en iyi epoch'tan alınır; bu seçim kararsız bir eğitimde skoru daha iyimser gösterebilir.
- **Zayıf sınıflar:** Validation'da ortalama F1 Web-Based için 0,19–0,28, Brute Force için 0,39–0,44'tür. Az veri ve etiket
  gürültüsü (L8) olası nedenlerdir; ayrı ayrı etkileri ölçülmedi.
- **Kesinti:** Eğitim bir kez durdu; yalnız 1D-CNN seed 33 kayıttan (epoch 71) sürdürüldü. Kesit denemesinde duraklatılan eğitim
  kesintisiz eğitimle aynı sonucu verdi; bu, tam veride ayrıca denenmedi.
- **Tekrarlanabilirlik:** Kesitte iki ayrı koşu aynı sonucu verdi. Başka GPU, sürücü veya PyTorch sürümünde aynı sayılar garanti edilmez.

### L13 — Test sonuçları (Aşama 09)
Test bir kez ölçüldü (run `ids_test_20261226T190721Z`, `results/09_ids/evaluation_report_test.md`).
- **Aynı veri setinden test:** Test, train ile aynı veri setinden ayrıldı. Validation'a yakın sonuç, modelin başka ağ, cihaz veya zamanda aynı
  başarımı göstereceği anlamına gelmez; dış veri setiyle deneme yapılmadı. Session ve zaman sızıntısı dışlanamaz (L1).
- **Yanlış alarm yüksek:** Benign kayıtların %11,6–12,5'i saldırı sayıldı; ajan modelinde %14,6. Sınıf oranları v2'de değiştirildiği için (L11)
  bu sayılardan gerçek ağdaki günlük alarm yükü hesaplanamaz.
- **Zayıf sınıflar:** Ortalama F1 Web-Based için 0,19–0,29, Brute Force için 0,38–0,44'tür. Accuracy bu zayıflığı göstermez; ana metrik
  Macro-F1'dir. Az veri, etiket gürültüsü (L8) ve yeniden örnekleme yasağının etkileri ayrı ayrı ölçülmedi.
- **DDoS ve DoS:** DDoS kayıtlarının %30–31'i DoS olarak tahmin edildi. Bir bölümü aynı feature vektörünün iki etiketi de taşımasından
  gelebilir (test satırlarının %7,06'sı çelişkili grupta).

## Eklenecek sınırlılıklar (aşamalara göre)
- Aşama 03: etiketi boş 9 satır dışlandı (danışman onaylı, 2026-12-22)
- Aşama 05: sınıf dengesizliği (v2'de Web-Based %0,64; Brute Force %0,34), split sonrası yeniden örnekleme yasağı — bkz. L13
- Aşama 11: 2023 trafiği ile Aralık 2026 tarihli CVE bilgisi arasındaki zaman farkı; raporlar geriye dönük güncel öneri senaryosudur
  (`results/11_rag/stage_report.md`)
- Aşama 12: Ücretsiz API'nin kotası ve model erişimi değişebilir. Temperature ayarlanamıyor ve seed gönderilmiyor; üç tekrar bağımsız
  çağrıdır, determinism iddiası yoktur. Mimariler farklı sayıda çağrı ve token kullanır; bu fark karıştırıcı etkendir
  (`results/12_agents/stage_report.md`)
- Aşama 14: raporları insan yerine yapay zekâ (Claude Opus 5.6) puanlar (2026-12-30). Rubriği, referans taslağını, prompt'ları ve ajan kodunu da aynı
  yapay zekâ yazdı; bağımsız değildir. İnsan puanı ve ikinci puanlayıcı olmadığı için uyum (Cohen kappa) hesaplanamaz; puanların insan yargısıyla
  ne kadar örtüştüğü ölçülmemiştir. Pilot puanlaması kör değildi: mimari adları formda yoktu, ama değerlendirici raporları önceden adlarıyla görmüştü.
  Final puanlaması da tam kör değildi: anahtar puanlar commit
  edildikten sonra açıldı, ama şablon rapor (M0), Türkçe harfsiz rapor ve kaynak gösteren (RAG) raporlar biçimlerinden tanınabiliyordu
  (`results/14_eval/stage_report.md`). Değerlendirici alert seçim kuralını bilir; Benign
  tahminlerinin etiketle uyuşmadığını gold dosyasını açmadan çıkarabilir (`results/10_alerts/stage_report.md`).
