# Yapay Zekâ Kullanım Beyanı (AI_USAGE)

Protokol Bölüm 15 (Etik ve araştırma bütünlüğü): *"Yapay zekâ yardımı, model/API sürümü ve öğrencinin katkısı açıklanır."*

## Kullanılan araç

| Alan | Değer |
|---|---|
| Araç | Claude Code (Anthropic), Claude desktop uygulaması |
| Model | Claude Opus 5.5 (`claude-opus-5-5`); 2026-12-22 near-duplicate denetiminden itibaren Claude Opus 5.6 (`claude-opus-5-6`) |
| Kullanım biçimi | Yerel depoda dosya oluşturma/düzenleme, kod yazma, açıklama |

> Not: Bu bölüm, projenin **deney katmanında** kullanılacak LLM'den (Gemini, Bölüm 12) ayrıdır.
> Ajan mimarilerindeki LLM kullanımı Bölüm 12–13 loglarında ayrıca belgelenir.

## Rol dağılımı

### Yapay zekânın rolü
- Kod yazma (betik iskeletleri, fonksiyonlar), kodun açıklanması ve hata ayıklama önerileri.
- Doküman taslakları (README, ROADMAP, CLAUDE.md, protokolün Markdown karşılığı, etik/sınırlılık iskeletleri).
- Öğrencinin paylaştığı çıktıların yorumlanmasına yardım.
- Aşama dallarını açmak (`asama-NN-<konu>`).
- Commit başlığı/açıklaması ve aşama sonu PR başlığı/açıklaması metinlerinin yazımı.

### Yapay zekânın YAPMADIĞI
- Hiçbir deney betiğini çalıştırmadı (veri denetimi, split, ön işleme, eğitim, Random Search, test, alert, RAG, ajan koşuları, değerlendirme).
- Ham veri, split, tahmin veya gold dosyalarını açmadı/okumadı.
- Sonuç, sayı veya metrik üretmedi/uydurmadı.
- Danışman onayı gerektiren kararları vermedi.
- Commit, push veya PR işlemi yapmadı (bunları öğrenci yapar).

### Öğrencinin rolü (Ömer Coşkun)
- **Tüm deneyleri çalıştırmak**; sonuçları üretmek ve doğrulamak.
- Yapay zekâ tarafından yazılan kodu incelemek, anlamak, gerekirse düzeltmek ve onaylamak.
- Metodolojik kararlar, danışmanla iletişim, sapma kayıtları ve onaylar.
- Commit, push ve PR işlemleri; akademik raporun yazımı ve sonuçların yorumu.

## Kullanım günlüğü

| Tarih | Aşama | AI'ın yaptığı | Öğrencinin yaptığı / onayı | Etkilenen dosyalar |
|---|---|---|---|---|
| 2026-12-21 | 02 | Depo yapısı kontrolü; CLAUDE.md, docs/protocol.md (docx'ten betikle birebir metin çıkarımı), ROADMAP, AI_USAGE, ethics/limitations iskeletleri; protocol.yaml, label_mapping_DRAFT.csv, requirements.txt, README güncellemesi. Hiçbir deney/veri dosyası çalıştırılmadı/açılmadı. | Görev tanımı, etiket listesi ve veri bağlamını sağladı; değişiklikleri inceleyip commit/push işlemini kendisi yapacak. | CLAUDE.md, README.md, requirements.txt, configs/protocol.yaml, configs/label_mapping_DRAFT.csv, docs/protocol.md, docs/ROADMAP.md, docs/AI_USAGE.md, docs/ethics.md, docs/limitations.md |
| 2026-12-21 | 02→03 | `src/data_audit.py` 45M satır için yeniden yazıldı (chunk'lı okuma, büyük/küçük harf duyarsız eşleme, yaml'dan ayar, çift hash, Parquet satır-grup dosyası). Yalnız sözdizimi kontrolü (py_compile) yapıldı; betik çalıştırılmadı. | Betiği önce 100k kesitte, sonra full veride çalıştıracak; commit/push yapacak. | src/data_audit.py, .gitignore, README.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-22 | 03 | Öğrencinin 100k kesit koşusundaki ParserError incelendi: AI'ın yazdığı label_mapping_DRAFT.csv'de tırnaksız virgül vardı, düzeltildi. data_audit.py'ye baştan paket kontrolü eklendi. Betik çalıştırılmadı (yalnız py_compile). | 100k kesit koşusunu çalıştırdı, hata çıktısını paylaştı; paketleri kurup tekrar çalıştıracak. | configs/label_mapping_DRAFT.csv, src/data_audit.py, docs/AI_USAGE.md |
| 2026-12-22 | 03 | Öğrencinin paylaştığı 100k kesit raporu yorumlandı; rapor tablosundaki `\|` biçim hatası düzeltildi, conflict_groups.csv Git dışına alındı, iki etiketin yazımı mapping taslağında doğrulandı olarak işaretlendi. Betik çalıştırılmadı (yalnız py_compile). | 100k kesit koşusunu tamamladı ve raporu paylaştı; full veri koşusunu yapacak. | src/data_audit.py, .gitignore, configs/label_mapping_DRAFT.csv, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-22 | 03 | Öğrencinin paylaştığı tam veri denetim raporu yorumlandı; toplamlar ve yüzdeler paylaşılan sayılardan hesaplandı. Aşama 03 raporu taslağı, L5–L6 sınırlılıkları ve danışman soruları yazıldı. Betik çalıştırılmadı, veri açılmadı. | Tam veri denetimini çalıştırdı, raporu ve boş etiketli satır listesini paylaştı; kararları danışmana soracak. | results/03_audit/stage_report.md, docs/limitations.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-22 | 03→04 | Danışman kararları rapora, protocol.yaml'a, deviation_log.csv'ye ve onaylı label_mapping.csv'ye işlendi. `src/split_data.py` yazıldı. Betik çalıştırılmadı (yalnız sözdizimi kontrolü). | Danışman onayını aldı ve aktardı; split betiğini kesitte ve tam veride çalıştıracak. | configs/, src/split_data.py, results/03_audit/stage_report.md, docs/, README.md, .gitignore |
| 2026-12-22 | 04 | Öğrencinin paylaştığı kesit ve tam split raporları yorumlandı, toplamlar Aşama 03 ile karşılaştırıldı; Aşama 04 raporu yazıldı. Betik çalıştırılmadı, veri açılmadı. | Split'i kesitte ve tam veride çalıştırdı, çıktıları paylaştı; G1 onayını danışmandan alacak. | results/04_split/stage_report.md, docs/ROADMAP.md, docs/limitations.md, docs/AI_USAGE.md, CLAUDE.md |
| 2026-12-22 | 04 | Near-duplicate denetimi için yöntem ve sınırları önerildi; seviyeler protocol.yaml'da sabitlendi, `src/near_duplicate.py` yazıldı, sapma kaydı önerildi. Betik çalıştırılmadı (yalnız py_compile), veri açılmadı. | Yöntemi ve seviyeleri sonuç görülmeden onayladı; betiği kesitte ve tam veride çalıştıracak. | configs/protocol.yaml, src/near_duplicate.py, docs/deviation_log.csv, docs/ROADMAP.md, docs/AI_USAGE.md, README.md |
| 2026-12-22 | 04 | Öğrencinin paylaştığı kesit ve tam veri near-duplicate raporları yorumlandı; yüzdeler paylaşılan sayımlardan doğrulandı. L1 ve Aşama 04 raporu güncellendi, danışmana sorulacak duyarlılık analizi önerildi. Betik çalıştırılmadı, veri açılmadı. | Denetimi kesitte ve tam veride çalıştırdı, raporları paylaştı; öneriyi danışmana soracak. | docs/limitations.md, results/04_split/stage_report.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-22 | 01–02 | Literatür matrisi şablonu ve 24 aday yayın hazırlandı; başlık, yazar ve DOI/bağlantılar Crossref ve arXiv kayıtlarından doğrulandı, tam metin okunmadı. Tarama sorguları, test erişim koşulları, G1 özeti ve aşama raporu taslakları yazıldı. requirements.txt sürümleri sabitlendi, PyTorch notu cu132'ye güncellendi, `src/env_info.py` genişletildi. Betik çalıştırılmadı (yalnız py_compile). | Literatür taramasını ve okumayı yapacak, PyTorch'u kurup temiz ortam denemesini çalıştıracak, danışman onaylarını alacak. | docs/literature_matrix.csv, docs/literature_search.md, docs/test_access_policy.md, results/01_plan/, results/02_env/, requirements.txt, src/env_info.py, README.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-22 | 02 | Öğrencinin paylaştığı kurulum, env_info ve kesit çıktıları yorumlandı; Aşama 02 raporu dolduruldu, `requirements-lock.txt` pip freeze ile üretildi. Deney betiği çalıştırılmadı. | PyTorch'u kurdu; ortam kaydını ve temiz ortamda kesit denemesini çalıştırdı, çıktıları paylaştı. | results/02_env/stage_report.md, results/01_plan/g1_summary.md, requirements-lock.txt, README.md, docs/ROADMAP.md, docs/AI_USAGE.md, results/env_info.json |
| 2026-12-22 | 01, 04 | Danışman kararları (protokol v2.1, tutarsızlıklar, test erişimi, near-duplicate ek analizi) belgelere işlendi; üç sapma kaydı önerildi. | Danışmanın cevabını aktardı; onaylayan sütununu doldurdu. | docs/deviation_log.csv, docs/test_access_policy.md, docs/protocol.md, docs/ROADMAP.md, docs/limitations.md, results/01_plan/, results/04_split/stage_report.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Kampüs dışı WoS/Scopus erişim sorunu incelendi; Scopus sorgularına filtre eklendi, Q5 daraltıldı, sonuç sayıları kayda geçirildi. Öğrencinin indirdiği Scopus listeleri başlık ve özetlere göre puanlanıp öneri sırası çıkarıldı; Öğrencinin isteğiyle 193 kaydın dahil/dışlama önerisi ve gerekçesi yazıldı (46'sı özete, 147'si başlığa göre); 22 yayın matrise eklendi. Tam metin okunmadı. | Q1–Q5'i Scopus'ta çalıştırdı ve listeleri indirdi; eleme önerilerini onayladı; tam metinleri okuyacak. | docs/literature_search.md, docs/literature_screening.csv, docs/literature_matrix.csv, docs/ROADMAP.md, results/01_plan/stage_report.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Öğrencinin izniyle L29 (S006) yayınının tam metni AI tarafından okundu; matris satırı ve okuma notları yazıldı. IAT ile ilgili özetten çıkarılan ilk yorum tam metne göre düzeltildi. | Okuma ve not yazma için izin verdi; notları makaleyle karşılaştıracak. | docs/literature_matrix.csv, docs/literature_screening.csv, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Öğrencinin isteğiyle 14 yayın daha AI tarafından okundu (L01–L04, L06, L16–L19, L23, L28, L34, L35, L40) ve matris satırları dolduruldu. Çoğunda yalnız ana bölümler okundu; hangileri olduğu `read_date` sütununda. L04 ve L34'ün bazı sayıları çekilen metinde eksikti, yazılmadı. L25, L32, L33, L36, L37 için açık tam metin bulunamadı. | Okuma ve not yazma için izin verdi; notları makalelerle karşılaştıracak. | docs/literature_matrix.csv, docs/literature_search.md, docs/ROADMAP.md, results/01_plan/stage_report.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | `Number` sütununun pencere uzunluğunu göstermesi, L01, L06 ve L28 yayınlarına dayanarak sınırlılıklara L7 olarak eklendi. Veri dosyası açılmadı, protokol değişmedi. | Eklenmesini onayladı. | docs/limitations.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | L01 ve L06'ya dayanarak etiket güvenilirliği sınırlılıklara L8 olarak eklendi; sorunun yalnız Web değil, Spoofing, Recon ve Brute Force sınıflarını da kapsadığı görüldü. L06 matris satırı buna göre düzeltildi. Veri dosyası açılmadı, protokol değişmedi. | Eklenmesini onayladı. | docs/limitations.md, docs/literature_matrix.csv, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Araştırma boşluğu ve özgünlük metni ile G1 özetinin literatür ve veri sorunları bölümleri yazıldı. Özgünlük kontrolü için L22 ve L46 okundu; arXiv'de bulunan L47 ve L48 matrise eklendi (L48'in yalnız özeti ve seçili bölümleri okundu). | Metnin yazılmasını istedi, L47 ve L48'in matriste kalmasını onayladı; metni kontrol edip onaylayacak. | results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/literature_matrix.csv, docs/literature_search.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | L33'ün tam metni üniversitenin IEEE Xplore erişimiyle AI tarafından okundu; matris satırı yazıldı. İddia düzeyinde doğrulama daha önce yapıldığı için katkı metninin 1. ve 2. boşluğu ile 2. katkısı daraltıldı. | L33'ün bulunmasını istedi; metni kontrol edecek. | docs/literature_matrix.csv, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/literature_search.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | L25, L32 ve L37'nin tam metni üniversitenin IEEE Xplore erişimiyle AI tarafından okundu, matris satırları yazıldı. L32 IDS alert'lerinde tek ajan/çok ajan karşılaştırması ve kanıtsız iddia ölçümü yaptığı için araştırma boşluğu ve katkı metni yeniden daraltıldı. L36 okunamadı. | Okunmalarını istedi; notları ve metni kontrol edecek. | docs/literature_matrix.csv, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/literature_search.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | L36'nın tam metni AI tarafından okundu, matris satırı yazıldı. IoT raporunda RAG etkisini aynı modelle ölçtüğü için araştırma boşluğu ve "İddia edilmeyenler" güncellendi. | PDF'i indirip paylaştı; notları ve metni kontrol edecek. | docs/literature_matrix.csv, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/literature_search.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | L43 ve L44'ün tam metni üniversitenin IEEE Xplore erişimiyle AI tarafından okundu, matris satırları yazıldı. Araştırma boşluğu tablosu ve "İddia edilmeyenler" güncellendi; L43'teki olumsuz öz eleştiri sonucu H2 için uyarı olarak eklendi. | Okunmalarını istedi; notları ve metni kontrol edecek. | docs/literature_matrix.csv, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/literature_search.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Yalnız Scopus taramasının yeterli bulunması tarama kaydına, Aşama 01 raporuna, G1 özetine ve yol haritasına işlendi. | Danışman kararını aktardı. | docs/literature_search.md, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/ROADMAP.md, docs/AI_USAGE.md |
| 2026-12-23 | 01 | Öğrencinin bildirdiği okuma tarihi 26 yayına yazıldı; okunan ve dahil edilen yayın sayıları tarama kaydına, Aşama 01 raporuna, G1 özetine ve yol haritasına işlendi. | 26 yayının hepsini okuduğunu bildirdi ve tarihin yazılmasını istedi. | docs/literature_matrix.csv, docs/literature_search.md, results/01_plan/stage_report.md, results/01_plan/g1_summary.md, docs/ROADMAP.md, docs/AI_USAGE.md |
