# Literatür taraması — sorgu, ölçüt ve kayıt

> AI yardımıyla hazırlanan **taslak**. Taramayı öğrenci yapar; sonuç sayıları öğrencinin çıktısından, eleme kararları AI önerisinden gelir; son karar öğrencinindir.
> Q1–Q5 Scopus'ta çalıştırıldı (2026-12-23). WoS'a kampüs dışından erişilemedi; danışman yalnız Scopus'u yeterli buldu (aşağıda). Protokol Bölüm 01: en az 15 doğrudan ilgili yayın.

## Sorgular

| # | Konu | Web of Science (Topic) |
|---|---|---|
| Q1 | DL IDS + CICIoT2023 | `TS=("CICIoT2023" AND ("intrusion detection" OR "attack detection") AND ("deep learning" OR CNN OR LSTM OR GRU))` |
| Q2 | Leakage ve veri kalitesi | `TS=(("intrusion detection" OR NIDS) AND ("data leakage" OR duplicat* OR "dataset quality" OR "label* error*"))` |
| Q3 | RAG + güvenlik raporlama | `TS=(("retrieval-augmented generation" OR RAG) AND (cybersecurity OR "incident response" OR "security alert*" OR "threat intelligence"))` |
| Q4 | LLM ajanları + güvenlik | `TS=(("multi-agent" OR agentic) AND ("large language model*" OR LLM) AND (cybersecurity OR "incident response" OR "security operations"))` |
| Q5 | Rapor/LLM değerlendirmesi | `TS=(("large language model*" OR LLM) AND (hallucination OR groundedness OR faithfulness) AND evaluation AND (security OR "retrieval-augmented"))` |
| Q5b | Q5'in daraltılmış hali | `TS=("retrieval-augmented generation" AND (groundedness OR faithfulness OR "hallucination detection" OR "factual consistency") AND (evaluation OR benchmark OR metric*))` |

Q5 fazla genel kaldığı için (1144 sonuç) yalnız sonuç sayısına bakılarak daraltıldı; taramada Q5b kullanıldı.

Scopus karşılığı: `TS=(` yerine `TITLE-ABS-KEY(` yazılır, parantez içi aynı kalır. Örnek:
`TITLE-ABS-KEY("CICIoT2023" AND ("intrusion detection" OR "attack detection") AND ("deep learning" OR CNN OR LSTM OR GRU))`

Filtre: 2023–2026, İngilizce, makale + bildiri. Q2 için yıl alt sınırı 2010 (temel eleştiri yayınları).
Scopus'ta filtre sorgunun sonuna yazılır (Q2'de `PUBYEAR > 2009`):
`AND PUBYEAR > 2022 AND PUBYEAR < 2027 AND LANGUAGE(english) AND (DOCTYPE(ar) OR DOCTYPE(cp))`

## Dahil etme ölçütleri
- Konu, sorgu gruplarından en az biriyle doğrudan ilgili.
- Yöntem ve değerlendirme (veri, split, metrik) tam metinden okunabiliyor.
- Hakemli yayın. Ön baskı yalnız hakemli karşılığı yoksa ve konu çok yeniyse alınır; matriste "ön baskı" olarak belirtilir.

## Dışlama ölçütleri
- Tam metne erişilemiyor ya da yayının varlığı DOI/bağlantı ile doğrulanamıyor.
- IDS sonucu veriyor ama veri seti veya bölme yöntemi belirtilmemiş.
- Aynı çalışmanın tekrarı (en güncel hakemli sürüm tutulur).

## Tarama kaydı (öğrenci doldurur)

| Tarih | Veri tabanı | Sorgu | Filtre | Sonuç | Başlık/özet elemesi sonrası | Dahil edilen |
|---|---|---|---|---:|---:|---:|
| — | WoS | — | çalıştırılmadı (erişim yok; danışman kararı) | — | — | — |
| 2026-12-23 | Scopus | Q1 | 2023–2026, İngilizce, makale + bildiri | 227 | 4 | 2 |
| 2026-12-23 | Scopus | Q2 | 2010–2026, İngilizce, makale + bildiri | 506 | 5 | 3 |
| 2026-12-23 | Scopus | Q3 | 2023–2026, İngilizce, makale + bildiri | 348 | 11 | 10 |
| 2026-12-23 | Scopus | Q4 | 2023–2026, İngilizce, makale + bildiri | 263 | 10 | 8 |
| 2026-12-23 | Scopus | Q5 | 2023–2026, İngilizce, makale + bildiri | 1144 | daraltıldı, elenmedi | — |
| 2026-12-23 | Scopus | Q5b | 2023–2026, İngilizce, makale + bildiri | 582 | 9 | 3 |

"Eleme sonrası" sayıları, öğrencinin onayladığı AI önerilerine dayanır. Bir yayın birden çok sorguda sayılabilir; benzersiz toplam 27'dir (22 yeni, 5'i matriste vardı). "Dahil edilen", okunup matriste `dahil` kararı alanlardır: benzersiz toplam 17. Kalan 10 yayının tam metni okunmadı.

İndirilen beş listede 1926 kayıt, tekrarlar çıkınca **1862 benzersiz yayın** var (61'i birden çok sorguda). Scopus dosyaları özet metni içerdiği için repoya konmaz.

**WoS erişimi (2026-12-23):** Uzaktan erişim uygulaması bağlıyken WoS, Clarivate tanıtım sayfasına yönlendirdi. WoS'un kurum doğrulama adresi (`webofknowledge.com`) uygulamanın yönlendirme listesinde yok. Tarama yalnız Scopus ile yapıldı. Danışman bunu yeterli buldu (2026-12-23, öğrenci aktarımı).

## Eleme listesi (`docs/literature_screening.csv`)
- 1862 yayının tamamı elle elenmedi. AI yardımıyla başlık, özet ve anahtar kelimelerde konu terimleri aranıp puanlandı; her sorgunun ilk 40 kaydı listeye alındı.
- Artı puan alan terimler: CICIoT2023, CNN/LSTM/GRU, çok sınıf, dengesizlik, macro-F1 (Q1); leakage, duplicate, etiket hatası, veri kalitesi (Q2); uyarı/olay raporu, SOC, kanıt, atıf, halüsinasyon, IoT (Q3–Q4); faithfulness, değerlendirme, LLM hakem, insan değerlendirmesi (Q5b). Başlıkta geçen terim 1,5 kat sayılır, atıf sayısı en fazla 1,5 puan ekler. Kapsam dışı terimler (ör. federated, tıp, sızma testi) puan düşürür.
- `priority` = A: özeti AI tarafından okunup önerilen 20 yayın; üçü ilk 40 dışından eklendi. B: yalnız puana göre gelenler.
- **Sınırlılık:** Puanlama, terimleri farklı yazılmış ilgili yayınları kaçırabilir. Bu, sistematik derleme değildir.
- `decision` (`dahil` / `dışlandı`) ve `decision_reason` sütunları öğrencinin isteğiyle **AI önerisi** olarak dolduruldu (2026-12-23). `decision_basis` kararın özete mi yalnız başlığa mı dayandığını gösterir (46 özet, 147 başlık). **Öğrenci onayı: 2026-12-23, değişiklik yapılmadan.**
- `dahil`, tam metin okumasına alındığı anlamına gelir; son karar matriste verilir. Gerekçesi "Yedek" ile başlayanlar, açılamayan bir yayının yerine alınabilir.
- Dahil edilen 22 yeni yayın matrise L25–L46 olarak eklendi.

## Matris (`docs/literature_matrix.csv`)
- 48 **aday** yayın içerir: L01–L24 ön aramadan, L25–L46 Scopus taramasından, L47–L48 özgünlük kontrolünden (2026-12-23): L48 arXiv aramasıyla, L47 onun kaynakçasından bulundu. `id_check`, başlık/yazar/DOI bilgisinin nereden doğrulandığını gösterir.
- 26 yayının analiz sütunları dolu (L01–L04, L06, L16–L19, L22, L23, L25, L28, L29, L32–L37, L40, L43, L44, L46–L48). Tam metinleri veya ana bölümlerini AI okudu (2026-12-23); hangi bölümlerin okunduğu `read_date` sütunundadır. Öğrenci 26 yayının hepsini okuduğunu bildirdi (2026-12-23).
- Kalan 22 adayın tam metni okunmadı; bunlarda `why_suggested` yalnız başlık, özet veya arama özetine dayanır.
- L25, L32, L33, L37, L43 ve L44 üniversitenin IEEE Xplore erişimiyle okundu. L36'nın PDF'ini öğrenci indirdi, AI okudu.
- `data`, `split`, `model`, `rag_source`, `agent_role`, `metrics`, `limitations`, `research_gap` sütunlarını öğrenci tam metinden doldurur. İlgisi yoksa `N/A` yazılır.
- `decision`: `dahil` / `dışlandı`; gerekçe `decision_reason` sütununa yazılır.
- Özgünlük iddiası bu tablo dolduktan sonra yazılır. En yakın çalışmalar önce okunmalı: L16, L17, L18; veri seti için L06.
