# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda, IoT ağındaki saldırı tespit sistemi (IDS) tarafından üretilen yedi kayıt incelenmiştir. P0007 (Mirai), P0006 (DDoS) ve P0002 (DoS) kayıtları yüksek paket oranları ve botnet göstergeleri nedeniyle en yüksek risk önceliğine sahiptir. P0003 (Recon) ve P0004 (Web-Based) orta riskli tarama ve uygulama katmanı tehditleri barındırırken, P0005 (Spoofing) ve P0001 (Benign) düşük risk grubundadır. Kayıtların hiçbirinde cihaz kimliği, IP adresi, zaman damgası veya oturum bilgisi bulunmamaktadır; olasılıklar kalibre edilmemiş softmax skorlarıdır. İncelemeye öncelikle yüksek hacimli trafik gösteren P0007 ve P0006 kayıtlarından başlanmalıdır.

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

- IDS bu kaydı Benign olarak sınıflandırmıştır ve herhangi bir alarm üretilmemiştir. [P0001-E04, P0001-E06, rfc8576#056]

### P0002

- Yüksek paket oranı ve UDP protokol kullanımı DoS saldırısı ile uyumlu olabilir. [P0002-E04, P0002-E24, attack-T1498.001#001]

### P0003

- Aktif tarama ve TCP bayrak dağılımı keşif (recon) faaliyetleriyle uyumlu olabilir. [P0003-E04, P0003-E15, attack-T1595#001]

### P0004

- HTTP trafiği ve TCP özellikleri web tabanlı faaliyetlerle uyumlu olabilir. [P0004-E04, P0004-E16, attack-T1071.001#001]

### P0005

- Ölçülen trafik özellikleri spoofing sınıflandırmasını desteklemektedir. [P0005-E04, P0005-E09, rfc4732#019]

### P0006

- Yüksek hacimli UDP trafiği DDoS saldırısı ile uyumlu olabilir. [P0006-E04, P0006-E24, cisa-ddos#005]

### P0007

- Protokol tipi ve trafik hacmi Mirai botnet faaliyetiyle uyumlu olabilir. [P0007-E02, P0007-E04, cisa-mirai#002]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- syn_flag_number değeri 0.1 olarak ölçülmüştür. [P0001-E06]
- TCP trafiği 0.8 oranında görülmüştür. [P0001-E23]

### P0002

- Yüksek paket oranı 21353.7 olarak ölçülmüştür. [P0002-E04]
- UDP protokol kullanımı tam oranla (1) görülmüştür. [P0002-E24]
- Paket sayısı (Number) 100 olarak bildirilmiştir. [P0002-E38]

### P0003

- Rate değeri 390.79 olarak ölçülmüştür. [P0003-E04]
- rst_count değeri 9 olarak kaydedilmiştir. [P0003-E15]
- TCP protokol kullanımı tam oranla görülmüştür. [P0003-E23]

### P0004

- Rate değeri 384.4 olarak ölçülmüştür. [P0004-E04]
- HTTP trafiği aktif (1) olarak görülmüştür. [P0004-E16]
- TCP protokol kullanımı tam oranla (1) kaydedilmiştir. [P0004-E23]

### P0005

- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [P0005-E09]
- HTTPS trafiği aktif (1) olarak bildirilmiştir. [P0005-E17]

### P0006

- Aşırı yüksek paket oranı 36750.2 olarak ölçülmüştür. [P0006-E04]
- UDP trafiği tam oranla (1) görülmüştür. [P0006-E24]
- Paket sayısı 100 olarak kaydedilmiştir. [P0006-E38]

### P0007

- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.4 olarak bildirilmiştir. [P0007-E04]
- Tot sum değeri 58136 olarak ölçülmüştür. [P0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0007 | Yüksek | IDS bu kaydı tam olasılıkla Mirai olarak sınıflandırmıştır. Protokol tipi ve yüksek trafik toplamı Mirai botnet faaliyetleri ile uyumlu olabilir. [P0007-E02, P0007-E04, cisa-mirai#002] | Mirai botnet sınıfı için tam olasılık (1.0) içermesi ve büyük ölçekli DDoS riski barındırması nedeniyle en yüksek önceliğe sahiptir. |
| 2 | P0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır. Aşırı yüksek paket oranı ve tam UDP trafiği dağıtık servis dışı bırakma saldırısı ile uyumlu olabilir. [P0006-E04, P0006-E24, cisa-ddos#005] | Aşırı yüksek paket oranına sahip bir DDoS saldırısı olasılığını yüksek oranda barındırmaktadır. |
| 3 | P0002 | Yüksek | IDS bu kaydı DoS olarak sınıflandırmıştır. Ölçülen yüksek paket oranı ve tam UDP kullanımı doğrudan ağ tabanlı servis dışı bırakma saldırısı ile uyumlu olabilir. [P0002-E04, P0002-E24, attack-T1498.001#001] | Yüksek paket oranı ile DoS saldırısı niteliği taşımaktadır. |
| 4 | P0003 | Orta | IDS bu kaydı Recon sınıfı olarak yüksek olasılıkla etiketlemiştir. TCP bayrak dağılımı aktif tarama faaliyetleriyle uyumlu olabilir. [P0003-E04, P0003-E15, attack-T1595#001] | Yüksek olasılıklı Recon sınıfı ile ağ tarama ve keşif faaliyeti göstermektedir. |
| 5 | P0004 | Orta | IDS bu kaydı Web-Based olarak sınıflandırmıştır. Aktif HTTP trafiği ve TCP özellikleri web tabanlı saldırı vektörleri ile uyumlu olabilir. [P0004-E04, P0004-E16, attack-T1071.001#001] | Web-Based sınıfında ve HTTP trafiği barındıran potansiyel uygulama katmanı riski taşımaktadır. |
| 6 | P0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır. Ölçülen ACK bayrak ve HTTPS trafik oranları kimlik aldatma veya iletişim bozma faaliyetleriyle uyumlu olabilir. [P0005-E04, P0005-E09, rfc4732#019] | Spoofing sınıfında olup iletişim aldatma ve bütünlük riski barındırmaktadır. |
| 7 | P0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve herhangi bir alarm üretilmemiştir. Ölçülen Rate değeri 80.17 ile düşük düzeydedir. [P0001-E04, rfc8576#056] | Benign olarak sınıflandırılmış olup düşük risk seviyesindedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak adres, zaman damgası veya oturum bilgisi bulunmadığından aralarındaki ilişki doğrulanamamaktadır.

## 8. Öneriler

### P0001

- Ağ izleme araçları kullanarak normal trafik taban çizgisini doğrulayın. *Koşul:* Cihaz davranışı beklenmeyen bir duruma işaret ederse [rfc8576#056]

### P0002

- Trafik akışını ve paket oranını ağ izleme araçlarıyla doğrulayın. *Koşul:* Yüksek hacimli UDP trafiği süreklilik arz ediyorsa [rfc4732#063]
- Saldırı kaynaklı paketleri engellemek için sınır yönlendiricilerde ingress filtering uygulayın. *Koşul:* Şüpheli kaynak adresleri doğrulandığı takdirde [owasp-dos#017]

### P0003

- Ağ geçidi ve güvenlik duvarı loglarını inceleyerek tarama faaliyetinin hedef alanını doğrulayın. *Koşul:* Aktif TCP bağlantı denemeleri gözlemlendiğinde [attack-T1595#001]
- Şüpheli port taraması yapan IP adreslerini geçici olarak karantinaya alın. *Koşul:* Tarama faaliyeti kesintisiz devam ediyorsa [attack-T1595.001#001]

### P0004

- HTTP/HTTPS isteklerini ve uygulama katmanı loglarını analiz edin. *Koşul:* Web sunucusuna yönelik anormal istekler tespit edildiğinde [attack-T1071.001#001]
- Ağ tabanlı saldırı tespit sistemlerini güncel web imzalarıyla yapılandırın. *Koşul:* Uygulama katmanı tehdidi doğrulanırsa [attack-T1071.001#002]

### P0005

- TCP ve DHCP trafik bütünlüğünü kontrol ederek sahte paketleri inceleyin. *Koşul:* Devam eden iletişimde kopmalar gözlemlendiğinde [rfc4732#019]
- Ağ sınırlarında geçersiz kaynak adreslerini filtreleyin. *Koşul:* Adres sahteciliği doğrulanırsa [owasp-dos#017]

### P0006

- Akış izleme araçları ile UDP trafik hacmini ve bant genişliği tüketimini doğrulayın. *Koşul:* Hizmet kesintisi belirtileri raporlandığında [cisa-ddos#006]
- DDoS koruma servislerini ve trafik filtreleme donanımlarını devreye sokun. *Koşul:* Hacimsel saldırı teyit edildiği takdirde [owasp-dos#017]

### P0007

- Ağdaki IoT cihazlarının varsayılan parola ve zayıf yapılandırmalarını denetleyin. *Koşul:* Botnet aktivitesi şüphesi doğrulandığında [cisa-mirai#002]
- Şüpheli trafik üreten cihazların ağ bağlantısını izole edin. *Koşul:* Zararlı davranış kesinleşirse [rfc8576#056]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm ve IP adresi bilgileri bulunmamaktadır.
- Zaman damgası ve oturum bilgisi eksik olduğundan kayıtlar arası ilişki kurulamamaktadır.
- Olasılıklar kalibre edilmemiş softmax skorlarıdır, kesinlik belirtmez.
- Özellik değerleri hammadde veri seti değerleridir; birimleri kaynak dosyada belirtilmemiştir.

- **P0001:** Cihaz kimliği, ürün veya sürüm bilgisi bulunmamaktadır. Olasılıklar kalibre edilmemiş softmax skorlarıdır.
- **P0002:** Adres, zaman damgası ve oturum bilgisi bulunmamaktadır. DDoS sınıfı ile yakın olasılık içermektedir.
- **P0003:** Cihaz bağlamı ve hedef IP bilgisi eksiktir.
- **P0004:** Hedef uygulama veya sürüm bilgisi bilinmemektedir.
- **P0005:** Varlık kimliği ve zaman damgası eksiktir.
- **P0006:** DoS sınıfının olasılığı da oldukça yakındır (0.4777), ayrım için ek bağlam gereklidir.
- **P0007:** Cihaz ve sürüm bilgisi bulunmamaktadır.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [owasp-dos#017] OWASP Denial of Service Cheat Sheet
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [rfc4732#019] RFC 4732: Internet Denial-of-Service Considerations
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#006] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
