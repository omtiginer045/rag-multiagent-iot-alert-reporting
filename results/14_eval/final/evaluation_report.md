# Aşama 14 — Mimari karşılaştırması

Run: `report_eval_20261230T231723Z` · Form: `review_final_20261230T224427Z` · Değerlendirici: `claude-opus-5-6` (yapay zekâ)

> Bütün kalite puanları **AI puanıdır**. İnsan puanı ve değerlendiriciler arası uyum (kappa) yoktur: N/A.
> Kod anahtarı (blind_key.json) puanlamadan önce açılmadı. Yine de puanlama tam kör değildir: değerlendirici, koşu günlüğündeki kelime sayılarını ve denetim bulgularını mimari adlarıyla görmüştü; R03 (sabit şablon) ve R16 (Türkçe harfsiz) biçimlerinden, kaynak gösteren raporlar da RAG kullanımından tanınabilir. Rubriği, promptları ve ajan kodunu da aynı AI yazdı.
> Tek batch (7 kayıt) kullanıldı; anlamlılık testi yapılmadı, sonuçlar betimleyicidir.

## Ana karşılaştırma: ilk tekrar

| Kriter | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Technical correctness | 4.00 | 3.00 | 2.00 | 4.00 | 3.00 | 3.00 |
| Evidence grounding | 2.00 | 3.00 | 2.00 | 3.00 | 4.00 | 2.00 |
| Threat intelligence | 3.00 | 3.00 | 3.00 | 3.00 | 3.00 | 3.00 |
| Actionability | 4.00 | 3.00 | 3.00 | 4.00 | 4.00 | 3.00 |
| Completeness | 3.00 | 3.00 | 3.00 | 4.00 | 4.00 | 4.00 |
| Risk assessment | 2.00 | 3.00 | 3.00 | 4.00 | 3.00 | 4.00 |
| Uncertainty handling | 4.00 | 4.00 | 4.00 | 5.00 | 4.00 | 4.00 |
| Clarity | 3.00 | 4.00 | 4.00 | 3.00 | 4.00 | 3.00 |
| SRQS (0-100) | 62.0 | 62.0 | 54.0 | 73.0 | 71.0 | 61.0 |
| SRQS, equal weights | 62.5 | 65.0 | 60.0 | 75.0 | 72.5 | 65.0 |

| Metrik | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Hallucination rate | 0.000 | 0.190 | 0.143 | 0.095 | 0.190 | 0.095 |
| Contradiction rate | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Supported claims / verifiable claims | 1.000 | 0.810 | 0.857 | 0.905 | 0.810 | 0.905 |
| Claims with a supporting citation | 0.333 | 0.714 | 0.524 | 0.667 | 0.810 | 0.571 |
| Citation accuracy | 1.000 | 0.694 | 0.414 | 0.522 | 0.589 | 0.418 |
| CVE validity | N/A | N/A | N/A | N/A | N/A | N/A |
| CVE relevance | N/A | N/A | N/A | N/A | N/A | N/A |
| Alert coverage | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Schema validity | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Unsupported correlation (count) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Latency (s) | 0.0 | 28.2 | 29.2 | 68.7 | 69.3 | 95.7 |
| Total tokens | 0 | 26964 | 35534 | 74556 | 104223 | 140504 |
| Cost (USD, estimated) | 0.0000 | 0.0338 | 0.0383 | 0.0758 | 0.0975 | 0.1259 |
| LLM calls | 0.0 | 1.0 | 1.0 | 3.0 | 3.0 | 4.0 |

## T2. Rapor kalitesi (M0 tek ölçüm; M1–M5 üç tekrarın ortalaması ± SD)

| Kriter | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Technical correctness | 4.00 | 3.00 ± 1.00 | 2.00 ± 0.00 | 3.33 ± 0.58 | 3.00 ± 0.00 | 3.00 ± 0.00 |
| Evidence grounding | 2.00 | 2.33 ± 0.58 | 2.33 ± 0.58 | 3.33 ± 0.58 | 3.33 ± 0.58 | 2.33 ± 0.58 |
| Threat intelligence | 3.00 | 3.00 ± 0.00 | 2.67 ± 0.58 | 3.00 ± 0.00 | 3.33 ± 0.58 | 3.00 ± 0.00 |
| Actionability | 4.00 | 2.67 ± 0.58 | 2.33 ± 0.58 | 4.00 ± 0.00 | 3.00 ± 1.00 | 3.00 ± 1.00 |
| Completeness | 3.00 | 3.00 ± 0.00 | 3.00 ± 0.00 | 4.00 ± 0.00 | 3.67 ± 0.58 | 4.00 ± 0.00 |
| Risk assessment | 2.00 | 3.00 ± 0.00 | 3.00 ± 0.00 | 3.33 ± 0.58 | 3.33 ± 0.58 | 3.67 ± 0.58 |
| Uncertainty handling | 4.00 | 4.00 ± 0.00 | 3.33 ± 1.15 | 4.33 ± 0.58 | 4.00 ± 0.00 | 4.33 ± 0.58 |
| Clarity | 3.00 | 4.00 ± 0.00 | 4.00 ± 0.00 | 3.00 ± 1.00 | 3.67 ± 0.58 | 3.00 ± 0.00 |
| SRQS (0-100) | 62.0 | 58.3 ± 6.4 | 51.7 ± 3.2 | 69.7 ± 3.1 | 66.0 ± 5.0 | 62.0 ± 6.6 |
| SRQS, equal weights | 62.5 | 62.5 ± 4.3 | 56.7 ± 2.9 | 70.8 ± 3.8 | 68.3 ± 3.8 | 65.8 ± 6.3 |

## T3. Güvenilirlik ve verimlilik (M0 tek ölçüm; M1–M5 üç tekrarın ortalaması ± SD)

| Metrik | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Hallucination rate | 0.000 | 0.175 ± 0.120 | 0.127 ± 0.073 | 0.143 ± 0.082 | 0.188 ± 0.005 | 0.143 ± 0.082 |
| Contradiction rate | 0.000 | 0.000 ± 0.000 | 0.048 ± 0.048 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 |
| Supported claims / verifiable claims | 1.000 | 0.825 ± 0.120 | 0.825 ± 0.055 | 0.857 ± 0.082 | 0.812 ± 0.005 | 0.857 ± 0.082 |
| Claims with a supporting citation | 0.333 | 0.587 ± 0.120 | 0.667 ± 0.143 | 0.778 ± 0.120 | 0.781 ± 0.025 | 0.619 ± 0.082 |
| Citation accuracy | 1.000 | 0.596 ± 0.097 | 0.463 ± 0.052 | 0.612 ± 0.081 | 0.622 ± 0.064 | 0.479 ± 0.075 |
| CVE validity | N/A | N/A | N/A | N/A | N/A | N/A |
| CVE relevance | N/A | N/A | N/A | N/A | N/A | N/A |
| Alert coverage | 1.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| Schema validity | 1.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| Unsupported correlation (count) | 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Latency (s) | 0.0 | 26.9 ± 3.5 | 32.9 ± 3.8 | 64.9 ± 3.2 | 66.1 ± 2.9 | 101.0 ± 23.2 |
| Total tokens | 0 | 26708 ± 1647 | 36454 ± 1132 | 75086 ± 572 | 102071 ± 1865 | 156530 ± 28757 |
| Cost (USD, estimated) | 0.0000 | 0.0332 ± 0.0041 | 0.0406 ± 0.0028 | 0.0769 ± 0.0013 | 0.0919 ± 0.0049 | 0.1421 ± 0.0316 |
| LLM calls | 0.0 | 1.0 ± 0.0 | 1.0 ± 0.0 | 3.0 ± 0.0 | 3.0 ± 0.0 | 4.3 ± 0.6 |

CVE satırları, raporlarda hiç CVE yoksa N/A'dır. Maliyet, ücretli tarifeye göre tahmindir; ücretsiz katman kullanıldı.

## Karşılaştırma çiftleri (ilk tekrar farkı / üç tekrar ortalamasının farkı)

| Fark | Neyi gösterir? | SRQS | Desteksiz iddia oranı | Doğru atıf oranı | Token |
|---|---|---|---|---|---|
| M2 - M1 | RAG etkisi (tek ajan) | -8.0 / -6.7 | -0.048 / -0.048 | -0.280 / -0.133 | +8,570 / +9,746 |
| M4 - M3 | RAG etkisi (çok ajan) | -2.0 / -3.7 | +0.095 / +0.045 | +0.067 / +0.010 | +29,667 / +26,985 |
| M3 - M1 | Görev ayrımı (RAG yok) | +11.0 / +11.3 | -0.095 / -0.032 | -0.173 / +0.017 | +47,592 / +48,378 |
| M4 - M2 | Görev ayrımı (RAG var) | +17.0 / +14.3 | +0.048 / +0.061 | +0.175 / +0.159 | +68,689 / +65,617 |
| M5 - M4 | Supervisor etkisi | -10.0 / -4.0 | -0.095 / -0.045 | -0.171 / -0.143 | +36,281 / +54,459 |

Çağrı ve token sayısı da mimariyle birlikte değişir; bu yüzden farklar yalnız RAG'a ya da görev ayrımına bağlanamaz.

## Ham sayılar (rapor başına)

| architecture | repeat | code | srqs | supported | unsupported | contradicted | not_verifiable | citations_supporting | citations | alerts_correct | alerts | automatic_findings |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M0 | 1 | R03 | 62.0 | 21 | 0 | 0 | 8 | 15 | 15 | 7 | 7 | 0 |
| M1 | 1 | R05 | 62.0 | 17 | 4 | 0 | 1 | 25 | 36 | 7 | 7 | 0 |
| M1 | 2 | R14 | 51.0 | 15 | 6 | 0 | 1 | 18 | 36 | 7 | 7 | 0 |
| M1 | 3 | R10 | 62.0 | 20 | 1 | 0 | 1 | 16 | 27 | 7 | 7 | 0 |
| M2 | 1 | R04 | 54.0 | 18 | 3 | 0 | 1 | 29 | 70 | 7 | 7 | 0 |
| M2 | 2 | R08 | 48.0 | 16 | 4 | 1 | 1 | 32 | 70 | 7 | 7 | 0 |
| M2 | 3 | R07 | 53.0 | 18 | 1 | 2 | 1 | 30 | 58 | 7 | 7 | 0 |
| M3 | 1 | R06 | 73.0 | 19 | 2 | 0 | 1 | 24 | 46 | 7 | 7 | 0 |
| M3 | 2 | R11 | 67.0 | 16 | 5 | 0 | 1 | 35 | 55 | 7 | 7 | 0 |
| M3 | 3 | R16 | 69.0 | 19 | 2 | 0 | 1 | 36 | 53 | 7 | 7 | 1 |
| M4 | 1 | R01 | 71.0 | 17 | 4 | 0 | 1 | 43 | 73 | 7 | 7 | 0 |
| M4 | 2 | R15 | 61.0 | 17 | 4 | 0 | 1 | 43 | 74 | 7 | 7 | 2 |
| M4 | 3 | R12 | 66.0 | 18 | 4 | 0 | 1 | 39 | 56 | 7 | 7 | 0 |
| M5 | 1 | R02 | 61.0 | 19 | 2 | 0 | 1 | 33 | 79 | 7 | 7 | 0 |
| M5 | 2 | R13 | 56.0 | 19 | 2 | 0 | 1 | 32 | 70 | 7 | 7 | 0 |
| M5 | 3 | R09 | 69.0 | 16 | 5 | 0 | 1 | 36 | 64 | 7 | 7 | 0 |

Şablon rapor (M0) ölçümleri yorumlamadığı için desteksiz iddia üretmez; düşük oranı tek başına üstünlük sayılmaz.
Başarısız ya da şemaya uymayan final koşusu yoktur; bu yüzden cezalı analiz ana tabloyla aynıdır.
