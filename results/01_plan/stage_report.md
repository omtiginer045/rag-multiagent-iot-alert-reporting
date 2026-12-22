# Aşama 01 — Araştırma soruları ve protokol kaydı: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `…` alanlarını öğrenci doldurur. Aşama henüz tamamlanmadı.

## Durum

| Konu | Belge | Durum |
|---|---|---|
| Araştırma soruları (RQ1–RQ4) ve hipotezler (H1–H3) | `docs/protocol.md`, Bölüm 01 | Protokolde tanımlı |
| Sabitler (seed, oran, arama bütçesi, tekrar sayısı) | `configs/protocol.yaml` | Git'te kayıtlı |
| Tarama sorguları ve ölçütler | `docs/literature_search.md` | Scopus'ta çalıştırıldı (2026-12-23); WoS açık |
| Literatür matrisi | `docs/literature_matrix.csv` | 48 aday; 19 yayının analiz sütunları dolu (AI okudu), öğrenci okuması açık |
| Test erişim yetkisi ve açılma koşulları | `docs/test_access_policy.md` | Temel kurallar onaylandı; ayrıntılı liste G1 özetinde |
| Sapma kaydı | `docs/deviation_log.csv` | 7 kayıt; hepsinin onaylayanı yazılı |
| Protokol tutarsızlıkları (a)–(c) | `docs/protocol.md` sonu | Öneriler onaylandı |

## Literatür taraması

| Alan | Değer |
|---|---|
| Tarama tarihi | 2026-12-23 |
| Veri tabanları | Scopus (WoS açık) |
| Bulunan / tam metne alınan / dahil edilen | 1862 / 27 / … |
| Tam metni okunan yayın | Öğrenci: … (en az 15). AI: 19 yayının tam metni veya ana bölümleri (2026-12-23) |

## Araştırma boşluğu ve özgünlük

> AI yardımıyla yazıldı (2026-12-23); öğrenci ve danışman onayı bekliyor. Dayanak: `docs/literature_matrix.csv`.
> "Yok", okunan bölümlerde görülmedi demektir. Bazı yayınların yalnız ana bölümleri okundu.

### Yakın çalışmalar

| Yayın | Veri | Çok ajan | RAG'li / RAG'siz | Tek / çok ajan | Raporun kanıta bağlılığı | İnsan değerlendirme |
|---|---|---|---|---|---|---|
| L16 CyberRAG | Web saldırı metinleri | Hayır | Var | Yok | Otomatik (factual consistency) | Yok |
| L17 Chou ve ark. | IoT akışı | Raporu tek ajan yazıyor | Yok | Yok | LLM hakem (faithfulness) | Yok |
| L18 Ikbarieh ve ark. | CICIoT2023, Edge-IIoTset | Hayır | Yok | Yok | Yok (genel rapor puanı) | Bir uzman |
| L19 Cadet ve ark. | Güvenlik logları | Hayır | Tek senaryoda | Yok | Yok (recall) | Referans yanıtlar iki analistten |
| L22 AutoBnB-RAG | Masa oyunu simülasyonu | Evet | Var | Yok (8 takım yapısı) | Yok (kazanma oranı) | Yok |
| L35 Briliyant ve ark. | CICIoT2023 senaryoları | Hayır | Üç arama yöntemi | Yok | LLM hakem (RAGAS) | Senaryoları iki uzman doğruladı |
| L46 Eilertsen ve ark. | Sunucu logları | Sıralı üç LLM | RAG yok | İş akışlı / akışsız | Yok (karar doğruluğu) | Yok |
| L47 MA-IDS | IoT akışı | Evet (2) | Var | Yok | Yok (sınıflandırma) | Yok |
| L48 RAG-IDS | Ağ akışı | Evet (3) | Görülmedi | Yok | Sonraki çalışmaya bırakılmış | Yok |

### Boşluk
1. **Etkiler ayrılmıyor.** RAG, görev ayrımı ve denetçi ajan genellikle tek paket olarak sunuluyor. Okunan yayınlarda üçünün etkisini
   aynı uyarılar ve aynı LLM ile ayrı ayrı ölçen bir tasarım bulunmadı. L23, çok ajanlı sistemlerin kendiliğinden daha iyi olmadığını gösteriyor.
2. **Rapordaki iddialar az denetleniyor.** Ölçüm çoğunlukla sınıflandırma doğruluğu veya genel puan. L34, kaynağa bağlı bir yanıtın
   yanlış olabileceğini; L35, iddiaların önemli kısmının desteksiz kaldığını; L40, LLM hakemin tek başına yetmediğini gösteriyor.
3. **Tespit skorları çoğu zaman iyimser koşullarda veriliyor.** L02 ve L04 gibi çalışmalarda rastgele bölme veya dengeleme var;
   L06, L28 ve L29 veri kaynaklı sorunları gösteriyor.

### Bu çalışmanın katkısı
1. Altı mimarinin (M0–M5) aynı 7 alert, aynı LLM ve aynı rapor şemasıyla karşılaştırılması: RAG etkisi (M1–M2, M3–M4),
   görev ayrımı (M1–M3, M2–M4) ve denetçi etkisi (M4–M5) ayrı görülür (RQ2, RQ3). Maliyet ve gecikme de ölçülür (RQ4).
2. Desteklenmeyen iddia oranının birincil sonuç olması; doğruluk ile kanıta bağlılığın ayrı puanlanması ve mimari adı gizli insan değerlendirmesi.
3. DNN, 1D-CNN, LSTM ve GRU'nun yeniden örnekleme olmadan, kopya gruplu split ve beş seed ile Macro-F1 üzerinden karşılaştırılması (RQ1);
   near-duplicate ve etiket sorunlarının açıkça raporlanması.

### İddia edilmeyenler
- "İlk" olma iddiası yoktur. IoT, RAG ve çok ajan birleşimi L47'de, ağ akışından olay raporu L17 ve L48'de vardır.
- RAG'in raporlama veya kararı iyileştirdiği yeni bir bulgu olarak sunulmaz; L16, L19 ve L22'de benzer sonuçlar vardır.
- Final deney tek 7-alert batch'tir; sonuç pilot niteliğindedir, anlamlılık veya genelleme iddiası yapılmaz (`docs/limitations.md`, L4).
- Yeni bir IDS modeli veya daha yüksek tespit skoru hedeflenmez.

### Bu metni değiştirebilecek açık noktalar
- Tam metnine ulaşılamayan yakın yayınlar: L32 (çok ajan, kanıt destekli anlatım), L33 (iddia onarımı), L36 ve L37. Özellikle L33, 2. boşluğu daraltabilir.
- Okunmamış yakın adaylar: L43 ve L44. WoS taraması yapılmadı.

## Danışman onayı

| Konu | Karar | Tarih |
|---|---|---|
| Protokol v2.1 | Onaylandı | 2026-12-22 |
| Tutarsızlık (a): son kontrol F1–F12'yi kapsar | Onaylandı | 2026-12-22 |
| Tutarsızlık (b): puan çıpaları Ek B, ağırlıklar Ek A | Onaylandı | 2026-12-22 |
| Tutarsızlık (c): "araştırma ekibi" ve "öğretim ekibi" aynı veri sağlayıcı | Onaylandı | 2026-12-22 |
| Test yalnız yazılı G3 onayıyla açılır; test ön işlemesi açılıştan sonra | Onaylandı | 2026-12-22 |
| Near-duplicate: split sabit kalır, Aşama 09'da ek analiz verilir | Onaylandı | 2026-12-22 |

Kararları öğrenci aktardı.

## Kontrol listesi

- ☐ Araştırma soruları ve literatür matrisi hazır.
- ☑ Protokol danışman onayından geçti ve sürümlendi. *(v2.1, 2026-12-22)*
- ☑ Test erişim yetkisi ve açılma koşulları belirlendi.
