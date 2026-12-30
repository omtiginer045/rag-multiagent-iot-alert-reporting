# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda BATCH-A grubuna ait yedi IoT ağ kaydı incelenmiştir. IDS analizleri sonucunda A0001 ve A0004 normal (Benign), A0002 ve A0006 DDoS, A0003 Recon, A0005 Spoofing, A0007 ise Mirai olarak sınıflandırılmıştır. A0007 ve A0002 yüksek taşkın oranları ve botnet göstergeleri nedeniyle en yüksek riski taşımaktadır. Kayıtlarda cihaz kimliği, IP adresi, zaman damgası ve birim bilgisi bulunmamaktadır; olasılıklar kalibre edilmemiş softmax değerleridir. Öncelikli olarak yüksek hacimli trafik üreten ve botnet belirtisi gösteren kayıtların ağ izolasyonu ve hız sınırlama mekanizmalarıyla denetlenmesi önerilir.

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

- HTTPS protokolünün kullanılması normal web trafiği ile uyumlu olabilir. [A0001-E17, attack-T1071.001#001]
- Rate değeri 432.7 olarak ölçülmüştür; bu değer düşük yoğunluklu trafikle uyumlu olabilir. [A0001-E04]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür; bu yüksek değer yoğun trafik ve olası bir ağ taşkını ile uyumlu olabilir. [A0002-E04, attack-T1498.001#001]
- Paketler arası ortalama süre (IAT) oldukça kısa bir aralıkta saptanmıştır, bu da yoğun paket akışını destekler. [A0002-E37, cisa-ddos#005]

### A0003

- RST ve ACK bayrak oranlarının 0.6 düzeyinde olması aktif tarama faaliyetleriyle uyumlu olabilir. [A0003-E07, A0003-E09, attack-T1595#001]
- Rate değeri 419.1 olarak ölçülmüştür; bu düşük oran hedefli tarama trafiğini destekleyebilir. [A0003-E04]

### A0004

- Benign sınıfı önde olsa da, Spoofing ve Recon sınıfları da önemli olasılıklar içermektedir.
- Rate değeri 20410.2 olarak ölçülmüştür; bu yüksek oran normal dışı trafik veya tarama faaliyetleri ile çelişebilir. [A0004-E04]
- HTTPS protokolünün kullanılması web tabanlı normal trafik olasılığını destekleyebilir. [A0004-E17, attack-T1071.001#001]

### A0005

- UDP protokolünün yoğunlukta olması ve ARP niteliği ortadaki adam (AiTM) teknikleriyle uyumlu olabilir. [A0005-E24, A0005-E26, attack-T1557#001]
- Rate değeri 287.1 olarak ölçülmüştür; bu değer düşük hızlı yönlendirme ve sorgu senaryolarını destekleyebilir. [A0005-E04]

### A0006

- SYN bayrağının yoğun kullanımı ve yüksek SYN sayısı, TCP SYN flood saldırı biçimiyle uyumludur. [A0006-E06, A0006-E13, rfc4987#002]
- Rate değeri 14019.3 olarak ölçülmüştür; bu değer servis erişimini zorlaştıracak düzeyde bir trafik yoğunluğunu destekleyebilir. [A0006-E04, cisa-ddos#013]

### A0007

- UDP protokolünün tamamen kullanılması ve sabit paket boyutları Mirai botnet faaliyetleri ile uyumlu olabilir. [A0007-E24, A0007-E32, cisa-mirai#002]
- Rate değeri 6349.1 olarak ölçülmüştür; bu oran IoT cihazları üzerinden yönlendirilen DDoS taşkın trafiğini destekleyebilir. [A0007-E04, attack-T1498.001#001]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- HTTPS protokol alanı aktif (1) durumdadır. [A0001-E17]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür. [A0002-E04]
- IAT değeri 7.0405e-06 olarak saptanmıştır. [A0002-E37]

### A0003

- rst_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E07]
- ack_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E09]
- Rate değeri 419.1 olarak kaydedilmiştir. [A0003-E04]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- HTTPS protokol alanı aktif (1) durumdadır. [A0004-E17]

### A0005

- UDP protokol değeri 0.8 olarak ölçülmüştür. [A0005-E24]
- ARP protokol değeri 0.1 olarak ölçülmüştür. [A0005-E26]
- Rate değeri 287.1 olarak kaydedilmiştir. [A0005-E04]

### A0006

- syn_flag_number değeri 0.99 olarak ölçülmüştür. [A0006-E06]
- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_count değeri 99 olarak kaydedilmiştir. [A0006-E13]

### A0007

- UDP protokolü aktif (1) durumdadır. [A0007-E24]
- Rate değeri 6349.1 olarak ölçülmüştür. [A0007-E04]
- Min paket boyutu 554 olarak ölçülmüştür. [A0007-E32]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | IDS kaydı %100 oranında Mirai olarak sınıflandırmıştır; UDP protokolünün yoğun kullanımı ve sabit paket boyutları yüksek ölçekli botnet riski taşır. [A0007-E04, A0007-E24, A0007-E32, cisa-mirai#002, attack-T1498.001#001] | Mirai botnet faaliyeti yüksek ölçekli DDoS riski taşıdığından en öncelikli kayıttır. |
| 2 | A0002 | Yüksek | IDS bu kaydı %57.12 olasılıkla DDoS olarak sınıflandırmıştır. Rate değerinin çok yüksek seviyede ölçülmesi yoğun bir ağ taşkını ile uyumlu olabilir. [A0002-E04, A0002-E37, attack-T1498.001#001, cisa-ddos#005] | Çok yüksek oranlı taşkın trafiği ve DDoS sınıflandırması nedeniyle kritik önceliktedir. |
| 3 | A0006 | Yüksek | IDS bu kaydı %65.86 olasılıkla DDoS olarak sınıflandırmıştır; TCP SYN flood göstergeleri ve yüksek trafik oranı ciddi bir taşkın riski oluşturur. [A0006-E04, A0006-E06, A0006-E13, rfc4987#002, cisa-ddos#013] | TCP SYN flood göstergeleri ve yüksek trafik yoğunluğu nedeniyle acil incelenmelidir. |
| 4 | A0005 | Yüksek | IDS bu kaydı %92.13 yüksek bir olasılıkla Spoofing olarak sınıflandırmıştır ve ARP/UDP nitelikleri ağ manipülasyonu riski taşır. [A0005-E04, A0005-E24, A0005-E26, attack-T1557#001] | Yüksek olasılıklı Spoofing ve ortadaki adam teknikleri potansiyel ağ manipülasyonu barındırır. |
| 5 | A0003 | Orta | IDS kaydı %99.97 olasılıkla Recon olarak sınıflandırmıştır ve bayrak oranları aktif taramaya işaret etmektedir. [A0003-E04, A0003-E07, A0003-E09, attack-T1595#001] | Yüksek oranlı Recon sınıflandırması aktif tarama faaliyetlerine işaret etmektedir. |
| 6 | A0004 | Orta | Benign tahmini yapılsa da kararsız olasılık dağılımı ve yüksek rate değeri dikkat çekmektedir. [A0004-E04, A0004-E17, attack-T1071.001#001] | Benign tahmini yapılsa da kararsız olasılık dağılımı ve yüksek oran nedeniyle ikincil inceleme gerektirir. |
| 7 | A0001 | Düşük | IDS bu kaydı %91.78 olasılıkla Benign olarak sınıflandırmıştır ve ölçülen değerler normal web trafiği ile uyumlu olabilir. [A0001-E04, A0001-E17, attack-T1071.001#001] | Yüksek Benign olasılığı ve düşük risk seviyesi nedeniyle en son önceliklidir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak bir oturum, zaman damgası veya IP adresi kanıtı bulunmadığından aralarındaki olası bir olay ilişkisi doğrulanamamaktadır.

## 8. Öneriler

### A0001

- Ağ izleme araçları üzerinden normal trafik akışının ve HTTPS bağlantılarının sürekliliğini doğrulayın. *Koşul:* Trafik akışında beklenmeyen bir artış veya anormallik gözlemlenmesi durumunda uygulanır. [attack-T1071.001#001]

### A0002

- Yüksek trafik üreten kaynak IP adreslerini ve ağ bant genişliği tüketimini inceleyin. *Koşul:* Ağ yavaşlaması veya hizmet kesintisi doğrulandığında uygulanır. [cisa-ddos#013]

### A0003

- Güvenlik duvarı loglarını inceleyerek aktif tarama veya bağlantı denemelerinin kaynağını doğrulayın. *Koşul:* Şüpheli port tarama faaliyetleri ağ loglarında tespit edildiğinde uygulanır. [attack-T1595#001]

### A0004

- MUD dosyaları veya ağ izleme araçları ile cihaz davranışlarının beklentilere uygun olup olmadığını kontrol edin. *Koşul:* Cihazın beklenmeyen ağ trafiği ürettiği doğrulanırsa uygulanır. [rfc8576#056]

### A0005

- Ağ üzerindeki ARP tablolarını ve DHCP sunucu yetkilendirmelerini kontrol edin. *Koşul:* Sahte DHCP veya ARP yönlendirme faaliyetleri şüphesi doğrulanırsa uygulanır. [attack-T1557.003#001]

### A0006

- SYN cookies mekanizmalarının etkin olup olmadığını ve sunucu kaynak kullanımını doğrulayın. *Koşul:* TCP SYN taşkın belirtileri veya yüksek kaynak tüketimi tespit edildiğinde uygulanır. [rfc4987#002]

### A0007

- IoT cihazlarının varsayılan parola ve konfigürasyonlarını tarayarak zafiyetleri kontrol edin. *Koşul:* Cihaz kimlikleri doğrulandıktan sonra uygulanır. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm, IP adresi ve zaman damgası bilgileri mevcut değildir.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak değerlendirilemez.
- Özellik değerleri hammaddedir ve kaynak dosyada birimleri belirtilmemiştir.
- Kayıtlar arasında zaman veya oturum bağı kurulamadığından olay korelasyonu sınırlıdır.

- **A0001:** Model olasılıkları kalibre edilmemiş softmax değerleridir; Recon sınıfı için %5.52 oranında düşük bir alternatif olasılık bulunmaktadır ve cihaz kimliği bilinmemektedir.
- **A0002:** DDoS ve DoS sınıfları arasındaki olasılıklar birbirine çok yakındır, bu durum saldırının dağıtık olup olmadığını kesin olarak ayırt etmeyi zorlaştırmaktadır.
- **A0003:** Olasılık oranı çok yüksek olmasına rağmen, cihaz ve adres bağlamı eksik olduğundan taramanın kaynağı ve hedefi bilinmemektedir.
- **A0004:** Modelin Benign tahmini ile Spoofing ve Recon sınıfları arasında belirgin bir belirsizlik vardır; olasılıklar dağılımı kararsızdır.
- **A0005:** Web-Based ve Recon gibi alternatif düşük olasılıklar mevcuttur; adres ve cihaz bilgisi eksiktir.
- **A0006:** DoS ve DDoS sınıfları arasında rekabet eden olasılıklar bulunmaktadır; kaynak IP adresleri bilinmediğinden saldırının ölçeği kesinleştirilememektedir.
- **A0007:** Model olasılığı tam 1.0 görünse de softmax skorlarının kalibre edilmediği unutulmamalıdır; etkilenen cihazların ürün veya sürüm bilgisi bulunmamaktadır.

## 10. Kaynaklar

- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
