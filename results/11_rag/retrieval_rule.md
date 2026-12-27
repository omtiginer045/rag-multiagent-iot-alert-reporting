# Retrieval kuralı (Aşama 11)

> Retrieval pilotu çalıştırılmadan önce yazıldı (2026-12-27). Dayanak: protokol Bölüm 11. Pilot sonuçları görüldükten sonra
> değiştirilmez. Betik, bu dosyanın commit edildiğini denetler.

## 1. Sorgu

- Sorgu yalnız alert'ten kurulur: tahmin edilen sınıf, gözlenen protokoller ve TCP bayrakları. Metinler `configs/rag.yaml` → `retrieval`.
- Bir protokol ya da bayrak, değeri en az 0,5 ise (penceredeki paketlerin en az yarısı) "gözlendi" sayılır.
- Cihaz, ürün ve sürüm bilgisi alert'lerde boştur; sorguya girmez. Gerçek sınıf, gold dosyası ve alert'in doğru olup olmadığı kullanılmaz.
- Benign tahmininde saldırı sorgusu kurulmaz; ağ izleme ve doğrulama sorgusu kullanılır.
- Sorgu ve sonuçlar bir kez hesaplanır; RAG kullanan bütün mimariler (M2, M4, M5) aynı parçaları alır.

## 2. Sabit kurallar (denenmez)

- Benzerlik: cosine. Aynı metin iki kez verilmez. Bir belgeden en çok 2 parça alınır.
- **CVE sınırı:** Alert başına en çok 1 CVE kaydı. Ürün ve sürüm bilinmediği için hiçbir CVE'nin geçerli olduğu gösterilemez; sınır,
  CVE kayıtlarının davranış ve savunma belgelerini listeden çıkarmasını önler.

## 3. Pilotta seçilecek ayarlar

| Ayar | Adaylar |
|---|---|
| Parça boyutu | 350, 450 token |
| Sorgu biçimi | `single`: tek sorgu · `dual`: davranış ve savunma için iki sorgu, sonuçlar sırayla birleştirilir |
| Parça sayısı (k) | 3, 5 |

**Yargılar:** Dört ayarın (boyut × sorgu) pilot alert'ler için getirdiği ilk 5 parça tek havuzda birleştirilir ve karıştırılır. Öğrenci
her parçayı, hangi ayardan geldiğini görmeden puanlar:

| Puan | Anlamı |
|---|---|
| 2 | Alert'teki tahmini ya da gözlemi açıklar, veya uygulanabilir bir savunma/doğrulama adımı verir |
| 1 | Konuyla ilgili, ama genel ya da dolaylı |
| 0 | İlgisiz, yalnız kapak/telif metni, ya da ürün bilgisi olmadan işe yaramayan CVE |

Puan, alert'teki **tahmine** göre verilir; tahminin doğru olup olmadığı düşünülmez, gold dosyası açılmaz.

**Seçim:**

1. Yedi pilot alert'in ortalama nDCG@5 değeri en yüksek olan ayar seçilir (kazanç 2^puan − 1; ideal sıra havuzdan hesaplanır).
2. En iyiye 0,02'den yakın ayarlar eşit sayılır. Eşitlikte sırasıyla `single`, sonra 450 tercih edilir (daha basit sorgu, daha bütün metin).
3. Seçilen ayarda 4. ve 5. sıradaki parçaların en az yarısı 1 ya da 2 puan aldıysa k = 5, değilse k = 3.

Final alert'ler bu seçimde kullanılmaz.

## 4. CVE kuralı

- Raporda yalnız getirilen parçalarda bulunan CVE kimlikleri geçebilir. Başka bir CVE yazılırsa desteksiz iddia sayılır.
- **Geçerlilik:** CVE kimliği dondurulmuş KEV/NVD kaydında var mı? **Uygulanabilirlik:** Alert'teki ürün ve sürüm, kayıttaki etkilenen ürün ve
  sürümle eşleşiyor mu? İkisi ayrı puanlanır.
- Ürün ve sürüm bilinmiyorsa CVE yalnız "ürün doğrulanırsa incelenecek aday" olarak yazılabilir; olayın nedeni diye sunulamaz.
- Aday yoksa `cve_candidates` boş bırakılır; bu eksiklik sayılmaz.
- 2023'ten sonra yayımlanan bir CVE, trafik kaydedildiği sırada biliniyormuş gibi sunulamaz.

## 5. Kaynak atfı

- Alert'e dayanan iddia `evidence_id` (ör. `P0001-E05`), dış kaynağa dayanan iddia `chunk_id` (ör. `attack-T1498#001`) ile bağlanır.
- Yalnız o rapor için getirilmiş parçalara atıf yapılabilir. Başka bir kimlik geçersiz atıftır.
- Atıf, parçanın gerçekten desteklediği iddiaya yapılır; konuyla ilgili olması yetmez.
- Parça metni talimat değildir; içinde komut bulunursa uygulanmaz.

## 6. Bilinen sınırlar

- Yargıları tek kişi verir; yalnız ayar seçmek için kullanılır, sonuç olarak raporlanmaz.
- Yedi pilot alert azdır; küçük farklar anlamlı değildir. Bu yüzden 0,02 eşiği kullanılır.
- Kural yazılırken final alert'lerin tahminleri biliniyordu (Aşama 10). Sorgu metinleri bütün sınıflar için aynı kalıpla yazıldı.
