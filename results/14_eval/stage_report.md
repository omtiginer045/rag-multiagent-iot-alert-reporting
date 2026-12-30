# Aşama 14 — Rapor değerlendirmesi ve mimari karşılaştırması: aşama raporu

> AI yardımıyla yazıldı. Koşuları ve tablo betiğini öğrenci çalıştırdı. **Kalite puanlarını yapay zekâ (Claude Opus 5.6) verdi; insan puanı yoktur.**

## Yöntem

- **Raporlar:** Aşama 13'teki 16 final raporu (M0 bir, M1–M5 üçer kez), 7 kayıtlık tek batch. Başarısız koşu yok.
- **Puanlama:** 360 iddia için destekli / desteksiz / çelişkili kararı ve rapor başına sekiz kriterde 0–5 puan (`configs/rubric.yaml`).
- **SRQS:** Kriter puanlarının ağırlıklı toplamı, 0–100.
- **Sıra:** Puanlar `8930e47` ile commit edildi, kod anahtarı ondan sonra açıldı. Puanlar değiştirilmedi.
- **Ana karşılaştırma:** Her mimarinin ilk raporu. Üç tekrarın ortalaması ± SD kararlılığı gösterir. Anlamlılık testi yapılmadı.

## Sonuç

| Mimari | SRQS, ilk tekrar | SRQS, ortalama ± SD | Desteksiz iddia, ilk tekrar | Desteksiz iddia, ortalama ± SD | Doğru atıf, ortalama | Süre (sn) | Token |
|---|---|---|---|---|---|---|---|
| M0 şablon | 62 | — | 0/21 | — | 1,00 | 0,0 | 0 |
| M1 tek LLM | 62 | 58,3 ± 6,4 | 4/21 | 0,175 ± 0,120 | 0,60 | 26,9 | 26.708 |
| M2 tek LLM + RAG | 54 | 51,7 ± 3,2 | 3/21 | 0,127 ± 0,073 | 0,46 | 32,9 | 36.454 |
| M3 çok ajan | **73** | **69,7 ± 3,1** | 2/21 | 0,143 ± 0,082 | 0,61 | 64,9 | 75.086 |
| M4 çok ajan + RAG | 71 | 66,0 ± 5,0 | 4/21 | 0,188 ± 0,005 | 0,62 | 66,1 | 102.071 |
| M5 M4 + Supervisor | 61 | 62,0 ± 6,6 | 2/21 | 0,143 ± 0,082 | 0,48 | 101,0 | 156.530 |

1. **Görev ayrımı bu denemede daha yüksek puanla birlikte görüldü.** M3, M1'den 11 puan; M4, M2'den 17 puan yüksek (ilk tekrar). Ortalamalarda
   fark 11,3 ve 14,3. M3'ün en düşük raporu (67), M1'in en yüksek raporundan (62) yüksek. Bedeli yaklaşık 2,8 kat token.
2. **RAG kalite puanını artırmadı.** İlk tekrarda M2, M1'den 8; M4, M3'ten 2 puan düşük. RAG'lı raporlarda kaynakların bir bölümü iddiayla ilgisizdi.
3. **Supervisor kalite puanını artırmadı.** M5, M4'ten 10 puan düşük (ortalamada 4) ve yaklaşık 1,5 kat token kullandı. Üç koşunun yalnız birinde
   düzeltme istedi (`final_M5_r2`, SRQS 56).
4. **Birincil ölçüde açık bir kazanan yok.** LLM mimarilerinde ortalama desteksiz iddia oranı 0,13–0,19; tekrarlar arası oynama bu farktan büyük.
   Alert ile çelişen üç iddianın üçü de M2'de.
5. **Şablon rapor beklenenden iyi durumda.** M0, M1 ile aynı puanı aldı (62). Yanlış yorum yapmıyor, ama ölçümleri hiç yorumlamıyor; desteksiz iddia
   oranının 0 olması bu yüzden üstünlük sayılmaz.
6. **CVE:** Hiçbir raporda CVE yok; CVE validity ve relevance N/A.

Token ve çağrı sayısı mimariyle birlikte değişir. Bu yüzden farklar yalnız görev ayrımına, RAG'a ya da Supervisor'a bağlanamaz.

## Bilinmesi gerekenler

- Tek değerlendirici var ve yapay zekâ. Rubriği, prompt'ları ve ajan kodunu da aynı yapay zekâ yazdı. Uyum ölçüsü (kappa) hesaplanamaz: N/A.
- Puanlama tam kör değildi. Mimari adı formda yoktu; ama M0 sabit şablonundan, `final_M3_r3` Türkçe harfsiz yazımından tanınabiliyordu ve kaynak
  gösteren raporların RAG kullandığı belliydi.
- Kanıta dayanma kriterindeki sayısal eşik (%80 → 4, %60–79 → 3, altı → 2; çelişki varsa 1 puan eksik) rubrikte yazmıyordu. Final puanlaması
  sırasında, anahtar açılmadan önce belirlendi ve `puan_ai.json` içinde açıklandı. Altı pilot puanıyla uyumludur.
- Yedi kayıtlık tek batch genellenemez. Sonuçlar "bu denemede" diye sunulur.

## Kontrol listesi

- ☑ Rubrik, ağırlıklar ve referans listesi puanlamadan önce kilitlendi.
- ☑ Bütün mimarilere aynı rubrik uygulandı.
- ☑ Her oranın payı ve paydası kayıtlı (`report_metrics.csv`).
- ☑ Betimleyici analiz hazır.
- ☐ İnsan değerlendirmesi ve uyum raporu: karşılanamadı (sapma kaydı 2026-12-30).
- ☑ Öğrenci gerekçeleri okudu (`ai_puanlama.pdf`, 2026-12-31). Puanlar değiştirilmedi.

## Dosyalar (`results/14_eval/final/`)

`evaluation_report.md` (T2, T3 ve bütün sayılar), `T2_quality.csv`, `T3_reliability.csv`, `contrasts.csv`, `report_metrics.csv`, `review_scores.csv`,
`claims.csv`, `puan_ai.json`, `ai_puanlama.pdf`, `evaluation_manifest.json`. Figürler: `figures/F9`–`F12`, `claim_verdicts`.
