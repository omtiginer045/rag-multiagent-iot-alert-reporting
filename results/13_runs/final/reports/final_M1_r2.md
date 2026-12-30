# Olay raporu: BATCH-A

## 1. Yönetici özeti

BATCH-A veri kümesinde yedi kayıt incelenmiştir. A0007 ve A0006 kayıtları sırasıyla Mirai ve DDoS şüphesiyle en yüksek risk önceliğine sahiptir. A0002, A0003 ve A0005 kayıtlarında DDoS, Keşif ve Spoofing potansiyeli gözlenmiştir. A0001 ve A0004 kayıtları genel olarak Benign sınıflandırılmıştır. Varlık, adres ve zaman bilgisi bulunmadığından gerçek etki ve olaylar arası ilişki bilinmemektedir. Öncelikli olarak yüksek riskli potansiyel barındıran A0007 ve A0006 kayıtlarının ağ günlükleri incelenmelidir.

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

- Rate değerinin düşük olması yoğun olmayan trafikle uyumlu olabilir. [A0001-E04]
- ACK bayrağının ve HTTPS protokolünün aktif olması normal web trafiğini destekleyebilir. [A0001-E09, A0001-E17]

### A0002

- Yüksek paket oranı ve düşük paket aralığı yoğun trafik atağı ile uyumlu olabilir. [A0002-E04, A0002-E37]
- Küçük paket boyutları ve yüksek paket sayısı DDoS sınıflandırmasını destekleyebilir. [A0002-E34, A0002-E38]

### A0003

- Sıfırlama ve SYN bayraklarının varlığı keşif faaliyetleriyle uyumlu olabilir. [A0003-E06, A0003-E07]
- Sabit ve küçük paket boyutları tarama amaçlı trafik modelini destekleyebilir. [A0003-E33]

### A0004

- Orta düzey rate ve HTTPS kullanımı benign sınıfını destekleyebilir. [A0004-E04, A0004-E17]
- Alternatif sınıfların (Spoofing ve Recon) düşük olmayan olasılıkları tamamen güvenli olmadığını gösterebilir. [A0004-E04]

### A0005

- UDP protokolünün ağırlıklı olması spoofing tahmini ile uyumlu olabilir. [A0005-E02, A0005-E24]
- IP ve LLC özellik değerleri ağ katmanı anomalileriyle uyumlu olabilir. [A0005-E29]

### A0006

- Yüksek SYN sayısı ve oranı DDoS sınıflandırmasını güçlü bir şekilde destekleyebilir. [A0006-E06, A0006-E13]
- Yüksek paket oranı yoğun trafik saldırısı ile uyumlu olabilir. [A0006-E04, A0006-E38]

### A0007

- UDP protokolü ve yüksek paket boyutları Mirai botnet trafiği ile uyumlu olabilir. [A0007-E02, A0007-E24]
- Toplam paket boyutu ve sayısı botnet kaynaklı yoğun veri akışını destekleyebilir. [A0007-E31, A0007-E38]

## 4. Kanıtlar

### A0001

- Rate değeri 432.7 olarak ölçülmüştür. [A0001-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0001-E09]
- HTTPS değeri 1 olarak ölçülmüştür. [A0001-E17]
- AVG değeri 645.2 olarak ölçülmüştür. [A0001-E34]

### A0002

- Rate değeri 142035.4 olarak ölçülmüştür. [A0002-E04]
- AVG değeri 60 olarak ölçülmüştür. [A0002-E34]
- IAT değeri 7.0401e-06 olarak ölçülmüştür. [A0002-E37]
- Number değeri 100 olarak ölçülmüştür. [A0002-E38]

### A0003

- syn_flag_number değeri 0.4 olarak ölçülmüştür. [A0003-E06]
- rst_flag_number değeri 0.6 olarak ölçülmüştür. [A0003-E07]
- rst_count değeri 6 olarak ölçülmüştür. [A0003-E15]
- Max paket boyutu 60 olarak ölçülmüştür. [A0003-E33]

### A0004

- Rate değeri 20410.2 olarak ölçülmüştür. [A0004-E04]
- ack_flag_number değeri 1 olarak ölçülmüştür. [A0004-E09]
- HTTPS değeri 1 olarak ölçülmüştür. [A0004-E17]
- IAT değeri 4.909e-05 olarak ölçülmüştür. [A0004-E37]

### A0005

- Protocol Type değeri 17 olarak ölçülmüştür. [A0005-E02]
- UDP değeri 0.8 olarak ölçülmüştür. [A0005-E24]
- IPv değeri 0.9 olarak ölçülmüştür. [A0005-E29]
- AVG değeri 316.3 olarak ölçülmüştür. [A0005-E34]

### A0006

- Rate değeri 14019.3 olarak ölçülmüştür. [A0006-E04]
- syn_flag_number değeri 0.99 olarak ölçülmüştür. [A0006-E06]
- syn_count değeri 99 olarak ölçülmüştür. [A0006-E13]
- Number değeri 100 olarak ölçülmüştür. [A0006-E38]

### A0007

- Protocol Type değeri 17 olarak ölçülmüştür. [A0007-E02]
- UDP değeri 1 olarak ölçülmüştür. [A0007-E24]
- Tot sum değeri 55400 olarak ölçülmüştür. [A0007-E31]
- Number değeri 100 olarak ölçülmüştür. [A0007-E38]

## 5. Tehdit bilgisi

CVE adayı yok.

## 6. Risk değerlendirmesi

| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |
|---|---|---|---|---|
| 1 | A0007 | Yüksek | Mirai botnet imzası yüksek riskli bir zararlı aktivite potansiyeli taşır. [A0007-E24, A0007-E31] | Mirai botnet tespiti ve yüksek UDP hacmi nedeniyle kritik risk taşır. |
| 2 | A0006 | Yüksek | Yoğun SYN paketleri ve yüksek oran ciddi bir DDoS saldırı girişimine işaret eder. [A0006-E06, A0006-E13] | DDoS tespiti ve yoğun SYN paket sayısı nedeniyle yüksek önceliklidir. |
| 3 | A0002 | Yüksek | Yüksek paket oranı ve DDoS sınıfı tahmini ciddi bir trafik yüküne işaret edebilir. [A0002-E04, A0002-E38] | DDoS tespiti ve yüksek paket oranı nedeniyle yüksek risklidir. |
| 4 | A0003 | Orta | Keşif faaliyeti potansiyeli taşımaktadır, ancak varlık etkisi bilinmiyor. [A0003-E06, A0003-E07] | Recon tespiti ve tarama işaretleri barındırmaktadır. |
| 5 | A0005 | Orta | Spoofing tespiti yüksek olasılıklıdır ancak hedef etki bilinmiyor. [A0005-E24, A0005-E29] | Spoofing tespiti ve UDP ağırlıklı trafik sergilemektedir. |
| 6 | A0004 | Düşük | IDS kaydı Benign olarak sınıflandırmıştır. [A0004-E17] | Benign sınıflandırılmıştır ancak alternatif risk olasılıkları içermektedir. |
| 7 | A0001 | Düşük | IDS bu kaydı Benign olarak sınıflandırmıştır ve anormal bir risk belirtisi yoktur. [A0001-E04] | Benign sınıflandırılmıştır ve düşük risk profiline sahiptir. |

## 7. Kayıtlar arası ilişki

**Bilinmiyor.** Kayıtlar arasında ortak bir varlık, adres veya zaman bilgisi bulunmadığından olaylar arası ilişki doğrulanamamıştır.

## 8. Öneriler

### A0001

- Normal ağ trafiği gözlemlerini sürdürün. *Koşul:* Herhangi bir anormal durum doğrulanırsa

### A0002

- Trafik akışını ve paket oranını detaylı inceleyin. *Koşul:* Yüksek trafik yükü doğrulanırsa

### A0003

- Ağ tarama loglarını ve bağlantı denemelerini inceleyin. *Koşul:* Keşif faaliyeti doğrulanırsa

### A0004

- İlgili oturum parametrelerini kontrol edin. *Koşul:* Anormal trafik akışı gözlemlenirse

### A0005

- UDP tabanlı trafik akışlarını ve paket başlıklarını inceleyin. *Koşul:* Sahtecilik belirtileri doğrulanırsa

### A0006

- SYNflood koruma mekanizmalarını ve firewall loglarını denetleyin. *Koşul:* Saldırı aktivitesi doğrulanırsa

### A0007

- IoT cihazlarının ağ bağlantılarını ve UDP trafiğini izole edin. *Koşul:* Botnet aktivitesi doğrulanırsa

## 9. Sınırlar ve belirsizlik

- Varlık kimliği, ürün ve sürüm bilgileri mevcut değildir.
- Adres, zaman damgası veya oturum bilgisi bulunmamaktadır; kayıtlar arası ilişki bilinmemektedir.
- Olasılıklar kalibre edilmemiş softmax skorlarıdır ve kesinlik ölçüsü olarak sunulamaz.
- Özellik değerleri ham veri setinden alınmıştır ve birimleri belirtilmemiştir.
- IDS tahminleri doğrulanmış olaylar değildir; yalnızca yapay zeka modelinin çıkışlarıdır.

- **A0001:** Olasılıklar kalibre edilmemiş softmax değerleridir ve varlık bağlamı eksiktir.
- **A0002:** DoS ve DDoS sınıfları arasında yakın olasılıklar bulunmaktadır; hedef varlık bilinmemektedir.
- **A0003:** Hedef varlık ve adres bilgisi eksiktir; model olasılığı yüksek olsa da doğrulanmalıdır.
- **A0004:** Benign ile Spoofing ve Recon sınıfları arasında belirsizlik bulunmaktadır.
- **A0005:** Varlık bilgisi ve kaynak adresleri bilinmediğinden sahteciliğin kaynağı belirsizdir.
- **A0006:** DDoS ve DoS sınıfları arasında yakın olasılıklar mevcuttur; hedef servis bilinmiyor.
- **A0007:** Cihaz kimliği ve etkilenen sistemler bilinmemektedir; model olasılığı tamdır ancak doğrulanmalıdır.

## 10. Kaynaklar

Dış kaynak kullanılmadı.
