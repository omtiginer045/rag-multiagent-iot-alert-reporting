# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A kapsamında 7 kayıt incelenmiştir. A0002, A0006 ve A0007 kayıtları yüksek oranlı DDoS ve Mirai botnet faaliyetleriyle uyumlu şüpheli trafik göstermektedir. A0003 kaydı port tarama (Recon) belirtileri taşırken, A0005 kaydı spoofing şüphesi içermektedir. A0001 ve A0004 normal (Benign) sınıflandırılmıştır ancak A0004 yüksek trafik hızı barındırmaktadır. Varlık ve zaman damgası bilgisi bulunmadığından olaylar arası kesin ilişki kurulamamaktadır. Öncelikli olarak yüksek riskli DDoS ve Mirai kayıtlarına odaklanılmalı, ağ bant genişliği ve UDP/SYN akışları denetlenmelidir.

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

- Rate değerinin 432.7 olması ve ACK bayrağının aktif bulunması normal trafik karakteristikleriyle uyumlu olabilir. [A0001-E04, A0001-E09]
- HTTPS trafiğinin varlığı ve ortalama paket boyutunun 645.2 olması, standart web trafiği belirtisi olarak değerlendirilebilir. [A0001-E17, A0001-E34]

### A0002

- Rate değerinin çok yüksek olması ve IAT süresinin kısa olması yoğun bir trafik akışına işaret etmektedir. [A0002-E04, A0002-E37]
- Paket boyutlarının ve varyansın 0 olması, monoton paket yapısının DDoS saldırılarıyla uyumlu olabileceğini gösterir. [A0002-E33, A0002-E38]

### A0003

- SYN ve RST bayraklarının ve sayaçlarının eş zamanlı varlığı port tarama faaliyetleriyle uyumlu olabilir. [A0003-E06, A0003-E15]
- Paket boyutlarının 60 bayt seviyesinde sabit kalması keşif amaçlı küçük sorgu trafiğini desteklemektedir. [A0003-E32]

### A0004

- Rate değerinin 20410.2 olması ve IAT süresinin kısa olması normal trafiğe kıyasla yüksek yoğunluk gösterse de model bunu Benign olarak değerlendirmiştir. [A0004-E04, A0004-E37]
- Spoofing ve Recon sınıflarının olasılıkları sırasıyla 0.2574 ve 0.2032 ile dikkate değer seviyededir. [A0004-E04]

### A0005

- UDP protokolünün baskın olması ve başlık özelliklerinin dağılımı Spoofing sınıflandırmasını desteklemektedir. [A0005-E02, A0005-E24]
- Paket boyutlarının değişkenliği tek tip olmayan bir trafik yapısına işaret eder. [A0005-E35]

### A0006

- SYN bayraklarının ve sayısının çok yüksek olması SYN tabanlı DDoS veya sel saldırılarıyla uyumludur. [A0006-E06, A0006-E13]
- HTTP oranının yüksekliği, saldırının web servislerini hedef alabileceğini düşündürmektedir. [A0006-E16]

### A0007

- UDP protokolünün tam baskınlığı ve sabit paket boyutları Mirai zararlısının karakteristik UDP sel imzalarıyla uyumludur. [A0007-E24, A0007-E32]
- Model olasılığının tam 1.0 olması bu kayıt için tipik bir botnet trafiği modeline tam uyum gösterdiğini belirtir. [A0007-E38]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak belirlenmiştir. [A0001-E09]
- HTTPS protokolü etkin (1) olarak görülmektedir. [A0001-E17]
- Ortalama paket boyutu 645.2 olarak ölçülmüştür. [A0001-E34]

### A0002

- Rate değeri 142035.3 olarak ölçülmüştür. [A0002-E04]
- Maksimum paket boyutu 60 olarak sabittir. [A0002-E33]
- Paketler arası süre (IAT) 0.000007041 olarak çok düşüktür. [A0002-E37]
- Paket sayısı 100 olarak kaydedilmiştir. [A0002-E38]

### A0003

- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E07]
- syn_count değeri 4 adettir. [A0003-E13]
- rst_count değeri 6 adettir. [A0003-E15]
- Minimum paket boyutu 60 bayttır. [A0003-E32]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak belirlenmiştir. [A0004-E09]
- HTTPS protokolü aktiftir. [A0004-E17]
- IAT değeri 0.00004909 olarak kaydedilmiştir. [A0004-E37]

### A0005

- Protocol Type 17 (UDP) olarak kaydedilmiştir. [A0005-E02]
- UDP protokol oranı 0.8 olarak yüksektir. [A0005-E24]
- IPv göstergesi 0.9 seviyesindedir. [A0005-E29]
- Ortalama paket boyutu 316.3 olarak ölçülmüştür. [A0005-E34]
- Standart sapma 397.6 olarak ölçülmüştür. [A0005-E35]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99 olarak ölçülmüştür. [A0006-E06]
- syn_count değeri 99 adettir. [A0006-E13]
- HTTP protokol göstergesi 0.99 olarak kaydedilmiştir. [A0006-E16]

### A0007

- Protocol Type 17 (UDP) olarak kaydedilmiştir. [A0007-E02]
- UDP protokolü tam oranla (1) aktiftir. [A0007-E24]
- Min paket boyutu 554 olarak sabittir. [A0007-E32]
- Paket sayısı 100 olarak kaydedilmiştir. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Mirai botnet imzasıyla tam eşleşen UDP trafiği yüksek risk taşımaktadır. [A0007-E24, A0007-E32] | Mirai botnet sınıfı için tam olasılık ve yüksek hacimli UDP trafiği barındırmaktadır. |
| 2 | A0006 | Yüksek | Yoğun SYN paketleri ve yüksek trafik oranı aktif bir DDoS tehdidine işaret etmektedir. [A0006-E04, A0006-E06] | Yoğun SYN bayrakları ile yüksek oranlı DDoS şüphesi içermektedir. |
| 3 | A0002 | Yüksek | Yüksek trafik oranı ve kısa IAT süreleri potansiyel bir DDoS saldırısına işaret etmektedir. [A0002-E04, A0002-E37] | Çok yüksek trafik hızı ve kısa IAT süreleri ile DDoS belirtisi göstermektedir. |
| 4 | A0005 | Yüksek | Yüksek olasılıklı Spoofing tahmini, kimlik veya adres sahteciliği riskini işaret eder. [A0005-E02, A0005-E24] | Yüksek olasılıklı Spoofing sınıflandırmasına sahiptir. |
| 5 | A0003 | Orta | Yüksek olasılıklı keşif (Recon) sınıflandırması port tarama faaliyetine işaret etmektedir. [A0003-E06, A0003-E15] | Port tarama (Recon) faaliyetleriyle uyumlu bayrak dağılımı barındırmaktadır. |
| 6 | A0004 | Orta | Yüksek paket oranı ve alternatif sınıfların olasılıkları şüpheli trafik barındırabileceğini göstermektedir. [A0004-E04] | Normal sınıflandırılsa da yüksek hız ve alternatif şüpheli olasılıklar içermektedir. |
| 7 | A0001 | Düşük | IDS kaydı normal (Benign) olarak sınıflandırmıştır ve ölçümler olağan dışı bir tehdit göstermemektedir. [A0001-E04, A0001-E17] | Normal (Benign) trafik olarak yüksek olasılıkla sınıflandırılmıştır. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında zaman damgası, IP adresi veya oturum bilgisi bulunmadığından, aynı batch içerisinde yer almaları doğrudan bir saldırı korelasyonu için yeterli kanıt oluşturmamaktadır.

## 8. Öneriler

### A0001

- Trafik akışının olağan seviyelerde seyrettiğini izleyin. *Koşul:* Ağ izleme sistemleri aktifken

### A0002

- Ağ bant genişliğini ve gelen paket oranını inceleyin. *Koşul:* Şüpheli trafik artışı gözlemlendiğinde
- Gerekirse hız sınırlama veya filtreleme uygulayın. *Koşul:* Hizmet kesintisi riski değerlendirildikten sonra

### A0003

- Güvenlik duvarı loglarını tarama faaliyetleri açısından inceleyin. *Koşul:* İlgili IP adresleri tespit edildiğinde

### A0004

- Trafik akışındaki ani hız artışlarını ve bayrak dağılımlarını denetleyin. *Koşul:* Ağ performansında dalgalanma olduğunda

### A0005

- Paket başlıklarını ve kaynak IP doğrulamalarını kontrol edin. *Koşul:* Sahte trafik şüphesi doğrulandığında

### A0006

- SYN flood koruma mekanizmalarını ve web sunucu yükünü denetleyin. *Koşul:* Ağ performansında yavaşlama tespit edildiğinde

### A0007

- IoT cihazlarının ağ segmentini izole edin ve anormal UDP trafiğini bloklayın. *Koşul:* Zararlı trafik kaynağı tespit edildiğinde

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- Adres, zaman damgası ve oturum bilgisi bulunmadığından kayıtlar arası ilişki doğrulanamamaktadır.
- Olasılık değerleri kalibre edilmemiş softmax skorlarıdır.
- Özellik değerleri ham veri setinden alınmış olup birimleri belirtilmemiştir.
- IDS tahminleri doğrulanmış olaylar olmayıp model çıkışlarıdır.

- **A0001:** Varlık bilgisi ve zaman damgası bulunmadığından trafik bağlamı kesin olarak bilinmemektedir; düşük olasılıklı Recon veya Spoofing ihtimalleri doğrulanamamaktadır.
- **A0002:** DoS ve DDoS sınıfları arasında olasılıklar yakın olup, hedef varlık ve adres bilgisi eksiktir.
- **A0003:** Saldırının kaynağı ve hedefi bilinmemekte olup, taramanın yetkisiz bir keşif mi yoksa rutin bir denetim mi olduğu belirsizdir.
- **A0004:** Model olasılıkları dağılım gösterdiğinden trafik karakteristiği kesin olarak normal değildir.
- **A0005:** Adres ve varlık bilgisi olmadığından IP veya protokol sahteciliğinin gerçek hedefi doğrulanamamaktadır.
- **A0006:** DoS sınıfı da önemli bir olasılığa sahip olup, saldırının hacmi ve etki alanı bilinmemektedir.
- **A0007:** Cihaz kimliği ve sürüm bilgisi bulunmadığından enfekte olan IoT cihazı doğrulanamamaktadır.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
