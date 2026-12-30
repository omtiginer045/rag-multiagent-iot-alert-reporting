# G4 onay paketi

> AI yardımıyla yazıldı; pilot sonuçları tamamlandı (2026-12-30). G4 onayı 2026-12-30'da verildi (öğrenci aktarımı).

## Onayı istenen kararlar

| No | Karar | Ayrıntı |
|---|---|---|
| 1 | Kaynak arşivi ve arama ayarı sabitlenir: 350 token'lık parçalar, kayıt başına 5 parça | `results/11_rag/stage_report.md` |
| 2 | Model, prompt'lar ve rapor şeması sabitlenir: `gemini-3.5-flash-lite`, düşünme seviyesi `high` | `configs/agents.yaml`, `prompts/`, `configs/report_schema.json` |
| 3 | Puanlama rubriği ve hesaplama kuralları sabitlenir | `configs/rubric.yaml` |
| 4 | Referans listesi, final raporları görülmeden kontrol edilip sabitlenir | `results/14_eval/reference_draft.md` |
| 5 | Sapma: model `temperature` ayarını yok saydığı için varsayılan ayar kullanılır | `docs/deviation_log.csv`, 2026-12-29 |
| 6 | Sapma: sunucu yoğunken (HTTP 503) koşu başarısız sayılmaz, sonra baştan yapılır | `docs/deviation_log.csv`, 2026-12-29 |
| 7 | Sapma: 16 raporu insan yerine yapay zekâ (Claude) puanlar, uyum ölçüsü verilmez | `docs/deviation_log.csv`, 2026-12-30 |
| 8 | Eşit token bütçeli ek deney ve tek ajanın kendi raporunu denetlemesi bu teslimde yapılmaz, sınırlılık olarak yazılır | Protokol Bölüm 12; ikinci deney orada "mümkünse" diye geçiyor |

## Değişiklik: tek değerlendirici yapay zekâ

Protokol iki bağımsız insan değerlendirici istiyor. Danışman puanlamadan çekildi (2026-12-29); teslim tarihi nedeniyle raporları yapay zekâ puanlar,
öğrenci gerekçeleri inceler (2026-12-30, öğrenci aktarımı). Protokol yapay zekâ değerlendirmesini yalnız insan puanına yardımcı olarak öngörüyor.
Bu yüzden uyum ölçüsü (Cohen kappa) hesaplanamaz ve kalite puanları insan değerlendirmesi olarak değil, AI puanı olarak sunulur.
Pilot puanları: `results/14_eval/pilot_v6/ai_puanlama.pdf`.

## Pilot sonuçları

`pilot_v5`'te altı mimarinin hepsi rapor üretti; raporların hepsi şemaya uydu ve 7/7 kaydı kapsadı. Bulunan sorunlar düzeltildi ve
`pilot_v6` yapıldı; o da 6/6 tamamlandı. Aşağıdaki değerler `pilot_v6`'ya aittir; mimari karşılaştırması olarak kullanılmaz.

| | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Şema geçerli, 7/7 kayıt | evet | evet | evet | evet | evet | evet |
| Süre (sn, beklemeler hariç) | 0,0 | 33,5 | 33,8 | 56,8 | 77,2 | 81,0 |
| Toplam token | 0 | 27.526 | 36.592 | 72.076 | 108.669 | 136.464 |
| Tahmini maliyet (USD, ücretli tarifeyle) | 0 | 0,035 | 0,040 | 0,070 | 0,104 | 0,110 |
| Rapor kelimesi | 886 | 671 | 812 | 1.106 | 1.019 | 989 |
| Otomatik denetim bulgusu | 0 | 1 | 0 | 0 | 2 | 0 |

Bulgular: M1'de 21 metin Türkçe harf kullanılmadan yazıldı. M4'te bir kaydın atıf listesi metindeki atıflarla uyuşmadı. Raporlarda
uydurma ya da başka kayda ait kaynak ve CVE yok.

Raporlar okununca görülen kusurlar:

- M5'te 14 önerinin 14'ünde, M3'te 14 önerinin 6'sında "koşul" alanına koşul yerine amaç yazılmış ("… önlemek için").
- M5, P0004 için güvenlik duvarı önerisine ilgisiz bir kaynak (HTML Smuggling) bağladı; denetçi ajan bunu fark etmedi ve düzeltme istemedi.

Prompt'lar bu kuralları zaten yazıyor. Bu yüzden yeni prompt değişikliği yapılmadı: kusurlar mimarilerin çıktı kalitesidir ve final raporlarında
rubrikle puanlanır. Düzeltme adımı `pilot_v5`'te çalıştığı için denenmiş durumdadır.

**Sunucu yoğunluğu:** 49 isteğin 31'i HTTP 503 aldı. M5 dört kez yarım kaldı, beşinci denemede tamamlandı; pilot yaklaşık 3 saat sürdü.
Final 13 yerine en çok 39 başarılı çağrı ister, aynı yoğunlukta uzun sürebilir.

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

- **Körlük tam değildir.** Puanlayan yapay zekâ rubriği, prompt'ları ve ajan kodunu da yazdı ve pilot raporlarını mimari adlarıyla görmüştü; kaynak kullanan raporlar kaynaklarından tanınabilir ve şablon raporun (M0) dili farklıdır. 
  İnsan puanıyla karşılaştırma yoktur.
- Tek alert batch'i vardır; anlamlılık testi yapılmaz ve sonuçlar betimleyicidir.
- Sonuçlar yalnız seçilen Gemini modeli için geçerlidir.

## Onay

| Kapı | Karar | Onaylayan | Tarih |
|---|---|---|---|
| G4 (1–8) | Onaylandı | Prof. Dr. Ayhan İstanbullu (öğrenci aktarımı) | 2026-12-30 |
