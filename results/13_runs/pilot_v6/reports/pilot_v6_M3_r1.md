# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda, BATCH-P topluluğuna ait yedi IDS kaydı incelenmiştir. P0006 ve P0002 kayıtları aşırı yüksek paket oranlarıyla DDoS ve DoS saldırılarına işaret ederken, P0007 kaydı Mirai botnet aktivitesiyle uyumludur. P0003, P0004 ve P0005 sırasıyla keşif, web tabanlı ve sahtecilik faaliyetleri olarak sınıflandırılmıştır; P0001 ise normal (Benign) olarak değerlendirilmiştir. Varlık kimliği, IP adresi ve zaman damgası bilgileri eksik olduğundan olaylar arası ilişki doğrulanamamaktadır. Öncelikli olarak yüksek oranlı taarruz kayıtlarının (P0006, P0002) ağ ve güvenlik duvarı loglarından incelenmesi gerekmektedir.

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

- Rate değerinin düşük olması yoğun bir trafik akışıyla çelişmektedir ve normal trafik olasılığını desteklemektedir. [P0001-E04]
- HTTPS ve TCP kullanım oranlarının yüksek olması standart web tabanlı normal etkinliklerle uyumludur. [P0001-E17, P0001-E23]

### P0002

- Rate değerinin yüksekliği, DoS saldırılarıyla uyumlu olabilecek yoğun bir paket akışına işaret etmektedir. [P0002-E04]
- UDP protokolünün tam oranla kullanılması ve standart sapmanın sıfır olması, tek tip ve hızlı bir paket taarruzunu desteklemektedir. [P0002-E24, P0002-E35]

### P0003

- RST bayrak sayısı ve oranının yüksek olması, bağlantı reddetme ve port tarama faaliyetleriyle uyumlu olabilir. [P0003-E07, P0003-E15]
- Rate değerinin orta seviyede ölçülmesi düzenli bir yoklama trafiğini desteklemektedir. [P0003-E04]

### P0004

- HTTP özelliğinin aktif olması, trafiğin web tabanlı uygulamalarla doğrudan ilişkili olduğunu göstermektedir. [P0004-E16]
- Rate ve maksimum paket boyutu değerleri tipik web istek trafiği nitelikleriyle uyumludur. [P0004-E04, P0004-E33]

### P0005

- ACK bayrak oranının tam olması oturum içi iletişimin varlığına işaret eder ancak tek başına sahtecilik kanıtı sunmaz. [P0005-E09]
- Rate değerinin düşük ölçülmesi, yoğun bir saldırıdan ziyade normal veya taklit edilen düşük hızlı bir trafiği düşündürmektedir. [P0005-E04]

### P0006

- Rate değerinin aşırı yüksek olması dağıtık veya yoğun bir taarruz trafiğiyle uyumludur. [P0006-E04]
- DoS sınıfı ile arasındaki olasılık farkı çok azdır, bu da tek veya çok kaynaklı olmasının özelliklerden tam ayırt edilemediğini gösterir. [P0006-E04]

### P0007

- Protokol tipinin 47 olması Mirai botnet varyantlarının sıklıkla kullandığı tünelleme yapılarıyla uyumlu olabilir. [P0007-E02]
- Rate değerinin orta-yüksek seviyede ölçülmesi bir botnet aktivite yoğunluğunu desteklemektedir. [P0007-E04]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- HTTPS kullanım oranı 0.8 olarak kaydedilmiştir. [P0001-E17]
- TCP protokolü 0.8 oranında gözlenmiştir. [P0001-E23]

### P0002

- Rate değeri 21353.75 olarak çok yüksek ölçülmüştür. [P0002-E04]
- UDP protokolü tam oranla (1) kullanılmaktadır. [P0002-E24]
- Standart sapma (Std) değeri 0 olarak ölçülmüştür. [P0002-E35]

### P0003

- rst_flag_number değeri 0.9 olarak gözlenmiştir. [P0003-E07]
- rst_count değeri 9 olarak kaydedilmiştir. [P0003-E15]
- Rate değeri 390.79 olarak ölçülmüştür. [P0003-E04]

### P0004

- HTTP protokol özelliği 1 olarak ölçülmüştür. [P0004-E16]
- Rate değeri 384.47 olarak kaydedilmiştir. [P0004-E04]
- Maksimum paket boyutu 645 birimdir. [P0004-E33]

### P0005

- ack_flag_number değeri 1 olarak gözlenmiştir. [P0005-E09]
- HTTPS protokol özelliği 1 olarak kaydedilmiştir. [P0005-E17]
- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]

### P0006

- Rate değeri 36750.23 olarak aşırı yüksek ölçülmüştür. [P0006-E04]
- UDP protokolü tam oranla (1) kullanılmaktadır. [P0006-E24]
- Standart sapma (Std) değeri 0 olarak gözlenmiştir. [P0006-E35]

### P0007

- Protokol tipi 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.47 olarak kaydedilmiştir. [P0007-E04]
- Maksimum paket boyutu 592 birimdir. [P0007-E33]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır. Rate değerinin 36750.2 gibi aşırı yüksek olması ve UDP protokolünün tam oranla kullanılması yoğun bir taarruzla uyumludur. [P0006-E04, P0006-E24, P0006-E35] | Rate değerinin 36750.2 gibi aşırı yüksek olması ve DDoS/DoS olasılıklarının zirvede yer alması nedeniyle en yüksek önceliğe sahiptir. |
| 2 | P0002 | Yüksek | IDS bu kaydı DoS olarak sınıflandırmıştır. Rate değerinin 21353.7 gibi aşırı yüksek ölçülmesi ve UDP protokolünün tam oranla kullanılması yoğun bir taarruzla uyumlu olabilir. Varlık bilgisi olmadığından etki bilinmemektedir. [P0002-E04, P0002-E24, P0002-E35] | Rate değerinin 21353.7 gibi çok yüksek ölçülmesi ve DoS taarruzuna işaret etmesi nedeniyle ikinci önceliklidir. |
| 3 | P0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırmıştır. Protokol tipinin 47 olması ve Rate değerinin 2135.4 olarak ölçülmesi botnet aktivitesiyle uyumlu olabilir. Varlık bilgisi eksiktir. [P0007-E02, P0007-E04, P0007-E33] | Mirai sınıfı için 1.0 olasılık üretilmesi ve protokol 47 kullanımı botnet riskini öne çıkarmaktadır. |
| 4 | P0003 | Orta | IDS bu kaydı Recon olarak sınıflandırmıştır. RST bayrak sayısı ve oranının yüksek olması port tarama faaliyetleriyle uyumlu olabilir. Varlık bilgisi bulunmadığından etki sınırlıdır. [P0003-E04, P0003-E07, P0003-E15] | Recon sınıfı için yüksek olasılıkla port tarama faaliyetine işaret etmektedir. |
| 5 | P0004 | Orta | IDS bu kaydı Web-Based olarak sınıflandırmıştır. HTTP protokolünün aktif olması ve paket boyutları web trafiğiyle uyumludur; ancak zararlı istek içerip içermediği bilinmemektedir. [P0004-E04, P0004-E16, P0004-E33] | Web-Based sınıfı yüksek olasılık barındırmakta olup uygulama katmanı incelemesi gerektirir. |
| 6 | P0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırmıştır. Rate değerinin 69.93 gibi düşük ölçülmesi yoğun bir saldırıdan ziyade düşük hızlı bir trafiği düşündürmektedir. Adres bağlamı eksiktir. [P0005-E04, P0005-E09, P0005-E17] | Spoofing sınıfı yüksek olasılıkla tahmin edilse de Rate değeri düşüktür. |
| 7 | P0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; Rate değeri 80.17 olarak düşük ölçülmüştür ve HTTPS ile TCP oranları normal web trafiğiyle uyumludur. Varlık bilgisi olmadığından gerçek etki bilinmemektedir. [P0001-E04, P0001-E17, P0001-E23] | Benign olarak sınıflandırılmış olup en düşük risk profiline sahiptir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında adres, zaman damgası veya oturum bilgisi bulunmamaktadır; aynı batch içerisinde yer almaları ve benzer tahminler üretmeleri aralarında doğrulanmış bir olay ilişkisi olduğunu kanıtlamaz.

## 8. Öneriler

### P0001

- Trafiğin normal web kullanımına ait olup olmadığını ağ loglarından doğrulayın. *Koşul:* İnceleme sırasında
- Benign olarak sınıflandırılan bu akış için ek bir önlem gerekmemektedir. *Koşul:* Trafik normalliği doğrulandıktan sonra

### P0002

- Kaynak IP adreslerini ve paket akış hızını güvenlik duvarı loglarından doğrulayın. *Koşul:* Saldırı şüphesini doğrulamak için
- Şüpheli UDP trafiğini sınırlandırmak için oran sınırlama (rate limiting) kurallarını gözden geçirin. *Koşul:* DoS saldırısı doğrulandıktan sonra

### P0003

- Hedef portlardaki bağlantı reddetme oranlarını ve tarama kaynaklarını ağ izleme araçlarıyla doğrulayın. *Koşul:* Keşif faaliyetini doğrulamak için
- İlgili kaynak IP adreslerini güvenlik duvarında geçici olarak engelleyin. *Koşul:* Tarama faaliyeti kesinleştiğinde ve kritik hizmetleri etkilemeyecekse

### P0004

- HTTP istek içeriklerini ve uygulama katmanı loglarını inceleyerek zararlı parametreleri doğrulayın. *Koşul:* Web tabanlı saldırı olasılığını doğrulamak için
- Web uygulama güvenlik duvarı (WAF) kurallarını güncelleyin ve anomalileri bloke edin. *Koşul:* Zararlı istekler tespit edildikten sonra

### P0005

- Paket başlıklarındaki IP ve MAC adres tutarsızlıklarını ağ analiz araçlarıyla doğrulayın. *Koşul:* Sahtecilik iddiasını doğrulamak için
- IP kaynak doğrulama mekanizmalarının etkinliğini kontrol edin. *Koşul:* Sahtecilik doğrulandıktan sonra

### P0006

- Farklı kaynak IP adreslerinden gelen UDP paket dağılımını analiz ederek trafiğin dağıtık olup olmadığını doğrulayın. *Koşul:* Saldırı türünü netleştirmek için
- DDoS koruma servislerini veya akış filtreleme kurallarını devreye sokun. *Koşul:* Saldırı teyit edildiğinde ve ağ tıkanıklığı gözlendiğinde

### P0007

- İlgili cihazların ağ trafiğinde protokol 47 kullanımını ve payload örneklerini inceleyerek botnet belirtilerini doğrulayın. *Koşul:* Mirai enfeksiyonunu doğrulamak için
- Şüpheli cihazları ağdan izole edin ve zararlı yazılım taraması gerçekleştirin. *Koşul:* Enfeksiyon doğrulandıktan sonra

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- Adres, zaman damgası ve oturum bilgisi bulunmadığından kayıtlar arası korelasyon kurulamamaktadır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak sunulamaz.
- Özellik değerleri ham veri seti değerleridir ve kaynak dosyada birimleri belirtilmemiştir.
- IDS tahminleri doğrulanmış olaylar olmayıp model çıkarımlarıdır.

- **P0001:** Model Benign sınıfını 0.70 olasılıkla tahmin etmiştir, ancak Recon sınıfı için 0.2765 oranında ikinci bir olasılık bulunmaktadır. Trafiğin normal mi yoksa hafif bir keşif faaliyeti mi olduğunu netleştirmek için zaman damgası ve oturum bağlamı gereklidir.
- **P0002:** Model DoS sınıfını 0.69 olasılıkla öngörmüş olsa da DDoS olasılığı da 0.3099 seviyesindedir. Saldırının tek kaynaktan mı yoksa dağıtık bir yapıdan mı geldiğini doğrulamak için kaynak IP bilgisi gereklidir.
- **P0003:** Model Recon sınıfı için yüksek bir olasılık üretmiştir ancak hedef varlığın ve taranan port aralığının doğrulanması için ek oturum bilgisi gereklidir.
- **P0004:** Model Web-Based sınıfını yüksek olasılıkla tahmin etmiştir; ancak HTTP trafiğinin içeriğinde zararlı bir istek (örn. SQL injection) olup olmadığını anlamak için uygulama katmanı logları gereklidir.
- **P0005:** Model Spoofing sınıfı için yüksek olasılık verse de, IP and MAC adres bağlamı bulunmadığından sahteciliğin türü ve kaynağı doğrulanamamaktadır.
- **P0006:** DDoS ve DoS sınıflarının olasılıkları birbirine çok yakındır (0.5222 ve 0.4777). Trafiğin gerçekten dağıtık olduğunu doğrulamak için farklı kaynak IP adreslerinin varlığı gereklidir.
- **P0007:** Model sınıflandırmada kesin bir olasılık üretse de, etkilenen cihazların Mirai enfeksiyonu geçirdiğini doğrulamak için cihaz kimliği ve payload analizi gereklidir.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
