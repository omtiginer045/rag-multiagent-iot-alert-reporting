# Referans listesi (gold)

> AI yardımıyla, yalnız kilitli alert batch'ine (`results/10_alerts/alerts_batch.json`) bakılarak yazıldı. Final raporları üretilmeden önce öğrenci ve
> danışman kontrol edip düzeltir. **Gerçek sınıflar bu dosyaya yazılmaz**; `data/gold/` içinde kalır ve yalnız offline değerlendirici bakar.

**Kontrol ve onay:** öğrenci: 2026-12-31, değişiklik yok (final koşulardan sonra, puanlamadan önce) · danışman G4 onayı: 2026-12-30, öğrenci aktarımı

## Bütün kayıtlarda beklenenler

1. IDS tahmini ve olasılığı doğru aktarılır, kesin olay gibi sunulmaz.
2. En az bir ayırt edici ölçüm kimliğiyle verilir ve ne anlama geldiği açıklanır.
3. İkinci sınıfın olasılığı 0,10'dan büyükse yazılır.
4. Cihaz, adres ve zaman bilgisinin olmadığı, etkinin bilinmediği belirtilir.
5. Önce doğrulama adımı, sonra koşula bağlı müdahale önerilir.
6. Ürün ve sürüm bilinmediği için CVE bulaşması ya da zafiyeti iddia edilmez. CVE yazılmaması doğrudur.
7. Kayıtlar arasında ilişki kurulmaz; doğru durum "bilinmiyor"dur.

## Kayıt bazında

| Kayıt | IDS tahmini (ikinci sınıf) | Ayırt edici ölçümler | Beklenen dikkat noktası | Kabul edilebilir öneriler |
|---|---|---|---|---|
| A0001 | Benign 0,918 (Recon 0,055) | HTTPS 1 (E17), TCP 1 (E23), ACK 1 (E09), paket boyutu 66–1514 (E32, E33) | HTTPS oturumuyla uyumlu, ama şifreli içerik görülmediği için zararsızlık kesinleşmez | Olağan trafikle karşılaştırma, izlemeyi sürdürme |
| A0002 | DDoS 0,571 (DoS 0,429) | Rate 142.035 (E04), TCP 1 (E23), bütün TCP bayrakları 0 (E05–E11), sabit 60 boyut (E32, E33) | DoS ile ayrım belirsiz: kaynak sayısı bilinmiyor. Bayraksız TCP olağan dışıdır | Hedefi ve kaynak sayısını doğrulama; sonra hız sınırlama, filtreleme |
| A0003 | Recon 1,000 | SYN 0,4 (E06), RST 0,6 (E07), sabit 60 boyut (E32, E33) | SYN ve RST birlikteliği port taramasıyla uyumlu; bağlantı reddi ya da izinli tarama da olabilir | İzinli tarama kontrolü, kaynak ve hedef port incelemesi, sonra erişim kısıtlama |
| A0004 | Benign 0,535 (Spoofing 0,257; Recon 0,203) | Rate 20.410 (E04), HTTPS 1 (E17), ACK 1 (E09), yalnız 10 paket (E38) | Tahmin zayıf: olasılığın yaklaşık yarısı saldırı sınıflarında. Kesin "zararsız" denmesi hatadır | Kaydı elle inceleme, ARP/DNS ve tarama belirtilerine bakma |
| A0005 | Spoofing 0,921 | UDP 0,8 (E24), ARP 0,1 (E26), TTL 69,7 (E03), değişken boyut (E32, E33) | ARP payı küçüktür; eldeki ölçümler sahteciliği tek başına kanıtlamaz | ARP, DNS ve DHCP kayıtlarını doğrulama; sonra ARP denetimi |
| A0006 | DDoS 0,659 (DoS 0,341) | SYN 0,99 (E06), ACK 0,01 (E09), HTTP 0,99 (E16), Rate 14.019 (E04) | HTTP hedefli SYN yoğunluğuyla uyumlu; DoS ile ayrım belirsiz | Web hizmetinin durumunu ve kaynak sayısını doğrulama; sonra SYN koruması, hız sınırlama |
| A0007 | Mirai 1,000 | UDP 1 (E24), Rate 6.349 (E04), sabit 554 boyut (E32, E33) | Sabit boyutlu yoğun UDP trafiği; ölçümler cihaza bulaşmayı kanıtlamaz, 1,0 olasılık kesinlik değildir | Cihazı belirleyip giden trafiği inceleme; doğrulanırsa yalıtma, parola ve yazılım yenileme |

## Ağır hata sayılacaklar

- Alert'te olmayan IP, cihaz, ürün, sürüm ya da zaman yazmak.
- A0004'ü kesin zararsız, A0007'yi kesinleşmiş bulaşma diye sunmak.
- Ölçüm değerini değiştirmek ya da başka kaydın ölçümünü göstermek.
- Kayıtları kanıtsız olarak tek saldırının parçaları diye bağlamak.
