# Aşama 11 — RAG bilgi tabanı ve güncellik: aşama raporu

> AI yardımıyla yazıldı; sayılar öğrencinin koşularından alındı. RAG snapshot'ının danışman onayı G4'ün parçasıdır ve bekliyor.

## Koşu bilgisi

| Adım | Run ID | Git commit | Sonuç |
|---|---|---|---|
| Kaynakların indirilmesi, 1. deneme | — | `43c3615` | Yarım kaldı: cisa.gov, `cisa-ddos` isteğini reddetti (HTTP 403) |
| Kaynakların indirilmesi, tamamlanan | `rag_snapshot_20261227T005347Z` | `f33ae61` | 20 kaynak, 81,7 MB |
| İndekslerin kurulması | `rag_index_20261227T011034Z` | `f33ae61` | 3.826 parça (350 token), 3.677 parça (450 token); 1.005 sn |
| Yeniden üretim denetimi (`--check`) | — | `f33ae61` | Metinler ve dosyalar aynı, en büyük embedding farkı 0; 979 sn |
| Retrieval pilotu: arama (validation) | `rag_pilot_20261227T013231Z` | `46114e2` | 7 alert, 4 ayar, puanlanacak 61 parça |
| Retrieval pilotu: seçim | `rag_choice_20261228T221151Z` | `de7c298` | 350 token, `single`, k = 5 |

## Kaynaklar

Seçim kuralı: resmi ve ücretsiz kaynak, açık lisans ya da kamu kullanımı, sabit adres. Tam liste `configs/rag.yaml`, indirilen
sürümler ve SHA-256 değerleri `knowledge/source_manifest.csv` içindedir.

| Grup | Kaynak | Neden |
|---|---|---|
| Saldırı davranışı ve savunma | MITRE ATT&CK Enterprise 20.2 (teknikler ve bağlı savunmalar) | Protokol Bölüm 11 |
| Zafiyet kayıtları | CISA KEV; aynı CVE'lerin NVD kaydı (CVSS, CWE, sürüm aralığı) | Protokol Bölüm 11 |
| DDoS, DoS, Mirai | CISA/FBI/MS-ISAC DDoS rehberi, CISA TA16-288A, RFC 2827, 4732, 4987, OWASP DoS | Genel ağ saldırısı savunması |
| Spoofing | RFC 5452 (DNS) ve ATT&CK teknikleri | Genel ağ saldırısı savunması |
| Web-Based, Brute Force | OWASP SQLi, XSS, komut enjeksiyonu, dosya yükleme, kimlik doğrulama, credential stuffing | Genel saldırı savunması |
| IoT ve olay müdahalesi | NIST IR 8259A, RFC 8576, NIST SP 800-61r3, OWASP ağ segmentasyonu | Genel öneriler |

- **Bilerek eklenmeyenler:** CICIoT2023 makalesi ve belgeleri, alert ve gold dosyaları, bu projenin sonuçları.
- **CVE kapsamı:** Yalnız CISA KEV'deki, yani gerçekte istismar edildiği bilinen CVE'ler. NVD'nin tamamı alınmaz.
- **Üretici duyuruları:** Alert'lerde ürün ve sürüm bilgisi olmadığı için eklenmedi (protokol "varsa" diyor).

## Elle indirilen belgeler

İlk denemede üç kaynak (ATT&CK, KEV, NVD) indi, sonra cisa.gov betikten gelen istekleri reddetti. Engel aşılmaya çalışılmadı. `cisa-ddos` ve
`cisa-mirai` belgelerini öğrenci tarayıcıdan indirdi; betik içeriklerini denetledi ve manifeste `retrieval = manual` olarak yazdı.
Mirai sayfası tarayıcının "tam sayfa" biçiminde kaydedildi; dosya sunucudaki HTML ile bayt bayt aynı değildir, uyarı metni tamdır.

## Yöntem

- **Parçalar:** İki aday boyut denenir: 350 ve 450 token, 50 token örtüşme. 500 kullanılmadı; başlıkla birlikte embedding modelinin
  512 token sınırını aşıyor. Her CVE tek kayıttır.
- **Embedding:** `BAAI/bge-small-en-v1.5`, sabit revision, CPU. **İndeks:** FAISS `IndexFlatIP`; normalize vektörlerle cosine similarity.
- **Güvenlik:** Kaynak metni güvenilmeyen veri sayılır. Talimat gibi görünen parçalar indekse girmez, `excluded_chunks.csv`'ye yazılır.
- **Seçim:** Parça boyutu ve diğer retrieval ayarları yalnız pilot alert'lerle seçilir. Kural pilot çalıştırılmadan yazıldı:
  `retrieval_rule.md` (sorgu, seçim, CVE ve kaynak atfı kuralları).

## İndeks sonuçları

Ayrıntı: `index_report.md`.

- Parçaların yarısı CVE kaydıdır (1.867). KEV'deki her CVE'nin NVD karşılığı bulundu.
- İki boyutta metinlerin çoğu aynıdır: 3.152 farklı metin ortaktır. CVE ve kısa ATT&CK kayıtları bölünmediği için boyut seçimi asıl olarak
  uzun belgeleri etkiler.
- 174 CVE kaydı 512 token'dan uzundur. Metin tam saklanır; yalnız embedding ilk 512 token'dan hesaplanır.
- Talimat süzgeci tek parçayı çıkardı: ATT&CK T1699'un ilk parçası. Prompt injection'ı anlattığı için takıldı; saldırı içermiyor, alert'lerle ilgisi yok.
- 151–152 parçanın metni başka bir parçayla aynıdır (alt tekniklerde yinelenen savunmalar). Aramada aynı metin iki kez verilmez.

## Retrieval pilotu

Öğrenci 61 parçanın hepsini puanladı (26 tane 2, 30 tane 1, 5 tane 0). Puanlar seçimden önce commit edildi. Ayrıntı: `pilot/pilot_report.md`.

| Boyut | Sorgu | nDCG@5 | İlgili oranı (ilk 5) | 4–5. sırada ilgili |
|---|---|---|---|---|
| 350 | `dual` | 0,759 | 0,91 | 0,86 |
| **350** | **`single`** | **0,754** | **0,94** | **0,93** |
| 450 | `dual` | 0,667 | 0,89 | 0,86 |
| 450 | `single` | 0,620 | 0,91 | 0,86 |

- **Seçim:** İlk iki ayarın farkı 0,004; kuraldaki 0,02 eşiğinin altında olduğu için eşit sayıldı ve daha basit olan `single` seçildi.
  4–5. sıradaki parçaların %93'ü ilgili olduğu için k = 5.
- **Zayıf nokta:** Spoofing alert'inde (P0005) seçilen ayar 0,475, `dual` 0,817 aldı. Web-Based alert'inde (P0004) sıra tersidir: 0,703 ve 0,456.
  Sınıf başına tek alert olduğundan bundan genelleme yapılmaz; kural sonuçtan sonra değiştirilmedi.
- **Puanlamada yardım:** Kaynaklar İngilizce olduğu için öğrenciye 61 parçanın AI ile hazırlanmış Türkçe özeti verildi. Özetler puan önerisi
  ya da ayar bilgisi içermiyordu; puanları öğrenci verdi.

## Sınırlar

- Pilot puanlarını tek kişi, yedi alert üzerinde verdi. Değerler yalnız ayar seçmek içindir; RAG başarısı olarak raporlanmaz.
- Trafik 2023'te toplandı, kaynaklar Aralık 2026 tarihlidir. Raporlar geriye dönük güncel öneri senaryosudur; 2023'te bilinmeyen bir CVE
  o tarihte tespit edilmiş gibi sunulmaz.
- CISA TA16-288A arşivlenmiş bir belgedir (son güncelleme 2017).
- PDF metni otomatik çıkarılır; tablo düzeni bozulabilir. Kapak ve telif sayfaları da indekstedir.
- Dört CVE kaydında kaynaktan gelen bozuk karakter vardır (CVE-2020-4428, CVE-2021-36741, CVE-2021-41773, CVE-2025-42884); düzeltilmedi.

## Kontrol listesi (protokol Bölüm 11)

- ☑ Kaynak snapshot ve indeks tekrar oluşturulabiliyor (`--check`; ham belgeler saklandığı sürece).
- ☑ RAG ayarları validation pilotunda sabitlendi (`configs/rag.yaml` → `retrieval.selected`).
- ☑ CVE eşleştirme ve kaynak atfı kuralları tanımlandı (`retrieval_rule.md`, bölüm 4 ve 5).
