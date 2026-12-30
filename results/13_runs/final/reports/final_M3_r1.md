# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda BATCH-A grubuna ait yedi IDS kaydı incelenmiştir. A0002 ve A0006 yüksek rate değerleri ve yoğun SYN/paket hacimleriyle DDoS şüphesi taşımaktadır; öncelikli olarak incelenmelidir. A0007 tam olasılıkla Mirai zararlısı olarak sınıflandırılmıştır. A0003 Recon, A0005 Spoofing, A0004 ise Benign, Spoofing ve Recon sınıfları arasında belirsizlik barındırmaktadır. A0001 ise düşük rate ile güvenli (Benign) trafik olarak görünmektedir. Tüm kayıtlarda cihaz kimliği, IP adresi ve zaman bilgisi eksik olduğundan olaylar ve varlıklar doğrulanamamaktadır; olasılıklar kalibre edilmemiş softmax değerleridir.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| A0001 | Benign | 0.918 | Düşük |
| A0002 | DDoS | 0.571 | Yüksek |
| A0003 | Recon | 1.000 | Orta |
| A0004 | Benign | 0.534 | Orta |
| A0005 | Spoofing | 0.921 | Orta |
| A0006 | DDoS | 0.659 | Yüksek |
| A0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### A0001

- IDS bu kaydı Benign olarak sınıflandırmıştır; ölçülen düşük rate değeri bu durumla uyumlu olabilir. [A0001-E04]
- HTTPS ve ACK bayrağının varlığı normal bir web trafiği oturumuna işaret etmektedir. [A0001-E09, A0001-E17]

### A0002

- IDS bu kaydı DDoS olarak sınıflandırmıştır; yüksek rate değeri ve yüzlerce paketin aynı boyutta gönderilmesi bu tahmini desteklemektedir. [A0002-E04, A0002-E33, A0002-E38]
- DoS sınıfı için de yüksek bir olasılık (%42.88) bulunduğundan, iki saldırı türü arasında kararsızlık mevcuttur. [A0002-E04]

### A0003

- IDS bu kaydı Recon olarak sınıflandırmıştır ve bu sınıf için çok yüksek bir olasılık atanmıştır. [A0003-E04]
- SYN ve RST sayaçlarının varlığı port tarama veya keşif faaliyetleriyle uyumlu olabilir. [A0003-E13, A0003-E15]

### A0004

- IDS bu kaydı Benign olarak sınıflandırmıştır, ancak Spoofing ve Recon sınıfları için de önemli olasılıklar mevcuttur. [A0004-E04]
- Ölçülen rate değerinin yüksek olması normal trafik varsayımını zayıflatabilir. [A0004-E04]

### A0005

- IDS bu kaydı Spoofing olarak sınıflandırmıştır ve yüksek bir olasılık değeri vermiştir. [A0005-E04]
- UDP protokol tipinin baskın olması bu sınıflandırmayı destekleyebilir. [A0005-E24]

### A0006

- IDS bu kaydı DDoS olarak sınıflandırmıştır; yüksek SYN sayaç değeri bu tahmini güçlü bir şekilde desteklemektedir. [A0006-E13]
- DoS sınıfı da yüksek bir olasılığa (%34.14) sahip olup, hacimli trafik karakteristiğini paylaşmaktadır. [A0006-E04]

### A0007

- IDS bu kaydı tam bir olasılıkla Mirai olarak sınıflandırmıştır. [A0007-E04]
- Sabit paket boyutu ve yüksek UDP paket sayısı Mirai zararlısının yaygın tarama veya saldırı örüntüleriyle uyumlu olabilir. [A0007-E33, A0007-E38]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1'dir. [A0001-E09]
- HTTPS protokolü etkindir (1). [A0001-E17]
- Number değeri 10'dur. [A0001-E38]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür. [A0002-E04]
- Max paket boyutu 60 olarak sabittir. [A0002-E33]
- Std değeri 0 olarak ölçülmüştür. [A0002-E35]
- Number değeri 100'dür. [A0002-E38]

### A0003

- Rate değeri 419.1 olarak ölçülmüştür. [A0003-E04]
- syn_count değeri 4'tür. [A0003-E13]
- rst_count değeri 6'dır. [A0003-E15]
- Number değeri 10'dur. [A0003-E38]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1'dir. [A0004-E09]
- HTTPS protokolü etkindir (1). [A0004-E17]
- Number değeri 10'dur. [A0004-E38]

### A0005

- Protocol Type değeri 17'dir. [A0005-E02]
- Rate değeri 287.1 olarak ölçülmüştür. [A0005-E04]
- UDP protokol göstergesi 0.8'dir. [A0005-E24]
- Number değeri 10'dur. [A0005-E38]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99'dur. [A0006-E06]
- syn_count değeri 99'dur. [A0006-E13]
- Number değeri 100'dür. [A0006-E38]

### A0007

- Protocol Type değeri 17'dir. [A0007-E02]
- Rate değeri 6349.1 olarak ölçülmüştür. [A0007-E04]
- Max paket boyutu 554 olarak sabittir. [A0007-E33]
- Number değeri 100'dür. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0002 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; aşırı yüksek rate değeri (142035.4) ve 100 paketlik sabit boyutlu hacim yoğun bir saldırı ile uyumlu olabilir. [A0002-E04, A0002-E33, A0002-E38] | Aşırı yüksek rate değeri (142035.4) ve 100 paketlik hacimle kritik seviyede DDoS şüphesi taşımaktadır. |
| 2 | A0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırmıştır; yüksek rate (14019.3) ve yoğun SYN sayaçları hacimli bir saldırıya işaret etmektedir. [A0006-E04, A0006-E06, A0006-E13, A0006-E38] | Yüksek rate değeri (14019.3) ve yoğun SYN paketleri ile hacimli DDoS saldırısı göstergesidir. |
| 3 | A0007 | Yüksek | IDS bu kaydı tam olasılıkla Mirai olarak sınıflandırmıştır; sabit paket boyutu ve yüksek UDP paket sayısı zararlı örüntüleriyle uyumludur. [A0007-E02, A0007-E04, A0007-E33, A0007-E38] | Tam olasılıkla Mirai zararlısı olarak sınıflandırılmış olup yüksek UDP hacmine sahiptir. |
| 4 | A0004 | Orta | IDS bu kaydı Benign olarak sınıflandırmıştır, ancak Spoofing ve Recon sınıfları için de önemli olasılıklar bulunmaktadır; ölçülen rate değeri (20410.2) belirsizlik yaratmaktadır. [A0004-E04, A0004-E09, A0004-E17, A0004-E38] | Benign, Spoofing ve Recon sınıfları arasında model belirsizliği ve yüksek rate değeri içermektedir. |
| 5 | A0003 | Orta | IDS bu kaydı yüksek bir olasılıkla Recon olarak sınıflandırmıştır; SYN ve RST sayaçlarının varlığı port tarama faaliyetleriyle uyumlu olabilir. [A0003-E04, A0003-E13, A0003-E15, A0003-E38] | Yüksek olasılıklı Recon sınıflandırması ve port tarama göstergeleri barındırmaktadır. |
| 6 | A0005 | Orta | IDS bu kaydı yüksek bir olasılıkla Spoofing olarak sınıflandırmıştır; UDP protokolünün baskın olması bu durumla uyumlu olabilir. [A0005-E02, A0005-E04, A0005-E24, A0005-E38] | Spoofing sınıfında yüksek olasılık ve UDP protokol baskınlığı sergilemektedir. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır; ölçülen düşük rate değeri (432.7) ve HTTPS trafiği normal bir web oturumuyla uyumludur. [A0001-E04, A0001-E09, A0001-E17, A0001-E38] | Düşük rate değeri ile güvenli (Benign) web trafiği niteliğindedir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında IP adresi, zaman damgası veya oturum bilgisi bulunmadığından, uyarılar arasındaki olası ilişkiler doğrulanamamaktadır.

## 8. Öneriler

### A0001

- Trafik akışını ve bağlantı istatistiklerini izleyin. *Koşul:* Normal web trafiği olduğunun doğrulanması için
- Güvenlik duvarı günlüklerini kontrol edin. *Koşul:* Benign sınıflandırmasının teyit edilmesi durumunda

### A0002

- Hedef IP ve port üzerindeki paket akışını ve yükünü doğrulayın. *Koşul:* DDoS saldırısının kesinleşmesinden önce
- Kaynak IP adreslerine yönelik oran sınırlaması (rate limiting) uygulayın. *Koşul:* Yüksek trafik oranının anormal olduğunun doğrulanması durumunda

### A0003

- İlgili portlardaki tarama girişimlerini IDS günlüklerinden doğrulayın. *Koşul:* Keşif faaliyetinin incelenmesi için
- Şüpheli kaynak IP adreslerini geçici olarak engelleyin. *Koşul:* Tarama faaliyetinin süreklilik arz ettiğinin doğrulanması durumunda

### A0004

- Trafik özelliklerini ve paket başlıklarını derinlemesine inceleyin. *Koşul:* Benign ve Spoofing sınıfları arasındaki belirsizliği gidermek için
- Anormal trafik artışı tespit edilirse ağ segmentini izole edin. *Koşul:* Saldırı olduğunun doğrulanması durumunda

### A0005

- Paket başlıklarındaki kaynak adres doğruluğunu kontrol edin. *Koşul:* Spoofing iddiasını doğrulamak için
- UDP tabanlı sahte trafik akışını engelleyecek filtreler uygulayın. *Koşul:* Sahte adres kullanımının teyit edilmesi durumunda

### A0006

- SYN paketlerinin hedef sistem üzerindeki etkisini ve yükünü doğrulayın. *Koşul:* DDoS saldırısının doğrulanmasından önce
- SYN flood koruma mekanizmalarını (SYN cookies) etkinleştirin. *Koşul:* Saldırı akışının süreklilik gösterdiğinin doğrulanması durumunda

### A0007

- UDP tabanlı trafiğin hedef cihazlardaki varlığını doğrulayın. *Koşul:* Mirai aktivitesini incelemek için
- Zararlı imzası taşıyan UDP trafiğini güvenlik duvarında engelleyin. *Koşul:* Zararlı faaliyetin doğrulanması durumunda

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün adı ve sürüm bilgisi bulunmamaktadır.
- IP adresi, zaman damgası veya oturum bilgisi eksiktir; kayıtlar arası ilişki bilinmemektedir.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır, kesinlik ölçüsü değildir.
- Özellik değerleri ham veri setinden alınmış olup birimleri belirtilmemiştir.

- **A0001:** Cihaz kimliği, adres ve zaman bilgisi bulunmadığından trafik bağlamı belirsizdir; olasılıklar kalibre edilmemiş softmax değerleridir ve Recon sınıfına karşı düşük bir alternatif olasılık (%5.52) bulunmaktadır.
- **A0002:** DoS ve DDoS sınıfları arasında olasılıklar oldukça yakındır; ek oturum veya hedef bilgisi olmadan ayrım yapmak zordur.
- **A0003:** Yüksek olasılığa rağmen, varış adresi ve zaman bilgisi eksik olduğundan keşif faaliyetinin hedefi doğrulanamamaktadır.
- **A0004:** Benign, Spoofing ve Recon sınıfları arasında belirgin bir belirsizlik vardır; model kararsızdır.
- **A0005:** Hangi alanların veya adreslerin spoof edildiği ham veride görünmemektedir; ek ağ bağlamı gereklidir.
- **A0006:** DDoS ve DoS sınıfları arasında geçişkenlik vardır; hedef cihaz doğrulaması yapılmadan kesin bir saldırı türü söylenemez.
- **A0007:** Model olasılığı 1.0 olsa bile, cihaz kimliği ve adres bilgisi olmadığından etkilenen varlık doğrulanamaz.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
