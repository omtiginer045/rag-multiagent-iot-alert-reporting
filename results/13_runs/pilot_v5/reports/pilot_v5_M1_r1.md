# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda BATCH-P grubuna ait yedi IDS kaydı incelenmiştir. Kayıtlar arasında varlık, adres ve zaman bilgisi bulunmadığından doğrudan olay korelasyonu kurulamamıştır. IDS tahminleri Benign, DoS, DDoS, Recon, Web-Based, Spoofing ve Mirai sınıflarını kapsamaktadır. P0007 kaydı Mirai olarak yüksek olasılıkla sınıflandırılmıştır. Varlık bilgisi ve sürüm eksikliği nedeniyle gerçek etki doğrulanamamaktadır. İlk olarak yüksek öncelikli şüpheli trafik içeren kayıtların incelenmesi önerilir.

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

- IDS bu kaydı Benign olarak sınıflandırmıştır. [P0001-E04, P0001-E23]

### P0002

- IDS bu kaydı DoS saldırısı olarak sınıflandırmıştır. [P0002-E04, P0002-E24]

### P0003

- IDS bu kaydı Recon olarak sınıflandırmıştır. [P0003-E04, P0003-E15]

### P0004

- IDS bu kaydı Web-Based olarak sınıflandırmıştır. [P0004-E16, P0004-E04]

### P0005

- IDS bu kaydı Spoofing olarak sınıflandırmıştır. [P0005-E04, P0005-E17]

### P0006

- IDS bu kaydı DDoS olarak sınıflandırmıştır. [P0006-E04, P0006-E24]

### P0007

- IDS bu kaydı Mirai olarak sınıflandırmıştır. [P0007-E04, P0007-E02]

## 4. Kanıtlar

### P0001

- Rate değeri 80.17 olarak ölçülmüştür. [P0001-E04]
- TCP protokolü yoğunluktadır. [P0001-E23]

### P0002

- Rate değeri 21353.75 olarak ölçülmüştür. [P0002-E04]
- UDP protokolü kullanılmaktadır. [P0002-E24]

### P0003

- Rate değeri 390.79 olarak ölçülmüştür. [P0003-E04]
- rst_count değeri 9 olarak kaydedilmiştir. [P0003-E15]

### P0004

- HTTP trafiği aktiftir. [P0004-E16]
- Rate değeri 384.46 olarak ölçülmüştür. [P0004-E04]

### P0005

- Rate değeri 69.93 olarak ölçülmüştür. [P0005-E04]
- HTTPS trafiği aktiftir. [P0005-E17]

### P0006

- Rate değeri 36750.23 olarak ölçülmüştür. [P0006-E04]
- UDP protokolü kullanılmaktadır. [P0006-E24]

### P0007

- Rate değeri 2135.47 olarak ölçülmüştür. [P0007-E04]
- Protocol Type değeri 47 olarak ölçülmüştür. [P0007-E02]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0007 | Yüksek | Mirai zararlısı imzasıyla yüksek olasılıklı eşleşme göstermektedir. [P0007-E04] | Mirai zararlısı olarak yüksek olasılıkla sınıflandırılmıştır. |
| 2 | P0006 | Yüksek | Çok yüksek paket oranı dağıtık hizmet engelleme saldırısı ile uyumludur. [P0006-E04] | Çok yüksek paket oranıyla DDoS şüphesi taşımaktadır. |
| 3 | P0002 | Orta | Yüksek paket oranı DoS aktivitesiyle uyumlu olabilir ancak etki bilinmemektedir. [P0002-E04] | Yüksek oranlı UDP trafiği ile DoS şüphesi taşımaktadır. |
| 4 | P0004 | Orta | HTTP tabanlı trafik web saldırıları ile uyumlu olabilir. [P0004-E16] | Web tabanlı saldırı olasılığı barındırmaktadır. |
| 5 | P0003 | Orta | RST bayrak sayısı keşif faaliyetleriyle uyumlu olabilir. [P0003-E15] | Reconnaissance faaliyetiyle uyumlu olabilir. |
| 6 | P0005 | Orta | Spoofing sınıflandırması kimlik doğrulama veya paket manipülasyonu şüphesi doğurur. [P0005-E04] | Spoofing şüphesi bulunmaktadır. |
| 7 | P0001 | Düşük | IDS kaydı normal trafik olarak değerlendirmiştir. [P0001-E04] | Benign olarak sınıflandırılmıştır. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar aynı batch içinde yer alsa da, adres, zaman ve oturum bilgisi bulunmadığı için aralarındaki ilişki kanıtlanamamıştır.

## 8. Öneriler

### P0001

- Trafiğin normal akışta olduğunu doğrula. *Koşul:* Ağ izleme araçları aktifse.

### P0002

- İlgili port ve hedef adres üzerindeki trafik yükünü incele. *Koşul:* Ağ yavaşlığı rapor edilirse.

### P0003

- Güvenlik duvarı loglarında bağlantı denemelerini kontrol et. *Koşul:* Yetkisiz port taraması şüphesi varsa.

### P0004

- Web sunucu loglarını ve gelen istekleri incele. *Koşul:* HTTP isteklerinde anormal parametreler görülürse.

### P0005

- Ağ arayüzünde paket başlıklarını ve MAC adreslerini doğrula. *Koşul:* Kimlik doğrulama hatası alınırsa.

### P0006

- Bant genişliği kullanımını ve akış loglarını kontrol et. *Koşul:* Ağ tıkanıklığı gözlemlenirse.

### P0007

- Aktif IoT cihazlarını ve bağlantılarını Mirai belirtileri açısından tara. *Koşul:* Şüpheli dış bağlantılar tespit edilirse.

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgisi bulunmamaktadır.
- Adres, zaman ve oturum bilgisi yer almamaktadır.
- Olasılıklar kalibre edilmemiş softmax skorlarıdır.
- Özellik değerleri ham veri setindedir ve birimleri belirtilmemiştir.

- **P0001:** Varlık ve adres bilgisi eksiktir, olasılıklar kalibre edilmemiştir.
- **P0002:** Hedef sistem ve servis bilgisi bulunmamaktadır.
- **P0003:** Tarama faaliyetinin kaynağı ve kapsamı bilinmemektedir.
- **P0004:** Uygulama sunucusunun kimliği ve zafiyet durumu bilinmemektedir.
- **P0005:** Paket başlıklarındaki uyumsuzluğun kaynağı net değildir.
- **P0006:** DoS ve DDoS olasılıkları birbirine yakındır, dağıtık kaynak bilgisi yoktur.
- **P0007:** Etkilenen cihazların IoT tabanlı olup olmadığı doğrulanamamaktadır.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
