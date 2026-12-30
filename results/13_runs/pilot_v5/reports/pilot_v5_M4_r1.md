# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda, IoT ağındaki IDS tarafından üretilen yedi kayıt incelenmiştir. Kayıtlarda Benign, DoS, Recon, Web-Based, Spoofing, DDoS ve Mirai sınıflarına ait tahminler gözlenmiştir. Trafikte yüksek UDP oranları, aktif tarama izleri ve olası botnet faaliyetleri tespit edilmiştir. Cihaz kimliği, IP adresi ve zaman bilgisi bulunmadığından olaylar kesinleştirilememiştir. Öncelikle yüksek riskli Mirai ve DDoS alarmlarına odaklanılmalıdır.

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

- IDS bu kaydi Benign olarak siniflandirmistir ancak bu kesin bir dogrulama degildir. [P0001-E04]
- Trafik HTTPS ve TCP protokol ozellikleri barindirmaktadir. [P0001-E17, P0001-E23, attack-T1071.001#001]

### P0002

- IDS bu kaydi DoS olarak siniflandirmistir ve yuksek UDP trafigi ile uyumlu olabilir. [P0002-E04, P0002-E24, attack-T1498.001#001]

### P0003

- IDS bu kaydi Recon olarak siniflandirmistir ve TCP bayrak dagilimi tarama faaliyetleri ile uyumlu olabilir. [P0003-E07, P0003-E15, attack-T1595#001]

### P0004

- IDS bu kaydi Web-Based olarak siniflandirmistir ve HTTP trafigi ile uyumludur. [P0004-E16, P0004-E23, attack-T1071.001#001]

### P0005

- IDS bu kaydi Spoofing olarak siniflandirmistir. [P0005-E09, attack-T1557.003#001]

### P0006

- IDS bu kaydi DDoS olarak siniflandirmistir ve yuksek paket orani bu sinifi desteklemektedir. [P0006-E04, P0006-E24, attack-T1498#001]

### P0007

- IDS bu kaydi Mirai olarak siniflandirmistir. [P0007-E02, P0007-E04, cisa-mirai#002]

## 4. Kanıtlar

### P0001

- Rate degeri 80.17 olarak olculmustur. [P0001-E04]
- HTTPS aktivitesi 0.8 seviyesindedir. [P0001-E17]
- TCP protokolu 0.8 oraninda gorulmektedir. [P0001-E23]

### P0002

- Rate degeri 21353.75 seviyesindedir. [P0002-E04]
- UDP protokol kullanimi 1 olarak olculmustur. [P0002-E24]

### P0003

- rst_flag_number degeri 0.9 olarak olculmustur. [P0003-E07]
- rst_count degeri 9 olarak bildirilmistir. [P0003-E15]

### P0004

- HTTP protokol degeri 1 olarak olculmustur. [P0004-E16]
- TCP protokol kullanimi 1'dir. [P0004-E23]

### P0005

- ack_flag_number degeri 1 olarak olculmustur. [P0005-E09]
- HTTPS degeri 1'dir. [P0005-E17]

### P0006

- Rate degeri 36750.23 olarak olculmustur. [P0006-E04]
- UDP protokolu 1 olarak bildirilmistir. [P0006-E24]

### P0007

- Protocol Type degeri 47 olarak olculmustur. [P0007-E02]
- Rate degeri 2135.47'dir. [P0007-E04]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0007 | Yüksek | IDS bu kaydi Mirai olarak siniflandirmistir. [P0007-E02, P0007-E04, cisa-mirai#002] | Mirai botnet siniflandirmasi yuksek risk tasimaktadir. |
| 2 | P0006 | Yüksek | IDS bu kaydi DDoS olarak siniflandirmistir; asiri yuksek paket orani mevcuttur. [P0006-E04, P0006-E24, attack-T1498#001] | DDoS siniflandirmasi yuksek trafik hacmi icermektedir. |
| 3 | P0002 | Orta | IDS bu kaydi DoS olarak siniflandirmistir; yuksek UDP paket orani gozlenmistir. [P0002-E04, P0002-E24, attack-T1498.001#001] | DoS siniflandirmasi servis surekliligini tehdit edebilir. |
| 4 | P0004 | Orta | IDS bu kaydi Web-Based olarak siniflandirmistir; HTTP protokolu kullanilmaktadir. [P0004-E16, P0004-E23, attack-T1071.001#001] | Web tabanli saldiri gostergesi barindirmaktadir. |
| 5 | P0003 | Orta | IDS bu kaydi Recon olarak siniflandirmistir; TCP bayrak dagilimi tarama faaliyeti ile uyumludur. [P0003-E07, P0003-E15, attack-T1595#001] | Aktif tarama faaliyeti tespit edilmistir. |
| 6 | P0005 | Orta | IDS bu kaydi Spoofing olarak siniflandirmistir. [P0005-E09, P0005-E17, attack-T1557.003#001] | Spoofing faaliyeti suphesi bulunmaktadir. |
| 7 | P0001 | Düşük | IDS bu kaydi Benign olarak siniflandirmistir ve varlik baglami bulunmamaktadir. [P0001-E04, P0001-E17, rfc8576#056] | Kayit Benign olarak siniflandirilmistir, oncelik dusuktur. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayitlar arasinda ortak adres, zaman veya oturum bilgisi bulunmadigindan aralarindaki iliski dogrulanamamaktadir.

## 8. Öneriler

### P0001

- Ag izleme cercevesi kurarak normal cihaz davranislarini belirleyin. *Koşul:* Cihaz kimligi ve normal trafik tabani dogrulanirsa. [rfc8576#056]

### P0002

- Hedef sistemdeki kaynak tuketimini ve trafik oranini dogrulayin. *Koşul:* DoS alarmi incelenirken. [attack-T1498.001#001]
- Edge router uzerinde ingress filtrelemesi uygulayin. *Koşul:* Kaynak IP adresleri dogrulandiktan sonra. [rfc2827#007]

### P0003

- Ag gunluklerini inceleyerek aktif tarama faaliyetlerini dogrulayin. *Koşul:* Tarama faaliyeti suphesi oldugunda. [attack-T1595#001]

### P0004

- Web sunucu gunluklerini ve HTTP isteklerini dogrulayin. *Koşul:* Web tabanli saldiri suphesi durumunda. [attack-T1071.001#001]
- Parametreli sorgular kullanarak web uygulamalarini guclendirin. *Koşul:* Uygulama surumu ve zafiyet dogrulandiktan sonra. [owasp-sqli#001]

### P0005

- DHCP ve ag yapilandirma gunluklerini dogrulayin. *Koşul:* Spoofing suphesi incelenirken. [attack-T1557.003#001]

### P0006

- Trafik hacmini ve akis istatistiklerini dogrulayin. *Koşul:* DDoS alarmi alindiginda. [attack-T1498#001]
- Ozel donanim veya akis sinirlama mekanizmalari uygulayin. *Koşul:* Yuksek hacimli saldiri teyit edildiginde. [cisa-ddos#005]

### P0007

- IoT cihazlarinin varsayilan parolalarini ve yazilim surumlerini dogrulayin. *Koşul:* Mirai bulasma riski degerlendirilirken. [cisa-mirai#002]
- Guvenlik duvari kurallarini guncelleyerek supheli baglantilari engelleyin. *Koşul:* Cihaz tehlikesi onaylandiginda. [rfc8576#011]

## 9. Sınırlar ve belirsizlik

- Cihaz kimligi, urun, surum ve IP adresi bilgileri eksiktir.
- Zaman damgasi ve oturum bilgisi bulunmadigindan olaylar iliskilendirilememistir.
- Olasilik degerleri kalibre edilmemis softmax skorlaridir.
- Ozellik degerleri ham veri seti degerleridir ve kesin birimleri belirtilmemistir.

- **P0001:** Cihaz kimligi, urun, surum ve zaman bilgisi bulunmamaktadir. Olasiliklar kalibre edilmemis softmax degerleridir.
- **P0002:** Varlik kimligi ve IP adresi bilinmemektedir. DDoS olasiligi da 0.3099 seviyesindedir.
- **P0003:** Cihaz ve ag baglami eksiktir, saldirinin kesin olarak gerceklestigi dogrulanamaz.
- **P0004:** Uygulama surumu ve hedef adres bilinmemektedir.
- **P0005:** Adres ve zaman bilgisi bulunmadigindan spoofing turu dogrulanamamaktadir.
- **P0006:** DoS olasiligi da 0.4777 ile cok yakindir, iki sinif arasinda belirsizlik vardir.
- **P0007:** Cihaz ve urun bilgisi mevcut degildir, Mirai bulasmasi kesinlestirilemez.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [rfc2827#007] RFC 2827: Network Ingress Filtering
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [owasp-sqli#001] OWASP SQL Injection Prevention Cheat Sheet
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
