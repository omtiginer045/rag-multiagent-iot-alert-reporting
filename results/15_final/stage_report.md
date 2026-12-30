# Aşama 15 — Figürler, etik ve nihai teslim: aşama raporu

> **TASLAK.** AI yardımıyla, depodaki dosyalar sayılarak yazıldı (2026-12-31). Danışman sonuçları, figürleri ve kodu 2026-12-31'de onayladı
> (G5, öğrenci aktarımı). Akademik rapor bekleniyor.

## Projenin sonucu

| Soru | Bu çalışmadaki cevap | Kaynak |
|---|---|---|
| Hangi IDS modeli? | Testte en yüksek ortalama Macro-F1 GRU'da (0,7314); LSTM (0,7307) çok yakın. DNN 0,7225, 1D-CNN 0,7048 | `results/09_ids/evaluation_report_test.md` |
| Ajanlara bölmek işe yaradı mı? | Bu denemede evet: M3, M1'den 11; M4, M2'den 17 puan yüksek (SRQS, ilk tekrar) | `results/14_eval/stage_report.md` |
| RAG işe yaradı mı? | Kalite puanını artırmadı: M2, M1'den 8; M4, M3'ten 2 puan düşük | aynı |
| Supervisor işe yaradı mı? | Kalite puanını artırmadı: M5, M4'ten 10 puan düşük, yaklaşık 1,5 kat token | aynı |
| Desteksiz iddia azaldı mı? | Açık bir kazanan yok; tekrarlar arası oynama mimari farkından büyük | aynı |

Rapor kalitesi puanlarını yapay zekâ verdi, insan puanı yoktur. Tek batch (7 kayıt) kullanıldı; raporlama sonuçları genellenemez.

## Teslim denetimi

| Teslim | Durum | Kanıt |
|---|---|---|
| 8 sınıf, %70/15/15 split, sızıntı denetimi | ☑ | Setler arası ortak satır, feature hash ve grup sayısı 0 (`results/04_split_v2/overlap_checks.json`) |
| Random Search | ☑ | 80 deneme + 40 yinelenen koşu, hepsi tamamlandı (`search_trials.csv`); bütçe onaylı sapmayla daraltıldı |
| 4 model × 5 seed | ☑ | 20 checkpoint; train, validation ve test için 20'şer satır metrik |
| 7 alert, tek batch, 16 rapor | ☑ | 16 rapor dosyası; alert, prompt ve RAG kayıtları hash'li |
| RAG kaynakları | ☑ | 20 kaynak; adres, tarih, lisans ve SHA-256 (`knowledge/source_manifest.csv`) |
| T1–T3 | ☑ | `evaluation_report_test.md`, `results/14_eval/final/` |
| F1–F12 | ☑ | 400 dpi PNG + PDF; üretim kodu `src/` altında |
| Başarısız deney kaydı | ☑ | Pilot koşuları (v1–v6), `run_log.csv`, aşama raporları |
| Yeniden çalıştırma komutları | ☑ | `README.md` |
| Sapma kaydı | ☑ | 14 kayıt, hepsinin onaylayanı yazılı (`docs/deviation_log.csv`) |
| Rubrik, referans listesi, puanlar | ☑ | `configs/rubric.yaml`, `results/14_eval/` |
| İki kör insan puanlayıcı | ☐ | Karşılanamadı; onaylı sapma (2026-12-30) |
| Etik beyan | ☑ | `docs/ethics.md`; CSV'nin hazırlanma adımları bilinmiyor, sınırlılık olarak yazıldı (L2) |
| Akademik final raporu | ☐ | Öğrenci yazacak |
| G5: sonuç, figür ve kod | ☑ | Danışman onayı, 2026-12-31 (öğrenci aktarımı) |
| G5: akademik rapor | ☐ | Rapor yazıldıktan sonra |

## Çalışmanın başlıca sınırları

- Zaman ve oturum bilgisi olmadığı için session sızıntısı dışlanamaz (L1). Veri dağılımı doğal değildir (L11).
- Rapor puanlarının tek kaynağı yapay zekâdır; rubriği, prompt'ları ve kodu da aynı yapay zekâ yazdı. Puanlama tam kör değildi.
- Genişletilmiş deney (protokol Bölüm 14: 10 bağımsız batch, 160 rapor) yapılmadı; sonraki çalışma olarak kalır.

Tam liste: `docs/limitations.md`.
