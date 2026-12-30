# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A veri kümesinde yedi kayıt incelenmiştir. A0007, A0002 ve A0006 kayıtlarında yüksek oranlı ağ taşkınları ve Mirai zararlısı belirtileri gözlenmiş olup öncelikle bu kayıtlar incelenmelidir. A0005 kaydında olası bir spoofing faaliyeti, A0003 kaydında ise aktif keşif faaliyetleri tespit edilmiştir. A0001 ve A0004 kayıtları düşük riskli meşru web trafiği ile uyumludur. Cihaz kimliği, zaman damgası ve adres bilgileri bulunmadığından olaylar arasındaki kesin ilişkiler bilinmemektedir. Olasılıklar kalibre edilmemiş softmax değerleridir.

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

- TCP protokolü ve HTTPS trafiğinin kullanılması normal web trafiği karakteristikleri ile uyumlu olabilir. [A0001-E17, attack-T1071.001#001]
- Düşük paket hızı ve ölçülen zaman aşımı değerleri normal operasyonel ağ davranışı ile örtüşmektedir. [A0001-E03, A0001-E04, rfc4732#063]

### A0002

- Yüksek paket oranı ve yoğun paket sayısı doğrudan ağ taşkını faaliyetleriyle uyumlu olabilir. [A0002-E04, A0002-E38, attack-T1498.001#001]
- Sabit ve küçük paket boyutları ile yüksek trafik yoğunluğu hedef sistemin kaynaklarını tüketmeye yönelik bir saldırı göstergesi olabilir. [A0002-E33, cisa-ddos#005]

### A0003

- SYN ve RST bayraklarının birlikte gözlenmesi aktif tarama ve keşif faaliyetleri ile uyumlu olabilir. [A0003-E13, A0003-E15, attack-T1595#001]
- Düşük paket hızı ve küçük paket boyutları ağ üzerinde port veya varlık keşfi yapıldığını gösterebilir. [A0003-E04, attack-T1018#001]

### A0004

- HTTPS protokolü ve ACK bayrağının aktif olması meşru web trafiği özellikleriyle uyumlu olabilir. [A0004-E09, A0004-E17, attack-T1071.001#001]
- Ölçülen yüksek paket hızı normal trafiğin yanı sıra alternatif şüpheli durumları da işaret edebilecek düzeydedir. [A0004-E04, rfc4732#063]

### A0005

- UDP protokolünün ve ARP gibi ağ katmanı özelliklerinin gözlenmesi DHCP veya benzeri protokol spoofing faaliyetleriyle uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, attack-T1557.003#001]
- Ağ yönlendirme ve adresleme protokollerindeki bu yapılandırma potansiyel bir ortadaki adam konumlandırma girişimini destekleyebilir. [A0005-E29, attack-T1557#001]

### A0006

- Yoğun SYN bayrağı ve yüksek SYN sayımı, TCP SYN flood saldırısı veya servis tüketim taşkını ile uyumlu olabilir. [A0006-E06, A0006-E13, rfc4987#002]
- HTTP protokolüyle birlikte görülen yüksek paket hızı web servislerini hedefleyen bir hizmet dışı bırakma girişimi göstergesi olabilir. [A0006-E04, A0006-E16, attack-T1499.002#001]

### A0007

- UDP protokolünün yoğun kullanımı ve yüksek paket sayısı IoT tabanlı ağ taşkın saldırıları ile uyumlu olabilir. [A0007-E24, A0007-E38, attack-T1498.001#001]
- Zayıf kimlik doğrulama veya varsayılan parolaları hedefleyen Mirai zararlısının yayılım ve saldırı özellikleri ile bu trafik örtüşebilir. [A0007-E04, cisa-mirai#002]

## 4. Kanıtlar

### A0001

- Header_Length değeri 32 olarak ölçülmüştür. [A0001-E01]
- Time_To_Live değeri 162.4 olarak kaydedilmiştir. [A0001-E03]
- Rate değeri 432.7 seviyesindedir. [A0001-E04]
- HTTPS trafiği aktiftir. [A0001-E17]

### A0002

- Time_To_Live değeri 64 olarak ölçülmüştür. [A0002-E03]
- Rate değeri 142000 seviyesindedir. [A0002-E04]
- Maksimum paket boyutu 60 olarak ölçülmüştür. [A0002-E33]
- Paket sayısı 100 olarak belirtilmiştir. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- ack_count değeri 6'dır. [A0003-E12]
- syn_count değeri 4'tür. [A0003-E13]
- rst_count değeri 6 olarak kaydedilmiştir. [A0003-E15]

### A0004

- Time_To_Live değeri 244 olarak ölçülmüştür. [A0004-E03]
- Rate değeri 20410 seviyesindedir. [A0004-E04]
- ack_flag_number aktiftir. [A0004-E09]
- HTTPS trafiği gözlenmektedir. [A0004-E17]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- UDP trafiği baskındır. [A0005-E24]
- ARP protokolü gözlenmiştir. [A0005-E26]
- IPv katmanı aktiftir. [A0005-E29]

### A0006

- Rate değeri 14020 seviyesindedir. [A0006-E04]
- syn_flag_number değeri yüksektir. [A0006-E06]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- HTTP protokolü aktiftir. [A0006-E16]

### A0007

- Protocol Type değeri 17 olarak ölçülmüştür. [A0007-E02]
- Rate değeri 6349 seviyesindedir. [A0007-E04]
- UDP trafiği kullanılmaktadır. [A0007-E24]
- Paket sayısı 100'dür. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır; UDP protokolünün yoğun kullanımı ve yüksek paket sayısı IoT tabanlı ağ taşkın saldırıları ile uyumlu olabilir. [A0007-E04, A0007-E24, A0007-E38, attack-T1498.001#001, cisa-mirai#002] | Mirai zararlısı ve yüksek oranlı UDP taşkını şüphesi nedeniyle en yüksek önceliktir. |
| 2 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; yüksek paket oranı ve küçük paket boyutları doğrudan ağ taşkını faaliyetleri ile uyumlu olabilir. [A0002-E04, A0002-E33, A0002-E38, attack-T1498.001#001, cisa-ddos#005] | Yüksek paket oranı ve DDoS sınıfı tespiti nedeniyle kritik önceliklidir. |
| 3 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; yoğun SYN bayrağı ve yüksek paket hızı, TCP SYN flood veya servis tüketim taşkını ile uyumlu olabilir. [A0006-E04, A0006-E06, A0006-E13, A0006-E16, rfc4987#002, attack-T1499.002#001] | Yoğun SYN taşkını ve DDoS tespiti nedeniyle yüksek önceliktir. |
| 4 | A0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır; UDP ve ARP protokol özelliklerinin gözlenmesi DHCP veya benzeri protokol spoofing faaliyetleriyle uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, A0005-E29, attack-T1557.003#001, attack-T1557#001] | Spoofing ve olası ortadaki adam riski barındırmaktadır. |
| 5 | A0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır; SYN ve RST bayraklarının birlikte gözlenmesi aktif tarama ve keşif faaliyetleri ile uyumlu olabilir. [A0003-E04, A0003-E13, A0003-E15, attack-T1595#001, attack-T1018#001] | Aktif tarama ve keşif faaliyeti tespiti içermektedir. |
| 6 | A0004 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; HTTPS ve ACK bayrağının aktif olması meşru web trafiği ile uyumlu olabilir. [A0004-E04, A0004-E09, A0004-E17, rfc4732#063, attack-T1071.001#001] | Benign sınıfında olmasına rağmen alternatif şüpheli olasılıklar barındırmaktadır. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; HTTPS trafiği ve düşük paket hızı normal web trafiği karakteristikleri ile uyumlu olabilir. [A0001-E03, A0001-E04, A0001-E17, rfc4732#063, attack-T1071.001#001] | Yüksek Benign olasılığı ile en düşük risk önceliğine sahiptir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak bir zaman, oturum veya adres bilgisi bulunmadığından, farklı saldırı türlerinin birbiriyle ilişkili olduğuna dair yeterli kanıt yoktur.

## 8. Öneriler

### A0001

- Ağ izleme çerçevesi kullanarak normal trafik taban çizgisini doğrulayın. *Koşul:* Ağ genelinde anormal akışların tespiti için. [rfc4732#063]
- Çıkış web trafiğini kısıtlayın ve onaylanmış hedeflerle sınırlayın. *Koşul:* Yetkisiz dış iletişim riskine karşı. [attack-T1071.001#002]

### A0002

- Ağ izleme araçları ile trafik artışlarını ve olası bant genişliği doygunluğunu doğrulayın. *Koşul:* DDoS belirtilerinin tespiti için. [cisa-ddos#013]
- Kaynak IP adresine dayalı filtreleme ve oran sınırlaması uygulayın. *Koşul:* Servis kesintisi riskini önlemek için kritik servislerde dikkatli uygulanmalıdır. [attack-T1498#001]

### A0003

- Ağ günlüklerini inceleyerek aktif tarama ve port taraması girişimlerini doğrulayın. *Koşul:* Keşif faaliyetlerinin kapsamını belirlemek için. [attack-T1595#001]
- Gereksiz açık portları ve servisleri kapatarak saldırı yüzeyini daraltın. *Koşul:* Keşif sonrası olası istismarları önlemek için. [attack-T1595.002#001]

### A0004

- Ağ izleme araçları ile normal trafik taban çizgisini kontrol edin. *Koşul:* Anormal akışların doğrulanması için. [rfc4732#063]
- Web trafiği bileşenlerini gözlemleyin ve yetkisiz dış bağlantıları kısıtlayın. *Koşul:* Şüpheli paket hızı gözlendiğinde. [attack-T1071.001#002]

### A0005

- Ağ üzerinde yetkisiz DHCP veya ARP yönlendirme faaliyetlerini inceleyerek doğrulayın. *Koşul:* Ortadaki adam riskini tespit etmek için. [attack-T1557.003#001]
- Statik ARP kayıtları veya DHCP snooping önlemlerini etkinleştirin. *Koşul:* Ağ güvenliğini artırmak için. [attack-T1557#001]

### A0006

- Ağ izleme araçları ve sunucu kaynak kullanım metriklerini inceleyerek SYN taşkınını doğrulayın. *Koşul:* Hizmet kesintisi belirtilerini tespit etmek için. [cisa-ddos#013]
- SYN cookies mekanizmalarını etkinleştirin ve oran sınırlaması uygulayın. *Koşul:* Sunucu kaynaklarının tükenmesini önlemek için. [rfc4987#002]

### A0007

- IoT cihazlarında zayıf veya varsayılan parolaların kullanılıp kullanılmadığını denetleyin. *Koşul:* Mirai enfeksiyon riskini doğrulamak için. [cisa-mirai#002]
- Ağ geçidinde dışarıya yönelik UDP taşkın trafiğini filtreleyin. *Koşul:* Botnet yayılımını ve taşkın etkisini engellemek için. [attack-T1498.001#001]

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm, adres ve zaman bilgileri bulunmamaktadır.
- Olasılıklar kalibre edilmemiş softmax değerleridir ve kesinlik ölçüsü olarak sunulamaz.
- Özellik değerleri ham veri setinden alınmıştır ve birimleri kaynak dosyada belirtilmemiştir.
- Trafik 2023 yılında kaydedilmiştir; mevcut bilgiler bu tarih bağlamında değerlendirilmelidir.

- **A0001:** Cihaz kimliği, ürün veya zaman bilgisi bulunmadığından trafiğin bağlamı tam olarak doğrulanamamaktadır; ayrıca olasılıklar kalibre edilmemiş softmax değerleridir.
- **A0002:** DDoS ve DoS sınıfları arasındaki olasılıklar birbirine yakındır, bu da kesin bir ayrım yapmayı zorlaştırmaktadır; varış adresi ve zaman bilgisi eksiktir.
- **A0003:** Model Recon sınıfına çok yüksek olasılık vermiştir, ancak taramanın hedefi ve kökeni hakkında varlık bağlamı eksiktir.
- **A0004:** Benign sınıfı için olasılık düşük bir marjla öndedir ve Spoofing ile Recon gibi alternatif sınıfların olasılıkları da dikkate değer düzeydedir.
- **A0005:** Spoofing tahmini yüksek olsa da, cihaz kimliği veya adres bilgisi bulunmadığından hangi protokolün manipüle edildiği kesin olarak doğrulanamamaktadır.
- **A0006:** DDoS ve DoS olasılıkları arasında yakınlık bulunmaktadır; saldırının dağıtık mı yoksa tekil bir kaynaktan mı geldiği IP adresleri olmadan doğrulanamaz.
- **A0007:** Model olasılığı 1.0 olmasına rağmen, etkilenen cihazların ürün veya sürüm bilgileri bulunmadığından Mirai enfeksiyonu kesin olarak kanıtlanamaz.

## 10. Kaynaklar

- [rfc8576#056] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc8576#002] RFC 8576: IoT Security - State of the Art and Challenges
- [rfc4732#063] RFC 4732: Internet Denial-of-Service Considerations
- [attack-T1071.001#001] MITRE ATT&CK T1071.001: Web Protocols
- [attack-T1071.001#002] MITRE ATT&CK T1071.001: Web Protocols
- [cisa-ddos#005] Understanding and Responding to Distributed Denial-of-Service Attacks
- [cisa-ddos#013] Understanding and Responding to Distributed Denial-of-Service Attacks
- [rfc4987#002] RFC 4987: TCP SYN Flooding Attacks and Common Mitigations
- [attack-T1498.001#001] MITRE ATT&CK T1498.001: Direct Network Flood
- [attack-T1498#001] MITRE ATT&CK T1498: Network Denial of Service
- [attack-T1595#001] MITRE ATT&CK T1595: Active Scanning
- [attack-T1595.002#001] MITRE ATT&CK T1595.002: Vulnerability Scanning
- [attack-T1018#001] MITRE ATT&CK T1018: Remote System Discovery
- [attack-T1557.003#001] MITRE ATT&CK T1557.003: DHCP Spoofing
- [attack-T1557#001] MITRE ATT&CK T1557: Adversary-in-the-Middle
- [attack-T1499.002#001] MITRE ATT&CK T1499.002: Service Exhaustion Flood
- [cisa-mirai#002] TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets
