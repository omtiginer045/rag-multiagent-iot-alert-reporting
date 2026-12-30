# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda, IDS tarafından üretilen yedi kayıt incelenmiştir. P0002 ve P0006 kayıtlarında yüksek oranlı UDP taşkın aktiviteleri gözlenmiş olup acil inceleme gerektirir. P0007 kaydı Mirai botnet faaliyetiyle tam uyumlu görünmektedir. P0003 ve P0004 sırasıyla tarama ve web tabanlı trafik sinyalleri vermektedir. Varlık kimlikleri, IP adresleri ve zaman damgaları mevcut olmadığından olaylar arasındaki korelasyon doğrulanamamaktadır. Öncelikli olarak yüksek oranlı trafik üreten kaynakların ağ bağlantıları incelenmeli, ardından botnet ve tarama faaliyetlerine karşı savunma önlemleri alınmalıdır.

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

- Rate değeri 80.17 olarak ölçülmüştür; bu değer yoğun olmayan normal trafikle uyumlu olabilir. [P0001-E04]
- TCP ve HTTPS protokollerinin ağırlıkta olması, IDS tarafından Benign sınıfı ile uyumlu bulunmuştur. [P0001-E17, P0001-E23, attack-T1071.001#001]

### P0002

- Rate değeri 21353.8 olarak ölçülmüştür; yüksek paket oranı DoS saldırılarına işaret edebilir. [P0002-E04, attack-T1498#001]
- UDP protokolünün kullanılması ve paket boyutunun küçük olması doğrudan ağ tabanlı bir taşkın saldırısı ile uyumlu olabilir. [P0002-E24, P0002-E34, attack-T1498.001#001]

### P0003

- Rst bayrak sayısı ve oranının yüksek olması, aktif tarama veya bağlantı denemeleriyle uyumlu olabilir. [P0003-E07, P0003-E15, attack-T1595#001]
- Rate değeri 390.8 olarak ölçülmüştür; bu durum keşif amaçlı ağ taraması göstergesi olabilir. [P0003-E04, attack-T1595.001#001]

### P0004

- HTTP protokolünün aktif olması, web tabanlı trafik ve olası uygulama katmanı saldırılarıyla uyumludur. [P0004-E16, attack-T1071.001#001]
- Rate değeri 384.5 olarak ölçülmüştür; bu oran web servislerine yönelik isteklerle uyumlu olabilir. [P0004-E04, owasp-dos#007]

### P0005

- ACK bayrak oranının 1 olması, TCP oturumlarında kimlik doğrulama veya spoofing senaryolarıyla ilişkili olabilir. [P0005-E09, rfc4732#019]
- Rate değeri 69.93 olarak ölçülmüştür; bu düşük oran, yönlendirme veya adres spoofing denemeleriyle uyumlu olabilir. [P0005-E04, attack-T1557.003#001]

### P0006

- Rate değeri 36750.2 olarak ölçülmüştür; aşırı yüksek paket oranı DDoS taşkın saldırılarıyla güçlü şekilde uyumludur. [P0006-E04, attack-T1498.001#001]
- UDP protokolünün kullanılması ve ortalama paket boyutunun küçük olması doğrudan UDP taşkın saldırılarını işaret edebilir. [P0006-E24, P0006-E34, cisa-ddos#005]

### P0007

- Rate değeri 2135.5 olarak ölçülmüştür; bu trafik seviyesi zararlı yazılım kaynaklı tarama ve botnet faaliyetleriyle uyumlu olabilir. [P0007-E04, cisa-mirai#002]
- Protokol türü ve paket istatistikleri, nesnelerin interneti (IoT) cihazlarını hedef alan Mirai benzeri botnet imzalarıyla uyumlu olabilir. [P0007-E02, P0007-E34, rfc8576#011]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- HTTPS protokolü 0.8 oranında gözlenmiştir. [P0001-E17]
- TCP protokolü 0.8 oranında gözlenmiştir. [P0001-E23]
- Ortalama paket boyutu 535.5 olarak ölçülmüştür. [P0001-E34]

### P0002

- Rate değeri 21353.8 olarak ölçülmüştür. [P0002-E04]
- UDP protokolü 1 oranındadır. [P0002-E24]
- Ortalama paket boyutu 60 olarak ölçülmüştür. [P0002-E34]

### P0003

- Rate değeri 390.8 olarak ölçülmüştür. [P0003-E04]
- Rst bayrak oranı 0.9 olarak ölçülmüştür. [P0003-E07]
- Rst count değeri 9 olarak ölçülmüştür. [P0003-E15]

### P0004

- Rate değeri 384.5 olarak ölçülmüştür. [P0004-E04]
- HTTP protokolü aktif (1) olarak gözlenmiştir. [P0004-E16]
- TCP protokolü 1 oranındadır. [P0004-E23]

### P0005

- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]
- ACK bayrak oranı 1 olarak ölçülmüştür. [P0005-E09]
- HTTPS protokolü 1 oranındadır. [P0005-E17]

### P0006

- Rate değeri 36750.2 olarak ölçülmüştür. [P0006-E04]
- UDP protokolü 1 oranındadır. [P0006-E24]
- Ortalama paket boyutu 60 olarak ölçülmüştür. [P0006-E34]

### P0007

- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.5 olarak ölçülmüştür. [P0007-E04]
- Ortalama paket boyutu 581.4 olarak ölçülmüştür. [P0007-E34]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | Aşırı yüksek trafik oranı ve UDP taşkın göstergeleri kritik düzeyde DDoS riskine işaret etmektedir. [P0006-E04, P0006-E24, attack-T1498.001#001, cisa-ddos#005] | Aşırı yüksek trafik oranı (36750.2) ile kritik seviyede DDoS riski taşımaktadır. |
| 2 | P0002 | Yüksek | Yüksek paket oranı ve UDP protokol kullanımı DoS aktivitesiyle uyumludur. [P0002-E04, P0002-E24, attack-T1498#001, attack-T1498.001#001] | Yüksek paket oranı ve UDP taşkın göstergeleri nedeniyle DoS riski barındırmaktadır. |
| 3 | P0007 | Yüksek | Modelin Mirai sınıfı için %100 olasılık vermesi ve botnet göstergeleri yüksek risk taşımaktadır. [P0007-E02, P0007-E04, cisa-mirai#002, rfc8576#011] | Mirai sınıfı için tam olasılıkla botnet ve IoT tehdidi göstergesi sunmaktadır. |
| 4 | P0004 | Orta | HTTP tabanlı trafik ve yüksek olasılıklı Web-Based sınıflandırması mevcuttur. [P0004-E04, P0004-E16, attack-T1071.001#001, owasp-dos#007] | Web tabanlı trafik ve potansiyel uygulama katmanı riski içermektedir. |
| 5 | P0003 | Orta | Yüksek RST bayrak oranları aktif tarama faaliyetiyle uyumludur. [P0003-E04, P0003-E07, P0003-E15, attack-T1595#001, attack-T1595.001#001] | Aktif tarama (Recon) ve yüksek RST bayrak oranları tespit edilmiştir. |
| 6 | P0005 | Orta | IDS modeli Spoofing sınıfını yüksek olasılıkla öngörmüştür. [P0005-E04, P0005-E09, rfc4732#019, attack-T1557.003#001] | Spoofing sınıflandırması ve ACK bayrak oranları ile şüpheli durumdadır. |
| 7 | P0001 | Düşük | IDS kaydı Benign olarak sınıflandırmıştır ve ölçülen trafik düşük oranlı görünmektedir; ancak varlık bağlamı eksiktir. [P0001-E04, P0001-E17, rfc8576#056] | Benign olarak sınıflandırılmış olup düşük risklidir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında IP adresi, zaman damgası veya oturum bilgisi bulunmadığından kayıtlar arası doğrudan bir ilişki kanıtlanamamaktadır.

## 8. Öneriler

### P0001

- Cihazın normal ağ davranışı tabanını oluşturun ve izleme mekanizmalarını devreye alın. *Koşul:* Varlık kimliği doğrulandıktan sonra uygulanmalıdır. [rfc8576#056]

### P0002

- Ağ geçidi yönlendiricilerinde ingress filtering kurallarını uygulayın. *Koşul:* Yüksek trafikli UDP akışları doğrulanırsa uygulanmalıdır. [attack-T1498#001]

### P0003

- Şüpheli IP adreslerinden gelen tarama trafiğini firewall seviyesinde engelleyin. *Koşul:* Aktif tarama faaliyeti loglar üzerinden doğrulanırsa uygulanmalıdır. [attack-T1595#001]

### P0004

- Web sunucusu isteklerini ve uygulama katmanı kaynak tüketimini izleyin. *Koşul:* Uygulama yavaşlaması veya anormal HTTP istekleri doğrulanırsa uygulanmalıdır. [owasp-dos#007]

### P0005

- Ağ geçidinde RFC 2827 ilkelerine uygun ingress filtering yapılandırmasını kontrol edin. *Koşul:* IP veya adres spoofing belirtileri doğrulanırsa uygulanmalıdır. [owasp-dos#017]

### P0006

- DDoS mitigation servislerini devreye sokun ve bant genişliği kullanımını sınırlayın. *Koşul:* Ağ bant genişliği doluluğu doğrulanırsa uygulanmalıdır. [cisa-ddos#004]

### P0007

- IoT cihazlarının varsayılan parolalarını değiştirin ve güncellemeleri denetleyin. *Koşul:* Cihaz kimlikleri doğrulandıktan sonra uygulanmalıdır. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün, sürüm ve IP adresi bilgileri mevcut değildir.
- Zaman damgası ve oturum bilgisi olmadığı için kayıtlar arası korelasyon kurulamamaktadır.
- Olasılık değerleri kalibre edilmemiş ham softmax skorlarıdır; kesinlik ölçüsü olarak alınmamalıdır.
- Özellik değerleri ham veri setinden alınmış olup birim bilgileri belirtilmemiştir.
- Saldırıların gerçekten gerçekleştiği doğrulanmamıştır; IDS tahminleri baz alınmıştır.

- **P0001:** Tahmin Benign yönünde ağırlıklı olsa da, Recon sınıfı için %27.65 oranında bir olasılık bulunmaktadır. Varlık kimliği ve zaman bilgisi eksik olduğundan normal davranış tabanı doğrulanamamaktadır.
- **P0002:** DDoS olasılığı da (%30.99) mevcuttur; saldırının tek kaynaklı mı yoksa dağıtık mı olduğu bilinmemektedir.
- **P0003:** Hedef sistem veya ağ bileşenlerinin kimliği bilinmediğinden taramanın etkisi belirsizdir.
- **P0004:** İstek içerikleri veya URL parametreleri görünmediğinden SQL enjeksiyonu veya uygulama DoS türü kesin olarak ayırt edilememektedir.
- **P0005:** Ağ adresi ve cihaz kimliği bilinmediği için spoofing türünün kaynağı doğrulanamamaktadır.
- **P0006:** DoS sınıfı ile olasılıkları yakındır (%47.77 DoS); saldırının tek mi yoksa çok kaynaklı mı olduğu kanıt eksikliğinden bilinmemektedir.
- **P0007:** Cihazın marka, model veya sürüm bilgisi bulunmadığından savunmasız yazılım bileşeni doğrulanamamaktadır.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [owasp-dos#007] OWASP Denial of Service Cheat Sheet
- [rfc4732#019] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [owasp-dos#017] OWASP Denial of Service Cheat Sheet
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#004] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
