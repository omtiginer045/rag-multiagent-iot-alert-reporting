# Aşama 12 — Karşılaştırılacak ajan mimarileri: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. Pilot koşuları tamamlandı; G4 onayı 2026-12-30'da verildi (öğrenci aktarımı). Final koşular Aşama 13'te yapılır.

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
- **Aynı çıktı:** Bütün raporlar `configs/report_schema.json` ile denetlenir ve aynı şablonla Markdown'a çevrilir. Uzunluk sınırları aynıdır.
- **Aynı kaynaklar:** RAG araması bir kez yapılır (350 token, `single`, k = 5); M2, M4 ve M5 aynı parçaları alır.
- **Aynı model:** Model, düşünme seviyesi ve token sınırı bütün çağrılarda aynıdır.
- **Bağımsız koşular:** Önceki koşunun çıktısı ya da belleği kullanılmaz (`store=False`). Sıra, her tekrar bloğunun içinde karıştırılır.
- Prompt'larda alert seçim kuralı, gerçek sınıflar ve kayıtların kaynağı yazmaz.

## Model ve SDK

| Alan | Değer |
|---|---|
| Model | `gemini-3.5-flash-lite`; pilot sonunda (G4) kilitlenir |
| SDK | `google-genai` 3.12.0, Interactions API |
| Düşünme seviyesi | `high` (modelin varsayılanı `minimal`; `pilot_v5`'ten sonra `medium`'dan yükseltildi) |
| Çıktı sınırı | 32.768 token, düşünme token'ları dahil |
| Temperature | Gönderilmez; model bu ayarı yok sayıyor (sapma önerisi) |
| Seed | Gönderilmez; üç tekrar bağımsız çağrıdır, determinism iddiası yoktur |
| Hesap kotası (öğrenci bildirdi, 2026-12-29) | 15 istek/dk, 250.000 token/dk, 500 istek/gün (başka bir projede görüldü; `bitirme-iot-ajan` için doğrulanacak) |

**Model seçimi:** İlk seçim `gemini-3.8-flash` idi. `pilot_v2` ve `pilot_v3`'te 15 denemenin 14'ü HTTP 503 verdi; geliştirici forumunda da aynı
sorun bildiriliyor ([örnek](https://discuss.ai.google.dev/t/gemini-3-8-flash-api-consistently-returns-503-unavailable-despite-available-quota/207507)). Bu yüzden pilotta, final koşulardan önce `gemini-3.5-flash-lite` modeline geçildi
(öğrenci kararı). Kararlı sürümdür, ücretsiz katmanda vardır, JSON şemasını destekler ve kapanış tarihi duyurulmamıştır. Daha hafif bir model
olduğu için rapor kalitesi 3.8 Flash'tan düşük olabilir; bütün LLM mimarileri aynı modeli kullandığından karşılaştırma etkilenmez, ama sonuçlar
yalnız bu model için geçerlidir. Pilot en çok 13, final en çok 39 istek ister.

Kaynaklar (2026-12-29'da okundu): [modeller](https://aistudio.google.com/docs/models),
[fiyatlar](https://aistudio.google.com/docs/pricing), [metin üretimi](https://aistudio.google.com/docs/text-generation),
[bölgeler](https://aistudio.google.com/docs/available-regions), [kullanım koşulları](https://aistudio.google.com/docs/terms).

## Hata kuralları

Koşulardan önce yazıldı. 503 kuralı `pilot_v2`'den sonra, final koşulardan önce değiştirildi (sapma önerisi, danışman onayı bekliyor).

| Durum | Ne yapılır? |
|---|---|
| Bağlantı hatası, zaman aşımı, 503 dışındaki 5xx | En çok 1 teknik tekrar; yine olmazsa koşu `failed` |
| Geçersiz JSON ya da yarım yanıt | Tekrarlanmaz; koşu `failed` |
| Şemaya uymayan rapor | Kaydedilir, `schema_valid = 0` |
| Kota (429) ya da model aşırı yoğun (503) | Her çağrıda en çok 60, 120 ve 300 sn beklenir; yine olmazsa oturum durur, koşu daha sonra baştan çalışır |
| Günlük istek sınırı koşuya yetmiyor | Koşu hiç başlamaz; kota sıfırlanınca aynı komutla devam edilir |
| İstek reddi (diğer 4xx) | Oturum durur; model sonuç üretmediği için başarısız koşu sayılmaz |

Her deneme `calls.jsonl` dosyasına yazılır; yarım kalan denemeler silinmez ve sayıları `run_log.csv` içinde `restarts` olarak verilir.
429 ve 503 beklemeleri `latency_s` süresine katılmaz, `wait_s` olarak ayrı yazılır. SDK'nın kendi gizli tekrarları kapalıdır.

## Güvenlik

- Ajanların aracı yoktur; yalnız metin alır ve JSON döndürür. Ağda ya da cihazda işlem yapamaz.
- Alert'lerde IP, cihaz, zaman ya da kişi bilgisi yoktur. Google'a yalnız alert batch'i, prompt'lar, açık kaynaklardan parçalar ve ara çıktılar gider.
- API anahtarı `.env` dosyasındadır (Git dışında); kayıtlara yazılmaz.

## Koşu bilgisi

| Adım | Sonuç |
|---|---|
| `pilot_v1` planı | Yazıldı: `agents_pilot_v1_20261228T234141Z`, commit `4b250f1`. Arama sonuçları Aşama 11 pilotuyla aynı |
| `pilot_v1` M0 denemesi | Yarıda kaldı: rapor yazıldı, maliyet hesabında betik durdu. API çağrısı yapılmadı |
| `pilot_v2` planı | `agents_pilot_v2_20261228T234528Z`, commit `0344081`; arama sonuçları `pilot_v1` ile aynı |
| `pilot_v2` M0 | Tamamlandı: şema geçerli, 7/7 kayıt, denetim bulgusu 0, 886 kelime, API çağrısı 0 |
| `pilot_v2` M1–M5 | 5/5 `failed`: Google sunucusu HTTP 503 döndürdü ("high demand"). 11 denemenin 10'u 503, biri başarılı |
| `pilot_v3` | Tamamlanmadı: M4'ün ilk çağrısında 4/4 deneme HTTP 503 verdi, oturum durdu. Model değiştiği için sürdürülmeyecek |
| `pilot_v4` (`gemini-3.5-flash-lite`) | Tamamlanmadı: M4'te Analyst (12,4 sn) ve Remediator (10,1 sn) yanıt verdi, Reporter isteği HTTP 400 ile reddedildi |
| `pilot_v5` | 6/6 tamamlandı, hepsi şemaya uydu ve 7/7 kaydı kapsadı; ayrıntı aşağıda |
| `pilot_v6` | 6/6 tamamlandı, hepsi şemaya uydu ve 7/7 kaydı kapsadı; ayrıntı aşağıda |

### `pilot_v6` sonuçları

Düşünme seviyesi `high`. M1, M3 ve M4 `96e1b0d`, M5, M2 ve M0 `599783b` commit'indeyken çalıştı; ajan kodu, ayarlar ve prompt'lar arada değişmedi
(plandaki dosya hash'leri her başlangıçta denetlenir).

| | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Şema geçerli, 7/7 kayıt | evet | evet | evet | evet | evet | evet |
| Süre (sn, beklemeler hariç) | 0,0 | 33,5 | 33,8 | 56,8 | 77,2 | 81,0 |
| Toplam token | 0 | 27.526 | 36.592 | 72.076 | 108.669 | 136.464 |
| Tahmini maliyet (USD, ücretli tarifeyle) | 0 | 0,035 | 0,040 | 0,070 | 0,104 | 0,110 |
| Rapor kelimesi | 886 | 671 | 812 | 1.106 | 1.019 | 989 |
| Otomatik denetim bulgusu | 0 | 1 | 0 | 0 | 2 | 0 |

- `pilot_v5`'teki sorunlar azaldı: başka kayda ait kaynak kalmadı, her yanıtta düşünme token'ı var, analizler ölçümleri yorumluyor.
- Türkçe harfsiz metin yine görüldü (M1, 21 metin). M4'te P0001'in atıf listesi metindeki atıflarla uyuşmadı.
- M5'te 14/14, M3'te 6/14 öneride "koşul" alanına amaç yazıldı. M5 denetçisi, P0004'teki ilgisiz kaynağı (`attack-T1027.006#002`) fark etmedi.
- Prompt'lar bu kuralları zaten içerdiği için yeni değişiklik yapılmadı; kusurlar final raporlarında puanlanır.
- 49 isteğin 31'i HTTP 503 aldı. M5'in yarım kalan dört denemesi `calls.jsonl` içinde duruyor; token ve süre yalnız tamamlanan denemeye aittir.

### `pilot_v5` sonuçları

Koşu `23c962b` commit'iyle yapıldı; düşünme seviyesi `medium`.

| | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Çağrı | 0 | 1 | 1 | 3 | 3 | 5 |
| Süre (sn, beklemeler hariç) | 0,0 | 13,2 | 17,2 | 29,3 | 31,7 | 60,1 |
| Toplam token | 0 | 20.116 | 28.765 | 59.988 | 87.659 | 153.358 |
| Rapor kelimesi | 886 | 433 | 596 | 590 | 550 | 784 |
| Başka kayda ait kaynak | — | — | 3 | — | 1 | 6 |
| Türkçe harfsiz uzun metin | 0 | 0 | 0 | 0 | 22 | 1 |

Bunlar pilot değerleridir; mimari karşılaştırması olarak kullanılmaz. Görülen sorunlar ve yapılan genel düzeltmeler:

- **Yanlış kayda bağlanan kaynak:** On atfın hepsi batch'te gerçekten vardı, ama başka kayıt için getirilmişti; uydurma kaynak yok. Her parçaya
  `for_alerts` alanı eklendi. Denetim artık `source_from_other_alert` ile `unknown_source_id` bulgularını ayırıyor.
- **Yüzeysel analiz:** M1 ve M3 çoğu kayıtta yalnız IDS tahminini yineledi. Prompt artık ölçümün tahmini destekleyip desteklemediğini istiyor.
- **Türkçe harfsiz metin:** 13 çağrının ikisinde (M4 Reporter, M5 Analyst) görüldü. Prompt'a doğru yazım örneği eklendi. Sorun yine çıkarsa koşu
  tekrarlanmaz, sonuç olarak kaydedilir.
- **Düşünme token'ı:** 13 çağrının dördünde model `medium` seviyesinde hiç düşünme token'ı kullanmadı. Seviye bütün mimariler için `high` yapıldı.

**`pilot_v4` neden durdu?** Gemini, rapor şemasını iç içe uzunluk ve sayı sınırları yüzünden reddetti ("too many states for serving").
[Google belgesi](https://aistudio.google.com/docs/structured-output) bu sınırların prompt'a taşınmasını ve yanıt geldikten sonra denetlenmesini öneriyor. API'ye giden kopyadan
`minItems`, `maxItems`, `minimum` ve `maximum` çıkarıldı; asıl şema (`configs/report_schema.json`) değişmedi ve her rapor yine onunla
denetlenir. "En az 1" kuralları prompt'lara yazıldı. Analyst çıktısı yine çoğunlukla Türkçe harfsizdi. Prompt'taki kötü örnek kaldırıldı, bütün
ajanların girdisinin sonuna aynı dil hatırlatması eklendi ve denetime `no_turkish_letters` bulgusu kondu.

**`pilot_v2` ne gösterdi?** Başarısızlıkların hiçbiri model çıktısından gelmedi; model aşırı yoğundu (2026-12-29, 00.12–00.22 UTC).
Tek başarılı çağrı (M3 Analyst) şemaya uydu: 14.545 girdi, 3.341 çıktı, 2.979 düşünme token'ı, 189 sn. Bu çıktıda Türkçe harf hiç
kullanılmamıştı ve sayılar 14 basamağa kadar yazılmıştı. `prompts/common.md` dosyasına bu iki konu için birer kural eklendi. Sonraki pilot
`pilot_v3` adıyla yapılır; `pilot_v2` kayıtları silinmez.

**`pilot_v1` neden durdu?** Fiyat tablosu 29 Aralık'ta başlıyordu, betik ise UTC tarihini kullandı ve orada gün henüz 28 Aralık'tı.
Tablodaki başlangıç tarihi kaldırıldı. Aynı düzeltmede M0 raporundaki büyük sayıların yazımı da okunur yapıldı (`2.135e+04` → `21350` gibi).
Kod ve ayar değiştiği için yeni plan `pilot_v2` adıyla yapılır; `pilot_v1` klasörü silinmez.

## Danışmana sorulacaklar

- Temperature ve 503 sapmaları (`docs/deviation_log.csv`, 2026-12-29).
- Protokol Bölüm 12'deki ek denemeler: eşit token bütçeli koşu ve tek ajanın kendi raporunu denetlemesi ("mümkünse"). Henüz kurulmadı;
  pilotta token kullanımı görülünce karar verilmesi önerilir.

## Kontrol listesi (protokol Bölüm 12)

- ☐ Altı konfigürasyon aynı giriş ve final schema ile çalışıyor.
- ☐ Model ve prompt sürümleri donduruldu. Gemini model ID, SDK, kota, anonimleştirme ve çağrı logları doğrulandı.
- ☐ Gerçek ağda otomatik aksiyon yok (kodda araç yok; pilot raporlarında da kontrol edilecek).
