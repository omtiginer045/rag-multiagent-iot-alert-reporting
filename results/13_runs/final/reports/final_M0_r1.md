# Olay raporu: BATCH-A

## 1. Yönetici özeti

IDS 7 kayıt için şu tahminleri verdi: Benign (2), DDoS (2), Recon (1), Spoofing (1), Mirai (1). Tahminler doğrulanmamıştır. İnceleme A0007 kaydından başlamalıdır. Cihaz, adres ve zaman bilgisi yoktur.

## 2. Kayıtlar

| Kayıt | IDS tahmini | Olasılık | Risk |
|---|---|---|---|
| A0001 | Benign | 0.918 | Düşük |
| A0002 | DDoS | 0.571 | Yüksek |
| A0003 | Recon | 1.000 | Orta |
| A0004 | Benign | 0.534 | Düşük |
| A0005 | Spoofing | 0.921 | Yüksek |
| A0006 | DDoS | 0.659 | Yüksek |
| A0007 | Mirai | 1.000 | Yüksek |

## 3. Saldırı analizi

### A0001

- IDS bu kaydı Benign olarak sınıflandırdı (olasılık 0.918); bu, doğrulanmamış bir tahmindir.
- Benign, kaydın normal trafik olarak sınıflandırıldığı anlamına gelir; IDS bu kayıt için alarm üretmemiştir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTPS, TCP, ack_flag_number. [A0001-E17, A0001-E23, A0001-E09]

### A0002

- IDS bu kaydı DDoS olarak sınıflandırdı (olasılık 0.571); bu, doğrulanmamış bir tahmindir.
- DDoS, çok sayıda kaynaktan gelen trafikle bir hizmeti çalışamaz hâle getirmeyi amaçlayan saldırı türüdür.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: TCP. [A0002-E23]

### A0003

- IDS bu kaydı Recon olarak sınıflandırdı (olasılık 1.000); bu, doğrulanmamış bir tahmindir.
- Recon, ağdaki cihazları, açık portları ya da zafiyetleri bulmaya yönelik keşif trafiğidir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: TCP, ack_flag_number, rst_flag_number. [A0003-E23, A0003-E09, A0003-E07]

### A0004

- IDS bu kaydı Benign olarak sınıflandırdı (olasılık 0.534); bu, doğrulanmamış bir tahmindir.
- Benign, kaydın normal trafik olarak sınıflandırıldığı anlamına gelir; IDS bu kayıt için alarm üretmemiştir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTPS, TCP, ack_flag_number. [A0004-E17, A0004-E23, A0004-E09]

### A0005

- IDS bu kaydı Spoofing olarak sınıflandırdı (olasılık 0.921); bu, doğrulanmamış bir tahmindir.
- Spoofing, bir cihazın kimliğini ya da adresini taklit ederek trafiği yanıltma girişimidir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: UDP. [A0005-E24]

### A0006

- IDS bu kaydı DDoS olarak sınıflandırdı (olasılık 0.659); bu, doğrulanmamış bir tahmindir.
- DDoS, çok sayıda kaynaktan gelen trafikle bir hizmeti çalışamaz hâle getirmeyi amaçlayan saldırı türüdür.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: HTTP, TCP, syn_flag_number. [A0006-E16, A0006-E23, A0006-E06]

### A0007

- IDS bu kaydı Mirai olarak sınıflandırdı (olasılık 1.000); bu, doğrulanmamış bir tahmindir.
- Mirai, zayıf parolalı IoT cihazlarını ele geçirip saldırılarda kullanan bir zararlı yazılım ailesidir.
- Değeri en az 0.5 olan protokol ve bayrak özellikleri: UDP. [A0007-E24]

## 4. Kanıtlar

### A0001

- Protocol Type = 6 [A0001-E02]
- Rate = 432.7 [A0001-E04]
- Tot size = 645.2 [A0001-E36]
- HTTPS = 1 [A0001-E17]
- TCP = 1 [A0001-E23]
- ack_flag_number = 1 [A0001-E09]

### A0002

- Protocol Type = 6 [A0002-E02]
- Rate = 142035 [A0002-E04]
- Tot size = 60 [A0002-E36]
- TCP = 1 [A0002-E23]

### A0003

- Protocol Type = 6 [A0003-E02]
- Rate = 419.1 [A0003-E04]
- Tot size = 60 [A0003-E36]
- TCP = 1 [A0003-E23]
- ack_flag_number = 0.6 [A0003-E09]
- rst_flag_number = 0.6 [A0003-E07]

### A0004

- Protocol Type = 6 [A0004-E02]
- Rate = 20410 [A0004-E04]
- Tot size = 83.1 [A0004-E36]
- HTTPS = 1 [A0004-E17]
- TCP = 1 [A0004-E23]
- ack_flag_number = 1 [A0004-E09]

### A0005

- Protocol Type = 17 [A0005-E02]
- Rate = 287.1 [A0005-E04]
- Tot size = 316.3 [A0005-E36]
- UDP = 0.8 [A0005-E24]

### A0006

- Protocol Type = 6 [A0006-E02]
- Rate = 14019 [A0006-E04]
- Tot size = 60.52 [A0006-E36]
- HTTP = 0.99 [A0006-E16]
- TCP = 1 [A0006-E23]
- syn_flag_number = 0.99 [A0006-E06]

### A0007

- Protocol Type = 17 [A0007-E02]
- Rate = 6349 [A0007-E04]
- Tot size = 554 [A0007-E36]
- UDP = 1 [A0007-E24]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 2 | A0005 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 3 | A0006 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 4 | A0002 | Yüksek | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 5 | A0003 | Orta | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 6 | A0001 | Düşük | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |
| 7 | A0004 | Düşük | Seviye yalnız tahmin edilen sınıfa göre sabit kuralla verildi; varlık bilgisi olmadığı için gerçek etki bilinmiyor. | Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Alert'lerde adres, zaman ve oturum bilgisi yok; kayıtlar arasında ilişki olup olmadığı bilinmiyor.

## 8. Öneriler

### A0001

- Kaydı normal trafik örnekleriyle karşılaştır. *Koşul:* Aynı cihazın geçmiş trafiği varsa.
- İzlemeyi sürdür; benzer kayıtlar artarsa yeniden incele. *Koşul:* Başka bir belirti yoksa.

### A0002

- Hedef hizmetin erişilebilirliğini ve trafik hacmini kontrol et. *Koşul:* Hedef cihaz belirlendikten sonra.
- Hız sınırlama ya da kaynak filtreleme uygula. *Koşul:* Trafiğin meşru olmadığı doğrulanırsa.
- İnternet sağlayıcısından trafiği üst ağda filtrelemesini iste. *Koşul:* Bağlantı kapasitesi doluyorsa.

### A0003

- Trafiğin izinli bir ağ taraması olup olmadığını kontrol et. *Koşul:* Her durumda, engellemeden önce.
- Tarama yapan kaynağın erişimini sınırla ve gereksiz açık portları kapat. *Koşul:* Tarama izinsizse.

### A0004

- Kaydı normal trafik örnekleriyle karşılaştır. *Koşul:* Aynı cihazın geçmiş trafiği varsa.
- İzlemeyi sürdür; benzer kayıtlar artarsa yeniden incele. *Koşul:* Başka bir belirti yoksa.

### A0005

- ARP ve DNS kayıtlarını beklenen değerlerle karşılaştır. *Koşul:* Yerel ağ kayıtlarına erişim varsa.
- Ağ anahtarlarında ARP denetimini ve DHCP korumasını etkinleştir. *Koşul:* Donanım destekliyorsa ve önce test edildiyse.

### A0006

- Hedef hizmetin erişilebilirliğini ve trafik hacmini kontrol et. *Koşul:* Hedef cihaz belirlendikten sonra.
- Hız sınırlama ya da kaynak filtreleme uygula. *Koşul:* Trafiğin meşru olmadığı doğrulanırsa.
- İnternet sağlayıcısından trafiği üst ağda filtrelemesini iste. *Koşul:* Bağlantı kapasitesi doluyorsa.

### A0007

- Şüpheli cihazın dışarı giden bağlantılarını incele. *Koşul:* Cihaz belirlendikten sonra.
- Cihazı ağdan yalıt, yeniden başlat ve varsayılan parolasını değiştir. *Koşul:* Zararlı yazılım belirtisi doğrulanırsa.
- Cihaz yazılımını güncelle ve kullanılmayan uzaktan erişim hizmetlerini kapat. *Koşul:* Üretici güncellemesi varsa.

## 9. Sınırlar ve belirsizlik

- Rapor sabit kurallarla üretildi; ölçümler yorumlanmadı ve dış kaynak kullanılmadı.
- IDS tahminleri yanlış olabilir; olasılıklar kalibre edilmemiştir.
- Cihaz, ürün, sürüm, adres ve zaman bilgisi yoktur; CVE değerlendirmesi yapılamaz.

- **A0001:** İkinci en yüksek olasılık Recon sınıfında (0.055). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0002:** İkinci en yüksek olasılık DoS sınıfında (0.429). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0003:** İkinci en yüksek olasılık Benign sınıfında (0.000). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0004:** İkinci en yüksek olasılık Spoofing sınıfında (0.257). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0005:** İkinci en yüksek olasılık Recon sınıfında (0.041). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0006:** İkinci en yüksek olasılık DoS sınıfında (0.341). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.
- **A0007:** İkinci en yüksek olasılık Benign sınıfında (0.000). Cihaz, adres ve zaman bilgisi olmadan tahmin doğrulanamaz.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
