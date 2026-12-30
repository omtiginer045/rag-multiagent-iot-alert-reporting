# Aşama 13 — Ajan deneylerinin yürütülmesi: aşama raporu

> **TASLAK.** AI yardımıyla, `results/13_runs/final/` kayıtlarından yazıldı. Koşuları öğrenci çalıştırdı. Rapor kalitesi burada değerlendirilmez; puanlama Aşama 14'tedir.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Plan | `agents_final_20261230T152536Z`, commit `2ef1b5f` |
| Tarih | 2026-12-30, 15:26–18:58 UTC |
| Alert batch | BATCH-A, 7 kayıt, SHA-256 `7b77ea063d6d9601…` |
| Model | `gemini-3.5-flash-lite` (bütün çağrılarda aynı model yanıt verdi) |
| Koşu sayısı | 16: M0 bir kez, M1–M5 üçer kez |

## Sonuç

- 16 koşunun 16'sı tamamlandı. Hepsinin şeması geçerli ve hepsi yedi kaydı da kapsıyor.
- Sayılan çağrı 37 (üst sınır 39). Ödenen ücret 0 USD; aynı kullanımın ücretli katmandaki tahmini karşılığı 1,15 USD.
- Rapor dosyalarının SHA-256 değerleri koşu kayıtlarıyla aynı. Kilitli dosyaların içeriği plandan sonra değişmedi.

Ortalama [en küçük – en büyük]:

| Mimari | Koşu | Süre (sn) | Çağrı | Token | Kelime | Tahmini maliyet (USD) |
|---|---|---|---|---|---|---|
| M0 | 1 | 0,01 | 0 | 0 | 906 | 0 |
| M1 | 3 | 26,9 [23,0–29,6] | 1 | 26.708 [24.948–28.211] | 735 [687–831] | 0,033 |
| M2 | 3 | 32,9 [29,2–36,8] | 1 | 36.454 [35.534–37.718] | 759 [741–784] | 0,041 |
| M3 | 3 | 64,9 [63,0–68,7] | 3 | 75.086 [74.556–75.692] | 915 [853–960] | 0,077 |
| M4 | 3 | 66,1 [63,7–69,3] | 3 | 102.071 [100.928–104.223] | 963 [897–996] | 0,092 |
| M5 | 3 | 101,0 [80,9–126,4] | 4,3 [4–5] | 156.530 [139.356–189.729] | 1.008 [930–1.099] | 0,142 |

Süre, 503 beklemelerini ve yarım kalan denemeleri içermez. Token sayısı girdi, çıktı ve düşünme token'larının toplamıdır.
Mimari başına en çok üç koşu olduğu için fark testi yapılmaz; değerler betimleyicidir.

## Otomatik denetim bulguları

| Koşu | Bulgu | Anlamı |
|---|---|---|
| `final_M4_r2` | `references_mismatch` × 2 | Kaynakça listesi ile metindeki atıflar iki kaynak parçasında uyuşmuyor |
| `final_M3_r3` | `no_turkish_letters` | 48 metinde Türkçe'ye özgü harf yok |

Bulgular raporları geçersiz kılmaz; raporlar düzeltilmedi ve koşular yinelenmedi. Diğer 14 koşuda bulgu yok.
`final_M5_r2`'de Supervisor bir sorun bildirdi ve Reporter raporu bir kez düzeltti; diğer iki M5 koşusunda düzeltme olmadı.

## Hatalar ve yeniden başlatmalar

- Toplam 120 istek gönderildi: 73'ü HTTP 503 (model aşırı yoğun), 47'si başarılı.
- Koşular 503 yüzünden toplam 9 kez baştan başlatıldı. Başarılı 47 yanıtın 10'u bu yarım denemelere aittir ve sonuçlara katılmadı; kayıtları `calls.jsonl` dosyalarındadır.
- 503 yanıtının teknik hata sayılmaması bir sapma önerisidir (`docs/deviation_log.csv`, 2026-12-29).

## Kontrol listesi

- ☑ Pilot (BATCH-P) ve final (BATCH-A) alert setleri ayrı.
- ☑ Bütün mimarilere aynı batch gönderildi; SHA-256 her oturumda plandakiyle karşılaştırıldı.
- ☑ Hata, süre, token ve maliyet kayıtları tutuldu.
- ☑ Bütün mimariler için aynı rubrik uygulandı (AI puanlaması, `results/14_eval/final/puan_ai.json`).

## Sınırlılıklar

- Üç tekrar bağımsız çağrıdır; seed gönderilmediği için sonuçlar birebir yeniden üretilemez.
- Puanlayıcı yapay zekâ bu tabloyu ve bulgu türlerini puanlamadan önce gördü. Rapor metinlerini açmadı, ama uzunluk ya da Türkçe harf eksikliği bazı raporların mimarisini ele verebilir; puanlama tam kör sayılmaz.
- Referans listesinin öğrenci kontrolü final raporları üretildikten sonra, puanlamadan önce yapıldı (2026-12-31); listede değişiklik olmadı.
