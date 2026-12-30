# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A kapsamında yedi kayıt incelenmiştir. Kayıtlardan A0007, A0006 ve A0002 yüksek olasılıklı Mirai ve DDoS saldırı göstergeleri sunmaktadır. A0003 ve A0005 tarama ve spoofing faaliyetleriyle uyumlu olabilecek özellikler taşırken, A0001 ve A0004 benign olarak sınıflandırılmıştır. Varlık kimliği, IP adresi ve zaman bilgisi bulunmadığı için olaylar arası doğrudan ilişki kurulamamaktadır. Öncelikli olarak yüksek riskli DDoS ve Mirai kayıtlarının ilgili ağ segmentlerinde doğrulanması gerekmektedir.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| A0001 | Benign | 0.918 | Düşük |
| A0002 | DDoS | 0.571 | Yüksek |
| A0003 | Recon | 1.000 | Orta |
| A0004 | Benign | 0.534 | Düşük |
| A0005 | Spoofing | 0.921 | Orta |
| A0006 | DDoS | 0.659 | Yüksek |
| A0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### A0001

- Rate değerinin 432.7 olması normal trafik yoğunluğuyla uyumlu olabilir. [A0001-E04]
- IDS bu kaydı 0.9178 olasılıkla Benign olarak sınıflandırmıştır.

### A0002

- Rate değerinin çok yüksek olması DDoS saldırı örüntüsüyle uyumlu olabilir. [A0002-E04]
- Paket boyutunun sabit ve küçük olması yoğun trafik şüphesini desteklemektedir. [A0002-E33, A0002-E35]

### A0003

- SYN ve RST bayraklarının birlikte görülmesi tarama faaliyeti ile uyumlu olabilir. [A0003-E06, A0003-E07]
- IDS bu kaydı 0.9997 yüksek olasılıkla Recon olarak sınıflandırmıştır.

### A0004

- Benign olasılığı 0.5345 ile düşük bir marjla öndedir.
- Spoofing (0.2574) ve Recon (0.2032) alternatif sınıfları göz ardı edilemez.

### A0005

- UDP protokolünün ve katman özelliklerinin varlığı Spoofing sınıflandırmasını desteklemektedir. [A0005-E02, A0005-E24]
- Rate değerinin orta seviyede olması ani bir yoğunluk göstermemektedir. [A0005-E04]

### A0006

- Yüksek SYN sayısı ve oranı DDoS saldırıörüntüsüyle güçlü bir şekilde uyumlu olabilir. [A0006-E06, A0006-E13]
- DoS (0.3414) olasılığı da yüksek oranda mevcuttur.

### A0007

- UDP protokolü ve büyük paket toplam boyutu Mirai botnet aktivitesiyle uyumlu olabilir. [A0007-E02, A0007-E31]
- IDS bu kaydı tam 1.0 olasılıkla Mirai olarak sınıflandırmıştır.

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- HTTPS bayrağı aktiftir. [A0001-E17]
- TCP protokolü kullanılmaktadır. [A0001-E23]
- Ortalama paket boyutu 645.2 olarak kaydedilmiştir. [A0001-E34]

### A0002

- Rate değeri 142000 olarak ölçülmüştür. [A0002-E04]
- Maksimum paket boyutu 60 olarak kaydedilmiştir. [A0002-E33]
- Paket sayısı 100 olarak belirtilmiştir. [A0002-E38]
- Standart sapma değeri 0 olarak ölçülmüştür. [A0002-E35]

### A0003

- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E07]
- syn_count 4 olarak belirtilmiştir. [A0003-E13]
- rst_count 6 olarak belirtilmiştir. [A0003-E15]

### A0004

- Rate değeri 20410 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]
- HTTPS bayrağı aktiftir. [A0004-E17]
- Ortalama paket boyutu 83.1 olarak kaydedilmiştir. [A0004-E34]

### A0005

- Protocol Type 17 olarak belirtilmiştir. [A0005-E02]
- Rate değeri 287.1 olarak ölçülmüştür. [A0005-E04]
- UDP protokolü ağırlıklıdır. [A0005-E24]
- IPv katmanı aktiftir. [A0005-E29]

### A0006

- Rate değeri 14020 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99 olarak ölçülmüştür. [A0006-E06]
- syn_count 99 olarak belirtilmiştir. [A0006-E13]
- HTTP özelliği 0.99 olarak ölçülmüştür. [A0006-E16]

### A0007

- Protocol Type 17 olarak belirtilmiştir. [A0007-E02]
- Rate değeri 6349 olarak ölçülmüştür. [A0007-E04]
- UDP protokolü aktiftir. [A0007-E24]
- Toplam paket boyutu sum değeri 55400 olarak kaydedilmiştir. [A0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Mirai zararlı yazılım aktivitesi yüksek olasılıkla tahmin edilmiştir ve kritik risk taşır. [A0007-E02, A0007-E24] | Mirai zararlı yazılımı olarak tam olasılıkla (1.0) sınıflandırılmıştır ve yüksek kritik risk taşır. |
| 2 | A0006 | Yüksek | Yoğun SYN trafiği ve DDoS sınıflandırması yüksek risk teşkil etmektedir. [A0006-E04, A0006-E06] | Yüksek SYN oranları ile DDoS saldırı göstergesi sunmaktadır. |
| 3 | A0002 | Yüksek | Yüksek Rate değeri ve DDoS sınıflandırması potansiyel bir hizmet engelleme saldırısına işaret edebilir. [A0002-E04, A0002-E33] | Çok yüksek trafik oranı (Rate) ile DDoS sınıflandırmasına sahiptir. |
| 4 | A0003 | Orta | Recon sınıfı yüksek olasılıkla tahmin edilmiştir ancak hedef varlık üzerindeki etkisi belirsizdir. [A0003-E06, A0003-E07] | Yüksek olasılıklı Recon (tarama) faaliyeti göstergesidir. |
| 5 | A0005 | Orta | Spoofing tahmini yüksek olasılıkladır ancak varlık bağlamı eksiktir. [A0005-E02, A0005-E24] | Spoofing sınıfında yüksek olasılıklı şüphe barındırmaktadır. |
| 6 | A0004 | Düşük | IDS kaydı Benign olarak sınıflandırmıştır, ancak alternatif sınıfların olasılıkları dikkat gerektirir. [A0004-E04, A0004-E09] | Benign sınıfındadır ancak alternatif olasılıklar (Spoofing/Recon) da içermektedir. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve tehdit göstergesi bulunmamaktadır. [A0001-E04, A0001-E17] | Yüksek olasılıkla Benign olarak sınıflandırılmış olup düşük risklidir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında zaman, IP adresi veya oturum bilgisi bulunmadığından olaylar arası doğrudan bir ilişki kurulamamaktadır.

## 8. Öneriler

### A0001

- Trafik akışını standart izleme araçlarıyla gözlemleyin. *Koşul:* Cihaz varlığı ve ağ segmenti doğrulandığında uygulanabilir.

### A0002

- Ağ bant genişliğini ve trafik kaynaklarını kontrol edin. *Koşul:* DDoS alarmı ağ yöneticisi tarafından doğrulandıktan sonra.

### A0003

- Güvenlik duvarı ve IDS loglarını tarama faaliyetleri açısından inceleyin. *Koşul:* Hedef IP adresleri ve oturum bilgileri belirlendiğinde.

### A0004

- Trafik akışını alternatif sınıflar açısından izleyin. *Koşul:* Anomali şüphesi artarsa detaylı paket analizi yapılmalıdır.

### A0005

- Paket başlıklarını ve kaynak IP doğrulamasını inceleyin. *Koşul:* Spoofing şüphesi doğrulanacaksa.

### A0006

- SYN flood koruma mekanizmalarını ve oran sınırlamalarını etkinleştirin. *Koşul:* DDoS saldırısı ağ üzerinde kesinleştiğinde.

### A0007

- UDP tabanlı trafik anomalilerini ve IoT cihazlarını tarayın. *Koşul:* Mirai enfeksiyonu şüphesi doğrulanmadan önce cihazlar incelenmelidir.

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- Adres, zaman damgası veya oturum bilgisi bulunmadığından kayıtlar arası ilişki bilinmemektedir.
- Olasılıklar kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü olarak sunulamaz.
- Özellik değerleri ham veri setinden alınmış olup birimleri kaynak dosyada belirtilmemiştir.
- Saldırıların gerçekleştiği doğrulanmamıştır, yalnızca IDS tahminleri incelenmiştir.

- **A0001:** Varlık ve adres bilgisi eksiktir; softmax olasılıkları kalibre edilmemiştir.
- **A0002:** DoS sınıfı 0.4288 olasılıkla yakındır; hedef varlık bilinmemektedir.
- **A0003:** Sınıflandırma olasılığı çok yüksek olmasına rağmen hedef sistem bağlamı bilinmemektedir.
- **A0004:** Model çıkışındaki sınıf olasılıkları birbirine yakın olduğundan kararsızlık mevcuttur.
- **A0005:** Gerçek bir IP sahteciliği olup olmadığı ağ adresleri olmadan doğrulanamaz.
- **A0006:** DDoS ve DoS sınıfları arasında yakınlık bulunmaktadır; hedef sistem bilinmemektedir.
- **A0007:** Olasılık 1.0 olmasına rağmen cihaz kimliği ve adres bilgisi bulunmadığı için enfekte cihaz doğrulanamaz.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
