# Olay raporu: BATCH-P

## 1. Yönetici özeti

Güvenlik izleme sisteminden alınan yedi kayıttan oluşan bu grupta; IDS tahminleri Benign, DoS, Recon, Web-Based, Spoofing, DDoS ve Mirai sınıflarını içermektedir. Varlık bilgisi, IP adresi ve zaman damgası bulunmadığı için olayların gerçek etkisi ve aralarındaki ilişki bilinmemektedir. Olasılıklar kalibre edilmemiş softmax değerleridir ve saldırıların kesin olarak gerçekleştiği söylenemez. Öncelikli olarak trafik ve ağ güvenliği izleme araçlarıyla anomali doğrulaması yapılmalı, potansiyel DoS/DDoS ve tarama faaliyetlerine karşı ağ sınır filtrelemesi gözden geçirilmelidir.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| P0001 | Benign | 0.700 | Düşük |
| P0002 | DoS | 0.690 | Orta |
| P0003 | Recon | 1.000 | Orta |
| P0004 | Web-Based | 0.982 | Orta |
| P0005 | Spoofing | 1.000 | Orta |
| P0006 | DDoS | 0.522 | Yüksek |
| P0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### P0001

- IDS bu kaydı Benign olarak sınıflandırmıştır ve bu durum normal trafik örüntüleriyle uyumlu olabilir. [P0001-E04, P0001-E23, P0001-E34, rfc8576#056]

### P0002

- IDS bu kaydı DoS olarak sınıflandırmıştır ve yüksek paket oranı doğrudan ağ akışını zorlayabilecek bir taarruzla uyumlu olabilir. [P0002-E02, P0002-E04, P0002-E38, attack-T1498#001, attack-T1498.001#001]

### P0003

- IDS bu kaydı Recon olarak sınıflandırmıştır; TCP bayrak dağılımı aktif tarama faaliyetleriyle uyumlu olabilir. [P0003-E07, P0003-E09, P0003-E15, attack-T1595#001]

### P0004

- IDS bu kaydı Web-Based olarak sınıflandırmıştır ve HTTP protokolünün varlığı web tabanlı uygulamalara yönelik trafikle uyumlu olabilir. [P0004-E16, P0004-E23, P0004-E33, attack-T1071.001#001]

### P0005

- IDS bu kaydı Spoofing olarak sınıflandırmıştır; bayrak kombinasyonları kimlik bürünme veya yanıltma faaliyetleriyle uyumlu olabilir. [P0005-E09, P0005-E17, P0005-E33, rfc4732#019]

### P0006

- IDS bu kaydı DDoS olarak sınıflandırmıştır ve yüksek paket gönderim hızı dağıtık servis dışı bırakma saldırılarıyla uyumlu olabilir. [P0006-E02, P0006-E04, P0006-E38, attack-T1498#001, cisa-ddos#005]

### P0007

- IDS bu kaydı Mirai olarak sınıflandırmıştır; bu durum IoT botnet faaliyetleri veya zararlı tarama davranışlarıyla uyumlu olabilir. [P0007-E02, P0007-E04, P0007-E38, cisa-mirai#002, rfc8576#011]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- TCP protokolü 0.8 oranında görülmektedir. [P0001-E23]
- Ortalama paket boyutu 535.5 birimdir. [P0001-E34]

### P0002

- Protokol tipi 17 (UDP) olarak ölçülmüştür. [P0002-E02]
- Rate değeri 21353.75 olarak yüksektir. [P0002-E04]
- Paket sayısı 100 olarak kaydedilmiştir. [P0002-E38]

### P0003

- rst_flag_number değeri 0.9 olarak ölçülmüştür. [P0003-E07]
- ack_flag_number değeri 0.9 olarak ölçülmüştür. [P0003-E09]
- rst_count değeri 9 olarak kaydedilmiştir. [P0003-E15]

### P0004

- HTTP özelliği 1 olarak aktif ölçülmüştür. [P0004-E16]
- TCP protokolü kullanılmaktadır. [P0004-E23]
- Maksimum paket boyutu 645 birimdir. [P0004-E33]

### P0005

- ack_flag_number değeri 1 olarak ölçülmüştür. [P0005-E09]
- HTTPS özelliği 1 olarak ölçülmüştür. [P0005-E17]
- Maksimum paket boyutu 1500 birimdir. [P0005-E33]

### P0006

- Protokol tipi 17 (UDP) olarak ölçülmüştür. [P0006-E02]
- Rate değeri 36750.23 olarak çok yüksektir. [P0006-E04]
- Paket sayısı 100 olarak kaydedilmiştir. [P0006-E38]

### P0007

- Protokol tipi 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.47 olarak ölçülmüştür. [P0007-E04]
- Paket sayısı 100 olarak kaydedilmiştir. [P0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | Çok yüksek trafik oranı ağ doygunluğuna yol açabilecek DDoS göstergeleriyle uyumludur. [P0006-E04, attack-T1498#001] | Çok yüksek trafik oranı (Rate) nedeniyle DDoS riski taşımaktadır. |
| 2 | P0007 | Yüksek | Mirai sınıflandırması IoT botnet riskini işaret etmektedir, ancak cihaz kimliği doğrulanmamıştır. [P0007-E04, cisa-mirai#002] | Mirai botnet sınıflandırması yüksek potansiyel tehlike barındırmaktadır. |
| 3 | P0002 | Orta | Yüksek oranlı UDP trafiği gözlenmiştir ancak varlık etkisi bilinmemektedir. [P0002-E04, attack-T1498#001] | Yüksek UDP paket hızı DoS şüphesi oluşturmaktadır. |
| 4 | P0005 | Orta | Yanıltma belirtileri raporlanmıştır ancak etkilenen varlıklar bilinmemektedir. [P0005-E09, rfc4732#019] | Yanıltma (Spoofing) belirtileri içermektedir. |
| 5 | P0003 | Orta | Aktif tarama belirtileri bulunmakta olup varlık etkisi belirsizdir. [P0003-E07, attack-T1595#001] | Aktif tarama (Recon) emareleri barındırmaktadır. |
| 6 | P0004 | Orta | Web protokolü trafiği mevcuttur ancak saldırı yükü doğrulanmamıştır. [P0004-E16, attack-T1071.001#001] | Web tabanlı trafik anomalisi gözlenmiştir. |
| 7 | P0001 | Düşük | Kayıt IDS tarafından zararsız olarak sınıflandırılmıştır ve doğrudan bir tehdit göstergesi yoktur. [P0001-E04] | Benign olarak sınıflandırılmış olup doğrudan tehdit içermemektedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında zaman damgası, oturum ve IP adresi bilgisi bulunmadığından olayların birbiriyle ilişkili olduğuna dair yeterli kanıt yoktur.

## 8. Öneriler

### P0001

- Ağ izleme çerçevesi üzerinden normal trafik taban çizgisini kontrol edin. *Koşul:* Cihaz davranışı beklenenden farklı olduğunda uygulanır. [rfc4732#063]

### P0002

- Ağ geçidi yönlendiricilerinde geçersiz gönderen adreslerini filtreleyin. *Koşul:* Aşırı trafik akışı doğrulanırsa uygulanır. [owasp-dos#017]

### P0003

- Ağ günlüklerini inceleyerek dış kaynaklı tarama girişimlerini doğrulayın. *Koşul:* Şüpheli TCP bayrakları gözlendiğinde uygulanır. [attack-T1595#001]

### P0004

- Web sunucusu erişim günlüklerini ve gelen HTTP isteklerini inceleyin. *Koşul:* HTTP tabanlı trafik anomalisi doğrulandığında uygulanır. [attack-T1071.001#002]

### P0005

- Ağ sınırında ingress filtrelemesini kontrol edin. *Koşul:* Kaynak adres sahteciliği şüphesi doğrulandığında uygulanır. [owasp-dos#017]

### P0006

- DDoS koruma donanımlarını ve trafik analiz araçlarını devreye alın. *Koşul:* Ağ bant genişliği doygunluğu gözlendiğinde uygulanır. [owasp-dos#017]

### P0007

- IoT cihazlarının varsayılan parolalarını ve yazılım sürümlerini kontrol edin. *Koşul:* Cihaz kimliği doğrulandıktan sonra uygulanır. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- IP adresi, zaman damgası veya oturum bilgisi bulunmamaktadır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır.
- Özellik değerleri ham veri setinden alınmış olup birimleri belirtilmemiştir.

- **P0001:** Varlık kimliği ve zaman bilgisi bulunmamaktadır. Olasılıklar kalibre edilmemiştir.
- **P0002:** Hedef varlık bilgisi ve sürüm verisi eksiktir.
- **P0003:** Hedef ağ bileşenleri ve taramanın kaynağı bilinmemektedir.
- **P0004:** Uygulama sürümü ve istek içerikleri bilinmemektedir.
- **P0005:** Adres ve oturum bilgisi eksiktir.
- **P0006:** Kaynak IP adresleri ve hedef sistemin kapasitesi bilinmemektedir.
- **P0007:** Etkilenen IoT cihazlarının marka ve sürüm bilgisi bilinmemektedir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [owasp-dos#017] OWASP Denial of Service Cheat Sheet
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [rfc4732#019] RFC 4732: Internet Denial-of-Service Considerations
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
