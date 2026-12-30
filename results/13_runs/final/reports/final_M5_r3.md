# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda, BATCH-A grubuna ait yedi IDS kaydı incelenmiştir. A0002, A0006 ve A0007 kayıtları DDoS, DoS ve Mirai botnet faaliyetleriyle uyumlu yüksek oranlı trafik göstergeleri sunarken; A0003 keşif (Recon), A0005 ise sahtecilik (Spoofing) şüphesi taşımaktadır. A0001 ve A0004 ise Benign olarak sınıflandırılmış olup normal trafik profiline işaret edebilir. Öncelikli olarak yüksek Rate ve SYN değerine sahip A0002 ve A0006 kayıtlarının ağ yoğunluğu incelenmelidir. Varlık kimliği, IP adresi, zaman damgası ve protokol sürüm bilgileri bulunmadığından olaylar kesinleştirilememekte ve varlık bazlı ilişkilendirme yapılamamaktadır.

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

- Rate değerinin 432.7 seviyesinde olması, yoğun olmayan normal web trafiği profiliyle uyumlu olabilir. [A0001-E04, rfc8576#056, attack-T1071.001#001]
- HTTPS ve TCP protokollerinin etkin olması, standart şifreli web oturumları sergileyen normal trafik niteliğini desteklemektedir. [A0001-E17, A0001-E23, attack-T1071.001#001]

### A0002

- Rate değerinin oldukça yüksek olması, hedef sistem kaynaklarını zorlayabilecek yoğun bir trafik akışına işaret edebilir. [A0002-E04, cisa-ddos#005, attack-T1498.001#001]
- Standart sapma değerinin 0 olması, paket özelliklerinin tamamen tekdüze ve otomatize taarruz kalıplarıyla uyumlu olabileceğini gösterir. [A0002-E35, attack-T1498.001#001]

### A0003

- SYN, RST ve ACK bayrak oranlarının dağılım göstermesi, aktif tarama ve keşif faaliyetlerinin karakteristik adımlarıyla uyumlu olabilir. [A0003-E06, A0003-E07, A0003-E09, attack-T1595#001]
- Rate değerinin 419.1 gibi düşük bir seviyede kalması, yavaş ve hedefli bir keşif taramasına işaret edebilir. [A0003-E04, attack-T1595.001#001]

### A0004

- Rate değerinin 20410 seviyesinde ölçülmesi, orta düzeyde bir trafik yoğunluğuna işaret etmekte olup IDS tarafından kısmen Benign olarak değerlendirilmiştir. [A0004-E04, rfc4732#063]
- Spoofing ve Recon sınıflarına ait olasılık payları, trafiğin normal dışı özellikler barındırabileceğini ancak sınıflandırma belirsizliğinin yüksek olduğunu göstermektedir. [A0004-E04, attack-T1071.001#001]

### A0005

- Protokol türünün 17 (UDP) olması ve UDP oranının yüksek öznitelik göstermesi, ağ katmanında sahtecilik ve manipülasyon şüphelerini destekleyebilir. [A0005-E02, A0005-E24, attack-T1557#001]
- ARP özelliğinin 0.1 değerinde görünmesi, yerel ağda adres sahteciliği faaliyetlerinin olabileceğine dair zayıf bir kanıt sunmaktadır. [A0005-E26, attack-T1557.003#001]

### A0006

- SYN bayrak sayısının 99 ve oranının 0.99 olması, TCP SYN taarruzlarıyla uyumlu olabilecek yoğun bağlantı isteği dalgalanmalarına işaret etmektedir. [A0006-E06, A0006-E13, rfc4987#002]
- HTTP özelliğinin 0.99 olması, web servislerini hedef alan uygulama katmanı servis tüketim taarruzları ile örtüşebilir. [A0006-E16, attack-T1499.002#001]

### A0007

- UDP protokolünün aktif olması ve paket boyutunun 554 bayt seviyesinde kalması, Mirai zararlısının UDP tabanlı taarruz kalıplarıyla uyumludur. [A0007-E02, A0007-E24, A0007-E33, cisa-mirai#002]
- Rate değerinin 6349 olarak ölçülmesi, botnet ağlarından yayılan yüksek hacimli trafik akışını destekleyebilir. [A0007-E04, cisa-mirai#002]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- HTTPS protokol alanı 1 değerini almıştır. [A0001-E17]
- TCP protokolü aktiftir (1). [A0001-E23]
- Time_To_Live değeri 162.4 seviyesindedir. [A0001-E03]

### A0002

- Rate değeri 142000 seviyesinde ölçülmüştür. [A0002-E04]
- Std değeri 0 olarak kaydedilmiştir. [A0002-E35]
- Max paket boyutu 60'tır. [A0002-E33]
- Number değeri 100 olarak belirtilmiştir. [A0002-E38]

### A0003

- syn_flag_number değeri 0.4'tür. [A0003-E06]
- rst_flag_number değeri 0.6'dır. [A0003-E07]
- ack_flag_number değeri 0.6'dır. [A0003-E09]
- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]

### A0004

- Rate değeri 20410 olarak ölçülmüştür. [A0004-E04]
- Time_To_Live değeri 244'tür. [A0004-E03]
- HTTPS protokol alanı 1 değerindedir. [A0004-E17]
- AVG paket boyutu 83.1'dir. [A0004-E34]

### A0005

- Protocol Type değeri 17'dir. [A0005-E02]
- UDP protokol oranı 0.8 olarak ölçülmüştür. [A0005-E24]
- ARP özelliği 0.1 değerindedir. [A0005-E26]
- Rate değeri 287.1'dir. [A0005-E04]

### A0006

- Rate değeri 14020 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number oranı 0.99'dur. [A0006-E06]
- syn_count değeri 99'dur. [A0006-E13]
- HTTP protokol özelliği 0.99'dur. [A0006-E16]

### A0007

- Protocol Type değeri 17'dir. [A0007-E02]
- UDP protokolü tam olarak aktiftir (1). [A0007-E24]
- Max paket boyutu 554'tür. [A0007-E33]
- Rate değeri 6349 olarak ölçülmüştür. [A0007-E04]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır ve Rate değerinin 142000 ile standart sapmanın 0 olması yoğun trafik akışıyla uyumlu olabilir. Varlık ve adres bilgisi eksiktir. [A0002-E04, A0002-E35, cisa-ddos#005, attack-T1498.001#001] | Çok yüksek Rate değeri (142000) ve tekdüze paket özellikleriyle kritik düzeyde DDoS şüphesi barındırmaktadır. |
| 2 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır ve SYN bayrak sayısı ile HTTP oranının yüksek olması servis tüketim taarruzlarıyla uyumlu olabilir. Varlık bilgisi eksiktir. [A0006-E04, A0006-E13, rfc4987#002, attack-T1499.002#001] | Yüksek SYN ve HTTP oranlarıyla birlikte yoğun trafik gösteren bir DDoS veya servis tüketim taarruzu potansiyeli taşımaktadır. |
| 3 | A0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır ve UDP protokolünün aktif olması ile yüksek Rate değeri botnet taarruz kalıplarıyla uyumlu olabilir. Cihaz ürünü ve sürümü bilinmemektedir. [A0007-E02, A0007-E04, cisa-mirai#002, rfc8576#011] | Mirai botnet sınıfı için tam olasılıkla (1.0) işaretlenmiş olup UDP tabanlı yüksek hacimli taarruz belirtisi göstermektedir. |
| 4 | A0005 | Yüksek | IDS bu kaydı Spoofing olarak sınıflandırmıştır ve UDP protokol oranının yüksek olması sahtecilik ve manipülasyon şüpheleriyle uyumlu olabilir. Varlık ve adres bilgisi eksiktir. [A0005-E02, A0005-E24, attack-T1557#001, attack-T1557.003#001] | Yüksek olasılıkla Spoofing sınıfına ait olan, ağ katmanında sahtecilik ve manipülasyon riski barındıran bir kayıttır. |
| 5 | A0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır ve bayrak dağılımı aktif tarama faaliyetleriyle uyumlu olabilir. Varlık kimliği ve konumu bilinmemektedir. [A0003-E04, A0003-E06, attack-T1595#001, attack-T1595.001#001] | Recon sınıfında yüksek olasılıkla tespit edilen, aktif tarama ve keşif faaliyetleriyle uyumlu olabilecek bir kayıttır. |
| 6 | A0004 | Orta | IDS bu kaydı Benign olarak sınıflandırmış olsa da, Spoofing ve Recon olasılıkları ile 20410 seviyesindeki Rate değeri anormal trafik barındırabileceğini gösterebilir. Varlık bilgisi yoktur. [A0004-E04, rfc4732#063, attack-T1071.001#001] | Benign sınıfında düşük eşikte kalmış, Spoofing ve Recon olasılıkları ile orta düzeyde trafik yoğunluğu içeren belirsiz bir kayıttır. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve Rate değerinin 432.7 olması normal web trafiği profiliyle uyumlu olabilir. Varlık bilgisi bilinmediğinden gerçek etki belirsizdir. [A0001-E04, A0001-E17, rfc8576#056, attack-T1071.001#001] | Yüksek Benign olasılığına sahip, normal trafik profiliyle uyumlu olabilecek düşük riskli bir gözlemdir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında zaman damgası, IP adresi veya oturum bilgisi bulunmamakta olup, aynı batch içinde yer almaları veya benzer tahminler üretmeleri tek başına aralarında doğrulanmış bir ilişki olduğunu göstermez.

## 8. Öneriler

### A0001

- Ağ izleme çerçevesi üzerinden trafik akışını gözlemleyin. *Koşul:* Ağ izleme sistemleri devrede olduğunda. [rfc8576#056]

### A0002

- Ağ trafiği yoğunluğunu ve kaynak kullanım metriklerini doğrulayın. *Koşul:* Şüpheli trafik artışı gözlendiğinde. [cisa-ddos#013]
- Sınır yönlendiricilerde kaynak tabanlı ve hıza duyarlı filtreleme uygulayın. *Koşul:* Yoğun trafik ve hizmet kesintisi doğrulandığında. [cisa-ddos#005]

### A0003

- Ağ günlüklerinde aktif tarama ve keşif izlerini inceleyin. *Koşul:* Şüpheli bağlantı girişimleri tespit edildiğinde. [attack-T1595#001]
- Güvenlik duvarı kurallarını ve dışarıya açık portları gözden geçirin. *Koşul:* Tarama faaliyeti doğrulandığında. [attack-T1595.002#001]

### A0004

- Trafik özelliklerini ve protokol davranışlarını doğrulayın. *Koşul:* Anormal trafik dalgalanmaları gözlendiğinde. [rfc4732#063]
- Ağ izleme araçları ile akış anomalilerini inceleyin. *Koşul:* Cihaz kimliği doğrulandığında. [rfc8576#056]

### A0005

- DHCP ve ağ katmanı sahtecilik göstergelerini doğrulayın. *Koşul:* Yetkisiz IP veya DHCP etkinlikleri şüphesi olduğunda. [attack-T1557.003#001]
- Kritik servislerde ARP ve DNS güvenliğini sıkılaştırın. *Koşul:* Sahtecilik faaliyeti doğrulandığında. [attack-T1557#001]

### A0006

- Web sunucu kaynak kullanımını ve SYN istek oranlarını doğrulayın. *Koşul:* Sunucu yavaşlaması veya yanıt vermeme durumu olduğunda. [cisa-ddos#013]
- SYN cookies ve rate-limiting önlemlerini aktif hale getirin. *Koşul:* DDoS veya servis tüketim taarruzu doğrulandığında. [rfc4987#002]

### A0007

- IoT cihazlarında varsayılan parolaları ve yazılım sürümlerini doğrulayın. *Koşul:* Cihaz envanteri çıkarıldığında. [cisa-mirai#002]
- Şüpheli dış UDP trafiğini engelleyin ve etkilenen cihazları izole edin. *Koşul:* Botnet bulaşması doğrulandığında. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün, sürüm ve IP adresi bilgileri eksiktir, bu nedenle gözlemlerin hangi varlıklara ait olduğu bilinmemektedir.
- Zaman damgası ve oturum bilgisi bulunmadığından kayıtlar arasında zamansal veya nedensel bir ilişki kurulamamaktadır.
- IDS olasılıkları kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü olarak değerlendirilmemelidir.
- Özellik değerleri ham veri setinden alınmış olup birim bilgileri kaynak dosyada belirtilmemiştir.

- **A0001:** Model yüksek olasılıkla Benign sınıfını öngörmüş olsa da, varlık kimliği, adres ve zaman damgası gibi bağlam bilgilerinin olmaması durumun kesin olarak doğrulanmasını engellemektedir; ayrıca Recon ve Spoofing sınıflarına ait düşük olasılıklar mevcuttur.
- **A0002:** DoS ve DDoS sınıfları arasında birbirine yakın olasılık oranları bulunmakta olup, saldırının dağıtık niteliğini kesinleştirmek için ağ konum bilgisi eksiktir.
- **A0003:** Model yüksek olasılıkla Recon sınıfını öngörmüş olsa da, taranan hedef varlığın kimliği ve ağ konumu bilinmediğinden taramanın kapsamı ve amacı doğrulanamamaktadır.
- **A0004:** Benign olasılığı zayıf bir eşikte kalmış olup Spoofing ve Recon sınıfları arasında rekabet eden olasılıklar nedeniyle kesin bir yargıya varılamamaktadır.
- **A0005:** Alternatif olasılıklar düşük kalmış olsa da, cihaz kimliği ve adres bağlamının yokluğunda spoofing eyleminin kaynağı doğrulanamamaktadır.
- **A0006:** DoS sınıfı da önemli bir olasılığa sahip olup, saldırının tek bir kaynaktan mı yoksa dağıtık botnet üzerinden mi gerçekleştirildiği IP bilgisi olmadan kesinleştirilemez.
- **A0007:** Model olasılığı tam 1.0 olarak hesaplasa da, etkilenen cihazın ürün, sürüm ve IP adresi bilgileri eksiktir; bu nedenle enfekte olan varlığın fiziksel kimliği doğrulanamamaktadır.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
