# Aşama 10 — Test örnekleri ve JSON alert üretimi: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin koşularından sonra doldurulur.

## Koşu bilgisi

| Alan | Pilot | Final |
|---|---|---|
| Kaynak | validation | test |
| Run ID | — | — |
| Git commit | — | — |
| Batch | `BATCH-P`, P0001–P0007 | `BATCH-A`, A0001–A0007 |
| Batch SHA-256 | — | — |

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
| — | — | — | — |

Gerçek sınıflar ve tahminlerin doğruluğu burada yazılmaz; ajan koşuları ve kör puanlama bitene kadar yalnız private gold dosyasındadır.

## Sınırlar

Kuralın 6. bölümündeki sınırlar geçerlidir: yedi kayıt model başarımını ya da Benign kaynaklı yanlış alarmı ölçmez; kayıtlar aynı olaya ait değildir.

## Kontrol listesi (protokol Bölüm 10)

- ☐ Yedi saldırı ailesinden birer benzersiz test kaydı; toplam 7, Benign yok.
- ☐ Gold label, label kodu ve cevap anahtarı alert'te yok.
- ☐ Aynı yedi kayıt içeren tek JSON batch tüm mimarilere gönderilecek.
