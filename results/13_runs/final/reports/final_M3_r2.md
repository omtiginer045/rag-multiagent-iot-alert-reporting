# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda, BATCH-A grubuna ait yedi IDS kaydı incelenmiştir. Kayıtlardan A0007 Mirai, A0002 ve A0006 DDoS, A0005 Spoofing, A0003 Recon olarak sınıflandırılmış; A0001 ve A0004 ise Benign olarak değerlendirilmiştir. Öncelikli olarak yüksek riskli Mirai ve DDoS uyarılarına odaklanılmalıdır. Cihaz kimliği, zaman damgası ve ağ adres bilgileri mevcut değildir; bu nedenle olaylar arası korelasyon kurulamamakta ve olasılıklar kalibre edilmemiş softmax skorları olarak sunulmaktadır.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| A0001 | Benign | 0.918 | Düşük |
| A0002 | DDoS | 0.571 | Yüksek |
| A0003 | Recon | 1.000 | Orta |
| A0004 | Benign | 0.534 | Düşük |
| A0005 | Spoofing | 0.921 | Yüksek |
| A0006 | DDoS | 0.659 | Yüksek |
| A0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### A0001

- Düşük rate değeri ve HTTPS ile ACK bayraklarının kullanımı normal web trafiği ile uyumlu olabilir. [A0001-E04, A0001-E09, A0001-E17]
- Gözlemlenen düşük IAT ve rate değerleri anomali göstermemektedir. [A0001-E04, A0001-E37]

### A0002

- Yüksek rate ve düşük IAT değerleri yoğun bir trafik akışına işaret etmektedir. [A0002-E04, A0002-E37]
- Standart sapmanın sıfır olması, paket boyutlarının tamamen tekdüze olduğunu göstermektedir. [A0002-E35]

### A0003

- RST ve SYN bayraklarının ve sayaçlarının varlığı bağlantı denemeleriyle uyumlu olabilir. [A0003-E06, A0003-E07, A0003-E13]
- Düşük rate değeri tarama faaliyetlerinin doğasıyla uyuşmaktadır. [A0003-E04]

### A0004

- ACK bayrağı ve HTTPS kullanımı normal oturum trafiğini destekleyebilir. [A0004-E09, A0004-E17]
- Orta düzeydeki rate değeri Benign sınıflandırmasını desteklese de Spoofing olasılığı da dikkate değerdir. [A0004-E04]

### A0005

- Protokol tipi ve UDP özelliklerinin baskın olması Spoofing sınıflandırmasını destekleyebilir. [A0005-E02, A0005-E24]
- ARP ve IP katmanı metrikleri ağ katmanı anomalileriyle uyumlu olabilir. [A0005-E26, A0005-E29]

### A0006

- Yoğun SYN bayrakları ve yüksek SYN sayaç değeri SYN tabanlı saldırı aktivitesiyle uyumlu olabilir. [A0006-E06, A0006-E13]
- Yüksek rate değeri ve HTTP katmanı özellikleri DDoS tahminini destekleyebilir. [A0006-E04, A0006-E16]

### A0007

- UDP protokolünün kullanılması Mirai zararlısının iletişim kalıplarıyla uyumlu olabilir. [A0007-E02, A0007-E24]
- Paket boyutlarının sabit olması otomatize edilmiş botnet trafiğini destekleyebilir. [A0007-E31, A0007-E32]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak belirlenmiştir. [A0001-E09]
- HTTPS trafiği 1 olarak bildirilmiştir. [A0001-E17]
- IAT değeri 0.0023 olarak ölçülmüştür. [A0001-E37]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür. [A0002-E04]
- Std değeri 0 olarak bildirilmiştir. [A0002-E35]
- IAT değeri 0.000007041 olarak ölçülmüştür. [A0002-E37]
- Number değeri 100 paket olarak ölçülmüştür. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E07]
- syn_count değeri 4 olarak belirlenmiştir. [A0003-E13]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak belirlenmiştir. [A0004-E09]
- HTTPS trafiği 1 olarak bildirilmiştir. [A0004-E17]
- IAT değeri 0.00004909 olarak ölçülmüştür. [A0004-E37]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- UDP değeri 0.8 olarak bildirilmiştir. [A0005-E24]
- ARP değeri 0.1 olarak bildirilmiştir. [A0005-E26]
- IPv değeri 0.9 olarak bildirilmiştir. [A0005-E29]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99 olarak bildirilmiştir. [A0006-E06]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- HTTP trafiği 0.99 olarak bildirilmiştir. [A0006-E16]

### A0007

- Protocol Type değeri 17 olarak bildirilmiştir. [A0007-E02]
- UDP değeri 1 olarak ölçülmüştür. [A0007-E24]
- Tot sum değeri 55400 olarak ölçülmüştür. [A0007-E31]
- Min değeri 554 olarak ölçülmüştür. [A0007-E32]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır; UDP protokolünün kullanılması ve sabit paket boyutları otomatize edilmiş botnet trafiğiyle uyumlu olabilir. [A0007-E02, A0007-E24, A0007-E31, A0007-E32] | Yüksek güven skorlu Mirai botnet aktivitesi potansiyel kritik risk oluşturduğu için en önceliklidir. |
| 2 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; 142035.4 seviyesindeki yüksek Rate ve sıfır standart sapma değeri yoğun trafik akışı ile uyumlu olabilir. [A0002-E04, A0002-E35, A0002-E37, A0002-E38] | Çok yüksek rate değerine sahip DDoS tahmini ciddi trafik yoğunluğu riski taşımaktadır. |
| 3 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; yoğun SYN bayrakları ve yüksek Rate değeri SYN tabanlı saldırı aktivitesiyle uyumlu olabilir. [A0006-E04, A0006-E06, A0006-E13, A0006-E16] | Yoğun SYN paketleri içeren DDoS tahmini aktif saldırı belirtisi olabilir. |
| 4 | A0005 | Yüksek | IDS bu kaydı Spoofing olarak sınıflandırmıştır; UDP protokolünün ve IP katmanı metriklerinin baskın olması ağ katmanı anomalileriyle uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, A0005-E29] | Ağ katmanı anomalileri ve Spoofing tahmini güvenlik riski barındırmaktadır. |
| 5 | A0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır; SYN ve RST bayraklarının varlığı bağlantı denemeleri ve tarama faaliyeti ile uyumlu olabilir. [A0003-E04, A0003-E06, A0003-E07, A0003-E13] | Recon tahmini keşif ve tarama faaliyetlerine işaret etmektedir. |
| 6 | A0004 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; Rate değeri ve ACK bayrağı normal oturum trafiğini desteklese de alternatif sınıf olasılıkları mevcuttur. [A0004-E04, A0004-E09, A0004-E17, A0004-E37] | Benign sınıflandırılmasına rağmen alternatif olasılıklar içermektedir. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; ölçülen Rate değeri 432.7 ve IAT değeri 0.0023 normal web trafiğiyle uyumlu olabilir. [A0001-E04, A0001-E09, A0001-E17, A0001-E37] | Yüksek Benign olasılığına sahip normal trafik niteliğindedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar aynı batch içerisinde yer alsa da, adres, zaman ve oturum bilgileri bulunmadığı için kayıtlar arasındaki olası ilişkiler desteklenmemektedir.

## 8. Öneriler

### A0001

- Normal web trafiği istatistiklerini ve bağlantı parametrelerini izleyin. *Koşul:* Cihaz ve oturum bilgileri doğrulandığında.

### A0002

- Trafik akışını ve paket oranlarını doğrulayın. *Koşul:* Anormal trafik artışı gözlemlendiğinde.
- Şüpheli IP kaynaklarına karşı hız sınırlama uygulayın. *Koşul:* DDoS saldırısı teyit edildiğinde.

### A0003

- Port taraması loglarını ve bağlantı denemelerini inceleyin. *Koşul:* Tarama faaliyeti şüphesi olduğunda.
- Gereksiz açık portları ve servisleri kapatın. *Koşul:* Yetkisiz erişim riski doğrulandığında.

### A0004

- Oturum ve paket analizini doğrulayın. *Koşul:* Alternatif sınıf olasılıkları incelenirken.

### A0005

- ARP ve IP adres eşleşmelerini doğrulayın. *Koşul:* Ağ katmanı anomalisi tespit edildiğinde.
- Statik ARP tabloları kullanın ve IP spoofing korumalarını etkinleştirin. *Koşul:* Spoofing faaliyeti doğrulandığında.

### A0006

- SYN flood loglarını ve bağlantı kuyruklarını kontrol edin. *Koşul:* Trafik artışı gözlemlendiğinde.
- SYN cookies mekanizmasını aktif hale getirin. *Koşul:* SYN tabanlı saldırı doğrulandığında.

### A0007

- Cihaz üzerindeki zararlı yazılım taramalarını ve ağ trafiğini doğrulayın. *Koşul:* Botnet faaliyeti şüphesi olduğunda.
- Etkilenen cihazı ağdan izole edin. *Koşul:* Mirai enfeksiyonu kesin olarak doğrulandığında.

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm ve ağ adresi bilgileri bulunmamaktadır.
- Zaman damgası ve oturum bilgileri eksik olduğu için kayıtlar arasında zamansal veya mantıksal korelasyon kurulamamaktadır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak değerlendirilmemelidir.
- Özellik değerleri ham veri setinden alınmış olup birimleri kaynak dosyada belirtilmemiştir.

- **A0001:** Olasılıklar kalibre edilmemiş softmax değerleridir; alternatif olarak düşük bir Recon olasılığı bulunmaktadır. Cihaz ve zaman bilgisi eksiktir.
- **A0002:** DDoS ve DoS sınıfları arasındaki olasılık farkı düşüktür; ağ bağlamı olmadan kesin ayrım yapılamaz.
- **A0003:** Model Recon sınıfına yüksek olasılık vermiştir, ancak port taraması türünü netleştirmek için ek oturum bilgisi gereklidir.
- **A0004:** Benign olasılığı sınırda olup Spoofing ve Recon sınıfları da önemli olasılıklara sahiptir.
- **A0005:** Model Spoofing sınıfı için yüksek olasılık üretmiştir, ancak hedef adresleri doğrulamak için paket içeriği eksiktir.
- **A0006:** DoS olasılığı da yüksek seviyededir; iki sınıf arasındaki ayrımı netleştirmek için trafik hacmi bilgisi gereklidir.
- **A0007:** Model olasılığı 1.0 çıkmıştır ancak cihaz kimliği ve imza doğrulaması olmadan kesin enfeksiyon kanıtlanamaz.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
