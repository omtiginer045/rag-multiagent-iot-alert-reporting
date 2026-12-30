# Olay raporu: BATCH-P

## 1. Yönetici özeti

Bu raporda, BATCH-P grubuna ait yedi IDS kaydı incelenmiştir. P0002 ve P0006 kayıtlarında yüksek hızlı DoS/DDoS saldırı göstergeleri, P0007 kaydında ise Mirai zararlı yazılım aktivitesi tespit edilmiştir. P0003 port taraması, P0004 web tabanlı trafik ve P0005 olası sahtecilik belirtileri göstermektedir. P0001 ise güvenli olarak etiketlenmiştir. Varlık kimliği, zaman ve adres bilgileri eksik olduğundan etkiler tam olarak değerlendirilememektedir. Öncelikli olarak yüksek oranlı DoS/DDoS ve Mirai uyarılarının doğrulanması gerekmektedir.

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

- Rate degeri 80.17 olarak dusuk olculmustur ve olagan trafik seviyesiyle uyumludur. [P0001-E04]
- Model kaydi yuzde 69.96 olasilikla Benign olarak siniflandirmistir. [P0001-E01]

### P0002

- Rate degeri 21353.75 olarak cok yuksek olculmustur ve DoS saldiri potansiyelini desteklemektedir. [P0002-E04]
- UDP protokolunun kullanim orani 1 olarak gozlenmistir. [P0002-E24]

### P0003

- Sifirlama bayragi orani 0.9 ve sayisi 9 olarak olculmustur, bu da port taramasi ile uyumludur. [P0003-E07, P0003-E15]
- Model kaydi yuzde 99.96 olasilikla Recon olarak siniflandirmistir. [P0003-E04]

### P0004

- HTTP protokol degeri 1 olarak olculmustur ve web tabanli trafigkle dogrudan uyumludur. [P0004-E16]
- Model kaydi yuzde 98.2 olasilikla Web-Based olarak siniflandirmistir. [P0004-E04]

### P0005

- Model kaydi yuzde 99.98 olasilikla Spoofing olarak siniflandirmistir. [P0005-E04]
- HTTPS ve TCP bayraklari sifreli trafik uzerinden sahtecilik ihtimalini isaret edebilir. [P0005-E09, P0005-E17]

### P0006

- Rate degeri 36750.23 olarak son derece yuksek olculmustur ve DDoS saldirisi ile uyumludur. [P0006-E04]
- UDP protokolu ve 100 paketlik yogun akis taarruz gostergesidir. [P0006-E24, P0006-E38]

### P0007

- Protokol tipi 47 ve toplam veri hacmi 58136 olarak olculmustur, Mirai karakteristigiyle uyumludur. [P0007-E02, P0007-E31]
- Model kaydi tam guvenle Mirai olarak siniflandirmistir. [P0007-E04]

## 4. Kanıtlar

### P0001

- Header_Length degeri 25.6 olarak olculmustur. [P0001-E01]
- Rate degeri 80.17 olarak olculmustur. [P0001-E04]
- HTTPS degeri 0.8 olarak olculmustur. [P0001-E17]
- TCP degeri 0.8 olarak olculmustur. [P0001-E23]

### P0002

- Header_Length degeri 8 olarak olculmustur. [P0002-E01]
- Rate degeri 21353.75 olarak olculmustur. [P0002-E04]
- UDP degeri 1 olarak olculmustur. [P0002-E24]
- AVG degeri 60 olarak olculmustur. [P0002-E34]

### P0003

- Rate degeri 390.79 olarak olculmustur. [P0003-E04]
- rst_flag_number degeri 0.9 olarak olculmustur. [P0003-E07]
- rst_count degeri 9 olarak olculmustur. [P0003-E15]
- TCP degeri 1 olarak olculmustur. [P0003-E23]

### P0004

- Rate degeri 384.46 olarak olculmustur. [P0004-E04]
- HTTP degeri 1 olarak olculmustur. [P0004-E16]
- TCP degeri 1 olarak olculmustur. [P0004-E23]
- Max degeri 645 olarak olculmustur. [P0004-E33]

### P0005

- Rate degeri 69.93 olarak olculmustur. [P0005-E04]
- ack_flag_number degeri 1 olarak olculmustur. [P0005-E09]
- HTTPS degeri 1 olarak olculmustur. [P0005-E17]
- TCP degeri 1 olarak olculmustur. [P0005-E23]

### P0006

- Rate degeri 36750.23 olarak olculmustur. [P0006-E04]
- UDP degeri 1 olarak olculmustur. [P0006-E24]
- AVG degeri 60 olarak olculmustur. [P0006-E34]
- Number degeri 100 olarak olculmustur. [P0006-E38]

### P0007

- Protocol Type degeri 47 olarak olculmustur. [P0007-E02]
- Rate degeri 2135.47 olarak olculmustur. [P0007-E04]
- IPv degeri 0.98 olarak olculmustur. [P0007-E29]
- Tot sum degeri 58136 olarak olculmustur. [P0007-E31]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | P0006 | Yüksek | Asiri yuksek paket hizi ve UDP trafigi dagitik hizmet engelleme saldirisi gostergesidir. [P0006-E04, P0006-E24] | Cok yuksek trafik hizi ve DDoS gostergeleri nedeniyle onceliklidir. |
| 2 | P0002 | Yüksek | Yuksek paket orani ve UDP akisi DoS saldirisi ile uyumludur. [P0002-E04, P0002-E24] | Yuksek hizli DoS saldiri potansiyeli tasimaktadir. |
| 3 | P0007 | Yüksek | Mirai zararalisina ozgu trafik kaliplari yuksek risk olusturmaktadir. [P0007-E02, P0007-E31] | Mirai zararli yazilim aktivitesi tespiti icermektedir. |
| 4 | P0003 | Orta | Yogun TCP reset bayraklari kesif faaliyeti suphesi dogurmaktadir. [P0003-E07, P0003-E15] | Port taramasi ve kesif faaliyeti belirtisi gostermektedir. |
| 5 | P0004 | Orta | HTTP odakli trafik gozlenmistir, web tabanli saldiri riski bulunmaktadir. [P0004-E04, P0004-E16] | Web tabanli trafik anomalisi barindirmaktadir. |
| 6 | P0005 | Orta | IDS Spoofing tahmini yapmistir ancak ek ag dogrulamasi gereklidir. [P0005-E09, P0005-E17] | Olasi spoofing faaliyeti icermektedir. |
| 7 | P0001 | Düşük | Trafik normal gorunmektedir ve IDS tarafindan guvenli olarak siniflandirilmistir. [P0001-E01, P0001-E04] | Benign olarak siniflandirilmis normal trafik kaydidir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayitlar arasinda zaman, IP adresi veya oturum bilgisi bulunmadigindan aralarindaki iliski dogrulanamamistir.

## 8. Öneriler

### P0001

- Rutin ag izleme faaliyetlerine devam edilsin. *Koşul:* Anormal trafik artisi gozlenmedigi surece ek islem gerekmez.

### P0002

- UDP trafigi sinirlandirilmali ve kaynak adresler incelenmelidir. *Koşul:* Ag performansinda dusus gozleniyorsa.

### P0003

- Guvenlik duvari kayitlari incelenerek dis taramalar kontrol edilmelidir. *Koşul:* Tekrarlayan TCP baglanti denemeleri dogrulanirsa.

### P0004

- Web sunucu loglari ve WAF uyarilari gozden gecirilmelidir. *Koşul:* Anormal HTTP istekleri tespit edilirse.

### P0005

- Ag katmaninda ARP ve IP eslesmeleri kontrol edilmelidir. *Koşul:* Sahte MAC veya IP uyumsuzlugu dogrulanirsa.

### P0006

- DDoS koruma onlemleri devreye sokulmali ve supheli UDP akislari filtrelenmelidir. *Koşul:* Bant genisligi doygunlugu dogrulanirsa.

### P0007

- IoT cihazlarinin paralolari ve ag baglantilari kontrol edilmelidir. *Koşul:* Zararli bulasan cihazlar tespit edildiginde karantinaya alinmalidir.

## 9. Sınırlar ve belirsizlik

- Varlik kimligi, urun ve surum bilgileri mevcut degildir.
- Zaman damgasi ve IP adresleri bulunmadigindan olaylar arasi korelasyon sinirlidir.
- Olasilik degerleri kalibre edilmemis raw softmax skorlaridir.
- Ozellik degerleri hammadde veri setindendir ve birimleri belirtilmemistir.

- **P0001:** Varlik ve zaman bilgisi bulunmamaktadir; Recon sinifi icin yuzde 27.6 olasilik ikincil bir ihtimal olarak mevcuttur.
- **P0002:** Hedef varlik ve adres bilgisi eksiktir; DoS ile DDoS ayrimi yapilamamaktadir.
- **P0003:** Taramayi yapan kaynak IP adresi ve hedef portlar bilinmemektedir.
- **P0004:** Web isteklerinin icerigi ve payload detaylari bilinmemektedir.
- **P0005:** Kimlik dogrulama veya IP cakismasi kaniti ham veride dogrulanmamistir.
- **P0006:** Saldirinin tek bir kaynakli mi yoksa dagitik mi oldugu IP verisi olmadan kesinlestirilemez.
- **P0007:** Etkilenen IoT cihazlarinin marka ve surum bilgisi bulunmamaktadir.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
