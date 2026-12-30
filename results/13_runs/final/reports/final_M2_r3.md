# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A grubunda yedi kayıt incelenmiştir. A0002, A0006 ve A0007 kayıtları yüksek oranda DDoS, SYN flood ve Mirai botnet saldırı belirtileri gösterirken, A0005 kaydı spoofing şüphesi taşımaktadır. A0001 ve A0004 kayıtları düşük riskli veya benign olarak sınıflandırılmış, A0003 ise keşif faaliyetiyle uyumludur. Varlık ve adres bilgisi eksik olduğundan etkilenen sistemler kesin olarak bilinmemektedir. Öncelikli olarak yüksek riskli DDoS ve Mirai trafik akışlarının engellenmesi, ardından ağ izleme loglarının incelenmesi önerilir.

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

- Rate değeri normal HTTPS trafiğiyle uyumlu olabilecek düzeydedir. [A0001-E04, A0001-E17, rfc8576#056]
- Header uzunluğu ve TCP bayrak dağılımı olağan dışı bir tehdit göstermemektedir. [A0001-E01, A0001-E09, rfc8576#056]

### A0002

- Çok yüksek paket oranı, dağıtık hizmet engelleme saldırısı (DDoS) ile uyumlu olabilir. [A0002-E04, A0002-E38, cisa-ddos#005]
- Düşük paket boyutları ve sıfır standart sapma, tekdüze trafik akışına işaret etmektedir. [A0002-E32, A0002-E35, attack-T1498.001#001]

### A0003

- SYN ve RST sayılarının varlığı, aktif tarama faaliyetleriyle uyumlu olabilecek port yoklamalarına işaret etmektedir. [A0003-E13, A0003-E15, attack-T1595#001]
- Düşük paket oranı ve standart boyuttaki paketler hedef bilgi toplama girişimini desteklemektedir. [A0003-E04, A0003-E33, attack-T1595.001#001]

### A0004

- Yüksek oran ve çoklu olasılık dağılımı, trafiğin normal dışı özellikler barındırabileceğini ancak kesin bir saldırı olmadığını göstermektedir. [A0004-E04, rfc8576#056]
- ACK bayrağının aktif olması standart oturum trafiğiyle uyumlu olabilir. [A0004-E09, attack-T1071.001#001]

### A0005

- UDP ve ARP protokol özelliklerinin bir arada görünmesi aldatma veya ortadaki adam (AiTM) faaliyetleriyle uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, attack-T1557#001]
- Başlık uzunluğu ve zaman aşımı değerleri ağ yapılandırma manipülasyonu şüphesini desteklemektedir. [A0005-E01, A0005-E03, attack-T1557.003#001]

### A0006

- Çok yüksek SYN sayısı, TCP SYN taşkın (SYN flood) saldırısı göstergesi olabilir. [A0006-E13, rfc4987#002]
- HTTP protokolünün baskın olması, web servislerini hedef alan hizmet engelleme girişimiyle uyumludur. [A0006-E04, A0006-E16, attack-T1499.002#001]

### A0007

- UDP protokolünün tam oranlı kullanımı, Mirai botnet tarafından gerçekleştirilen doğrudan ağ taşkını ile uyumludur. [A0007-E02, A0007-E24, cisa-mirai#002]
- Paket boyutunun sabit ve yüksek olması, IoT cihazlarını hedef alan botnet yayılım veya saldırı trafiğini desteklemektedir. [A0007-E31, A0007-E38, attack-T1498.001#001]

## 4. Kanıtlar

### A0001

- Header_Length değeri 32 olarak ölçülmüştür. [A0001-E01]
- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- HTTPS protokolü aktif durumdadır. [A0001-E17]

### A0002

- Rate değeri 142035.3 olarak ölçülmüştür. [A0002-E04]
- Min paket boyutu 60 olarak ölçülmüştür. [A0002-E32]
- Paket sayısı 100 olarak ölçülmüştür. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- SYN sayısı 4 olarak ölçülmüştür. [A0003-E13]
- RST sayısı 6 olarak ölçülmüştür. [A0003-E15]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- Time_To_Live değeri 244 olarak ölçülmüştür. [A0004-E03]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- UDP değeri 0.8 olarak ölçülmüştür. [A0005-E24]
- ARP değeri 0.1 olarak ölçülmüştür. [A0005-E26]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- HTTP değeri 0.99 olarak ölçülmüştür. [A0006-E16]

### A0007

- Protocol Type değeri 17 olarak ölçülmüştür. [A0007-E02]
- UDP değeri 1 olarak ölçülmüştür. [A0007-E24]
- Tot sum değeri 55400 olarak ölçülmüştür. [A0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Mirai botnet faaliyetleri kritik bant genişliğini tüketerek büyük ölçekli DDoS saldırılarına sebep olabilir. [A0007-E24, A0007-E31, cisa-mirai#002] | Mirai botnet kaynaklı yüksek hacimli UDP taşkın saldırısı potansiyeli. |
| 2 | A0002 | Yüksek | Ölçülen aşırı yüksek trafik oranı hedef sistemlerde hizmet kesintisine yol açabilecek doğrudan bir DDoS göstergesi olabilir. [A0002-E04, cisa-ddos#005] | Aşırı yüksek paket oranıyla doğrudan DDoS saldırı göstergesi. |
| 3 | A0006 | Yüksek | SYN ve HTTP taşkınları sunucu kaynaklarını tüketerek hizmet kesintisine neden olabilir. [A0006-E04, A0006-E13, rfc4987#002] | TCP SYN taşkın saldırısı ve web servis kesintisi riski. |
| 4 | A0005 | Yüksek | Spoofing saldırıları kimlik doğrulamasını bypass ederek trafik yönlendirmeye ve veri toplamaya yol açabilir. [A0005-E24, A0005-E26, attack-T1557#001] | Ağ yönlendirme ve spoofing veya AiTM faaliyeti riski. |
| 5 | A0003 | Orta | Keşif faaliyeti potansiyel bir saldırının hazırlık aşaması olabilir ancak doğrudan sistem hasarı oluşturmaz. [A0003-E13, A0003-E15, attack-T1595#001] | Aktif tarama ve keşif faaliyeti. |
| 6 | A0004 | Düşük | IDS kaydı Benign olarak sınıflandırmıştır, ancak alternatif olasılıklar nedeniyle düşük düzeyde belirsizlik vardır. [A0004-E04, rfc8576#056] | Kararsız sınıflandırma ve düşük riskli anormal akış. |
| 7 | A0001 | Düşük | IDS bu kaydı düşük olasılıkla da olsa Benign olarak sınıflandırmıştır ve belirgin bir tehdit kanıtı yoktur. [A0001-E04, rfc8576#056] | Benign sınıflandırılmış düşük riskli normal trafik. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak IP adresi, zaman damgası veya oturum bilgisi bulunmadığından olaylar arasındaki ilişki doğrulanamamıştır.

## 8. Öneriler

### A0001

- Ağ izleme çerçevesinin sürekliliğini sağlayın. *Koşul:* Normal trafik tabanı oluşturulurken uygulanmalıdır. [rfc4732#063]

### A0002

- Ağ geçidinde hız sınırlaması ve trafik filtrelemesi uygulayın. *Koşul:* Yüksek trafik hacmi doğrulanıp kritik servislerin etkilendiği görüldüğünde uygulanmalıdır. [attack-T1498#001]

### A0003

- Güvenlik duvarı günlüklerinde dışarıdan gelen tarama ve port yoklama girişimlerini inceleyin. *Koşul:* Keşif faaliyeti şüphesi doğrulanmadan önce güvenlik duvarı logları kontrol edilmelidir. [attack-T1595.002#001]

### A0004

- Ağ izleme araçları ile anormal akışları gözlemleyin. *Koşul:* Trafik baselinesi oluşturulurken uygulanmalıdır. [rfc4732#063]

### A0005

- Statik ARP girişleri tanımlayın ve DHCP snooping özelliklerini etkinleştirin. *Koşul:* Ağda yetkisiz IP ve MAC eşleşmeleri doğrulandığında uygulanmalıdır. [attack-T1557.003#001]

### A0006

- SYN cookies mekanizmasını aktif hale getirin ve web sunucu istek limitlerini sınırlayın. *Koşul:* Yüksek SYN paket oranı ve sunucu yavaşlaması doğrulanmalıdır. [rfc4987#002]

### A0007

- Varsayılan parolaları değiştirin ve IoT cihazlarında zafiyet taraması gerçekleştirin. *Koşul:* Mirai botnet trafiği şüphesi ağda gözlemlendiğinde uygulanmalıdır. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün, sürüm ve IP adresi bilgileri mevcut değildir.
- Zaman damgası ve oturum bilgisi bulunmadığından kayıtlar arası korelasyon sınırlıdır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır.
- Özellik değerleri ham veri setinden alınmış olup birim bilgileri yer almamaktadır.
- IDS tahminleri doğrulanmamış model çıkışlarıdır.

- **A0001:** Varlık kimliği, adres ve zaman bilgisi bulunmadığından trafiğin kaynağı ve hedefi bilinmemektedir.
- **A0002:** Kaynak IP adresleri ve hedef sistemin varlık bilgisi bilinmediğinden etkinin boyutu belirsizdir; DDoS ve DoS olasılıkları yakındır.
- **A0003:** Taramayı gerçekleştiren kaynak IP adresi ve hedef ağ varlıkları bilinmemektedir.
- **A0004:** Benign, Spoofing ve Recon olasılıkları birbirine yakın olduğundan model kararsızlığı söz konusudur; varlık bağlamı eksiktir.
- **A0005:** Hangi cihazın veya IP adresinin etkilendiği, ARP ve DHCP tablosu doğrulanmadan bilinemez.
- **A0006:** Hedef sunucunun kaynak tüketimi ve etkilenen istemci oturumlarının durumu bilinmemektedir.
- **A0007:** Etkilenen IoT cihazlarının marka, model ve parola zafiyetleri bilinmemektedir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
