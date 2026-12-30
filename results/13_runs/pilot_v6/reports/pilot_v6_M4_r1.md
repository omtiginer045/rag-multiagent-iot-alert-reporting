# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu rapor, IDS tarafından üretilen yedi kayıtlık BATCH-P veri setini incelemektedir. Gözlemler arasında yüksek oranlı DDoS ve DoS taşkın saldırıları (P0002, P0006), Mirai botnet şüphesi (P0007), web tabanlı aktivite (P0004), aktif tarama (P0003), spoofing (P0005) ve normal web trafiği (P0001) yer almaktadır. Öncelikli olarak P0006 ve P0002 kayıtlarındaki yüksek trafik oranları doğrulanmalı ve bant genişliği incelenmelidir. Cihaz kimliği, zaman damgası ve kaynak adresleri bilinmediğinden kayıtlar arası doğrudan ilişki kurulamamakta ve olasılıklar kalibre edilmemiş softmax değerleri olarak kalmaktadır.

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

- IDS bu kaydı 0.6996 olasılıkla Benign olarak sınıflandırmıştır. [P0001-E04]
- Rate değerinin 80.17 olması ve HTTPS protokolünün kullanılması normal web trafiği ile uyumlu olabilir. [P0001-E04, P0001-E17, attack-T1071.001#001]
- Recon sınıfı için 0.2765 oranında ikincil bir olasılık mevcuttur. [P0001-E01]

### P0002

- IDS bu kaydı 0.69 olasılıkla DoS olarak sınıflandırmıştır. [P0002-E04]
- Yüksek Rate değeri ve UDP protokolü ağ tabanlı taşkın saldırısı ile uyumlu olabilir. [P0002-E04, P0002-E24, attack-T1498.001#001]
- DDoS sınıfı için 0.3099 oranında alternatif bir olasılık bulunmaktadır. [P0002-E04, attack-T1498#001]

### P0003

- IDS bu kaydı 0.9996 olasılıkla Recon olarak sınıflandırmıştır. [P0003-E04]
- TCP protokolü ve yüksek sıfırlama bayrağı aktif tarama faaliyetleriyle uyumlu olabilir. [P0003-E07, P0003-E23, attack-T1595#001]
- Rate değerinin 390.79 olması bilgi toplama amaçlı aktif tarama trafiğini destekleyebilir. [P0003-E04, attack-T1595.001#001]

### P0004

- IDS bu kaydı 0.982 olasılıkla Web-Based olarak sınıflandırmıştır. [P0004-E16]
- HTTP protokolünün aktif olması web tabanlı trafik karakteristikleri ile uyumlu olabilir. [P0004-E16, P0004-E23, attack-T1071.001#001]
- Rate değerinin 384.47 olması uygulama katmanı aktivitelerini destekleyebilir. [P0004-E04, owasp-dos#007]

### P0005

- IDS bu kaydı 0.9998 olasılıkla Spoofing olarak sınıflandırmıştır. [P0005-E04]
- ACK bayrağının ve TCP protokolünün aktif olması devam eden iletişimlere müdahale girişimleriyle uyumlu olabilir. [P0005-E09, P0005-E23, rfc4732#019]
- Rate değerinin 69.93 olması düşük hızlı manipülasyon trafiğini destekleyebilir. [P0005-E04]

### P0006

- IDS bu kaydı 0.5222 olasılıkla DDoS olarak sınıflandırmıştır. [P0006-E04]
- Aşırı yüksek Rate değeri ve UDP protokolü dağıtık taşkın saldırısı ile uyumlu olabilir. [P0006-E04, P0006-E24, attack-T1498.001#001]
- DoS sınıfı için 0.4777 oranında yakın bir olasılık değeri de bulunmaktadır. [P0006-E04, cisa-ddos#005]

### P0007

- IDS bu kaydı 1.0 olasılıkla Mirai olarak sınıflandırmıştır. [P0007-E04]
- Rate değerinin 2135.47 olması botnet tarama veya yayılma faaliyetleriyle uyumlu olabilir. [P0007-E04, cisa-mirai#002]
- Protokol türü ve ağ katmanı özellikleri zafiyet taramaları ile benzerlik gösterebilir. [P0007-E02, rfc8576#011]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- HTTPS protokolü oranı 0.8 olarak gözlemlenmiştir. [P0001-E17]
- TCP protokolü oranı 0.8 olarak gözlemlenmiştir. [P0001-E23]
- IAT değeri 0.0168 olarak ölçülmüştür. [P0001-E37]

### P0002

- Rate değeri 21353.75 olarak ölçülmüştür. [P0002-E04]
- UDP protokol göstergesi 1 olarak gözlemlenmiştir. [P0002-E24]
- Paket sayısı 100 olarak ölçülmüştür. [P0002-E38]

### P0003

- Rate değeri 390.79 olarak ölçülmüştür. [P0003-E04]
- rst_flag_number değeri 0.9 olarak ölçülmüştür. [P0003-E07]
- TCP protokol göstergesi 1 olarak gözlemlenmiştir. [P0003-E23]

### P0004

- Rate değeri 384.47 olarak ölçülmüştür. [P0004-E04]
- HTTP protokol göstergesi 1 olarak gözlemlenmiştir. [P0004-E16]
- TCP protokol göstergesi 1 olarak gözlemlenmiştir. [P0004-E23]

### P0005

- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [P0005-E09]
- HTTPS protokol göstergesi 1 olarak gözlemlenmiştir. [P0005-E17]
- TCP protokol göstergesi 1 olarak gözlemlenmiştir. [P0005-E23]

### P0006

- Rate değeri 36750.23 olarak ölçülmüştür. [P0006-E04]
- UDP protokol göstergesi 1 olarak gözlemlenmiştir. [P0006-E24]
- Paket sayısı 100 olarak ölçülmüştür. [P0006-E38]

### P0007

- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.47 olarak ölçülmüştür. [P0007-E04]
- IPv protokol göstergesi 0.98 olarak gözlemlenmiştir. [P0007-E29]
- Paket sayısı 100 olarak ölçülmüştür. [P0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | IDS bu kaydı 0.5222 olasılıkla DDoS olarak sınıflandırmıştır. Rate değerinin 36750.23 olması dağıtık taşkın saldırısı ile uyumlu olabilir. [P0006-E04, P0006-E24, attack-T1498.001#001, cisa-ddos#005] | Aşırı yüksek rate değeri (36750.23) ile potansiyel kritik DDoS taşkın saldırısı göstermektedir. |
| 2 | P0002 | Yüksek | IDS bu kaydı 0.69 olasılıkla DoS olarak sınıflandırmıştır. Rate değerinin 21353.75 ve UDP protokolünün aktif olması taşkın saldırısı ile uyumlu olabilir. [P0002-E04, P0002-E24, attack-T1498.001#001] | Yüksek rate değeri (21353.75) içeren DoS taşkın saldırısı şüphesi barındırmaktadır. |
| 3 | P0007 | Yüksek | IDS bu kaydı 1.0 olasılıkla Mirai olarak sınıflandırmıştır. Rate değerinin 2135.47 olması botnet yayılma veya tarama faaliyetleriyle uyumlu olabilir. [P0007-E04, P0007-E02, cisa-mirai#002, rfc8576#011] | Yüksek olasılıkla (1.0) Mirai botnet faaliyeti ve potansiyel yayılma riski taşımaktadır. |
| 4 | P0004 | Orta | IDS bu kaydı 0.982 olasılıkla Web-Based olarak sınıflandırmıştır. Rate değerinin 384.47 ve HTTP protokolünün aktif olması uygulama katmanı aktiviteleriyle uyumlu olabilir. [P0004-E04, P0004-E16, attack-T1071.001#001, owasp-dos#007] | Yüksek olasılıkla (0.982) web tabanlı uygulama katmanı saldırısı şüphesi içermektedir. |
| 5 | P0005 | Orta | IDS bu kaydı 0.9998 olasılıkla Spoofing olarak sınıflandırmıştır. Rate değerinin 69.93 ve ACK bayrağının aktif olması iletişim müdahale girişimleriyle uyumlu olabilir. [P0005-E04, P0005-E09, rfc4732#019] | Spoofing sınıfında yüksek olasılık (0.9998) ile iletişim müdahale riski barındırmaktadır. |
| 6 | P0003 | Orta | IDS bu kaydı 0.9996 olasılıkla Recon olarak sınıflandırmıştır. Rate değerinin 390.79 olması ve TCP sıfırlama bayraklarının aktif olması aktif tarama faaliyetleriyle uyumlu olabilir. [P0003-E04, P0003-E07, P0003-E23, attack-T1595#001, attack-T1595.001#001] | Recon sınıfında yüksek olasılık (0.9996) ile aktif tarama ve keşif faaliyeti göstermektedir. |
| 7 | P0001 | Düşük | IDS bu kaydı 0.6996 olasılıkla Benign olarak sınıflandırmıştır. Rate değerinin 80.17 olması ve HTTPS protokolünün kullanılması normal web trafiği ile uyumlu olabilir. [P0001-E04, P0001-E17, attack-T1071.001#001] | Benign olarak sınıflandırılmış olup düşük risk seviyesine sahiptir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak bir zaman damgası, oturum veya adres bilgisi bulunmadığından kayıtlar arası doğrudan bir ilişki kanıtlanamamıştır.

## 8. Öneriler

### P0001

- Normal ağ trafiği baselinesını ve MUD dosyası uyumluluğunu doğrulayın. *Koşul:* Beklenmeyen bir sapma gözlemlendiğinde. [rfc8576#056]
- Ağ izleme çerçevesini kurarak anormal akışları gözlemleyin. *Koşul:* Ağ tabanlı izleme etkinleştirilmeden önce. [rfc4732#063]

### P0002

- Hedef sistem kaynak kullanımını ve bant genişliği durumunu doğrulayın. *Koşul:* Ağ performansında düşüş yaşandığında. [attack-T1498#001]
- Kaynak IP adreslerini filtreleyin ve oran sınırlaması uygulayın. *Koşul:* Taşkın trafiği onaylandığında ve hizmet sürekliliği sağlandığında. [attack-T1498.001#001]

### P0003

- Gelen TCP bağlantı isteklerini ve port tarama günlüklerini doğrulayın. *Koşul:* Ağ tarama aktivitesi tespit edildiğinde. [attack-T1595#001]
- Şüpheli IP adreslerinden gelen bağlantıları güvenlik duvarında kısıtlayın. *Koşul:* Tarama faaliyeti kesinleştirildiğinde. [attack-T1595.001#001]

### P0004

- HTTP istek payload içeriklerini ve veritabanı sorgu loglarını doğrulayın. *Koşul:* Uygulama katmanında hata veya yavaşlama gözlemlendiğinde. [owasp-sqli#001]
- Parametrelendirilmiş sorgular ve WAF kuralları uygulayın. *Koşul:* Web tabanlı saldırı girişimi doğrulandığında. [owasp-sqli#001]

### P0005

- Ağ geçidi yönlendiricilerinde giriş filtrelemesi yapılandırmasını doğrulayın. *Koşul:* Sahte kaynak adresleri şüphesi olduğunda. [rfc2827#007]
- DNS ve DHCP sunucu günlüklerini aldatma faaliyetlerine karşı inceleyin. *Koşul:* Ağ yapılandırma tutarsızlığı tespit edildiğinde. [attack-T1557.003#001]

### P0006

- Bant genişliği kullanımını ve trafik kaynak IP çeşitliliğini doğrulayın. *Koşul:* Hizmet kesintisi riski algılandığında. [cisa-ddos#004]
- DDoS koruma ve trafik temizleme servislerini devreye alın. *Koşul:* Dağıtık taşkın saldırısı kesin olarak doğrulandığında. [cisa-ddos#005]

### P0007

- Cihaz yazılım sürümlerini, parola karmaşıklığını ve zafiyet durumunu doğrulayın. *Koşul:* IoT cihazlarında yetkisiz erişim şüphesi olduğunda. [cisa-mirai#002]
- Varsayılan parolaları değiştirin ve etkilenen cihazları ağdan izole edin. *Koşul:* Mirai botnet bulaşması doğrulandığında ve servis kesintisi planlandığında. [rfc8576#011]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm, adres ve zaman bilgisi bulunmamaktadır.
- Olasılıklar kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü değildir.
- Özellik değerleri ham veri setinden alınmış olup birimleri belirtilmemiştir.
- Kayıtlar arasında kronolojik veya oturum tabanlı bağlantı kurulamamıştır.

- **P0001:** Cihaz kimliği, ürün, sürüm, adres ve zaman bilgisi bulunmamaktadır. Olasılıklar kalibre edilmemiş softmax değerleridir; Recon sınıfı için %27.65 oranında ikincil bir olasılık yer almaktadır.
- **P0002:** Cihaz ve sürüm bilgisi eksiktir; DDoS ve DoS sınıfları arasında yakın skorlar bulunmaktadır ve olayın tekil mi yoksa dağıtık mı olduğunu doğrulamak için kaynak adresleri gereklidir.
- **P0003:** Cihaz kimliği, zaman damgası ve adres bilgisi yoktur; taramanın amacını kesinleştirmek için hedef sistem bilgileri gereklidir.
- **P0004:** Uygulama sürümü, URL veya HTTP payload içeriği bilinmemektedir; saldırının SQL enjeksiyonu veya uygulama katmanı DoS olup olmadığını doğrulamak için ek içerik analizi gereklidir.
- **P0005:** Adres ve zaman bilgisi bulunmadığından kimlik sahteciliğinin türü kesin olarak doğrulanamamaktadır.
- **P0006:** DoS ve DDoS olasılıkları birbirine oldukça yakındır; saldırının dağıtık olup olmadığını doğrulamak için birden fazla kaynaktan gelen trafik verilerine ihtiyaç vardır.
- **P0007:** Cihaz ve sürüm bilgisi bulunmamaktadır; cihazın Mirai botnetine dahil olup olmadığını doğrulamak için donanım kimliği ve zararlı yazılım imzası gereklidir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.001#001] MITRE ATT&CK T1595.001: Scanning IP Blocks
- [owasp-dos#007] OWASP Denial of Service Cheat Sheet
- [owasp-sqli#001] OWASP SQL Injection Prevention Cheat Sheet
- [rfc4732#019] RFC 4732: Internet Denial-of-Service Considerations
- [rfc2827#007] RFC 2827: Network Ingress Filtering
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#004] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
