# Literatür taraması — sorgu, ölçüt ve kayıt

> AI yardımıyla hazırlanan **taslak**. Taramayı öğrenci yapar; tarih, sonuç sayısı ve kararlar öğrenci tarafından doldurulur.
> Sorgular WoS ve Scopus'ta **denenmedi**. Protokol Bölüm 01: en az 15 doğrudan ilgili yayın.

## Sorgular

| # | Konu | Web of Science (Topic) |
|---|---|---|
| Q1 | DL IDS + CICIoT2023 | `TS=("CICIoT2023" AND ("intrusion detection" OR "attack detection") AND ("deep learning" OR CNN OR LSTM OR GRU))` |
| Q2 | Leakage ve veri kalitesi | `TS=(("intrusion detection" OR NIDS) AND ("data leakage" OR duplicat* OR "dataset quality" OR "label* error*"))` |
| Q3 | RAG + güvenlik raporlama | `TS=(("retrieval-augmented generation" OR RAG) AND (cybersecurity OR "incident response" OR "security alert*" OR "threat intelligence"))` |
| Q4 | LLM ajanları + güvenlik | `TS=(("multi-agent" OR agentic) AND ("large language model*" OR LLM) AND (cybersecurity OR "incident response" OR "security operations"))` |
| Q5 | Rapor/LLM değerlendirmesi | `TS=(("large language model*" OR LLM) AND (hallucination OR groundedness OR faithfulness) AND evaluation AND (security OR "retrieval-augmented"))` |

Scopus karşılığı: `TS=(` yerine `TITLE-ABS-KEY(` yazılır, parantez içi aynı kalır. Örnek:
`TITLE-ABS-KEY("CICIoT2023" AND ("intrusion detection" OR "attack detection") AND ("deep learning" OR CNN OR LSTM OR GRU))`

Filtre önerisi: 2023–2026, İngilizce, makale + bildiri. Q2 için yıl alt sınırı 2010 (temel eleştiri yayınları).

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
| … | WoS | Q1 | … | … | … | … |
| … | Scopus | Q1 | … | … | … | … |

## Matris (`docs/literature_matrix.csv`)
- 24 **aday** yayın içerir; WoS/Scopus taramasının yerine geçmez. `id_check`, başlık/yazar/DOI bilgisinin nereden doğrulandığını gösterir.
- Yayınların tam metni okunmadı. `why_suggested` yalnız başlık, özet veya arama özetine dayanır.
- `data`, `split`, `model`, `rag_source`, `agent_role`, `metrics`, `limitations`, `research_gap` sütunlarını öğrenci tam metinden doldurur. İlgisi yoksa `N/A` yazılır.
- `decision`: `dahil` / `dışlandı`; gerekçe `decision_reason` sütununa yazılır.
- Özgünlük iddiası bu tablo dolduktan sonra yazılır. En yakın çalışmalar önce okunmalı: L16, L17, L18; veri seti için L06.
