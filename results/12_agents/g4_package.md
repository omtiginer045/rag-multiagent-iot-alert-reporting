# G4 onay paketi

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları `pilot_v6` bitince doldurulur. Onay verilmeden final koşular başlamaz.

## Onayı istenen kararlar

| No | Karar | Ayrıntı |
|---|---|---|
| 1 | Kaynak arşivi ve arama ayarı sabitlenir: 350 token'lık parçalar, kayıt başına 5 parça | `results/11_rag/stage_report.md` |
| 2 | Model, prompt'lar ve rapor şeması sabitlenir: `gemini-3.5-flash-lite`, düşünme seviyesi `high` | `configs/agents.yaml`, `prompts/`, `configs/report_schema.json` |
| 3 | Puanlama rubriği ve hesaplama kuralları sabitlenir | `configs/rubric.yaml` |
| 4 | Referans listesi, final raporları görülmeden kontrol edilip sabitlenir | `results/14_eval/reference_draft.md` |
| 5 | Sapma: model `temperature` ayarını yok saydığı için varsayılan ayar kullanılır | `docs/deviation_log.csv`, 2026-12-29 |
| 6 | Sapma: sunucu yoğunken (HTTP 503) koşu başarısız sayılmaz, sonra baştan yapılır | `docs/deviation_log.csv`, 2026-12-29 |
| 7 | Sapma: 16 raporu tek değerlendirici (öğrenci) puanlar, uyum ölçüsü verilmez | `docs/deviation_log.csv`, 2026-12-29 |
| 8 | Eşit token bütçeli ek deney ve tek ajanın kendi raporunu denetlemesi bu teslimde yapılmaz, sınırlılık olarak yazılır | Protokol Bölüm 12; ikinci deney orada "mümkünse" diye geçiyor |

## Değişiklik: tek değerlendirici

Protokol iki bağımsız insan değerlendirici istiyor. Danışman puanlamadan çekildi; 16 raporu yalnız öğrenci puanlayacak (2026-12-29, öğrenci aktarımı).
Bu yüzden uyum ölçüsü (Cohen kappa) hesaplanamaz ve kalite puanları tek kişinin değerlendirmesi olarak sunulur.

## Pilot sonuçları

`pilot_v5`'te altı mimarinin hepsi rapor üretti; raporların hepsi şemaya uydu ve 7/7 kaydı kapsadı. Bulunan sorunlar düzeltildi ve
`pilot_v6` başlatıldı. Aşağıdaki değerler `pilot_v6`'ya aittir; mimari karşılaştırması olarak kullanılmaz.

| | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Şema geçerli, 7/7 kayıt | — | evet | — | evet | evet | — |
| Süre (sn, beklemeler hariç) | — | 33,5 | — | 56,8 | 77,2 | — |
| Toplam token | — | 27.526 | — | 72.076 | 108.669 | — |
| Otomatik denetim bulgusu | — | 1 | — | 0 | 2 | — |

Bulgular: M1'de 21 metin Türkçe harf kullanılmadan yazıldı. M4'te bir kaydın atıf listesi metindeki atıflarla uyuşmadı. Kalan koşular Gemini
sunucusunun yoğunluğu (HTTP 503) yüzünden bekliyor.

## Rubrik özeti

Kriterler ve ağırlıklar protokol Ek A'daki gibidir: teknik doğruluk 20, kanıta dayanma 20, tehdit bilgisi 15, uygulanabilirlik 15, tamlık 10,
risk değerlendirmesi 10, belirsizlik 5, açıklık 5. Her kritere kısa bir puanlama yönergesi eklendi. Protokolün açık bıraktığı noktalarda önerilen kurallar:

- **Kod anahtarı:** Bütün puanlar dışa aktarılıp commit edilmeden açılmaz; açıldıktan sonra puan değiştirilmez.
- **Başarısız rapor:** Koşusu başarısız olan ya da şemaya uymayan rapor puanlanmaz, sayısı verilir. Ek analizde puanı 0 sayılır.
- **Kaynak kullanmayan mimariler:** Yalnız kaynak vermedikleri için "tehdit bilgisi" puanı düşürülmez.
- **İddialar:** Analiz cümleleri, risk gerekçeleri, CVE'ler ve kayıtlar arası ilişki açıklaması rapordan otomatik çıkarılır, elle seçilmez.

## Puanlama nasıl yapılacak?

- Form tek bir HTML dosyasıdır, tarayıcıda internetsiz açılır. Raporlar R01–R16 kodlarıyla ve karışık sırada görünür; mimari adı yazmaz.
- **Bölüm 1:** Her mimarinin ilk raporu, 6 rapor. Protokole göre ana karşılaştırma budur. **Bölüm 2:** Kalan 10 rapor.
- Pilot raporlarında 22–29 iddia var; her raporda ayrıca sekiz kriter puanlanır. Rapor başına 20–30 dakika tahmin ediliyor: Bölüm 1 için
  2–3 saat, tamamı için 5–8 saat. Bu süre ölçülmedi.

## Bilinen sınırlar

- **Körlük tam değildir.** Koşuları öğrenci yapıyor, kaynak kullanan raporlar kaynaklarından tanınabilir ve şablon raporun (M0) dili farklıdır. 
  Puanlayan kişi projenin içindedir; ikinci bir puanla karşılaştırma yoktur.
- Tek alert batch'i vardır; anlamlılık testi yapılmaz ve sonuçlar betimleyicidir.
- Sonuçlar yalnız seçilen Gemini modeli için geçerlidir.

## Onay

| Kapı | Karar | Onaylayan | Tarih |
|---|---|---|---|
| G4 (1–8) | — | — | — |
