# Olay raporu: BATCH-P

## 1. Yönetici özeti

BATCH-P topluluğunda yedi IDS kaydı incelenmiştir. P0006 ve P0002 kayıtları yüksek oranlı DoS/DDoS taşkın saldırılarıyla, P0007 kaydı Mirai botnet faaliyetiyle uyumlu yüksek riskli bulgular sunmaktadır. P0003, P0004 ve P0005 orta riskli tarama, web tabanlı trafik ve spoofing belirtileri gösterirken, P0001 kaydı normal trafikle uyumludur. Öncelikli olarak P0006, P0002 ve P0007 kayıtlarındaki trafik hacmi ve botnet göstergeleri incelenmelidir. Cihaz kimlikleri, IP adresleri ve zaman damgaları eksik olduğundan olaylar arası kesin ilişki kurulamamakta ve olasılıklar kalibre edilmemiş softmax skorları olarak kalmaktadır.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| P0001 | Benign | 0.700 | Düşük |
| P0002 | DoS | 0.690 | Yüksek |
| P0003 | Recon | 1.000 | Orta |
| P0004 | Web-Based | 0.982 | Orta |
| P0005 | Spoofing | 1.000 | Orta |
| P0006 | DDoS | 0.522 | Yüksek |
| P0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### P0001

- Trafiğin büyük ölçüde TCP ve HTTPS protokolleri üzerinden gerçekleştiği gözlenmektedir. [P0001-E17, P0001-E23, attack-T1071.001#001]
- Rate değerinin 80.17 olması, olağan trafik seviyeleriyle uyumlu olabilir. [P0001-E04, rfc8576#056]

### P0002

- UDP protokolü ve yüksek paket sayısı, doğrudan ağsel bir taşkın faaliyetiyle uyumlu olabilir. [P0002-E02, P0002-E24, P0002-E38, attack-T1498.001#001]
- Rate değerinin 21350 olması, hedef kaynakları tüketmeyi amaçlayan bir DoS saldırısına işaret edebilir. [P0002-E04, cisa-ddos#006]

### P0003

- RST bayrak sayısı ve oranının yüksek olması, aktif tarama veya port yoklaması faaliyetleriyle uyumlu olabilir. [P0003-E07, P0003-E15, attack-T1595#001]
- Rate değerinin 390.8 seviyesinde ölçülmesi, keşif amaçlı hedef yoklamalarını destekleyebilir. [P0003-E04, attack-T1595.001#001]

### P0004

- HTTP protokolünün aktif olması, web tabanlı trafik ve olası uygulama katmanı etkileşimleriyle uyumludur. [P0004-E16, P0004-E23, attack-T1071.001#001]
- Rate değerinin 384.5 olması ve HTTP özelliklerinin varlığı, web tabanlı saldırı veya istekleri işaret edebilir. [P0004-E04, owasp-dos#007]

### P0005

- Yüksek ACK bayrak oranı, devam eden iletişimlere yönelik müdahale veya aldatma girişimleriyle uyumlu olabilir. [P0005-E09, P0005-E12, rfc4732#019]
- Rate değerinin 69.93 olması, düşük yoğunluklu protokol manipülasyonları ile uyumlu olabilir. [P0005-E04, attack-T1557.003#001]

### P0006

- Çok yüksek Rate ve UDP protokolü kullanımı, doğrudan ağ taşkın saldırılarıyla uyumludur. [P0006-E02, P0006-E04, P0006-E24, attack-T1498.001#001]
- DoS ve DDoS olasılıklarının birbirine çok yakın olması, tekil veya dağıtık kaynaklı taşkın ayrımını belirsiz kılmaktadır. [P0006-E38, cisa-ddos#005]

### P0007

- Protokol tipi ve paket özellikleri, IoT cihazlarını hedef alan zararlı yazılım ve botnet faaliyetleriyle uyumlu olabilir. [P0007-E02, P0007-E29, cisa-mirai#002]
- Rate değerinin 2135 olması, botnet kaynaklı tarama veya trafik üretimi belirtileriyle uyumlu olabilir. [P0007-E04, rfc8576#011]

## 4. Kanıtlar

### P0001

- Header_Length değeri 25.6 olarak ölçülmüştür. [P0001-E01]
- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- HTTPS protokolü için ölçüm değeri 0.8'dir. [P0001-E17]
- TCP protokolü için ölçüm değeri 0.8'dir. [P0001-E23]

### P0002

- Protocol Type değeri 17 olarak ölçülmüştür. [P0002-E02]
- Rate değeri 21350 olarak ölçülmüştür. [P0002-E04]
- UDP protokolü kullanım oranı 1 olarak ölçülmüştür. [P0002-E24]
- Paket sayısı 100 olarak ölçülmüştür. [P0002-E38]

### P0003

- Protocol Type değeri 6 olarak ölçülmüştür. [P0003-E02]
- Rate değeri 390.8 olarak ölçülmüştür. [P0003-E04]
- rst_flag_number değeri 0.9 olarak ölçülmüştür. [P0003-E07]
- rst_count değeri 9 olarak ölçülmüştür. [P0003-E15]

### P0004

- Rate değeri 384.5 olarak ölçülmüştür. [P0004-E04]
- HTTP protokolü kullanım değeri 1 olarak ölçülmüştür. [P0004-E16]
- TCP protokolü kullanım değeri 1 olarak ölçülmüştür. [P0004-E23]
- Maksimum paket boyutu 645 olarak ölçülmüştür. [P0004-E33]

### P0005

- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [P0005-E09]
- ack_count değeri 10 olarak ölçülmüştür. [P0005-E12]
- HTTPS protokolü kullanım değeri 1 olarak ölçülmüştür. [P0005-E17]

### P0006

- Protocol Type değeri 17 olarak ölçülmüştür. [P0006-E02]
- Rate değeri 36750 olarak ölçülmüştür. [P0006-E04]
- UDP protokolü kullanım değeri 1 olarak ölçülmüştür. [P0006-E24]
- Paket sayısı 100 olarak ölçülmüştür. [P0006-E38]

### P0007

- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135 olarak ölçülmüştür. [P0007-E04]
- IPv kullanım değeri 0.98 olarak ölçülmüştür. [P0007-E29]
- Paket sayısı 100 olarak ölçülmüştür. [P0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; 36750 oran değeri ve UDP protokolü doğrudan ağ taşkın saldırılarıyla uyumludur. [P0006-E02, P0006-E04, P0006-E24, P0006-E38, attack-T1498.001#001, cisa-ddos#005] | Çok yüksek rate değeri ve doğrudan DDoS taşkın saldırısı göstergeleri nedeniyle en acil müdahale gerektiren kayıttır. |
| 2 | P0002 | Yüksek | IDS bu kaydı DoS olarak sınıflandırmıştır; Rate değeri 21350 ve paket sayısı 100 olarak ölçülmüştür, bu durum taşkın faaliyetiyle uyumlu olabilir. [P0002-E02, P0002-E04, P0002-E24, P0002-E38, attack-T1498.001#001, cisa-ddos#006] | Yüksek rate ile DoS taşkın faaliyeti belirtmesi nedeniyle yüksek önceliklidir. |
| 3 | P0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır; 2135 oran değeri ve protokol özellikleri botnet faaliyetleriyle uyumlu olabilir. [P0007-E02, P0007-E04, P0007-E29, P0007-E38, cisa-mirai#002, rfc8576#011] | Mirai botnet olasılığının yüksek olması ve IoT ağlarında kritik risk oluşturması nedeniyle önceliklidir. |
| 4 | P0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır; yüksek rst bayrak sayısı ve 390.8 oran değeri aktif tarama faaliyetleriyle uyumlu olabilir. [P0003-E04, P0003-E07, P0003-E15, attack-T1595#001, attack-T1595.001#001] | Aktif tarama ve port yoklaması faaliyetlerine işaret eden yüksek RST bayrak oranları barındırmaktadır. |
| 5 | P0004 | Orta | IDS bu kaydı Web-Based olarak sınıflandırmıştır; HTTP protokolünün aktif olması ve 384.5 oran değeri uygulama katmanı etkileşimleriyle uyumlu olabilir. [P0004-E04, P0004-E16, P0004-E23, P0004-E33, attack-T1071.001#001, owasp-dos#007] | Web tabanlı trafik ve uygulama katmanı etkileşimleri şüphesi taşımaktadır. |
| 6 | P0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır; yüksek ACK oranı ve 69.93 oran değeri iletişim müdahaleleriyle uyumlu olabilir. [P0005-E04, P0005-E09, P0005-E12, P0005-E17, rfc4732#019, attack-T1557.003#001] | İletişim müdahalesi ve spoofing potansiyeli içermektedir. |
| 7 | P0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve Rate değeri 80.17 olarak ölçülmüştür; bu durum olağan trafikle uyumlu olabilir. [P0001-E01, P0001-E04, P0001-E17, P0001-E23, rfc8576#056, attack-T1071.001#001] | Sınıflandırma Benign olup olağan trafikle uyumlu görünmektedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak oturum, zaman damgası veya IP adresi bilgisi bulunmadığından ve her kayıt bağımsız özellikler barındırdığından aralarında doğrulanmış bir ilişki kurulamamıştır.

## 8. Öneriler

### P0001

- Ağ izleme araçları kullanarak normal trafik taban çizgisi oluşturun. *Koşul:* Trafik akışının olağan davranışa uygun olduğunu doğrulamak için. [rfc4732#063]
- HTTPS ve web trafiği yönelimlerini gözlemleyin. *Koşul:* Beklenmeyen dış bağlantıların bulunmadığını teyit etmek için. [attack-T1071.001#002]

### P0002

- UDP tabanlı trafik akışını ve paket oranını inceleyin. *Koşul:* Yüksek hacimli taşkın belirtilerini doğrulamak için. [attack-T1498.001#001]
- Giriş filtreleme ve oran sınırlama kurallarını uygulayın. *Koşul:* Hedef kaynakların aşırı yüklenmesini önlemek için. [attack-T1498#001]

### P0003

- Ağ günlüklerini inceleyerek kaynak IP adreslerini ve tarama hedeflerini doğrulayın. *Koşul:* Keşif faaliyetinin kapsamını belirlemek için. [attack-T1595#001]
- Şüpheli port yoklamalarına karşı güvenlik duvarı kurallarını sıkılaştırın. *Koşul:* Aktif tarama girişimlerini engellemek için. [attack-T1595.001#001]

### P0004

- Web sunucusu isteklerini ve yavaş HTTP istek kalıplarını inceleyin. *Koşul:* Uygulama katmanı kaynak tüketimini doğrulamak için. [owasp-dos#007]
- Uygulama güvenlik duvarı kurallarını gözden geçirin. *Koşul:* Web tabanlı saldırıları önlemek için. [attack-T1027.006#002]

### P0005

- TCP ve DHCP trafik akışlarını inceleyerek anormal ACK veya adres dağıtımlarını doğrulayın. *Koşul:* Aldatma girişiminin varlığını teyit etmek için. [attack-T1557.003#001]
- Kenar routerlarda RFC uyumlu giriş filtrelemesi uygulayın. *Koşul:* IP spoofing girişimlerini engellemek için. [owasp-dos#017]

### P0006

- Trafik hacmini ve kaynak IP çeşitliliğini analiz edin. *Koşul:* DDoS saldırısının boyutunu ve kökenini doğrulamak için. [cisa-ddos#005]
- DDoS mitigation ve oran sınırlama sistemlerini devreye alın. *Koşul:* Bant genişliği tükenmesini önlemek için. [attack-T1498.001#001]

### P0007

- IoT cihazlarının zayıf veya varsayılan parolalarla yapılandırılıp yapılandırılmadığını denetleyin. *Koşul:* Botnet enfeksiyon riskini doğrulamak için. [cisa-mirai#002]
- Zararlı botnet iletişimini engellemek için ağ düzeyinde filtreleme uygulayın. *Koşul:* Cihazların botnet ağına dahil olmasını önlemek için. [rfc8576#011]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm ve adres bilgileri mevcut değildir.
- Zaman damgası veya oturum bilgisi bulunmadığından kayıtlar arası ilişki bilinmemektedir.
- Olasılık değerleri kalibre edilmemiş ham softmax skorlarıdır.
- Özellik değerleri ham veri seti değerleridir ve kaynak dosyada birimleri belirtilmemiştir.

- **P0001:** Cihaz kimliği, ürün, sürüm ve zaman bilgisi bulunmadığından trafiğin bağlamı tam olarak doğrulanamamaktadır; ayrıca olasılıklar kalibre edilmemiş softmax değerleridir.
- **P0002:** DDoS olasılığı 0.3099 ile yakın olduğundan, tekil veya dağıtık DoS ayrımı net değildir; varlık kimliği ve zaman bilgisi eksiktir.
- **P0003:** Taramanın hedefi ve kökeni hakkında bilgi bulunmamaktadır; cihaz bağlamı ve zaman bilgisi eksiktir.
- **P0004:** İstek içeriği veya URL bilgisi olmadığından web tabanlı saldırının türü kesin olarak doğrulanamamaktadır.
- **P0005:** Hangi parametrenin veya adresin spoof edildiğine dair kanıt bulunmamaktadır; cihaz ve ağ adresi bilgisi eksiktir.
- **P0006:** Birden fazla kaynaktan gelip gelmediğini gösteren IP veya oturum bilgisi bulunmadığından DoS ve DDoS kesin olarak ayrılamamaktadır.
- **P0007:** Cihaz türü, üreticisi veya sürümü doğrulanmadığı için kaydın gerçekten Mirai botnetine ait olup olmadığı kesin olarak kanıtlanamamaktadır.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#006] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [owasp-dos#007] OWASP Denial of Service Cheat Sheet
- [attack-T1027.006#002] MITRE ATT&CK T1027.006: HTML Smuggling
- [rfc4732#019] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [owasp-dos#017] OWASP Denial of Service Cheat Sheet
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
