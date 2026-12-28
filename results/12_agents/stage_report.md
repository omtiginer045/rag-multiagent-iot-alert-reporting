# Aşama 12 — Karşılaştırılacak ajan mimarileri: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. LLM koşuları henüz yapılmadı; `—` alanları öğrencinin koşularından sonra doldurulur.

## Mimariler

| ID | Akış | RAG | Koşu başına çağrı |
|---|---|---|---|
| M0 | Kural tabanlı şablon (`configs/m0_templates.yaml`) | — | 0 |
| M1 | Tek ajan | — | 1 |
| M2 | Tek ajan | ✓ | 1 |
| M3 | Analyst → Remediator → Reporter | — | 3 |
| M4 | Analyst → Remediator → Reporter | ✓ | 3 |
| M5 | M4 + Supervisor; sorun varsa Reporter bir kez düzeltir | ✓ | 4–5 |

Final: M1–M5 üçer kez, teknik tekrarlar hariç en çok 39 çağrı.

## Karşılaştırmayı adil tutan kurallar

- **Aynı girdi:** Yedi alert'lik batch, dosyadaki metniyle bütün ajanlara gider. SHA-256 her koşudan önce denetlenir.
- **Aynı talimat:** Ortak kurallar ve görev metinleri tektir (`prompts/`). M1 ve M2 üç görevi tek çağrıda, M3–M5 ayrı ajanlarda alır.
- **Aynı çıktı:** Bütün raporlar `configs/report_schema.json` ile üretilir ve aynı şablonla Markdown'a çevrilir. Uzunluk sınırları aynıdır.
- **Aynı kaynaklar:** RAG araması bir kez yapılır (350 token, `single`, k = 5); M2, M4 ve M5 aynı parçaları alır.
- **Aynı model:** Model, düşünme seviyesi ve token sınırı bütün çağrılarda aynıdır.
- **Bağımsız koşular:** Önceki koşunun çıktısı ya da belleği kullanılmaz (`store=False`). Sıra, her tekrar bloğunun içinde karıştırılır.
- Prompt'larda alert seçim kuralı, gerçek sınıflar ve kayıtların kaynağı yazmaz.

## Model ve SDK

| Alan | Değer |
|---|---|
| Model | `gemini-3.8-flash`; pilot sonunda (G4) kilitlenir |
| SDK | `google-genai` 3.12.0, Interactions API |
| Düşünme seviyesi | `medium` (modelin varsayılanı) |
| Çıktı sınırı | 32.768 token, düşünme token'ları dahil |
| Temperature | Gönderilmez; model bu ayarı yok sayıyor (sapma önerisi) |
| Seed | Gönderilmez; üç tekrar bağımsız çağrıdır, determinism iddiası yoktur |
| Hesap kotası (öğrenci bildirdi, 2026-12-29) | 5 istek/dk, 250.000 token/dk, 20 istek/gün |

**Model seçimi:** Ücretsiz katmanda bulunan kararlı sürümler arasından seçildi. `gemini-3.5-flash-lite` günde 500 istek veriyor, ama daha hafif bir
modeldir. Pilot en çok 13, final en çok 39 istek ister; günde 20 istekle pilot bir güne sığar, final birkaç güne bölünür. Kota proje
başına sayıldığı için deney ayrı bir projede yapılacaktır.

Kaynaklar (2026-12-29'da okundu): [modeller](https://aistudio.google.com/docs/models),
[fiyatlar](https://aistudio.google.com/docs/pricing), [metin üretimi](https://aistudio.google.com/docs/text-generation),
[bölgeler](https://aistudio.google.com/docs/available-regions), [kullanım koşulları](https://aistudio.google.com/docs/terms).

## Hata kuralları (koşulardan önce yazıldı)

| Durum | Ne yapılır? |
|---|---|
| Bağlantı hatası, zaman aşımı, 5xx | En çok 1 teknik tekrar; yine olmazsa koşu `failed` |
| Geçersiz JSON ya da yarım yanıt | Tekrarlanmaz; koşu `failed` |
| Şemaya uymayan rapor | Kaydedilir, `schema_valid = 0` |
| Kota (429) | 60, 120 ve 300 sn beklenir; yine olmazsa oturum durur, koşu daha sonra baştan çalışır |
| Günlük istek sınırı koşuya yetmiyor | Koşu hiç başlamaz; kota sıfırlanınca aynı komutla devam edilir |
| İstek reddi (diğer 4xx) | Oturum durur; model sonuç üretmediği için başarısız koşu sayılmaz |

Her deneme `calls.jsonl` dosyasına yazılır; yarım kalan denemeler silinmez. SDK'nın kendi gizli tekrarları kapalıdır.

## Güvenlik

- Ajanların aracı yoktur; yalnız metin alır ve JSON döndürür. Ağda ya da cihazda işlem yapamaz.
- Alert'lerde IP, cihaz, zaman ya da kişi bilgisi yoktur. Google'a yalnız alert batch'i, prompt'lar, açık kaynaklardan parçalar ve ara çıktılar gider.
- API anahtarı `.env` dosyasındadır (Git dışında); kayıtlara yazılmaz.

## Koşu bilgisi

| Adım | Sonuç |
|---|---|
| `pilot_v1` planı | Yazıldı: `agents_pilot_v1_20261228T234141Z`, commit `4b250f1`. Arama sonuçları Aşama 11 pilotuyla aynı |
| `pilot_v1` M0 denemesi | Yarıda kaldı: rapor yazıldı, maliyet hesabında betik durdu. API çağrısı yapılmadı |
| `pilot_v2` planı ve M0 | — |
| `pilot_v2` M1–M5 | — |

**`pilot_v1` neden durdu?** Fiyat tablosu 29 Aralık'ta başlıyordu, betik ise UTC tarihini kullandı ve orada gün henüz 28 Aralık'tı.
Tablodaki başlangıç tarihi kaldırıldı. Aynı düzeltmede M0 raporundaki büyük sayıların yazımı da okunur yapıldı (`2.135e+04` → `21350` gibi).
Kod ve ayar değiştiği için yeni plan `pilot_v2` adıyla yapılır; `pilot_v1` klasörü silinmez.

## Danışmana sorulacaklar

- Temperature sapması (`docs/deviation_log.csv`, 2026-12-29).
- Protokol Bölüm 12'deki ek denemeler: eşit token bütçeli koşu ve tek ajanın kendi raporunu denetlemesi ("mümkünse"). Henüz kurulmadı;
  pilotta token kullanımı görülünce karar verilmesi önerilir.

## Kontrol listesi (protokol Bölüm 12)

- ☐ Altı konfigürasyon aynı giriş ve final schema ile çalışıyor.
- ☐ Model ve prompt sürümleri donduruldu. Gemini model ID, SDK, kota, anonimleştirme ve çağrı logları doğrulandı.
- ☐ Gerçek ağda otomatik aksiyon yok (kodda araç yok; pilot raporlarında da kontrol edilecek).
