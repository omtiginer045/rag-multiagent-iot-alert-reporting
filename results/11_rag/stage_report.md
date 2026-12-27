# Aşama 11 — RAG bilgi tabanı ve güncellik: aşama raporu

> **TASLAK.** AI yardımıyla yazıldı. `—` alanları öğrencinin koşularından sonra doldurulur.

## Koşu bilgisi

| Adım | Run ID | Git commit | Sonuç |
|---|---|---|---|
| Kaynakların indirilmesi, 1. deneme | — | `43c3615` | Yarım kaldı: cisa.gov, `cisa-ddos` isteğini reddetti (HTTP 403) |
| Kaynakların indirilmesi, tamamlanan | — | — | — |
| İndekslerin kurulması | — | — | — |
| Yeniden üretim denetimi (`--check`) | — | — | — |
| Retrieval pilotu (validation) | — | — | — |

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
`cisa-mirai` belgelerini öğrenci tarayıcıdan indirir; betik içeriklerini denetler ve manifeste `retrieval = manual` olarak yazar.

## Yöntem

- **Parçalar:** İki aday boyut denenir: 350 ve 450 token, 50 token örtüşme. 500 kullanılmadı; başlıkla birlikte embedding modelinin
  512 token sınırını aşıyor. Her CVE tek kayıttır.
- **Embedding:** `BAAI/bge-small-en-v1.5`, sabit revision, CPU. **İndeks:** FAISS `IndexFlatIP`; normalize vektörlerle cosine similarity.
- **Güvenlik:** Kaynak metni güvenilmeyen veri sayılır. Talimat gibi görünen parçalar indekse girmez, `excluded_chunks.csv`'ye yazılır.
- **Seçim:** Parça boyutu ve diğer retrieval ayarları yalnız pilot alert'lerle seçilir. Seçim kuralı pilot sonucu görülmeden yazılacak.

## Sınırlar

- Trafik 2023'te toplandı, kaynaklar Aralık 2026 tarihlidir. Raporlar geriye dönük güncel öneri senaryosudur; 2023'te bilinmeyen bir CVE
  o tarihte tespit edilmiş gibi sunulmaz.
- CISA TA16-288A arşivlenmiş bir belgedir (son güncelleme 2017).
- PDF metni otomatik çıkarılır; tablo düzeni bozulabilir.

## Kontrol listesi (protokol Bölüm 11)

- ☐ Kaynak snapshot ve indeks tekrar oluşturulabiliyor.
- ☐ RAG ayarları validation pilotunda sabitlendi.
- ☐ CVE eşleştirme ve kaynak atfı kuralları tanımlandı.
