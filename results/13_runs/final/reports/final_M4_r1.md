# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda, BATCH-A grubuna ait yedi IoT ağ kaydı incelenmiştir. IDS analizine göre A0002, A0006 ve A0007 kayıtları sırasıyla DDoS, DDoS ve Mirai sınıflarında yüksek riskli trafik taşkınları göstermektedir. A0003 keşif (Recon) ve A0005 aldatmaca (Spoofing) şüphesiyle orta risk seviyesindedir. A0001 ve A0004 kayıtları ise Benign (normal) sınıfındadır. Cihaz kimliği, zaman damgası ve adres bilgileri bulunmadığından olaylar arasındaki ilişkiler bilinmemektedir. Öncelikli olarak yüksek hacimli taşkın oluşturan A0002, A0006 ve A0007 kayıtlarının incelenmesi ve ağ trafik kaynaklarının doğrulanması önerilir.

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

- Rate değerinin 432.7 olması yoğun olmayan normal trafik özellikleri ile uyumludur. [A0001-E04, rfc4732#063]
- HTTPS ve ACK bayrağının etkin olması standart web iletişimiyle uyumlu olup Benign sınıfını destekler. [A0001-E09, A0001-E17, attack-T1071.001#001]

### A0002

- Rate değerinin 142000 seviyesinde çok yüksek olması doğrudan ağ trafiği taşkını ile uyumludur. [A0002-E04, attack-T1498.001#001]
- Paket sayısının ve ortalama boyutun bu seviyede olması yoğun istek akışını gösterir ve DDoS tahminini destekler. [A0002-E34, A0002-E38, cisa-ddos#005]

### A0003

- SYN ve RST sayaçlarının sırasıyla 4 ve 6 olması aktif tarama faaliyetleriyle uyumludur. [A0003-E13, A0003-E15, attack-T1595#001]
- Rate değerinin 419.1 seviyesinde kalması keşif taramalarının düşük hız karakteristikleriyle uyuşmaktadır. [A0003-E04, attack-T1595.001#001]

### A0004

- HTTPS trafiğinin aktif olması ve TTL değerinin 244 olması standart ağ iletişimi ile uyumludur. [A0004-E03, A0004-E17, attack-T1071.001#001]
- Rate değerinin 20400 olması Benign sınıfını desteklemekle birlikte alternatif sınıfların olasılıklarını artırmaktadır. [A0004-E04, rfc4732#063]

### A0005

- Protokol tipinin 17 (UDP) olması ve UDP özelliğinin yüksek değer alması protokol tabanlı sapmaları destekler. [A0005-E02, A0005-E24, attack-T1557#001]
- ARP özelliğinin 0.1 değerinde görünmesi olası bir adres aldatmaca faaliyeti ile uyumludur. [A0005-E26, attack-T1557.003#001]

### A0006

- SYN sayısının 99 ve Rate değerinin 14000 olması yoğun TCP SYN taşkını göstergesidir. [A0006-E04, A0006-E13, rfc4987#002]
- HTTP özelliğinin 0.99 olması web servislerine yönelik hizmet engelleme saldırısı ile uyumludur. [A0006-E16, attack-T1499.002#001]

### A0007

- Protokolün UDP olması ve ortalama paket boyutunun 554 bayt olması Mirai botnet trafiği ile uyumludur. [A0007-E24, A0007-E34, cisa-mirai#002]
- Rate değerinin 6349 ve toplam boyutun 55400 olması yüksek hacimli UDP taşkın faaliyetini destekler. [A0007-E04, A0007-E31, attack-T1498.001#001]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak belirlenmiştir. [A0001-E09]
- HTTPS protokolü aktiftir. [A0001-E17]

### A0002

- Rate değeri 142000 olarak ölçülmüştür. [A0002-E04]
- AVG paket boyutu 60 olarak kaydedilmiştir. [A0002-E34]
- Number değeri 100 olarak belirtilmiştir. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_count değeri 4 olarak kaydedilmiştir. [A0003-E13]
- rst_count değeri 6 olarak ölçülmüştür. [A0003-E15]

### A0004

- Time_To_Live değeri 244 seviyesindedir. [A0004-E03]
- Rate değeri 20400 olarak ölçülmüştür. [A0004-E04]
- HTTPS protokolü aktiftir. [A0004-E17]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- Rate değeri 287.1 olarak kaydedilmiştir. [A0005-E04]
- UDP özelliği 0.8 değerindedir. [A0005-E24]
- ARP özelliği 0.1 değerindedir. [A0005-E26]

### A0006

- Time_To_Live değeri 64 seviyesindedir. [A0006-E03]
- Rate değeri 14000 olarak ölçülmüştür. [A0006-E04]
- syn_count değeri 99 olarak kaydedilmiştir. [A0006-E13]
- HTTP özelliği 0.99 değerindedir. [A0006-E16]

### A0007

- Rate değeri 6349 olarak ölçülmüştür. [A0007-E04]
- UDP özelliği 1 değerindedir. [A0007-E24]
- Tot sum değeri 55400 olarak ölçülmüştür. [A0007-E31]
- AVG paket boyutu 554 olarak kaydedilmiştir. [A0007-E34]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; 142000 seviyesindeki aşırı yüksek Rate değeri yoğun ağ taşkını ile uyumludur. [A0002-E04, A0002-E34, A0002-E38, cisa-ddos#005, attack-T1498.001#001] | 142000 seviyesindeki aşırı yüksek paket hacmi ile doğrudan DDoS taşkın belirtisi göstermesi nedeniyle en yüksek önceliğe sahiptir. |
| 2 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; 99 SYN sayısı ve HTTP özelliği yoğun TCP SYN taşkını ile uyumludur. [A0006-E04, A0006-E13, A0006-E16, rfc4987#002, attack-T1499.002#001] | Yoğun SYN sayımı ve TCP SYN taşkını özellikleri taşıması nedeniyle yüksek riskli önceliktedir. |
| 3 | A0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır; yüksek UDP oranı ve paket boyutu Mirai botnet UDP taşkın faaliyeti ile uyumludur. [A0007-E04, A0007-E24, A0007-E31, A0007-E34, cisa-mirai#002, attack-T1498.001#001] | Mirai botnet kaynaklı yüksek hacimli UDP taşkın faaliyeti ile uyumlu olduğundan yüksek önceliklidir. |
| 4 | A0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır; SYN ve RST sayaçları ile düşük hız karakteristiği aktif tarama faaliyetleriyle uyumludur. [A0003-E04, A0003-E13, A0003-E15, attack-T1595#001, attack-T1595.001#001] | Aktif tarama ve keşif faaliyetleri barındırdığı için orta seviye önceliktedir. |
| 5 | A0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır; UDP protokolü ve ARP özelliği aldatmaca veya aradaki adam faaliyetleriyle uyumlu olabilir. [A0005-E02, A0005-E04, A0005-E24, A0005-E26, attack-T1557#001, attack-T1557.003#001] | Spoofing ve aradaki adam potansiyeli taşıdığı için orta seviye önceliktedir. |
| 6 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; ölçülen Rate değeri 432.7 ve HTTPS trafiği normal web iletişimi ile uyumludur. [A0001-E04, A0001-E09, A0001-E17, rfc4732#063, attack-T1071.001#001] | Benign sınıfında ve düşük oranlı normal trafik özellikleri gösterdiği için düşük önceliktedir. |
| 7 | A0004 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; HTTPS trafiği ve TTL değeri standart ağ iletişimi ile uyumludur. [A0004-E03, A0004-E04, A0004-E17, rfc4732#063, attack-T1071.001#001] | Benign sınıfında tahmin edilen ve standart web trafiği özelliklerine sahip olduğu için en düşük önceliktedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında zaman damgası, oturum veya adres bilgisi bulunmadığından ve kanıtlar bağımsız ağ olaylarını yansıttığından olaylar arası ilişki bilinmemektedir.

## 8. Öneriler

### A0001

- Ağ izleme araçları kullanarak normal trafik taban çizgisini ve akışlarını doğrulayın. *Koşul:* Normal trafik davranışı izlenirken uygulanır. [rfc4732#063]
- Dış web trafiğini izleyin ve kısıtlayın. *Koşul:* Beklenmeyen dış bağlantılar veya anormallikler tespit edilirse uygulanır. [attack-T1071.001#002]

### A0002

- Trafik hacmini ve kaynak IP çeşitliliğini inceleyerek DDoS saldırısının varlığını doğrulayın. *Koşul:* Ağ tıkanıklığı veya servis yavaşlaması gözlendiğinde öncelikle doğrulanmalıdır. [cisa-ddos#013]
- Doğrudan ağ taşkınlarına karşı kaynak adres filtrelemesi ve hız sınırlaması uygulayın. *Koşul:* DDoS atağı kesinleştiğinde uygulanır. [attack-T1498#001]

### A0003

- Ağ günlüklerini inceleyerek tarama faaliyetlerinin hedef aldığı portları ve IP bloklarını doğrulayın. *Koşul:* Keşif taraması şüphesi bulunduğunda uygulanır. [attack-T1595.001#001]
- Yetkisiz port taramalarını engellemek için güvenlik duvarı kurallarını sıkılaştırın. *Koşul:* Tarama faaliyeti doğrulandığında uygulanır. [attack-T1595.002#001]

### A0004

- Ağ izleme çerçevesi kullanarak HTTPS trafiğinin normal akışını doğrulayın. *Koşul:* Trafik anormallikleri gözlemlendiğinde uygulanır. [rfc4732#063]
- Kritik sunuculardan giden web trafiğini izleyin ve kısıtlayın. *Koşul:* Beklenmeyen dış iletişimler tespit edilirse uygulanır. [attack-T1071.001#002]

### A0005

- Ağdaki DHCP ve ARP trafik kayıtlarını inceleyerek sahte sunucu veya aldatmaca girişimlerini doğrulayın. *Koşul:* Ağ yönlendirme sapmaları tespit edildiğinde uygulanır. [attack-T1557.003#001]
- Güvenli protokoller kullanarak kimlik doğrulama mekanizmalarını güçlendirin. *Koşul:* Aldatma faaliyeti doğrulandığında uygulanır. [attack-T1557#001]

### A0006

- SYN sayaçlarını ve web sunucu kaynak kullanımını kontrol ederek SYN taşkını saldırısını doğrulayın. *Koşul:* Web servislerinde yavaşlama veya erişimsizlik yaşandığında uygulanır. [cisa-ddos#013]
- SYN cookies mekanizmasını etkinleştirin ve şüpheli kaynak IP adreslerini engelleyin. *Koşul:* SYN taşkını kesinleştiğinde uygulanır. [rfc4987#002]

### A0007

- IoT cihazlarının varsayılan parolalarını ve yapılandırmalarını kontrol ederek olası Mirai bulaşmasını doğrulayın. *Koşul:* Ağda anormal UDP trafiği gözlendiğinde uygulanır. [cisa-mirai#002]
- Varsayılan kimlik bilgilerini değiştirin ve şüpheli UDP trafik çıkışlarını engelleyin. *Koşul:* Mirai enfeksiyonu veya botnet faaliyeti doğrulandığında uygulanır. [rfc8576#011]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm, IP adresi ve zaman damgası bilgileri mevcut değildir.
- Olasılık değerleri kalibre edilmemiş ham softmax skorlarıdır ve kesinlik ölçüsü değildir.
- Özellik değerleri ham veri seti değerleridir ve kaynak dosyada birimleri belirtilmemiştir.
- Kayıtlar arasında oturum veya zaman bağıntısı bulunmadığından olaylar arası korelasyon sınırlıdır.

- **A0001:** Cihaz kimliği, zaman damgası ve adres bilgisi bulunmamaktadır; olasılıklar kalibre edilmemiş softmax değerleridir.
- **A0002:** DoS ve DDoS sınıfları arasında yakın olasılıklar bulunmakta olup belirsizlik yüksektir; saldırının dağıtık yapısını doğrulamak için kaynak IP çeşitliliği gereklidir.
- **A0003:** Model Recon sınıfına çok yüksek güven vermiştir, ancak hedef varlık kimliği bilinmediği için taramanın kapsamı ve amacı belirsizdir.
- **A0004:** Benign tahmini dar bir marjla öndedir; Spoofing ve Recon sınıfları yüksek olasılıklara sahip olup model kararsızlığı göstermektedir.
- **A0005:** Model Spoofing lehine yüksek olasılık vermiştir, ancak ağ adresi ve cihaz bilgisi eksik olduğu için aldatmacanın türü doğrulanamamaktadır.
- **A0006:** DDoS and DoS sınıfları arasında yakınlaşma vardır; saldırının dağıtık nitelikte olduğunu kesinleştirmek için kaynak IP çeşitliliği bilinmelidir.
- **A0007:** Model Mirai için tam olasılık vermiştir, ancak etkilenen cihazın kimliği, ürün bilgisi ve varsayılan parola durumu bilinmemektedir.

## 10. Kaynaklar

- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
