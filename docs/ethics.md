# Etik ve Araştırma Bütünlüğü

> Protokol Bölüm 15 "Etik ve araştırma bütünlüğü" esas alınır.

## 1. Veri lisansı ve paylaşım yetkisi
- Veri seti: CICIoT2023 (Neto et al., 2023; UNB CIC). Kullanılan sürüm: `CIC2023_FULL_MERGED.csv` (39 feature sürümü).
- Lisans / kullanım koşulları (2026-12-31'de okundu): CICIoT2023'ün [resmi sayfasında](https://www.unb.ca/cic/datasets/iotdataset-2023.html) ayrı
  bir lisans metni yok; kaynak yayın olarak Neto et al. (2023) veriliyor. [CIC veri setleri sayfası](https://www.unb.ca/cic/datasets/index.html)
  genel olarak yeniden dağıtıma izin veriyor ve veri seti ile yayına atıf yapılmasını şart koşuyor.
- Birleştirilmiş CSV'yi öğrenciye hocası gönderdi (öğrenci aktarımı, 2026-12-31). Dosyayı kimin, hangi kaynak dosyalardan birleştirdiği
  bilinmiyor. Kullanılan dosyanın SHA-256 değeri `results/audit/audit_report.md` içindedir.
- Ham veri Git'e girmez, üçüncü taraflarla paylaşılmaz.

## 2. Kişisel veri, IP ve cihaz kimlikleri
- Veride IP adresi, cihaz kimliği, kullanıcı ya da zaman sütunu yok: 39 trafik özelliği ve 2 etiket sütunu var (`results/03_audit/`). Trafik, CIC'in
  laboratuvar ağında üretilmiştir.
- Dış API'ye (Gemini) gönderilecek alert'ler: yalnızca izinli ve anonimleştirilmiş alanlar. Kural: alert'e yalnız 39 trafik özelliği, IDS tahmini ve olasılıklar yazılır;
  IP, cihaz, zaman, satır numarası ve gerçek sınıf yazılmaz (`configs/protocol.yaml`, `results/10_alerts/alert_schema.json`).
- Ücretsiz katmanda gönderilen verinin ürün iyileştirmede kullanılabileceği riski: Google koşullarına göre ücretsiz katman
  içeriği ürün geliştirmede kullanılabilir ve insan tarafından incelenebilir. Önlem: kişisel ya da gizli bilgi gönderilmez; danışman kullanımı
  onayladı (2026-12-26, öğrenci aktarımı).

## 3. Etik kurul
- Etik kurul gerekliliğini danışman/kurum belirler; otomatik muafiyet varsayılmaz.
- Durum: Danışman etik kurul onayının **gerekmediğini** belirtti (2026-12-26, öğrenci aktarımı).
- İnsan değerlendirici olmadı; onam gerekmedi. Raporları yapay zekâ puanladı (`docs/deviation_log.csv`, 2026-12-30).

## 4. Yapay zekâ kullanımı
- Ayrıntılar: [`docs/AI_USAGE.md`](AI_USAGE.md). Deney betiklerinin tamamını öğrenci çalıştırdı. **Tek istisna:** 16 raporun
  kalite puanlarını Claude Opus 5.6 verdi; bu puanlar her yerde AI puanı olarak etiketlidir (`results/14_eval/stage_report.md`).
- Deney katmanında kullanılan LLM (model ID, sürüm, SDK): `gemini-3.5-flash-lite`, `google-genai` 3.12.0
  (ilk denemelerde `gemini-3.8-flash`).

## 5. Araştırma bütünlüğü taahhütleri
- Kaynak uydurma, sonuç seçme, test verisiyle tuning ve başarısız deney gizleme yasaktır.
- Protokol sapmaları `docs/deviation_log.csv`'de tarih, gerekçe ve test erişim durumuyla kayıtlıdır.
- Başarısız koşular (NaN, OOM, timeout, geçersiz JSON) loglanır ve raporlanır.

## 6. Güvenlik
- Gerçek ağda saldırı veya otomatik müdahale yapılmaz. Ajanlar yalnız rapor üretir.
- API anahtarları ortam değişkeninde (`.env`) tutulur, Git'e girmez.
