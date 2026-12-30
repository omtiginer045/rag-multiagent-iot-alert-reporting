# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A topluluğunda yedi IoT ağ kaydı incelenmiştir. IDS modelleri kayıtların bir kısmını normal olarak sınıflandırırken, A0002 ve A0006 kayıtlarında DDoS, A0007 kaydında Mirai zararlısı, A0003'te keşif faaliyeti ve A0005'te Spoofing tespiti yapmıştır. En yüksek öncelik, yüksek hacimli UDP trafiği ve Mirai sınıflandırması nedeniyle A0007'ye, ardından aşırı paket oranına sahip DDoS kayıtlarına verilmiştir. Varlık kimlikleri, adresler ve zaman damgaları mevcut değildir; olasılıklar kalibre edilmemiş softmax değerleridir ve kayıtlar arasında doğrudan ilişki kurulamamaktadır. Öncelikli olarak trafik hacimleri ve potansiyel botnet faaliyetleri doğrulanmalıdır.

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

- IDS bu kaydı yüksek bir olasılıkla Benign olarak sınıflandırmıştır. [A0001-E04, rfc8576#056]
- Düşük paket oranı ve HTTPS protokolü kullanımı normal ağ trafiği özellikleri ile uyumludur. [A0001-E04, A0001-E17, attack-T1071.001#001]

### A0002

- Yüksek paket oranı ve düşük paket boyutu özellikleri ağ tabanlı hizmet engelleme saldırılarıyla uyumludur. [A0002-E04, A0002-E34, attack-T1498.001#001]
- DDoS ve DoS sınıflarının olasılıkları birbirine oldukça yakındır. [A0002-E04, cisa-ddos#005]

### A0003

- IDS bu kaydı yüksek bir olasılıkla keşif faaliyeti olarak sınıflandırmıştır. [A0003-E06, A0003-E07, attack-T1595#001]
- SYN ve RST bayraklarının birlikte görülmesi aktif tarama kalıplarıyla uyumlu olabilir. [A0003-E13, A0003-E15, attack-T1595.002#001]

### A0004

- Model kaydı Benign olarak sınıflandırmış olsa da Spoofing ve Recon olasılıkları da mevcuttur. [A0004-E04, rfc8576#056]
- HTTPS trafiği ve standart bayrak kombinasyonları meşru trafikle uyumlu olabilir. [A0004-E17, A0004-E09, attack-T1071.001#001]

### A0005

- IDS bu kaydı yüksek bir olasılıkla Spoofing olarak sınıflandırmıştır. [A0005-E02, A0005-E24, attack-T1557#001]
- UDP protokolü ve ARP/IPv özelliklerindeki dağılım ağ katmanında aldatma teknikleriyle uyumlu olabilir. [A0005-E26, A0005-E29, attack-T1557.003#001]

### A0006

- Yoğun SYN bayrakları ve yüksek SYN paket sayısı, TCP SYN flood türünde bir saldırıyla uyumludur. [A0006-E06, A0006-E13, rfc4987#002]
- DDoS and DoS sınıfları arasında olasılık dağılımı yakın seyretmektedir. [A0006-E04, cisa-ddos#013]

### A0007

- IDS bu kaydı Mirai olarak sınıflandırmıştır. [A0007-E02, A0007-E24, cisa-mirai#002]
- Yüksek hacimli UDP trafiği özellikleri, IoT botnetleri tarafından gerçekleştirilen saldırı kalıplarıyla uyumlu olabilir. [A0007-E04, A0007-E31, attack-T1498.001#001]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak tespit edilmiştir. [A0001-E09]
- HTTPS protokolü etkindir (1). [A0001-E17]
- Paket sayısı 10'dur. [A0001-E38]

### A0002

- Rate değeri 1.42e+05 olarak çok yüksek ölçülmüştür. [A0002-E04]
- Ortalama paket boyutu 60'tır. [A0002-E34]
- Paket sayısı 100'dür. [A0002-E38]
- Paketler arası varış süresi 7.04e-06 saniyedir. [A0002-E37]

### A0003

- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_flag_number değeri 0.6'dır. [A0003-E07]
- syn_count değeri 4'tür. [A0003-E13]
- rst_count değeri 6'dır. [A0003-E15]

### A0004

- Rate değeri 2.04e+04 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1'dir. [A0004-E09]
- HTTPS protokolü etkindir (1). [A0004-E17]
- Paket sayısı 10'dur. [A0004-E38]

### A0005

- Protocol Type değeri 17 (UDP) olarak ölçülmüştür. [A0005-E02]
- UDP özelliği 0.8 oranında görülmektedir. [A0005-E24]
- IPv özelliği 0.9'dur. [A0005-E29]
- ARP özelliği 0.1 olarak bildirilmiştir. [A0005-E26]

### A0006

- Rate değeri 1.40e+04 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99'dur. [A0006-E06]
- syn_count değeri 99 olarak yüksektir. [A0006-E13]
- HTTP özelliği 0.99'dur. [A0006-E16]

### A0007

- Protocol Type 17 (UDP) olarak ölçülmüştür. [A0007-E02]
- Rate değeri 6349 olarak ölçülmüştür. [A0007-E04]
- UDP protokolü tam olarak kullanılmaktadır (1). [A0007-E24]
- Tot sum değeri 55400'dür. [A0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır. Yüksek hacimli UDP trafiği özellikleri botnet kaynaklı saldırı kalıplarıyla uyumludur. [A0007-E02, A0007-E04, A0007-E24, cisa-mirai#002, attack-T1498.001#001] | Mirai zararlısı tespiti ve yüksek hacimli UDP trafiği nedeniyle en yüksek kritik önceliğe sahiptir. |
| 2 | A0002 | Yüksek | Çok yüksek paket oranı ve küçük paket boyutu nedeniyle IDS bu kaydı DDoS olarak sınıflandırmıştır. Bu durum hizmet kesintisine yol açabilir. [A0002-E04, A0002-E34, attack-T1498.001#001, cisa-ddos#005] | Çok yüksek paket oranı ile DDoS sınıflandırmasına sahip olup hizmet kesintisi riski taşır. |
| 3 | A0006 | Yüksek | Yoğun SYN bayrakları ve yüksek SYN paket sayısı nedeniyle IDS bu kaydı DDoS olarak sınıflandırmıştır. Bu durum TCP SYN flood saldırısı ile uyumludur. [A0006-E04, A0006-E06, A0006-E13, rfc4987#002, cisa-ddos#013] | Yoğun SYN paketleri ile TCP SYN flood / DDoS belirtisi göstermektedir. |
| 4 | A0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır. UDP protokolü ve ARP/IPv özelliklerindeki dağılım ağ katmanında aldatma teknikleriyle uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, attack-T1557#001, attack-T1557.003#001] | Spoofing sınıflandırması ve ağ katmanı aldatma riski barındırmaktadır. |
| 5 | A0003 | Orta | IDS bu kaydı yüksek bir olasılıkla keşif faaliyeti olarak sınıflandırmıştır. SYN ve RST bayraklarının birlikte görülmesi aktif tarama kalıplarıyla uyumludur. [A0003-E06, A0003-E07, A0003-E13, attack-T1595#001, attack-T1595.002#001] | Yüksek olasılıklı keşif faaliyeti tarama riski oluşturur. |
| 6 | A0004 | Düşük | Model bu kaydı Benign olarak sınıflandırmış olsa da alternatif sınıf olasılıkları mevcuttur. Trafik özellikleri standart HTTPS akışıyla uyumludur. [A0004-E04, A0004-E17, rfc8576#056, attack-T1071.001#001] | Benign sınıflandırılmış ancak alternatif sınıf olasılıkları içeren düşük riskli bir gözlemdir. |
| 7 | A0001 | Düşük | IDS bu kaydı yüksek bir olasılıkla Benign olarak sınıflandırmıştır. Rate değeri ve HTTPS protokolü normal ağ trafiği özellikleri ile uyumludur. [A0001-E04, A0001-E17, rfc8576#056, attack-T1071.001#001] | Benign olarak sınıflandırılmış, normal trafik özellikleri gösteren düşük riskli kayıttır. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında adres, zaman damgası veya oturum bilgisi bulunmadığından ve her kayıt bağımsız özellikler içerdiğinden olaylar arasındaki ilişki bilinmemektedir.

## 8. Öneriler

### A0001

- Normal ağ trafiği temel çizgisini gözlemleyin ve MUD dosyası yapılandırmasını doğrulayın. *Koşul:* Cihaz kimliği doğrulandıktan sonra uygulanır. [rfc8576#056]
- HTTPS trafiğini izleyin ve olağandışı dış bağlantıları kısıtlayın. *Koşul:* Gerekirse ağ düzeyinde uygulanır. [attack-T1071.001#002]

### A0002

- Ağ izleme araçlarını kullanarak trafik hacmini ve olası bant genişliği doygunluğunu doğrulayın. *Koşul:* Anomali gözlemlendiğinde uygulanır. [cisa-ddos#013]
- Şüpheli kaynak IP adresleri için ağ düzeyinde filtreleme uygulayın. *Koşul:* Saldırı kaynağı kesin olarak doğrulandıktan sonra uygulanır. [attack-T1498#001]

### A0003

- Ağ günlüklerini inceleyerek aktif tarama ve port taraması girişimlerini doğrulayın. *Koşul:* Tarama faaliyeti şüphesi olduğunda uygulanır. [attack-T1595#001]
- Gereksiz portları kapatın ve güvenlik duvarı kurallarını sıkılaştırın. *Koşul:* Hedef sistemler belirlendikten sonra uygulanır. [attack-T1595.002#001]

### A0004

- Ağ izleme çerçevesi kullanarak anormal akışları kontrol edin. *Koşul:* Trafik analizi sırasında uygulanır. [rfc4732#063]
- Çıkış web trafiğini kısıtlayın ve izleyin. *Koşul:* Kritik sunucularda uygulanır. [attack-T1071.001#002]

### A0005

- DHCP ve ARP yapılandırmalarını kontrol ederek olası sahte sunucuları doğrulayın. *Koşul:* Aldatma şüphesi olduğunda uygulanır. [attack-T1557.003#001]
- Ağ erişim denetimlerini ve şifrelenmiş protokol kullanımını artırın. *Koşul:* AiTM riski doğrulandığında uygulanır. [attack-T1557#001]

### A0006

- Sunucu kaynak kullanımını ve SYN kuyruğu durumunu izleyerek saldırı belirtilerini doğrulayın. *Koşul:* Yüksek trafik anında uygulanır. [cisa-ddos#013]
- SYN çerezleri veya uygun TCP azaltma tekniklerini uygulayın. *Koşul:* SYN flood saldırısı doğrulandıktan sonra uygulanır. [rfc4987#002]

### A0007

- Cihazlarda zayıf veya varsayılan parolaların kullanılıp kullanılmadığını denetleyin. *Koşul:* IoT cihaz kimlikleri doğrulandıktan sonra uygulanır. [cisa-mirai#002]
- Şüpheli UDP trafik akışlarını engelleyin ve botnet iletişimini sınırlandırın. *Koşul:* Mirai enfeksiyonu doğrulandığında uygulanır. [attack-T1498.001#001]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün, sürüm ve adres bilgileri mevcut değildir.
- Kayıtlarda zaman damgası veya oturum bilgisi bulunmadığından olaylar arası korelasyon kurulamamaktadır.
- Model olasılıkları kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü olarak değerlendirilmemelidir.
- Özellik değerleri ham veri setinden alınmış olup birimler kaynak dosyada belirtilmemiştir.
- IDS tahminleri doğrulanmamış çevrimdışı gözlemler veya uyarılar niteliğindedir.

- **A0001:** Varlık kimliği, ürün, sürüm ve adres bilgileri eksiktir; olasılıklar kalibre edilmemiş softmax değerleridir ve bu kayıt bir çevrimdışı gözlemdir.
- **A0002:** DDoS ve DoS sınıfları arasında yüksek yakınlık bulunduğundan kesin ayrım için ek trafik bağlamı gereklidir; varlık kimliği bilinmemektedir.
- **A0003:** Hedef varlık ve adres bilgileri bulunmamaktadır; tarama faaliyetinin türünü netleştirmek için ek ağ günlükleri gereklidir.
- **A0004:** Benign sınıfı olasılığı zayıftır ve alternatif sınıflarla karışıklık bulunmaktadır; varlık kimliği bilinmemektedir.
- **A0005:** Cihaz ve adres bilgileri eksiktir; UDP tabanlı faaliyetin kaynağını doğrulamak için ağ topolojisi gereklidir.
- **A0006:** DDoS ile DoS arasında sınıf belirsizliği mevcuttur; saldırının dağıtık niteliğini doğrulamak için kaynak bilgisi gereklidir.
- **A0007:** Cihaz ve ürün kimliği bilinmemektedir; Mirai bulaşmasını kesinleştirmek için cihaz yapılandırmaları incelenmelidir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
