# Etik ve Araştırma Bütünlüğü

> İskelet. Protokol Bölüm 15 "Etik ve araştırma bütünlüğü" esas alınır. `[TODO]` alanları öğrenci tarafından doldurulur.

## 1. Veri lisansı ve paylaşım yetkisi
- Veri seti: CICIoT2023 (Neto et al., 2023; UNB CIC). Kullanılan sürüm: `CIC2023_FULL_MERGED.csv` (39 feature sürümü).
- Lisans / kullanım koşulları: `[TODO: UNB CIC lisans metni ve bağlantısı]`
- CSV'yi sağlayan ekip ve paylaşım yetkisi: `[TODO]`
- Ham veri Git'e girmez, üçüncü taraflarla paylaşılmaz.

## 2. Kişisel veri, IP ve cihaz kimlikleri
- Veri denetiminde kişisel/IP/cihaz kimliği içeren sütun olup olmadığı: `[TODO: Aşama 03 audit sonucuna göre]`
- Dış API'ye (Gemini) gönderilecek alert'ler: yalnızca izinli ve anonimleştirilmiş alanlar. Kural: alert'e yalnız 39 trafik özelliği, IDS tahmini ve olasılıklar yazılır;
  IP, cihaz, zaman, satır numarası ve gerçek sınıf yazılmaz (`configs/protocol.yaml`, `results/10_alerts/alert_schema.json`).
- Ücretsiz katmanda gönderilen verinin ürün iyileştirmede kullanılabileceği riski: Google koşullarına göre ücretsiz katman
  içeriği ürün geliştirmede kullanılabilir ve insan tarafından incelenebilir. Önlem: kişisel ya da gizli bilgi gönderilmez; danışman kullanımı
  onayladı (2026-12-26, öğrenci aktarımı).

## 3. Etik kurul
- Etik kurul gerekliliğini danışman/kurum belirler; otomatik muafiyet varsayılmaz.
- Durum: Danışman etik kurul onayının **gerekmediğini** belirtti (2026-12-26, öğrenci aktarımı).
- İnsan değerlendiriciler (Bölüm 14) için onam/bilgilendirme: `[TODO]`

## 4. Yapay zekâ kullanımı
- Ayrıntılar: [`docs/AI_USAGE.md`](AI_USAGE.md). Deneylerin tamamı öğrenci tarafından çalıştırılmıştır.
- Deney katmanında kullanılan LLM (model ID, sürüm, SDK): `gemini-3.5-flash-lite`, `google-genai` 3.12.0
  (ilk denemelerde `gemini-3.8-flash`).

## 5. Araştırma bütünlüğü taahhütleri
- Kaynak uydurma, sonuç seçme, test verisiyle tuning ve başarısız deney gizleme yasaktır.
- Protokol sapmaları `docs/deviation_log.csv`'de tarih, gerekçe ve test erişim durumuyla kayıtlıdır.
- Başarısız koşular (NaN, OOM, timeout, geçersiz JSON) loglanır ve raporlanır.

## 6. Güvenlik
- Gerçek ağda saldırı veya otomatik müdahale yapılmaz. Ajanlar yalnız rapor üretir.
- API anahtarları ortam değişkeninde (`.env`) tutulur, Git'e girmez.
