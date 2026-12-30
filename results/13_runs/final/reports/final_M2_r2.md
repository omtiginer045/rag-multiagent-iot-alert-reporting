# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A veri kümesinde yedi IDS kaydı incelenmiştir. A0007 kaydı Mirai botnet faaliyeti (yüksek hacimli UDP), A0002 ve A0006 kayıtları DDoS taarruzları, A0005 kaydı ise Spoofing olarak yüksek olasılıkla sınıflandırılmıştır. A0003 keşif faaliyeti, A0001 ve A0004 ise iyi niyetli veya karışık olasılıklara sahiptir. Öncelikli olarak A0007 ve DDoS uyarılarına (A0002, A0006) odaklanılmalıdır. Varlık kimlikleri ve adres bilgileri eksik olduğundan etkilenen sistemler doğrulanmalıdır.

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

- Header_Length değerinin 32 olması ve HTTPS trafiğinin bulunması standart web trafiği ile uyumlu olabilir. [A0001-E01, A0001-E17, attack-T1071.001#001]
- Rate değerinin 432.7 olarak ölçülmesi düşük yoğunluklu normal aktiviteyi desteklemektedir. [A0001-E04, rfc8576#056]

### A0002

- Rate değerinin 142035.4 kadar yüksek olması doğrudan ağsel bir trafik yığılması ile uyumlu olabilir. [A0002-E04, attack-T1498.001#001]
- Paket boyutlarının küçük ve sabit olması otomatikleştirilmiş taarruz özelliklerini destekleyebilir. [A0002-E33, cisa-ddos#005]

### A0003

- SYN bayrak oranının ve RST sayısının gözlenmesi aktif tarama ve keşif faaliyetleri ile uyumlu olabilir. [A0003-E06, A0003-E15, attack-T1595#001]
- Rate değerinin düşük olması hedeflenmiş ve yavaş bir tarama faaliyeti olabileceğini gösterebilir. [A0003-E04, attack-T1595.002#001]

### A0004

- Rate değerinin 20410.2 düzeyinde ölçülmesi normal trafik dışı yoğunluğa işaret edebilir. [A0004-E04, rfc8576#056]
- HTTPS trafiğinin ve ack bayrağının bulunması meşru web bağlantı özellikleri ile uyumludur. [A0004-E09, A0004-E17, attack-T1071.001#001]

### A0005

- Protokol tipinin UDP (17) olması ve UDP özelliklerinin baskın olması spoofing senaryoları ile uyumlu olabilir. [A0005-E02, A0005-E24, attack-T1557#001]
- Header uzunluğunun küçük ölçülmesi ağ katmanında manipülasyon belirtilerini destekleyebilir. [A0005-E01, rfc5452#027]

### A0006

- SYN sayısının 99 olması ve HTTP protokolünün yoğun kullanımı HTTP/SYN tabanlı servis dışı bırakma saldırıları ile uyumludur. [A0006-E13, A0006-E16, attack-T1499.002#001]
- Rate değerinin 14019.3 olması yüksek hacimli istek akışını desteklemektedir. [A0006-E04, rfc4987#002]

### A0007

- UDP protokolünün tam oranla kullanılması ve toplam veri boyutunun yüksek olması Mirai zararlısının UDP kalıplarıyla uyumludur. [A0007-E02, A0007-E24, A0007-E31, cisa-mirai#002]
- Header uzunluğunun 8 olması standart UDP başlık yapısını ve IoT cihaz trafiğini desteklemektedir. [A0007-E01, cisa-mirai#001]

## 4. Kanıtlar

### A0001

- Header_Length değeri 32 olarak ölçülmüştür. [A0001-E01]
- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- HTTPS protokolü etkin (1) durumdadır. [A0001-E17]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür. [A0002-E04]
- Maksimum paket boyutu 60 olarak ölçülmüştür. [A0002-E33]
- Paket sayısı 100 olarak ölçülmüştür. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_count değeri 6 olarak ölçülmüştür. [A0003-E15]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]
- HTTPS protokolü etkin (1) durumdadır. [A0004-E17]

### A0005

- Header_Length değeri 9.6 olarak ölçülmüştür. [A0005-E01]
- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- UDP protokolü oranı 0.8 olarak ölçülmüştür. [A0005-E24]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- HTTP protokolü oranı 0.99 olarak ölçülmüştür. [A0006-E16]

### A0007

- Protocol Type değeri 17 olarak ölçülmüştür. [A0007-E02]
- UDP protokolü etkin (1) durumdadır. [A0007-E24]
- Toplam veri boyutu (Tot sum) 55400 olarak ölçülmüştür. [A0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Modelin kesin Mirai sınıflandırması ve yüksek hacimli UDP trafiği IoT botnet enfeksiyonu riskini göstermektedir. [A0007-E01, A0007-E02, A0007-E24, A0007-E31, cisa-mirai#002, cisa-mirai#001] | Kesin Mirai botnet sınıflandırması ve yüksek hacimli UDP taarruz göstergesi. |
| 2 | A0002 | Yüksek | Yüksek paket oranı ve modelin DDoS sınıflandırması potansiyel bir hizmet dışı bırakma saldırısına işaret etmektedir. [A0002-E04, A0002-E33, A0002-E38, attack-T1498.001#001, cisa-ddos#005] | Çok yüksek paket oranı ve DDoS taarruz olasılığı. |
| 3 | A0006 | Yüksek | Yüksek SYN sayısı ve HTTP taarruz göstergeleri kritik servislerin erişilebilirliğini tehdit etmektedir. [A0006-E04, A0006-E13, A0006-E16, attack-T1499.002#001, rfc4987#002] | Yüksek SYN sayısı ve HTTP servis dışı bırakma göstergeleri. |
| 4 | A0005 | Yüksek | Yüksek olasılıklı Spoofing tahmini ve UDP/DHCP tabanlı anormallikler ağ güvenliği açısından risk oluşturur. [A0005-E01, A0005-E02, A0005-E24, attack-T1557#001, rfc5452#027] | Yüksek olasılıklı Spoofing ve protokol manipülasyonu bulgusu. |
| 5 | A0003 | Orta | IDS kaydı Recon olarak yüksek olasılıkla sınıflandırılmıştır ancak varlık bağlamı eksiktir. [A0003-E04, A0003-E06, A0003-E15, attack-T1595#001, attack-T1595.002#001] | Yüksek olasılıklı Recon ve aktif tarama faaliyeti. |
| 6 | A0004 | Orta | Model Benign tahmini yapsa da Spoofing ve Recon oranları da yüksektir, varlık bilgisi bilinmemektedir. [A0004-E04, A0004-E09, A0004-E17, rfc8576#056, attack-T1071.001#001] | Benign tahmini ile birlikte yüksek rate ve alternatif risk olasılıkları. |
| 7 | A0001 | Düşük | IDS bu kaydı iyi niyetli (Benign) olarak sınıflandırmıştır ve olağan dışı bir tehdit bulgusu yoktur. [A0001-E01, A0001-E04, A0001-E17, rfc8576#056] | Yüksek olasılıklı Benign sınıflandırması ve düşük risk profili. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak IP adresi, zaman damgası veya oturum bilgisi bulunmadığından olaylar arası ilişki doğrulanamamıştır.

## 8. Öneriler

### A0001

- Mevcut ağ izleme çerçevesinin sürdürülmesi *Koşul:* Normal trafik davranışının doğrulanması durumunda [rfc4732#063]

### A0002

- Ağ kaynak kullanımının ve bant genişliği metriklerinin incelenmesi *Koşul:* Yüksek trafik akışının sürekliliği doğrulanırsa [cisa-ddos#013]

### A0003

- Giriş ve çıkış güvenlik duvarı loglarının tarama faaliyetleri açısından incelenmesi *Koşul:* Şüpheli port taraması belirtileri doğrulanırsa [attack-T1018#001]

### A0004

- Web trafiği kaynaklarının ve çıkış filtrelerinin gözden geçirilmesi *Koşul:* Trafik anomalisi doğrulanırsa [attack-T1071.001#002]

### A0005

- DHCP ve ARP yapılandırmalarının yetkisiz sunuculara karşı denetlenmesi *Koşul:* Ağda sahte adres dağıtımı doğrulanırsa [attack-T1557.003#001]

### A0006

- Web sunucu kaynak tüketiminin ve SYN korumalarının etkinliğinin kontrol edilmesi *Koşul:* Sunucu yanıt vermeme durumu doğrulanırsa [cisa-ddos#013]

### A0007

- IoT cihazlarının varsayılan parolalarının değiştirilmesi ve güncellemelerin denetlenmesi *Koşul:* Zayıf parola veya botnet bulaşma belirtisi doğrulanırsa [rfc8576#011]

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- IP adresi, zaman damgası ve oturum bilgisi bulunmamaktadır.
- Model olasılıkları kalibre edilmemiş softmax değerleridir.
- Özellik değerleri ham veri kümesinden alınmış olup birimler belirtilmemiştir.
- IDS tahminleri doğrulanmış olaylar olmayıp yalnız model çıkarımlarıdır.

- **A0001:** Cihaz kimliği, IP adresleri ve zaman bilgisi bulunmadığından trafik akışının tam bağlamı bilinmemektedir.
- **A0002:** Hedef varlık ve kaynak IP adresleri bilinmediğinden saldırının etki alanı belirsizdir; ayrıca DDoS ile DoS olasılıkları birbirine yakındır.
- **A0003:** Taranan varlıkların kimliği ve ağ konumu bilinmediğinden keşfin kapsamı belirsizdir.
- **A0004:** Benign, Spoofing ve Recon olasılıkları birbirine yakın olduğundan model kararı belirsizlik içermektedir.
- **A0005:** Etkilenen cihaz ve adres bilgisi eksik olduğu için kimliğe bürünme veya ortadaki adam konumunun gerçek hedefi bilinmemektedir.
- **A0006:** DDoS ve DoS olasılıkları birbirine yakın olup hedef sunucunun kaynak tüketim durumu bilinmemektedir.
- **A0007:** Cihazın fabrika parolaları veya zayıf yapılandırma durumu bilinmemektedir.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [attack-T1018#001] MITRE ATT&CK T1018: Remote System Discovery
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [rfc5452#027] RFC 5452: Measures for Making DNS More Resilient against Forged Answers
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [cisa-mirai#001] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
- [rfc8576#011] RFC 8576: IoT Security - State of the Art and Challenges
