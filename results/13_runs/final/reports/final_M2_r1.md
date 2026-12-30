# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A kapsamında yedi IDS kaydı incelenmiştir. Kayıtlardan A0007, A0002 ve A0006 yüksek oranlı Mirai botnet ve DDoS saldırı belirtileri gösterirken, A0003 aktif tarama, A0005 ise sahtekarlık (Spoofing) şüphesi taşımaktadır. A0001 ve A0004 kayıtları Benign sınıfında değerlendirilmiş olup model belirsizlikleri barındırmaktadır. Varlık kimliği ve zaman bilgisi bulunmadığından doğrudan etki ve olay korelasyonu bilinmemektedir. Öncelikli olarak yüksek riskli botnet ve DDoS kayıtlarına (A0007, A0002, A0006) müdahale edilmelidir.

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

- Trafik HTTPS ve TCP protokolleri üzerinden gerçekleşmektedir ve normal web trafiği örüntüleriyle uyumludur. [A0001-E17, A0001-E23, rfc8576#056]
- Ölçülen paket oranı ve başlık uzunluğu anormal bir yoğunluk sergilememektedir. [A0001-E01, A0001-E04, rfc4732#063]

### A0002

- Çok yüksek paket hızı ve küçük paket boyutu doğrudan ağ taarruzu veya DDoS belirtisiyle uyumludur. [A0002-E04, A0002-E34, attack-T1498.001#001]
- Sınıflandırma olasılıkları DDoS ve DoS arasında yakın seyretmektedir. [A0002-E38, cisa-ddos#013]

### A0003

- SYN ve RST sayaçlarındaki hareketlilik aktif tarama faaliyetleriyle uyumludur. [A0003-E13, A0003-E15, attack-T1595#001]
- Model bu kaydı yüksek bir olasılıkla Recon sınıfına atamıştır. [A0003-E04, attack-T1595#001]

### A0004

- Model kaydı Benign olarak sınıflandırmıştır ancak Spoofing ve Recon olasılıkları da belirgindir. [A0004-E04, rfc8576#056]
- HTTPS ve ACK bayrakları web trafiği özelliklerini desteklemektedir. [A0004-E09, A0004-E17, rfc8576#056]

### A0005

- UDP protokolü ve ARP özellikleri ağ sahtekarlığı (Spoofing) göstergeleriyle uyumludur. [A0005-E02, A0005-E26, attack-T1557.003#001]
- Model bu kaydı yüksek bir olasılıkla Spoofing sınıfına atamıştır. [A0005-E24, A0005-E29, attack-T1557#001]

### A0006

- Yüksek SYN sayısı ve HTTP istek yoğunluğu servis dışı bırakma veya SYN flood saldırılarıyla uyumludur. [A0006-E13, A0006-E16, rfc4987#002, attack-T1499.002#001]
- Model kaydı DDoS sınıfı olarak öngörmüştür ve DoS olasılığı da yüksektir. [A0006-E04, A0006-E38, rfc4987#002]

### A0007

- UDP protokolü üzerinden yüksek boyutlu paket akışı Mirai botnet faaliyetleri ile tam uyumludur. [A0007-E02, A0007-E24, A0007-E34, cisa-mirai#002, rfc8576#011]
- Model bu kaydı tam güvenle (%100) Mirai sınıfı olarak sınıflandırmıştır. [A0007-E04, cisa-mirai#002]

## 4. Kanıtlar

### A0001

- Header_Length değeri 32 olarak ölçülmüştür. [A0001-E01]
- Rate değeri 432.7 olarak ölçülmüştür; bu değer normal trafik akışıyla uyumludur. [A0001-E04]
- HTTPS bayrağı aktiftir (değer 1). [A0001-E17]
- TCP protokolü kullanılmaktadır (değer 1). [A0001-E23]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür; bu değer aşırı yüksek trafik yoğunluğunu gösterir. [A0002-E04]
- Ortalama paket boyutu (AVG) 60 olarak ölçülmüştür. [A0002-E34]
- Paket sayısı (Number) 100 olarak bildirilmiştir. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_count değeri 4 olarak tespit edilmiştir. [A0003-E13]
- rst_count değeri 6 olarak ölçülmüştür. [A0003-E15]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]
- HTTPS bayrağı 1 olarak bildirilmiştir. [A0004-E17]

### A0005

- Protocol Type değeri 17 (UDP) olarak ölçülmüştür. [A0005-E02]
- UDP protokol oranı 0.8 olarak bildirilmiştir. [A0005-E24]
- ARP protokolü oranı 0.1 olarak ölçülmüştür. [A0005-E26]
- IPv protokol oranı 0.9 olarak bildirilmiştir. [A0005-E29]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_count değeri 99 olarak bildirilmiştir. [A0006-E13]
- HTTP oranı 0.99 olarak ölçülmüştür. [A0006-E16]
- Paket sayısı (Number) 100 olarak bildirilmiştir. [A0006-E38]

### A0007

- Protocol Type değeri 17 (UDP) olarak ölçülmüştür. [A0007-E02]
- Rate değeri 6349.1 olarak ölçülmüştür. [A0007-E04]
- UDP bayrağı 1 olarak bildirilmiştir. [A0007-E24]
- Ortalama paket boyutu (AVG) 554 olarak ölçülmüştür. [A0007-E34]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Mirai botnet imzasıyla tam uyumlu UDP taarruz trafiği tespit edilmiştir; cihaz güvenliği acilen incelenmelidir. [A0007-E02, A0007-E04, A0007-E24, A0007-E34, cisa-mirai#002, rfc8576#011] | Mirai botnet sınıfı için 1.0 olasılık ve yıkıcı UDP taarruz göstergesi barındırmaktadır. |
| 2 | A0002 | Yüksek | Aşırı yüksek paket hızı ve yoğun trafik göstergeleri mevcuttur; ağ kaynaklarını tüketebilir. [A0002-E04, A0002-E34, attack-T1498.001#001, cisa-ddos#013] | Aşırı yüksek paket hızı (142035.4) ile kritik düzeyde DDoS şüphesi içermektedir. |
| 3 | A0006 | Yüksek | Yoğun HTTP ve SYN paket akışı sunucu kaynaklarını tüketebilecek düzeydedir. [A0006-E04, A0006-E13, A0006-E16, rfc4987#002, attack-T1499.002#001] | Yüksek SYN ve HTTP istek oranları ile servis dışı bırakma riski taşımaktadır. |
| 4 | A0005 | Yüksek | Ağ sahtekarlığı belirtileri yüksek olasılıkla tespit edilmiştir; ara konum saldırılarına yol açabilir. [A0005-E02, A0005-E26, A0005-E29, attack-T1557.003#001, attack-T1557#001] | Yüksek olasılıklı Spoofing ve ara konum saldırısı riski barındırmaktadır. |
| 5 | A0003 | Orta | Etkin tarama işaretleri yüksek olasılıkla tespit edilmiştir; ancak izinli bir denetim olup olmadığı belirsizdir. [A0003-E13, A0003-E15, attack-T1595#001] | Aktif tarama (Recon) faaliyeti tespit edilmiştir. |
| 6 | A0004 | Orta | Benign olasılığı düşük sınırdadır ve alternatif sınıflar riski artırmaktadır. [A0004-E04, A0004-E17, rfc8576#056] | Benign sınıfında olmasına rağmen alternatif risk olasılıkları içermektedir. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve özellikler normal web trafiği ile uyumludur. [A0001-E04, A0001-E17, rfc8576#056] | Yüksek olasılıkla normal (Benign) trafik görünümündedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak varlık, IP adresi, zaman damgası veya oturum bilgisi bulunmadığından olaylar arasındaki ilişki doğrulanamamaktadır.

## 8. Öneriler

### A0001

- Ağ izleme çerçevesini kullanarak normal trafik taban çizgisini doğrulayın. *Koşul:* Cihaz kimliği ve varlık bağlamı doğrulandıktan sonra. [rfc4732#063]

### A0002

- Ağ izleme araçları ile trafik yoğunluğunu ve sunucu kaynak kullanımını inceleyin. *Koşul:* DDoS belirtileri doğrulanmadan önce ağ trafiği analiz edilmelidir. [cisa-ddos#013]

### A0003

- Tarama yapan kaynak IP adresini ve amacını doğrulayın. *Koşul:* Ağ yönetiminde yetkisiz bir tarama faaliyeti tespit edilirse. [attack-T1595#001]

### A0004

- HTTPS trafiğini ve web sunucusu loglarını inceleyerek anormal durumları araştırın. *Koşul:* Model belirsizliği giderilene kadar trafik izlenmelidir. [rfc8576#056]

### A0005

- DHCP ve ARP loglarını inceleyerek sahte sunucu veya IP çakışmalarını kontrol edin. *Koşul:* Ağda yetkisiz DHCP veya ARP etkinlikleri doğrulanırsa. [attack-T1557.003#001]

### A0006

- Web sunucusu kaynak kullanımını ve SYN çerez (SYN cookies) korumalarını etkinleştirin. *Koşul:* Sunucu yanıt vermeme durumu veya aşırı kaynak tüketimi gözlendiğinde. [rfc4987#002]

### A0007

- Etkilenen IoT cihazının ağ bağlantısını izole edin ve varsayılan parolaları değiştirin. *Koşul:* Cihaz Mirai bulaşması açısından şüpheli bulunduğunda. [cisa-mirai#002]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün, sürüm ve IP adresi bilgileri mevcut değildir.
- Zaman damgası ve oturum bilgisi bulunmadığı için kayıtlar arası korelasyon kurulamamaktadır.
- IDS olasılıkları kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü olarak alınmamalıdır.
- Özellik değerleri ham veri setinden alınmış olup birimler kaynak dosyada belirtilmemiştir.

- **A0001:** Varlık kimliği, IP adresi ve zaman bilgisi eksiktir; softmax olasılıkları kalibre edilmemiştir.
- **A0002:** DDoS ve DoS sınıfları arasındaki olasılık farkı düşüktür; hedef sistemin varlık bilgisi bilinmemektedir.
- **A0003:** Taranan varlığın kimliği ve meşru bir güvenlik taraması olup olmadığı bilinmemektedir.
- **A0004:** Benign olasılığı zayıftır; alternatif sınıflar önemli oranda risk payına sahiptir ve varlık bağlamı eksiktir.
- **A0005:** Sahtekarlık girişiminin hangi protokol katmanında (DHCP, ARP veya DNS) gerçekleştiği net değildir.
- **A0006:** Saldırının tek bir kaynaktan mı yoksa botnet ağı üzerinden mi geldiği bilinmemektedir.
- **A0007:** Cihazın zayıf parola veya varsayılan kimlik bilgileriyle ele geçirilip geçirilmediği bilinmemektedir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
