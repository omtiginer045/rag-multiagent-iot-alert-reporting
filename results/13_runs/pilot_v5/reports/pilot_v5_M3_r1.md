# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda bir IoT IDS tarafından üretilen yedi kayıt incelenmiştir. Kayıtlarda Benign, DoS, Recon, Web-Based, Spoofing, DDoS ve Mirai sınıflarında tahminler gözlenmiştir. En yüksek öncelikli riskler aşırı yüksek trafik oranına sahip DDoS (P0006) ve Mirai (P0007) uyarılarıdır. Cihaz kimliği, zaman damgası ve adres bilgileri bulunmamaktadır; olasılıklar kalibre edilmemiş softmax değerleridir.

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

- IDS bu kaydı Benign olarak sınıflandırdı. [P0001-E04, P0001-E23]

### P0002

- IDS bu kaydı DoS olarak sınıflandırdı. [P0002-E04, P0002-E24]

### P0003

- IDS bu kaydı Recon olarak sınıflandırdı. [P0003-E07, P0003-E15]

### P0004

- IDS bu kaydı Web-Based olarak sınıflandırdı. [P0004-E16, P0004-E04]

### P0005

- IDS bu kaydı Spoofing olarak sınıflandırdı. [P0005-E09, P0005-E17]

### P0006

- IDS bu kaydı DDoS olarak sınıflandırdı ancak DoS ile yakın olasılıktadır. [P0006-E04, P0006-E24]

### P0007

- IDS bu kaydı Mirai olarak sınıflandırdı. [P0007-E02, P0007-E04]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- TCP protokol oranı 0.8 düzeyindedir. [P0001-E23]

### P0002

- Rate değeri 21353.75 olarak ölçülmüştür. [P0002-E04]
- UDP protokol oranı 1 olarak bildirilmiştir. [P0002-E24]

### P0003

- rst_flag_number değeri 0.9 olarak ölçülmüştür. [P0003-E07]
- rst_count değeri 9'dur. [P0003-E15]

### P0004

- HTTP protokolü etkindir. [P0004-E16]
- Rate değeri 384.46 olarak ölçülmüştür. [P0004-E04]

### P0005

- ack_flag_number değeri 1'dir. [P0005-E09]
- HTTPS protokol oranı 1 olarak ölçülmüştür. [P0005-E17]

### P0006

- Rate değeri 36750.23 olarak ölçülmüştür. [P0006-E04]
- UDP protokol oranı 1'dir. [P0006-E24]

### P0007

- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]
- Rate değeri 2135.47 olarak bildirilmiştir. [P0007-E04]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | IDS bu kaydı DDoS olarak sınıflandırdı. Aşırı yüksek trafik oranı (36750.23) ve UDP protokolü bulunmaktadır. [P0006-E04, P0006-E24] | Aşırı yüksek trafik oranı (36750.23) ile DDoS şüphesi barındırmaktadır. |
| 2 | P0007 | Yüksek | IDS bu kaydı Mirai olarak sınıflandırdı. Protokol tipi 47 ve yüksek paket oranı botnet faaliyetini işaret edebilir. [P0007-E02, P0007-E04] | Mirai botnet imzası ve yüksek olasılık içermektedir. |
| 3 | P0002 | Orta | IDS bu kaydı DoS olarak sınıflandırdı. Yüksek Rate (21353.75) ve UDP protokolü gözlendi. [P0002-E04, P0002-E24] | Yüksek oranlı DoS saldırısı potansiyeli taşımaktadır. |
| 4 | P0004 | Orta | IDS bu kaydı Web-Based olarak sınıflandırdı. HTTP protokolünün etkin olduğu ve rate değerinin 384.46 olduğu görüldü. [P0004-E04, P0004-E16] | Web tabanlı saldırı göstergeleri barındırmaktadır. |
| 5 | P0005 | Orta | IDS bu kaydı Spoofing olarak sınıflandırdı. HTTPS ve ack bayrakları yüksek oranlarda ölçüldü. [P0005-E09, P0005-E17] | Spoofing sınıflandırması ve yüksek flag oranları vardır. |
| 6 | P0003 | Orta | IDS bu kaydı Recon olarak sınıflandırdı. RST bayrak sayısı ve oranı tarama faaliyetine işaret edebilir. [P0003-E07, P0003-E15] | Recon (tarama) faaliyeti şüphesi bulunmaktadır. |
| 7 | P0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırdı. Rate değeri 80.17 ve TCP protokolü 0.8 olarak ölçüldü. [P0001-E04, P0001-E23] | Benign (normal) olarak sınıflandırılmış düşük riskli kayıttır. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında adres, zaman damgası veya oturum bilgisi bulunmadığından ilişki bilinmemektedir.

## 8. Öneriler

### P0001

- Normal trafik akışını izlemeye devam edin. *Koşul:* Cihaz kimliği veya ek anomali doğrulanmadığı sürece işlem gerekmez.

### P0002

- Hedef varlık üzerinde UDP trafik yoğunluğunu ve paket oranını doğrulayın. *Koşul:* Ağ performansında yavaşlama gözlendiğinde uygulanmalıdır.
- Gerekirse şüpheli UDP kaynak adresleri için geçici hız sınırlaması (rate limiting) uygulayın. *Koşul:* DoS saldırısı teyit edilirse.

### P0003

- Port tarama faaliyetlerini güvenlik duvarı loglarından inceleyin. *Koşul:* Ağ taraması şüphesi doğrulanmalıdır.
- İlgili portlar için erişim kısıtlamalarını gözden geçirin. *Koşul:* Yetkisiz tarama tespit edilirse.

### P0004

- Web sunucu loglarını ve HTTP isteklerini inceleyin. *Koşul:* Web tabanlı saldırı belirtileri doğrulanmalıdır.
- WAF kurallarını güncelleyin. *Koşul:* Zararlı istek kalıpları tespit edilirse.

### P0005

- ARP ve IP doğrulama mekanizmalarını kontrol edin. *Koşul:* Sahtecilik iddiası doğrulanmalıdır.
- Ağ segmentasyonunu ve MAC adres bağlamını inceleyin. *Koşul:* Spoofing faaliyeti teyit edilirse.

### P0006

- DDoS koruma sistemlerini ve akış verilerini acilen kontrol edin. *Koşul:* Yüksek trafik anında hizmet kesintisi riski doğrulanmalıdır.
- Şüpheli trafik kaynaklarını engellemek için trafik filtrelemesi uygulayın. *Koşul:* DDoS saldırısı kesinleştiğinde.

### P0007

- IoT cihazlarının ağ bağlantılarını ve iletişim kurdukları adresleri inceleyin. *Koşul:* Zararlı yazılım bulaşma riski doğrulanmalıdır.
- Etkilenen cihazları ağdan izole edin ve bellenim güncellemelerini kontrol edin. *Koşul:* Mirai enfeksiyonu teyit edilirse.

## 9. Sınırlar ve belirsizlik

- Cihaz kimliği, ürün, sürüm ve adres bilgileri mevcut değildir.
- Zaman damgası ve oturum bilgisi bulunmadığından kayıtlar arası ilişki bilinmemektedir.
- Olasılıklar kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak sunulamaz.
- Özellik değerleri ham veri seti değerleridir, birimleri kaynak dosyada belirtilmemiştir.

- **P0001:** Olasılıklar kalibre edilmemiş softmax skorlarıdır, adres ve zaman bilgisi bulunmamaktadır.
- **P0002:** DDoS sınıfı ile yakın olasılık içermektedir, cihaz kimliği bilinmemektedir.
- **P0003:** Alternatif sınıfların olasılıkları çok düşüktür, ancak ağ bağlamı eksiktir.
- **P0004:** Gerçek bir web tabanlı saldırının doğrulanması için oturum bilgisi gereklidir.
- **P0005:** Adres ve zaman bilgisi olmadığı için sahtecilik iddiası doğrulanamaz.
- **P0006:** DDoS ve DoS sınıflarının olasılıkları birbirine çok yakındır.
- **P0007:** Ürün ve sürüm bilgisi bilinmediğinden Mirai imzası kesinleştirilemez.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
