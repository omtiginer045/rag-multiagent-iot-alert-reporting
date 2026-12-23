# Aşama 01 — Araştırma soruları ve protokol kaydı: aşama raporu

> AI yardımıyla yazıldı. Aşama **tamamlandı**; danışman G1'i onayladı (öğrenci aktarımı, 2026-12-23).

## Durum

| Konu | Belge | Durum |
|---|---|---|
| Araştırma soruları (RQ1–RQ4) ve hipotezler (H1–H3) | `docs/protocol.md`, Bölüm 01 | Protokolde tanımlı |
| Sabitler (seed, oran, arama bütçesi, tekrar sayısı) | `configs/protocol.yaml` | Git'te kayıtlı |
| Tarama sorguları ve ölçütler | `docs/literature_search.md` | Scopus'ta çalıştırıldı (2026-12-23) |
| Literatür matrisi | `docs/literature_matrix.csv` | 48 aday; 26 yayının analiz sütunları dolu; 26'sını öğrenci okudu (öğrenci beyanı, 2026-12-23) |
| Test erişim yetkisi ve açılma koşulları | `docs/test_access_policy.md` | Onaylandı (G1, 2026-12-23) |
| Sapma kaydı | `docs/deviation_log.csv` | 7 kayıt; hepsinin onaylayanı yazılı |
| Protokol tutarsızlıkları (a)–(c) | `docs/protocol.md` sonu | Öneriler onaylandı |

## Literatür taraması

| Alan | Değer |
|---|---|
| Tarama tarihi | 2026-12-23 |
| Veri tabanları | Scopus (WoS'a erişilemedi; danışman yalnız Scopus'u yeterli buldu) |
| Bulunan / tam metne alınan / dahil edilen | 1862 / 27 / 17. Tarama dışından gelen 9 yayınla birlikte matriste 26 yayın dahil |
| Tam metni okunan yayın | Öğrenci: 26 (öğrenci beyanı, 2026-12-23). AI: 26 yayının tam metni veya ana bölümleri (2026-12-23) |

## Araştırma boşluğu ve özgünlük

> AI yardımıyla yazıldı (2026-12-23); danışman G1 ile onayladı (2026-12-23). Dayanak: `docs/literature_matrix.csv`.
> "Yok", okunan bölümlerde görülmedi demektir. Bazı yayınların yalnız ana bölümleri okundu.

### Yakın çalışmalar

| Yayın | Veri | Çok ajan | RAG'li / RAG'siz | Tek / çok ajan | Raporun kanıta bağlılığı | İnsan değerlendirme |
|---|---|---|---|---|---|---|
| L16 CyberRAG | Web saldırı metinleri | Hayır | Var | Yok | Otomatik (factual consistency) | Yok |
| L17 Chou ve ark. | IoT akışı | Raporu tek ajan yazıyor | Yok | Yok | LLM hakem (faithfulness) | Yok |
| L18 Ikbarieh ve ark. | CICIoT2023, Edge-IIoTset | Hayır | Yok | Yok | Yok (genel rapor puanı) | Bir uzman |
| L19 Cadet ve ark. | Güvenlik logları | Hayır | Tek senaryoda | Yok | Yok (recall) | Referans yanıtlar iki analistten |
| L22 AutoBnB-RAG | Masa oyunu simülasyonu | Evet | Var | Yok (8 takım yapısı) | Yok (kazanma oranı) | Yok |
| L32 Cognitive SOC | Ağ akışı (UNSW-NB15) | Evet (3) | Var; RAG'siz LLM yok | Var, fakat farklı LLM'lerle | İddia düzeyinde, otomatik (kanıta bağlanma) | Yok |
| L33 EFIR | CVE soruları | Hayır | RAG hep var; onarımlı / onarımsız | Yok | İddia düzeyinde, otomatik | 300 iddiada, denetleyici için |
| L35 Briliyant ve ark. | CICIoT2023 senaryoları | Hayır | Üç arama yöntemi | Yok | LLM hakem (RAGAS) | Senaryoları iki uzman doğruladı |
| L36 LENS | IoT akışı (RT-IoT2022) | Beş modül; LLM'i yalnız biri kullanıyor | Var, aynı modelle | Yok | Otomatik (yalnız ATT&CK/CVE kimlikleri) | Sonraki çalışmaya bırakılmış |
| L37 LAIDS | Kurumsal loglar | Evet (2) | Var | Yok | Ölçülmemiş (raporda kanıt türleri ayrılıyor) | Yok |
| L43 VERIFY-RAG | Siber tehdit soruları | Evet | RAG hep var; denetimli / denetimsiz | Yok | Otomatik (NLI ve LLM hakem) | 50 hakem etiketi elle kontrol |
| L44 Demo sistemi | IoT akışı (ACI IoT 2023) | Evet | Var | Yok | Otomatik (NLI), testin %1'i | Yok |
| L46 Eilertsen ve ark. | Sunucu logları | Sıralı üç LLM | RAG yok | İş akışlı / akışsız | Yok (karar doğruluğu) | Yok |
| L47 MA-IDS | IoT akışı | Evet (2) | Var | Yok | Yok (sınıflandırma) | Yok |
| L48 RAG-IDS | Ağ akışı | Evet (3) | Görülmedi | Yok | Sonraki çalışmaya bırakılmış | Yok |

### Boşluk
1. **Etkiler ayrılmıyor.** RAG, görev ayrımı ve denetçi ajan genellikle tek paket olarak sunuluyor. Okunan yayınlarda üçünün etkisini
   aynı uyarılar ve aynı LLM ile ayrı ayrı ölçen bir tasarım bulunmadı. En yakın ikisi L32 ve L36. L32, IDS alert'lerinde tek ajanlı RAG ile üç ajanlı
   sistemi karşılaştırıyor, fakat sistemler farklı LLM'ler kullanıyor ve RAG'siz LLM yok; farkın görev ayrımından mı modelden mi geldiği
   bilinmiyor. L36, IoT raporunda RAG etkisini aynı modelle ölçüyor, fakat tek ajan/çok ajan karşılaştırması ve denetçi ajan yok.
   L33 ve L43 denetim adımının etkisini ayırıyor, ajan karşılaştırması yapmıyor ve IDS raporu üretmiyor. L23, çok ajanlı sistemlerin kendiliğinden daha iyi olmadığını gösteriyor.
2. **IDS raporlarındaki iddialar bağımsız denetlenmiyor.** L32 kanıtsız iddia oranını IDS alert'lerinde ölçüyor, fakat otomatik olarak ve
   yalnız kanıta bağlanmaya bakarak; iddianın doğruluğunu ölçmüyor. L36 yalnız ATT&CK ve CVE kimliklerini denetliyor. L33 bunu CVE soruları için iddia düzeyinde yapıyor, fakat iddiaları eleyen ve
   başarıyı ölçen aynı otomatik denetleyici. IDS raporu üreten yayınlarda L17 üreticiyle aynı LLM'i hakem yapıyor,
   L18 genel puan veriyor, L48 ölçümü sonraya bırakıyor. L34, kaynağa bağlı bir yanıtın yanlış olabileceğini; L35, iddiaların önemli kısmının desteksiz kaldığını; L40, LLM hakemin tek başına yetmediğini gösteriyor.
3. **Tespit skorları çoğu zaman iyimser koşullarda veriliyor.** L02 ve L04 gibi çalışmalarda rastgele bölme veya dengeleme var;
   L06, L28 ve L29 veri kaynaklı sorunları gösteriyor. L25, split'ten önce sentetik veri eklemenin CICIoT2023'te macro-F1'i 0,88'den 0,96'ya
   çıkardığını, aynı gerçek test satırlarında ise iyileşme olmadığını ölçüyor.

### Bu çalışmanın katkısı
1. Altı mimarinin (M0–M5) aynı 7 alert, aynı LLM ve aynı rapor şemasıyla karşılaştırılması: RAG etkisi (M1–M2, M3–M4),
   görev ayrımı (M1–M3, M2–M4) ve denetçi etkisi (M4–M5) ayrı görülür (RQ2, RQ3). Maliyet ve gecikme de ölçülür (RQ4).
2. IDS alert raporlarındaki desteklenmeyen iddiaların, sistemdeki denetçiden bağımsız ve mimari adını görmeyen insanlarca puanlanması;
   doğruluk ile kanıta bağlılığın ayrı ölçülmesi.
3. DNN, 1D-CNN, LSTM ve GRU'nun yeniden örnekleme olmadan, kopya gruplu split ve beş seed ile Macro-F1 üzerinden karşılaştırılması (RQ1);
   near-duplicate ve etiket sorunlarının açıkça raporlanması.

### İddia edilmeyenler
- "İlk" olma iddiası yoktur. IoT, RAG ve çok ajan birleşimi L44 ve L47'de, ağ akışından olay raporu L17, L36, L44 ve L48'de vardır.
- İddia düzeyinde doğrulama ve desteklenmeyen iddia ölçümü yeni bir yöntem olarak sunulmaz; L33 ve L43 siber güvenlik RAG'inde, L32 IDS alert'lerinde yapmıştır.
- Tek ajan ile çok ajanı karşılaştırmak yeni değildir; L32 yapmıştır. Fark, aynı LLM ile ve RAG etkisinden ayrı ölçmektir.
- RAG'in raporlama veya kararı iyileştirdiği yeni bir bulgu olarak sunulmaz; L16, L19, L22 ve L36'da benzer sonuçlar vardır. L36 bunu IoT raporunda, aynı modelle ölçmüştür.
- Denetçinin her zaman yararlı olduğu varsayılmaz. L43'te küçük modellerin öz eleştirisi accuracy'yi 0,460'tan 0,411'e düşürmüştür; H2'nin tersi çıkarsa sonuç olduğu gibi raporlanır.
- Final deney tek 7-alert batch'tir; sonuç pilot niteliğindedir, anlamlılık veya genelleme iddiası yapılmaz (`docs/limitations.md`, L4).
- Yeni bir IDS modeli veya daha yüksek tespit skoru hedeflenmez.

### Bu metni değiştirebilecek açık noktalar
- Özgünlük için en yakın görünen adayların hepsi okundu; matristeki 22 adayın tam metni okunmadı. WoS taranmadı.

## Danışman onayı

| Konu | Karar | Tarih |
|---|---|---|
| Protokol v2.1 | Onaylandı | 2026-12-22 |
| Tutarsızlık (a): son kontrol F1–F12'yi kapsar | Onaylandı | 2026-12-22 |
| Tutarsızlık (b): puan çıpaları Ek B, ağırlıklar Ek A | Onaylandı | 2026-12-22 |
| Tutarsızlık (c): "araştırma ekibi" ve "öğretim ekibi" aynı veri sağlayıcı | Onaylandı | 2026-12-22 |
| Test yalnız yazılı G3 onayıyla açılır; test ön işlemesi açılıştan sonra | Onaylandı | 2026-12-22 |
| Near-duplicate: split sabit kalır, Aşama 09'da ek analiz verilir | Onaylandı | 2026-12-22 |
| Literatür taramasında yalnız Scopus yeterli | Onaylandı | 2026-12-23 |
| G1: veri denetimi ve split, test açılma koşulları, katkı metni, L7–L8 | Onaylandı | 2026-12-23 |

Kararları öğrenci aktardı.

## Kontrol listesi

- ☑ Araştırma soruları ve literatür matrisi hazır. *(26 yayın okundu, 2026-12-23)*
- ☑ Protokol danışman onayından geçti ve sürümlendi. *(v2.1, 2026-12-22)*
- ☑ Test erişim yetkisi ve açılma koşulları belirlendi.
