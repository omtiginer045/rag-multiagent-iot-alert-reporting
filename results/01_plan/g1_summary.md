# G1 onay özeti — protokol, veri denetimi ve split

> **TASLAK.** Danışmana gönderilmeden önce `…` alanları doldurulur.
> G1, Aşama 01–04'ü kapsar. Aşama 01 ve 02'nin açık maddeleri kapanmadan onay istenmez.

| Aşama | Durum | Rapor |
|---|---|---|
| 01 Plan | … | `results/01_plan/stage_report.md` |
| 02 Ortam | Tamamlandı | `results/02_env/stage_report.md` |
| 03 Veri denetimi | Tamamlandı | `results/03_audit/stage_report.md` |
| 04 Split | Tamamlandı | `results/04_split/stage_report.md` |

## Veri
- 45.019.243 satır, 39 feature, 34 alt tür → 8 ana sınıf. Etiketi boş 9 satır dışlandı.
- Satırların %54,7'si fazla kopya; %29,49'unda aynı feature vektörü birden fazla ana sınıf taşıyor (grupların %99,74'ü DDoS + DoS).
- Brute Force (%0,028) ve Web-Based (%0,053) çok küçük sınıflar.

## Split (seed 42, feature-hash gruplu)
- Train 31.513.461 · validation 6.752.887 · test 6.752.886 satır (%70/15/15).
- Birebir vektör, grup ve ID kesişimi 0; sekiz sınıf her sette var.
- Near-duplicate: 3 anlamlı basamakta test satırlarının %75,86'sının train'de eşi var. Test başarımı iyimser olabilir.
- Session, cihaz ve zaman sızıntısı dışlanamıyor.

## Onay istenen konular
1. Protokol v2.1 ve tutarsızlık (a)–(c) için öneriler.
2. Veri denetimi ve split'in sabitlenmesi.
3. Test erişim koşulları (`docs/test_access_policy.md`); test setinin ön işlemesinin açılıştan sonraya bırakılması dahil.
4. Near-duplicate denetiminin yöntemi ve seviyeleri (`docs/deviation_log.csv`, 4. kayıt).
5. Aşama 09'da near-duplicate eşi olmayan test alt kümesinde ek duyarlılık analizi.

Onay: … · Tarih: …
