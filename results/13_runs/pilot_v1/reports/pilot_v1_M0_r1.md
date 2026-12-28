# Olay raporu: BATCH-P

## 1. Yönetici özeti

IDS 7 kayıt için şu tahminleri verdi: Benign (1), DoS (1), Recon (1), Web-Based (1), Spoofing (1), DDoS (1), Mirai (1). Tahminler doğrulanmamıştır. İnceleme P0007 kaydından başlamalıdır. Cihaz, adres ve zaman bilgisi yoktur.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| P0001 | Benign | 0.700 | Düşük |
| P0002 | DoS | 0.690 | Yüksek |
| P0003 | Recon | 1.000 | Orta |
| P0004 | Web-Based | 0.982 | Yüksek |
| P0005 | Spoofing | 1.000 | Yüksek |
| P0006 | DDoS | 0.522 | Yüksek |
| P0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### P0001

- IDS bu kaydı Benign olarak sınıflandırdı (olasılık 0.700); bu, doğrulanmamış bir tahmindir.
- Benign, kaydın normal trafik olarak sınıflandırıldığı anlamına gelir; IDS bu kayıt için alarm üretmemiştir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTPS, TCP, ack_flag_number. [P0001-E17, P0001-E23, P0001-E09]

### P0002

- IDS bu kaydı DoS olarak sınıflandırdı (olasılık 0.690); bu, doğrulanmamış bir tahmindir.
- DoS, bir hizmeti aşırı trafik ya da istekle çalışamaz hâle getirmeyi amaçlayan saldırı türüdür.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: UDP. [P0002-E24]

### P0003

- IDS bu kaydı Recon olarak sınıflandırdı (olasılık 1.000); bu, doğrulanmamış bir tahmindir.
- Recon, ağdaki cihazları, açık portları ya da zafiyetleri bulmaya yönelik keşif trafiğidir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: TCP, ack_flag_number, rst_flag_number. [P0003-E23, P0003-E09, P0003-E07]

### P0004

- IDS bu kaydı Web-Based olarak sınıflandırdı (olasılık 0.982); bu, doğrulanmamış bir tahmindir.
- Web-Based, web uygulamalarındaki açıkları hedefleyen saldırıları kapsar.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTP, TCP, ack_flag_number. [P0004-E16, P0004-E23, P0004-E09]

### P0005

- IDS bu kaydı Spoofing olarak sınıflandırdı (olasılık 1.000); bu, doğrulanmamış bir tahmindir.
- Spoofing, bir cihazın kimliğini ya da adresini taklit ederek trafiği yanıltma girişimidir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTPS, TCP, ack_flag_number. [P0005-E17, P0005-E23, P0005-E09]

### P0006

- IDS bu kaydı DDoS olarak sınıflandırdı (olasılık 0.522); bu, doğrulanmamış bir tahmindir.
- DDoS, çok sayıda kaynaktan gelen trafikle bir hizmeti çalışamaz hâle getirmeyi amaçlayan saldırı türüdür.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: UDP. [P0006-E24]

### P0007

- IDS bu kaydı Mirai olarak sınıflandırdı (olasılık 1.000); bu, doğrulanmamış bir tahmindir.
- Mirai, zayıf parolalı IoT cihazlarını ele geçirip saldırılarda kullanan bir zararlı yazılım ailesidir.

## 4. Kanıtlar

### P0001

- Protocol Type = 6 [P0001-E02]
- Rate = 80.17 [P0001-E04]
- Tot size = 535.5 [P0001-E36]
- HTTPS = 0.8 [P0001-E17]
- TCP = 0.8 [P0001-E23]
- ack_flag_number = 0.8 [P0001-E09]

### P0002

- Protocol Type = 17 [P0002-E02]
- Rate = 2.135e+04 [P0002-E04]
- Tot size = 60 [P0002-E36]
- UDP = 1 [P0002-E24]

### P0003

- Protocol Type = 6 [P0003-E02]
- Rate = 390.8 [P0003-E04]
- Tot size = 60 [P0003-E36]
- TCP = 1 [P0003-E23]
- ack_flag_number = 0.9 [P0003-E09]
- rst_flag_number = 0.9 [P0003-E07]

### P0004

- Protocol Type = 6 [P0004-E02]
- Rate = 384.5 [P0004-E04]
- Tot size = 158.4 [P0004-E36]
- HTTP = 1 [P0004-E16]
- TCP = 1 [P0004-E23]
- ack_flag_number = 0.9 [P0004-E09]

### P0005

- Protocol Type = 6 [P0005-E02]
- Rate = 69.93 [P0005-E04]
- Tot size = 407.5 [P0005-E36]
- HTTPS = 1 [P0005-E17]
- TCP = 1 [P0005-E23]
- ack_flag_number = 1 [P0005-E09]

### P0006

- Protocol Type = 17 [P0006-E02]
- Rate = 3.675e+04 [P0006-E04]
- Tot size = 60 [P0006-E36]
- UDP = 1 [P0006-E24]

### P0007

- Protocol Type = 47 [P0007-E02]
- Rate = 2135 [P0007-E04]
- Tot size = 581.4 [P0007-E36]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0007 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 2 | P0005 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 3 | P0004 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 4 | P0002 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 5 | P0006 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 6 | P0003 | Orta | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 7 | P0001 | Düşük | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Alert'lerde adres, zaman ve oturum bilgisi yok; kayıtlar arasında ilişki olup olmadığı bilinmiyor.

## 8. Öneriler

### P0001

- Kaydı normal trafik örnekleriyle karşılaştır. *Koşul:* Aynı cihazın geçmiş trafiği varsa.
- İzlemeyi sürdür; benzer kayıtlar artarsa yeniden incele. *Koşul:* Başka bir belirti yoksa.

### P0002

- Hedef hizmetin erişilebilirliğini ve kaynak kullanımını kontrol et. *Koşul:* Hedef cihaz belirlendikten sonra.
- Trafiği üreten kaynağı sınırla ya da engelle. *Koşul:* Kaynağın meşru olmadığı doğrulanırsa.

### P0003

- Trafiğin izinli bir ağ taraması olup olmadığını kontrol et. *Koşul:* Her durumda, engellemeden önce.
- Tarama yapan kaynağın erişimini sınırla ve gereksiz açık portları kapat. *Koşul:* Tarama izinsizse.

### P0004

- Web sunucusu ve uygulama kayıtlarında olağan dışı istek ara. *Koşul:* Hedef uygulama belirlendikten sonra.
- Girdi doğrulamasını gözden geçir ve web uygulaması güvenlik duvarı kuralı ekle. *Koşul:* Zararlı istek doğrulanırsa.

### P0005

- ARP ve DNS kayıtlarını beklenen değerlerle karşılaştır. *Koşul:* Yerel ağ kayıtlarına erişim varsa.
- Ağ anahtarlarında ARP denetimini ve DHCP korumasını etkinleştir. *Koşul:* Donanım destekliyorsa ve önce test edildiyse.

### P0006

- Hedef hizmetin erişilebilirliğini ve trafik hacmini kontrol et. *Koşul:* Hedef cihaz belirlendikten sonra.
- Hız sınırlama ya da kaynak filtreleme uygula. *Koşul:* Trafiğin meşru olmadığı doğrulanırsa.
- İnternet sağlayıcısından trafiği üst ağda filtrelemesini iste. *Koşul:* Bağlantı kapasitesi doluyorsa.

### P0007

- Şüpheli cihazın dışarı giden bağlantılarını incele. *Koşul:* Cihaz belirlendikten sonra.
- Cihazı ağdan yalıt, yeniden başlat ve varsayılan parolasını değiştir. *Koşul:* Zararlı yazılım belirtisi doğrulanırsa.
- Cihaz yazılımını güncelle ve kullanılmayan uzaktan erişim hizmetlerini kapat. *Koşul:* Üretici güncellemesi varsa.

## 9. Sınırlar ve belirsizlik

- Rapor sabit kurallarla üretildi; ölçümler yorumlanmadı ve dış kaynak kullanılmadı.
- IDS tahminleri yanlış olabilir; olasılıklar kalibre edilmemiştir.
- Cihaz, ürün, sürüm, adres ve zaman bilgisi yoktur; CVE değerlendirmesi yapılamaz.

- **P0001:** İkinci en yüksek olasılık Recon sınıfında (0.277). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0002:** İkinci en yüksek olasılık DDoS sınıfında (0.310). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0003:** İkinci en yüksek olasılık Benign sınıfında (0.000). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0004:** İkinci en yüksek olasılık Recon sınıfında (0.017). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0005:** İkinci en yüksek olasılık Benign sınıfında (0.000). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0006:** İkinci en yüksek olasılık DoS sınıfında (0.478). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **P0007:** İkinci en yüksek olasılık Benign sınıfında (0.000). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
