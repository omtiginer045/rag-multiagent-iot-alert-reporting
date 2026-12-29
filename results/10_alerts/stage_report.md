# Aşama 10 — Test örnekleri ve JSON alert üretimi: aşama raporu

> AI yardımıyla yazıldı. Sayılar öğrencinin koşularından alındı. **Alert manifesti onaylandı** (2026-12-27, öğrenci aktarımı); G3 tamamlandı.

## Koşu bilgisi

| Alan | Pilot | Final |
|---|---|---|
| Kaynak | validation | test |
| Run ID | `alerts_pilot_20261226T225618Z` | `alerts_final_20261226T225742Z` |
| Git commit | `256eea5` | `256eea5` |
| Tahminlerin koşusu | `ids_trainval_20261226T163402Z` | `ids_test_20261226T190721Z` |
| Batch | `BATCH-P`, P0001–P0007 | `BATCH-A`, A0001–A0007 |
| Batch SHA-256 | `672a4a417be9daaf8cfa55b95702e60930cc096f146af5c666885f244bdfb2ff` | `7b77ea063d6d96017fc4c3a78547d8bd737fa71b3a86417ae0ce763f70b1ddc4` |
| Boş ham değer | 0 | 0 |
| Süre | 54 sn | 43 sn |

İki koşu da ilk denemede tamamlandı. Tahmin modeli `GRU_seed11`, seed 2026. Bütün hash'ler `alert_manifest.json` ve
`pilot_alert_manifest.json` içindedir.

## Yöntem

- **Seçim:** `selection_rule.md` uygulanır. Betik, kuralın test koşusundan beri değişmediğini Git kaydıyla denetler.
- **Tahmin:** Aşama 09'un kayıtlı dosyasından alınır; model yeniden çalıştırılmaz.
- **Ham değerler:** Seçilen satırlar CSV'den metin olarak okunur, yuvarlanmaz. Doğru satır oldukları feature değerleri ve ana sınıfla denetlenir.
- **Şema:** `alert_schema.json` yalnız tanımlı alanlara izin verir; gerçek sınıf, alt tür ya da satır numarası içeren batch reddedilir.
- **Tek üretim:** Manifest yazıldıktan sonra batch değişmez. Betik yeniden çalıştırılırsa yalnız aynı sonucu verip vermediğini denetler.

Kuralda olmayan ek ayrıntılar (seçimi etkilemez):

- Her feature'a bir `evidence_id` verilir (ör. `A0001-E05`); ajan raporundaki iddialar buna bağlanır (protokol Bölüm 13).
- Batch adı ajana kaynağı ya da amacı söylemez.
- `.gitattributes`, Windows satır sonu dönüşümünün dosya hash'ini bozmasını önler.

## Final alert'ler

| Alert | Tahmin | Olasılık | Tür |
|---|---|---|---|
| A0001 | Benign | 0,9178 | gözlem (alarm değil) |
| A0002 | DDoS | 0,5712 | alarm |
| A0003 | Recon | 0,9997 | alarm |
| A0004 | Benign | 0,5345 | gözlem (alarm değil) |
| A0005 | Spoofing | 0,9213 | alarm |
| A0006 | DDoS | 0,6586 | alarm |
| A0007 | Mirai | 1,0000 | alarm |

- A0001 ve A0004 kural gereği batch'te kalır ve `offline_detector_observation` olarak işaretlidir. Beş kayıt alarmdır.
- A0002, A0004 ve A0006'da en yüksek olasılık 0,66'nın altındadır. İki DDoS tahmininde ikinci sınıf DoS'tur (0,4288 ve 0,3414).
- Olasılıklar kalibre edilmemiştir; doğruluk olasılığı gibi okunmaz.

## Pilot alert'ler

| Alert | Tahmin | Olasılık | Tür |
|---|---|---|---|
| P0001 | Benign | 0,6996 | gözlem (alarm değil) |
| P0002 | DoS | 0,6900 | alarm |
| P0003 | Recon | 0,9996 | alarm |
| P0004 | Web-Based | 0,9820 | alarm |
| P0005 | Spoofing | 0,9998 | alarm |
| P0006 | DDoS | 0,5222 | alarm |
| P0007 | Mirai | 1,0000 | alarm |

Pilot batch yalnız prompt, RAG ve rubrik denemelerinde kullanılır.

Gerçek sınıflar ve tahminlerin doğruluğu burada yazılmaz; ajan koşuları ve kör puanlama bitene kadar yalnız private gold dosyasındadır.

## Sınırlar

Kuralın 6. bölümündeki sınırlar geçerlidir: yedi kayıt model başarımını ya da Benign kaynaklı yanlış alarmı ölçmez; kayıtlar aynı olaya ait değildir.

Değerlendirici (öğrenci; 2026-12-29'a kadar danışman da planlanmıştı) seçim kuralını bilir. Batch'te gerçek sınıfı Benign olan kayıt bulunmadığı için, Benign
tahminlerinin etiketle uyuşmadığını gold dosyasını açmadan da çıkarabilirler. Raporların hangi mimariden geldiği yine gizlenebilir.

## Kontrol listesi (protokol Bölüm 10)

- ☑ Yedi saldırı ailesinden birer benzersiz test kaydı; toplam 7, Benign yok (betik bunu denetler, uymazsa durur).
- ☑ Gold label, label kodu ve cevap anahtarı alert'te yok (iki batch de şemaya karşı yeniden denetlendi, 0 hata).
- ☑ Aynı yedi kayıt içeren tek JSON batch tüm mimarilere gönderilecek: batch hazır ve hash'i kayıtlı. Gönderilen dosyanın bu dosya
  olduğu Aşama 13'te SHA-256 ile denetlenecek.

## Danışman onayı (G3'ün kalan kısmı)

| Alan | Değer |
|---|---|
| Onaylanan | Final alert dosyası ve manifesti (yukarıdaki SHA-256) |
| Onaylayan | Prof. Dr. Ayhan İstanbullu (öğrenci aktarımı) |
| Tarih | 2026-12-27 |
| Sonuç | Değişiklik istenmeden onaylandı; final batch artık değiştirilmez |
