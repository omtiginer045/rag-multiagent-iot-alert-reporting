# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu rapor BATCH-A grubundaki yedi IoT ağ kaydını incelemektedir. A0007, A0002, A0006 ve A0005 kayıtları sırasıyla Mirai, DDoS, DDoS ve Spoofing gibi yüksek riskli tehdit sınıflarında sınıflandırılmıştır; özellikle Mirai botnet ve yoğun UDP/SYN taşkın trafiği dikkati çekmektedir. A0003 Recon tarama faaliyeti gösterirken, A0001 ve A0004 Benign olarak etiketlenmiştir. Kayıtlarda cihaz kimliği, IP adresi ve zaman damgası bulunmamaktadır; olasılıklar uncalibrated softmax değerleridir. İlk olarak yüksek paket oranına sahip DDoS ve Mirai kayıtlarının incelenmesi önerilir.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| A0001 | Benign | 0.918 | Düşük |
| A0002 | DDoS | 0.571 | Yüksek |
| A0003 | Recon | 1.000 | Orta |
| A0004 | Benign | 0.534 | Orta |
| A0005 | Spoofing | 0.921 | Yüksek |
| A0006 | DDoS | 0.659 | Yüksek |
| A0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### A0001

- IDS bu kaydı Benign olarak sınıflandırmıştır ve bu sınıflandırma yüksek bir olasılığa sahiptir. [A0001-E01, A0001-E04, rfc8576#056]
- Düşük trafik oranı ve HTTPS protokolünün kullanımı normal ağ trafiği ile uyumlu olabilir. [A0001-E04, A0001-E17, attack-T1071.001#001]

### A0002

- Yüksek paket oranı ve küçük paket boyutları doğrudan ağ taşkını belirtileriyle uyumlu olabilir. [A0002-E04, A0002-E33, A0002-E38, attack-T1498.001#001]
- IDS bu kaydı DDoS olarak sınıflandırmıştır, ancak DoS sınıfı da yüksek bir olasılığa sahiptir. [A0002-E04, cisa-ddos#005]

### A0003

- Düşük paket boyutu ve TCP bayrak dağılımı aktif tarama faaliyetleriyle uyumlu olabilir. [A0003-E13, A0003-E15, A0003-E33, attack-T1595#001]
- IDS bu kaydı yüksek bir olasılıkla Recon olarak sınıflandırmıştır. [A0003-E04, attack-T1595.001#001]

### A0004

- IDS bu kaydı Benign olarak sınıflandırmıştır ancak Spoofing ve Recon sınıfları da önemli olasılık oranlarına sahiptir. [A0004-E04, rfc8576#056]
- Orta düzeydeki trafik oranı ve HTTPS kullanımı normal ağ trafiği ile uyumlu olabilir. [A0004-E04, A0004-E17, attack-T1071.001#001]

### A0005

- IDS bu kaydı Spoofing olarak sınıflandırmıştır ve UDP protokolünün ağırlıklı kullanımı bu sınıflandırmayı desteklemektedir. [A0005-E02, A0005-E24, attack-T1557#001]
- Düşük trafik oranı ve ARP nitelikleri ağ manipülasyonları ile uyumlu olabilir. [A0005-E04, A0005-E29, attack-T1557.003#001]

### A0006

- Yüksek SYN bayrak ve sayım değerleri TCP SYN taşkın saldırıları ile uyumlu olabilir. [A0006-E06, A0006-E13, rfc4987#002]
- IDS bu kaydı DDoS olarak sınıflandırmıştır, ancak DoS sınıfı da kayda değer bir olasılığa sahiptir. [A0006-E04, A0006-E38, cisa-ddos#013]

### A0007

- UDP protokolünün tam katılımı ve paket boyutları Mirai botnet faaliyetleri ile uyumlu olabilir. [A0007-E24, A0007-E33, cisa-mirai#002]
- IDS bu kaydı tam bir olasılıkla Mirai olarak sınıflandırmıştır. [A0007-E04, A0007-E38, rfc8576#011]

## 4. Kanıtlar

### A0001

- Header_Length değeri 32 olarak ölçülmüştür. [A0001-E01]
- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0001-E09]
- HTTPS değeri 1 olarak ölçülmüştür. [A0001-E17]

### A0002

- Time_To_Live değeri 64 olarak ölçülmüştür. [A0002-E03]
- Rate değeri 142000 olarak ölçülmüştür. [A0002-E04]
- Max paket boyutu 60 olarak ölçülmüştür. [A0002-E33]
- Number değeri 100 olarak ölçülmüştür. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_count değeri 4 olarak ölçülmüştür. [A0003-E13]
- rst_count değeri 6 olarak ölçülmüştür. [A0003-E15]
- Max paket boyutu 60 olarak ölçülmüştür. [A0003-E33]

### A0004

- Time_To_Live değeri 244 olarak ölçülmüştür. [A0004-E03]
- Rate değeri 20410 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]
- HTTPS değeri 1 olarak ölçülmüştür. [A0004-E17]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- Rate değeri 287.1 olarak ölçülmüştür. [A0005-E04]
- UDP özelliği 0.8 olarak ölçülmüştür. [A0005-E24]
- IPv özelliği 0.9 olarak ölçülmüştür. [A0005-E29]

### A0006

- Rate değeri 14019 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99 olarak ölçülmüştür. [A0006-E06]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- Number değeri 100 olarak ölçülmüştür. [A0006-E38]

### A0007

- Rate değeri 6349 olarak ölçülmüştür. [A0007-E04]
- UDP özelliği 1 olarak ölçülmüştür. [A0007-E24]
- Max paket boyutu 554 olarak ölçülmüştür. [A0007-E33]
- Number değeri 100 olarak ölçülmüştür. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | IDS bu kaydı tam olasılıkla Mirai olarak sınıflandırmıştır; UDP protokolünün yoğun kullanımı ve paket özellikleri Mirai botnet faaliyetleri ile uyumlu olabilir. [A0007-E04, A0007-E24, A0007-E33, A0007-E38, cisa-mirai#002, rfc8576#011] | Mirai botnet sınıfı ve yoğun UDP taşkın trafiği en yüksek potansiyel etkiye sahiptir. |
| 2 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmış olup, yüksek paket oranı 142000 ve küçük paket boyutları doğrudan ağ taşkını belirtileriyle uyumlu olabilir. [A0002-E04, A0002-E33, A0002-E38, attack-T1498.001#001, cisa-ddos#005] | DDoS sınıflandırması ve çok yüksek paket oranı doğrudan hizmet kesintisi riski barındırır. |
| 3 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; yüksek SYN bayrak ve sayım değerleri TCP SYN taşkın saldırıları ile uyumlu olabilir. [A0006-E04, A0006-E06, A0006-E13, A0006-E38, rfc4987#002, cisa-ddos#013] | TCP SYN taşkın belirtileri gösteren yüksek oranlı bir DDoS kaydıdır. |
| 4 | A0005 | Yüksek | IDS bu kaydı Spoofing olarak sınıflandırmıştır; UDP protokolünün ağırlıklı kullanımı ve ARP nitelikleri ağ manipülasyonları ile uyumlu olabilir. [A0005-E02, A0005-E04, A0005-E24, A0005-E29, attack-T1557#001, attack-T1557.003#001] | Spoofing sınıflandırması ve ağ manipülasyonu bulguları orta-yüksek risk taşır. |
| 5 | A0003 | Orta | IDS bu kaydı 0.9997 olasılıkla Recon olarak sınıflandırmıştır; düşük paket boyutu 60 ve TCP bayrak dağılımı aktif tarama faaliyetleriyle uyumlu olabilir. [A0003-E04, A0003-E13, A0003-E15, A0003-E33, attack-T1595#001, attack-T1595.001#001] | Recon sınıflandırması aktif tarama faaliyetlerine işaret etmektedir. |
| 6 | A0004 | Orta | IDS bu kaydı Benign olarak sınıflandırmıştır ancak Spoofing ve Recon sınıfları da önemli oranlardadır; orta düzey trafik oranı 20410 dikkat gerektirebilir. [A0004-E04, A0004-E17, rfc8576#056, attack-T1071.001#001] | Benign sınıflandırılsa da orta düzey trafik oranı ve alternatif riskli sınıflar barındırır. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; ölçülen düşük trafik oranı 432.7 ve HTTPS kullanımı normal trafikle uyumlu olabilir. [A0001-E01, A0001-E04, A0001-E17, rfc8576#056, attack-T1071.001#001] | Düşük trafik oranına sahip ve yüksek olasılıkla Benign olarak sınıflandırılmış kayıttır. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar aynı batch içerisinde yer alsa da oturum, zaman damgası veya adres bilgisi bulunmadığından kayıtlar arasında doğrudan bir ilişki kanıtı mevcut değildir.

## 8. Öneriler

### A0001

- Ağ izleme çerçevesi kullanarak normal trafik taban çizgisini doğrulayın. *Koşul:* Ağ trafiği analizi yapılmadan önce. [rfc4732#063]
- HTTPS trafiğini ve çıkış noktalarını kısıtlayıp izleyin. *Koşul:* Kritik sunuculardan dış ağa giden web trafiği doğrulanırsa. [attack-T1071.001#002]

### A0002

- Ağ izleme araçları ve bant genişliği raporları ile trafik artışını ve anormal istekleri doğrulayın. *Koşul:* Yüksek kaynak tüketimi veya hizmet kesintisi gözlemlendiğinde. [cisa-ddos#013]
- Şüpheli kaynak IP adreslerine karşı ağ düzeyinde filtreleme uygulayın. *Koşul:* DDoS saldırı kaynağı doğrulanırsa. [attack-T1498#001]

### A0003

- Ağ günlüklerini inceleyerek aktif tarama ve port tarama faaliyetlerinin kaynağını doğrulayın. *Koşul:* Ağ tarama belirtileri fark edildiğinde. [attack-T1595#001]
- Zafiyet taraması yapan IP bloklarına karşı güvenlik duvarı kurallarını sıkılaştırın. *Koşul:* Tarama kaynakları doğrulandıktan sonra. [attack-T1595.001#001]

### A0004

- Ağ izleme servisleri aracılığıyla cihaz davranışlarını ve trafik akışını doğrulayın. *Koşul:* Anormal trafik dalgalanmaları tespit edilirse. [rfc8576#056]
- Çıkış web trafiğini kısıtlayın ve izleyin. *Koşul:* Şüpheli dış bağlantılar doğrulanırsa. [attack-T1071.001#002]

### A0005

- DHCP ve ARP trafik günlüklerini inceleyerek sahte sunucu veya adres manipülasyonunu doğrulayın. *Koşul:* Ağ manipülasyonu şüphesi olduğunda. [attack-T1557.003#001]
- Çözümleyici trafiklerinde UDP sorgularını TCP'ye yönlendirme mekanizmalarını yapılandırın. *Koşul:* DNS veya ağ spoofing girişimi doğrulanırsa. [rfc5452#027]

### A0006

- Sunucu kaynak kullanımını ve ağ bağlantı kuyruklarını izleyerek SYN taşkın belirtilerini doğrulayın. *Koşul:* Servis yanıt süreleri uzadığında veya çökme yaşandığında. [cisa-ddos#013]
- TCP SYN koruma mekanizmalarını etkinleştirin. *Koşul:* SYN taşkın saldırısı doğrulanırsa. [rfc4987#002]

### A0007

- Ağdaki IoT cihazlarının varsayılan parola ve konfigürasyonlarını kontrol edin. *Koşul:* Botnet taraması veya şüpheli IoT trafiği doğrulanırsa. [cisa-mirai#002]
- Yüksek hacimli UDP taşkın trafiğini engellemek için sınır yönlendirici filtreleri uygulayın. *Koşul:* DDoS saldırısı kesinleştirildiğinde. [attack-T1498.001#001]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm, adres ve zaman bilgisi sağlanmamıştır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak değerlendirilemez.
- Özellik değerleri ham veri setinden alınmış olup birimleri kaynak dosyada belirtilmemiştir.
- Kayıtlar arasında zaman damgası ve oturum bilgisi olmadığından olaylar arası korelasyon sınırlıdır.

- **A0001:** Olasılıklar uncalibrated softmax değerleridir; yakın sınıflar arasında Recon ve Spoofing bulunmakta olup cihaz kimliği eksiktir.
- **A0002:** DDoS ve DoS sınıflarının olasılıkları birbirine çok yakın olduğundan sınıflandırma belirsizliği bulunmaktadır ve adres bilgisi yoktur.
- **A0003:** Model olasılığı çok yüksek olmasına rağmen IP adresi ve zaman bilgisi eksik olduğu için tarama faaliyeti kesin olarak doğrulanamaz.
- **A0004:** Benign, Spoofing ve Recon sınıfları arasında belirgin bir olasılık dağılımı belirsizliği bulunmaktadır.
- **A0005:** Alternatif sınıflar arasında Recon ve Web-Based bulunmakta olup DHCP veya ARP aldatmasının doğrulanması için ek varlık bilgisi gereklidir.
- **A0006:** DDoS ve DoS tahminleri birbirine yakın olup saldırının dağıtık mi yoksa tekil mi olduğunu ayırt etmek için kaynak adresi bilinmemektedir.
- **A0007:** Olasılık 1.0 olmasına rağmen cihaz modeli veya sürümü bilinmediği için Mirai bulaşması kesin olarak doğrulanamaz.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc5452#027] RFC 5452: Measures for Making DNS More Resilient against Forged Answers
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
