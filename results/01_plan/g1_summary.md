# G1 onay özeti — protokol, veri denetimi ve split

> **TASLAK.** Danışmana gönderilmeden önce `…` alanları doldurulur.
> G1, Aşama 01–04'ü kapsar. Aşama 01 ve 02'nin açık maddeleri kapanmadan onay istenmez.

| Aşama | Durum | Rapor |
|---|---|---|
| 01 Plan | Devam ediyor: öğrencinin tam metin okuması ve WoS taraması açık | `results/01_plan/stage_report.md` |
| 02 Ortam | Tamamlandı | `results/02_env/stage_report.md` |
| 03 Veri denetimi | Tamamlandı | `results/03_audit/stage_report.md` |
| 04 Split | Tamamlandı | `results/04_split/stage_report.md` |

## Veri
- 45.019.243 satır, 39 feature, 34 alt tür → 8 ana sınıf. Etiketi boş 9 satır dışlandı.
- Satırların %54,7'si fazla kopya; %29,49'unda aynı feature vektörü birden fazla ana sınıf taşıyor (grupların %99,74'ü DDoS + DoS).
- Brute Force (%0,028) ve Web-Based (%0,053) çok küçük sınıflar.

## Split (seed 42, feature-hash gruplu)
- Train 31.513.461 · validation 6.752.887 · test 6.752.886 satır (%70/15/15).
- Birebir vektör, grup ve ID kesişimi 0; sekiz sınıf her sette var.
- Near-duplicate: 3 anlamlı basamakta test satırlarının %75,86'sının train'de eşi var. Test başarımı iyimser olabilir.
- Session, cihaz ve zaman sızıntısı dışlanamıyor.

## Literatür ve özgünlük
- Scopus'ta 1862 benzersiz kayıt bulundu; matriste 48 aday var. 26'sını AI okudu (çoğunun ana bölümleri). Öğrencinin okuduğu: … (en az 15).
- "İlk" olma iddiası yok: IoT + RAG + çok ajan birleşimi (L44, L47), IoT raporunda RAG etkisinin ölçülmesi (L36) ve IDS alert'lerinde tek ajan/çok ajan karşılaştırması (L32) daha önce yapılmış.
- Katkı: RAG, görev ayrımı ve denetçi ajan etkisinin aynı uyarılar ve aynı LLM ile, tek tasarımda ayrı ayrı ölçülmesi; IDS raporlarındaki desteksiz iddiaların denetçi ajandan bağımsız, kör insan puanlamasıyla ölçülmesi.
- Ayrıntı: `results/01_plan/stage_report.md`, "Araştırma boşluğu ve özgünlük".

## Literatürden çıkan veri sorunları (kullanılan CSV'de ölçülmedi)
- **`Number` sütunu** paket penceresinin uzunluğudur: DDoS, DoS ve Mirai'de 100, diğer sınıflarda 10. Bu üç sınıfı ayırmayı kolaylaştırır (`docs/limitations.md`, L7).
- **Etiketler:** Bir ön baskıya göre Web kayıtlarının %94'ü, Spoofing'in %93'ü, Recon'un %79'u ve Brute Force'un %77'si gerçekte normal trafik
  olabilir (L8). CSV'de bunu düzeltecek bilgi yok. 7 alert'in 4'ü bu sınıflardan gelecek.

## Onay istenen konular
1. Veri denetimi ve split'in sabitlenmesi.
2. Testin açılma koşulları listesi (`docs/test_access_policy.md`, Bölüm 4).
3. Araştırma boşluğu ve katkı metni.
4. L7 ve L8'in sınırlılık olarak yazılması; protokolün, feature listesinin ve etiketlerin değişmemesi.
5. WoS'a erişilemezse yalnız Scopus taramasının yeterli sayılması.

## Daha önce onaylananlar (2026-12-22, öğrenci aktarımı)
- Protokol v2.1 ve tutarsızlık (a)–(c) için öneriler.
- Test yalnız yazılı G3 onayıyla açılır; test ön işlemesi açılıştan sonra yapılır.
- Near-duplicate denetiminin yöntemi; split sabit kalır, Aşama 09'da eşi olmayan test alt kümesinde ek analiz verilir.

Onay: … · Tarih: …
