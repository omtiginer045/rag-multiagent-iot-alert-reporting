# Olay raporu: BATCH-A

## 1. Yönetici özeti

Bu raporda BATCH-A grubuna ait yedi IoT ağ trafiği kaydı incelenmiştir. IDS modelleri kayıtları Benign, DDoS, Recon, Spoofing ve Mirai olarak sınıflandırmıştır. A0002 ve A0006 yüksek paket oranları ve sabit boyutlu trafikle DDoS göstergesi taşırken, A0007 Mirai zararlısı imzalarıyla uyumlu UDP trafiği sergilemektedir. A0003 keşif faaliyetleri, A0005 ise spoofing anomalisi barındırmaktadır. A0001 ve A0004 normal web ve oturum trafiği olarak değerlendirilmiştir. Kayıtlar arasında IP adresi, zaman damgası veya oturum bilgisi bulunmadığından olaylar arası korelasyon doğrulanamamaktadır. Öncelikli olarak DDoS ve Mirai şüpheli kayıtlara müdahale edilmelidir.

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

- Dusuk paket orani ve sinirli paket sayisi normal trafik ozellikleri ile uyumludur. [A0001-E04, A0001-E38]
- ACK bayraginin aktif olmasi ve HTTPS protokolunun kullanilmasi standart web trafigini desteklemektedir. [A0001-E09, A0001-E17]

### A0002

- Yuksek paket orani ve 100 paketlik hacim yogun bir trafik akisini gostermektedir. [A0002-E04, A0002-E38]
- Paket boyutlarinin tamamen sabit ve standart sapmanin sifir olmasi otomatik bir saldiri araci ile uyumlu olabilir. [A0002-E33, A0002-E35]

### A0003

- RST ve SYN bayraklarinin karisik kullanimi anormal baglanti denemelerini gostermektedir. [A0003-E06, A0003-E07]
- Raporlanan sifirlama sayisi kesif amacli taramalarla uyumlu olabilir. [A0003-E15]

### A0004

- Yuksek paket oranina ragmen ACK bayraginin varligi normal oturum trafigiyle uyumlu olabilir. [A0004-E04, A0004-E09]
- HTTPS protokolunun kullanilmasi guvenli web trafigine isaret etmektedir. [A0004-E17]

### A0005

- UDP protokolunun baskin olmasi ve protokol tipi degeri kimlik dogrulama anomalileri ile uyumlu olabilir. [A0005-E02, A0005-E24]
- Standart sapma degerindeki yuksek degiskenlik duzensiz paket boyutlarini gostermektedir. [A0005-E35]

### A0006

- Yogun SYN bayragi kullanimi ve yuksek SYN sayisi DDoS saldiri kaliplariyla uyumludur. [A0006-E06, A0006-E13]
- Yuksek paket orani ve 100 paketlik hacim ani trafik yuklenmesini desteklemektedir. [A0006-E04, A0006-E38]

### A0007

- UDP protokolunun kullanimi ve sabit paket boyutu Mirai zararlisi imzalariyla uyumlu olabilir. [A0007-E24, A0007-E33]
- Yuksek paket orani ve paket sayisi yogun bir UDP trafigine isaret etmektedir. [A0007-E04, A0007-E38]

## 4. Kanıtlar

### A0001

- Rate degeri 432.7 olarak olculmustur. [A0001-E04]
- ack_flag_number degeri 1 olarak belirlenmistir. [A0001-E09]
- HTTPS protokolu 1 degeri ile aktiftir. [A0001-E17]
- Number degeri 10 olarak raporlanmistir. [A0001-E38]

### A0002

- Rate degeri 142035.4 olarak olculmustur. [A0002-E04]
- Max paket boyutu 60 olarak sabittir. [A0002-E33]
- Std degeri 0 olarak olculmustur. [A0002-E35]
- Number degeri 100 olarak raporlanmistir. [A0002-E38]

### A0003

- Rate degeri 419.1 olarak olculmustur. [A0003-E04]
- syn_flag_number degeri 0.4 olarak kaydedilmistir. [A0003-E06]
- rst_flag_number degeri 0.6 olarak kaydedilmistir. [A0003-E07]
- rst_count degeri 6 olarak raporlanmistir. [A0003-E15]

### A0004

- Rate degeri 20410.2 olarak olculmustur. [A0004-E04]
- ack_flag_number degeri 1 olarak belirlenmistir. [A0004-E09]
- HTTPS protokolu 1 olarak aktiftir. [A0004-E17]
- Ortalama paket boyutu 83.1 olarak olculmustur. [A0004-E34]

### A0005

- Protocol Type degeri 17 olarak olculmustur. [A0005-E02]
- UDP protokol alani 0.8 olarak raporlanmistir. [A0005-E24]
- ARP protokol alani 0.1 olarak kaydedilmistir. [A0005-E26]
- Std degeri 397.6 olarak olculmustur. [A0005-E35]

### A0006

- Rate degeri 14019.3 olarak olculmustur. [A0006-E04]
- syn_flag_number degeri 0.99 olarak olculmustur. [A0006-E06]
- syn_count degeri 99 olarak raporlanmistir. [A0006-E13]
- Number degeri 100 olarak belirtilmistir. [A0006-E38]

### A0007

- Rate degeri 6349.1 olarak olculmustur. [A0007-E04]
- UDP protokolu 1 olarak aktiftir. [A0007-E24]
- Max paket boyutu 554 olarak sabittir. [A0007-E33]
- Number degeri 100 olarak raporlanmistir. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0002 | Yüksek | IDS bu kaydi DDoS olarak siniflandirmistir; olculen cok yuksek paket orani ve tamamen sabit paket boyutlari yogun bir saldiri ile uyumlu olabilir. [A0002-E04, A0002-E33, A0002-E35, A0002-E38] | Cok yuksek paket orani ve tamamen sabit paket boyutlariyla yogun DDoS saldiri gostergesi tasımaktadir. |
| 2 | A0006 | Yüksek | IDS bu kaydi DDoS olarak siniflandirmistir; yogun SYN bayragi kullanimi, yuksek SYN sayisi ve paket orani ani trafik yuklenmesi ile uyumludur. [A0006-E04, A0006-E06, A0006-E13, A0006-E38] | Yuksek paket hizi ve yogun SYN bayragi kullanimi ile aktif DDoS yuku barindirmaktadir. |
| 3 | A0007 | Yüksek | IDS bu kaydi Mirai olarak siniflandirmistir; UDP protokolunun kullanimi ve sabit paket boyutu zararli imzalariyla uyumlu olabilir. [A0007-E04, A0007-E24, A0007-E33, A0007-E38] | Mirai zararlisina ait yuksek oranli sabit boyutlu UDP trafigi tespiti icermektedir. |
| 4 | A0003 | Orta | IDS bu kaydi Recon olarak siniflandirmistir; RST ve SYN bayraklarinin karisik kullanimi ve sifirlama sayisi kesif amacli taramalarla uyumlu olabilir. [A0003-E04, A0003-E06, A0003-E07, A0003-E15] | Karisik SYN ve RST bayraklari ile potansiyel kesif faaliyetleri barindirmaktadir. |
| 5 | A0005 | Orta | IDS bu kaydi Spoofing olarak siniflandirmistir; UDP protokolunun baskin olmasi ve standart sapma degerindeki degiskenlik kimlik dogrulama anomalileri ile uyumlu olabilir. [A0005-E02, A0005-E24, A0005-E26, A0005-E35] | UDP baskinligi ve yuksek standart sapma ile kimlik dogrulama ve spoofing anomalisi gostermektedir. |
| 6 | A0001 | Düşük | IDS bu kaydi Benign olarak siniflandirmistir ve olculen paket orani ile HTTPS protokolu normal web trafigiyle uyumludur. Varlık bilgisi bulunmamaktadir. [A0001-E04, A0001-E09, A0001-E17, A0001-E38] | Dusuk oranli ve normal HTTPS ozellikli benign trafik kaydidir. |
| 7 | A0004 | Düşük | IDS bu kaydi Benign olarak siniflandirmistir; yuksek paket oranina ragmen ACK bayraginin varligi ve HTTPS kullanimi normal oturum trafigiyle uyumlu olabilir. [A0004-E04, A0004-E09, A0004-E17, A0004-E34] | Yuksek oranli ancak normal oturum gostergelerine sahip benign trafik kaydidir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayitlar arasinda IP adresi, zaman damgasi veya oturum bilgisi bulunmadigindan aralarindaki iliski dogrulanamamaktadir.

## 8. Öneriler

### A0001

- Standart ag trafigi izleme araclarıyla baglanti surekliligini gozlemleyin. *Koşul:* Trafik hacminde anormal bir artis gozlenirse uygulanir.

### A0002

- Etkilenen IP adresleri veya kaynak portlar icin ag akis loglarini dogrulayin. *Koşul:* Saldiri belirtileri netlesmeden once trafik kaynagi dogrulanmalidir.
- Kaynak IP adresleri uzerinden gelen asiri talepleri sinirlandirmak icin rate limiting uygulayin. *Koşul:* Yuksek trafik akisinin servisi aksattigi dogrulanirsa uygulanir.

### A0003

- Guvenlik duvari loglarini inceleyerek hedef port taramalarini arastirin. *Koşul:* Tarama faaliyetinin surekliligi dogrulanmalidir.
- Supheli port taramasi gerceklestiren kaynak IP adreslerini gecici olarak bloke edin. *Koşul:* Tarama faaliyetinin kotu niyetli oldugu teyit edilirse uygulanir.

### A0004

- Oturum performansini ve paket iletim oranlarini izleyin. *Koşul:* Ag tikanikligi gozlemlendiginde uygulanir.

### A0005

- ARP ve UDP trafik loglarini inceleyerek adres uyusmazliklarini kontrol edin. *Koşul:* Kimlik dogrulama hatasi suphesi dogrulanmalidir.
- Ag segmentindeki ARP tablosu butunlugunu dogrulayin. *Koşul:* Spoofing faaliyeti teknik olarak teyit edilirse uygulanir.

### A0006

- SYN flood koruma mekanizmalarinin aktif olup olmadigini kontrol edin. *Koşul:* Yuksek SYN paket oraninin sistemi etkiledigi dogrulanmalidir.
- SYN cookies ozelligini etkinlestirin veya SYN rate limiting uygulayin. *Koşul:* DoS saldirisi etkileri dogrulanirsa uygulanir.

### A0007

- Etkilenen cihazlarin firmware ve zararli yazilim tarama loglarini inceleyin. *Koşul:* Cihaz kimligi tespit edilmeden once varlik envanteri dogrulanmalidir.
- Zararli iletisim kurdugu belirlenen IP adreslerine yonelik ag erisimini engelleyin. *Koşul:* Mirai enfeksiyonu ve dis baglanti teyit edilirse uygulanir.

## 9. Sınırlar ve belirsizlik

- Varlik kimligi, urun, surum ve IP adresi bilgileri bulunmamaktadir.
- Zaman damgasi veya oturum bilgisi eksik oldugundan kayitlar arasindaki zamansal iliski bilinmemektedir.
- Model olasiliklari kalibre edilmemis softmax skorlaridir ve kesinlik olcusu olarak degerlendirilemez.
- Ozellik degerleri ham veri setinden alinmis olup birimleri belirtilmemistir.
- Kayitlarin bir kismi IDS tarafindan dogrudan alarm olarak uretilmemis, cevrimdizi gozlem olarak kaydedilmistir.

- **A0001:** Model olasiligi yuksek olsa da skor kalibre edilmemistir ve varlik kimligi bilinmemektedir.
- **A0002:** DoS sinifi ile arasindaki olasilik farki dusuktur; ag baglami ve zaman bilgisi eksiktir.
- **A0003:** Model skoru yuksek olsa da cihaz veya adres bilgisi olmadigindan kesif faaliyeti kesin olarak dogrulanamaz.
- **A0004:** Spoofing ve Recon siniflari da dikkate deger olasiliklara sahiptir, bu da tahminde belirsizlik yaratmaktadir.
- **A0005:** Model spoofing sinifina yuksek olasilik verse de adres ve varlik bilgisi eksiktir.
- **A0006:** DoS sinifi da yuksek olasiliga sahiptir ve zaman damgasi eksikligi olayin kapsamini sinirlamaktadir.
- **A0007:** Model olasiligi tam 1.0 olsa da bu skor kalibre edilmemistir ve cihaz dogrulamasi gereklidir.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
