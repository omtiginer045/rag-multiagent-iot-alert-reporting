<!--
Bu dosya docs/Omer_Deney_Protokolu_FINAL_v2_1.docx (Deney Protokolü v2.1, 11 Aralık 2026) belgesinin
tam metinsel karşılığıdır. Metin docx'ten betikle çıkarılmıştır; içerik değiştirilmemiş, özetlenmemiştir.
Yalnız biçim Markdown'a çevrilmiştir (başlıklar, tablolar, madde işaretleri, sayfa sonları "---").
Docx'teki 4 gömülü temsili figür metin olarak aktarılamadığından yerlerine not konmuştur.
Sayfa altbilgisi: "Deney protokolü | Ömer Coşkun · <sayfa no>".
Bağlayıcı belge docx'tir; tutarsızlık halinde docx esas alınır. Dosyanın sonundaki
"Bilinen tutarsızlıklar" bölümü protokol metnine ait değildir, öğrencinin notudur.
-->

# Bitirme projesi

**Deney tasarımı ve uygulama rehberi**

RAG-Enhanced Multi-Agent Architectures for Evidence-Grounded IoT Intrusion Alert Reporting

Öğrenci: Ömer Coşkun | Balıkesir Üniversitesi, Bilgisayar Mühendisliği  
Danışman: Prof. Dr. Ayhan İstanbullu | Sürüm 2.1 • 11 Aralık 2026

### Araştırmanın amacı

CICIoT2023 üzerinde dört derin öğrenme modelinin kontrollü karşılaştırılması ve seçilen modelin sabit JSON çıktıları üzerinden RAG ve çok ajanlı raporlama mimarilerinin bilimsel olarak değerlendirilmesi. IDS sınıflandırması ile raporlama ayrı görevlerdir; ajanlar dedektörün etiketini değiştirmez ve gerçek sistemde müdahale yapmaz.

### Değiştirilemez kapsam

- Yalnızca araştırma ekibinin sağlayacağı CICIoT2023 CSV; 8 ana sınıf: 7 saldırı ailesi ve Benign. Tüm alt türler ilgili ana aileye eşlenir; DDoS ve DoS dahil.
- %70 eğitim / %15 doğrulama / %15 bağımsız test; sızıntı önleme nedeniyle grup kısıtları oranları tam karşılamazsa onay alınır.
- DNN, 1D-CNN, LSTM, GRU; Random Search; sabit split üzerinde beş bağımsız eğitim seed’i.
- Tek sabit IDS checkpoint’i; 7 saldırı ailesinden birer test kaydı = 7 alert; aynı batch üzerinden altı mimari, her çalıştırmada tek konsolide rapor.
- Ana çıktı bilimsel deney ve rapor; yeni arayüz, cross-dataset ve gerçek ağda saldırı/müdahale kapsam dışı.

### Aşamalar

01 Araştırma planı → 02 Ortam → 03 Veri denetimi → 04 Split → 05 Ön işleme → 06 Modeller → 07 Random Search → 08 Beş seed → 09 IDS ölçümleri → 10 JSON alert → 11 RAG → 12 Agent mimarileri → 13 Rapor değerlendirme → 14 İstatistik → 15 Teslim ve etik.

Her aşama kontrol listesi tamamlanmadan sonraki aşamaya geçilmez. Bu rehber bir deney önerisidir; SCIE kabulünü garanti etmez. CSV henüz incelenmediğinden etiket eşlemesi, donanım ve örnek kapasitesi veri denetiminde doğrulanır.

---

## 01  Araştırma soruları ve protokol kaydı

RQ1: Dört DL mimarisi arasında multiclass IDS performansı ve kararlılık nasıl farklılaşır? Birincil IDS metriği Macro-F1; ikincil metrikler sınıf bazlı recall, FAR ve hesaplama maliyetidir.

RQ2: Aynı LLM ve aynı uyarılar kullanıldığında RAG, kanıta dayalı raporlama kalitesini artırır mı? RQ3: Görev ayrımı ve supervisor denetimi, desteklenmeyen iddiaları azaltır mı? RQ4: Bu kazanımlar gecikme ve maliyet artışına değer mi?

Hipotezler: H1 RAG factual correctness ve completeness değerlerini iyileştirir; H2 supervisor unsupported claim oranını azaltır; H3 ajan sayısının artması latency ve token tüketimini artırabilir. Sonuçların hipotezi desteklememesi de geçerli bilimsel bulgudur.

### Literatür ve ön kayıt

- En az 15 doğrudan ilgili yayın incele: DL IDS, CICIoT2023, RAG, security incident reporting, multi-agent evaluation ve leakage. WoS/Scopus tarama sorgusu, tarih, dahil etme/dışlama ölçütleri kaydedilir.
- Her çalışma için veri, split, model, RAG kaynağı, ajan rolü, metrik, kısıt ve araştırma boşluğunu tabloya işle. Özgünlük iddiasını literatürle doğrula.
- protocol.md: araştırma soruları, ana metrikler, seed’ler, search bütçesi, seçim kuralları, alert örneklemi, değerlendirme rubriği ve istatistik planı. Git commit ile dondur.
- Sonradan yapılan değişiklikleri tarih, gerekçe ve test verisine erişim durumu ile deviation_log.csv içinde tut; sonuç gördükten sonra başarı kriteri değiştirme.

### Aşama kontrol listesi / teslim koşulu

☐ Araştırma soruları ve literatür matrisi hazır.

☐ Protokol danışman onayından geçti ve sürümlendi.

☐ Test erişim yetkisi ve açılma koşulları belirlendi.

---

## 02  Çalışma ortamı ve dosya yapısı

Python kullan. VS Code (Visual Studio Code) veya Jupyter Notebook kabul edilir. TensorFlow/Keras ya da PyTorch seç; dört modelde aynı çatı kullan. Notebook kullanıyorsan kernel yeniden başlatıldığında Run All hatasız çalışmalı. Ağır işlerde GPU kullan; CPU/GPU, RAM, OS, Python, CUDA ve paket sürümlerini kaydet.

### Önerilen depo düzeni

data/raw/ → orijinal CSV (salt okunur, Git dışında)

data/splits/ → train_ids.csv, val_ids.csv, test_ids.csv

configs/ → protocol.yaml, search_space.yaml, best_params.json

notebooks/ veya src/ → 01_audit … 09_agent_eval

artifacts/ → scaler, label encoder, checkpoints, manifests

results/ → search_trials, metrics, predictions, reports, costs

knowledge/ → kaynak manifesti, dondurulmuş indeks

figures/ → PDF/SVG ve 400 dpi PNG

docs/ → README, protocol, ethics, limitations

Git kullan; .env, API anahtarı, özel veri ve ham CSV’yi commit etme. requirements.txt veya environment.yml ve çalıştırma komutları oluştur. Her koşuda run_id, tarih, commit, config hash, seed, split hash ve donanımı logla. Modeller arası kıyaslamada aynı donanımı kullan; farklıysa açıkça belirt.

### Örnek notebook sırası

01_data_audit, 02_split, 03_preprocess, 04_model_build, 05_random_search, 06_final_training, 07_ids_evaluation, 08_alerts, 09_rag, 10_agents, 11_report_evaluation, 12_figures.

### Aşama kontrol listesi / teslim koşulu

☐ Ortam yeniden kurulabiliyor.

☐ Gizli anahtarlar ve veri Git dışında.

☐ Notebook veya script baştan sona yeniden çalışabiliyor.

---

## 03  Veri denetimi ve sınıflar

Öğretim ekibinin verdiği CSV tek kaynak olacak. SHA-256, satır/sütun sayısı, dosya boyutu, etiket sütunu, feature isimleri, veri türleri ve hazırlama geçmişini kaydet. Ham etiketleri CSV’den çıkar; 8 ana sınıfa eşlemeden önce envanter oluştur.

- Hedef sınıflar: Benign, DDoS, DoS, Mirai, Recon, Spoofing, Web-Based ve Brute Force. Alt türler varsa resmi veri sözlüğü ve danışman onaylı label_mapping.csv ile ana aileye eşle. Ham etiketi audit için sakla; modele verme. Eşlenemeyen etiket varsa dur; hiçbir saldırı ailesini sessizce dışlama.
- NaN, ±Inf, sabit sütun, hatalı veri tipi, etiket boşluğu, fiziksel açıdan imkânsız değer ve duplicate incele. Veri hazırlama kararlarını yaz.
- Etiket, etiket kodu, dosya adı, attack_id, row index ve doğrudan hedefi ifşa eden sütunları model girdisinden çıkar; cihaz ve zaman bilgisi varsa yalnız split için sakla.
- Feature-only hash oluştur: etiket hariç, sabit kolon sırası, tip ve eksik değer temsilini standardize ederek birebir eşleşen vektörleri bul. Hash çakışması şüphesinde gerçek değerleri karşılaştır.
- Aynı feature vektörü farklı etiket taşıyorsa otomatik çoğunluk etiketi verme. Çelişkili grupları raporla; danışman onayıyla karantinaya al veya aynı grupta tut. Dışlamanın sınıf etkisini göster.
- Aynı etiketli duplicate’leri silmek yerine aynı gruba atamak birincil tercih olabilir; silme yapılırsa sayıları ve doğal dağılıma etkisini raporla.

### Zorunlu veri tablosu

| Etiket | Ham N | Geçerli N | Duplicate N | Çelişki N |
|---|---|---|---|---|
| 8 ana sınıf (ayrı satırlar) | … | … | … | … |
| Toplam | … | … | … | … |

### Aşama kontrol listesi / teslim koşulu

☐ CSV, 8 ana sınıf ve alt tür eşlemesi doğrulandı.

☐ Feature sözlüğü ve audit raporu var.

☐ Dışlanan kayıtların gerekçesi ve sayısı kayıtlı.

---

## 04  %70 / %15 / %15 bölme ve leakage

Amaç: aynı veya ilişkili kayıtların farklı setlere girmesini engellemek. Sabit split_seed=42; bütün modeller ve tüm eğitim seed’leri aynı split’i kullanır. Oranlar geçerli veri üzerinden hedeflenir.

| Set | Oran | İzin verilen kullanım |
|---|---|---|
| Train | %70 | Fit, model ağırlıkları, preprocessing |
| Validation | %15 | Early stopping, Random Search, model seçimi, kalibrasyon, agent pilotu |
| Test | %15 | Yalnız kilitli nihai IDS ölçümü ve final alert benchmark |

- PCAP, session, capture veya zaman blokları güvenilir biçimde mevcutsa bunları split grubu yap; duplicate hash ile bağlantılı grupları birleştir. Bir grup asla bölünmez.
- Grupları sınıf oranları ve hedef set büyüklüklerine göre deterministik ata; stratified group holdout kullan. Tam oran mümkün değilse gerçek oranları ve nedeni yaz. Sekiz sınıfın her sette bulunması ve testte her saldırı ailesinden en az 1 kayıt olması zorunlu; sağlanmazsa dur ve danışmana bildir.
- CSV kaynak bilgisi içermiyorsa feature-hash gruplu stratified split yap. Bu yalnızca exact duplicate overlap’ı önler; session, device ve temporal leakage’ın dışlandığını iddia etme. Gerekirse orijinal metadata talep et.
- Her sete stabil row_id ver. ID ve feature hash kesişimlerini üç çiftte kontrol et. Her sınıfın her sette bulunmasını doğrula. Near-duplicate ve zaman komşuluğunu mümkünse denetle.
- Test etiketlerini ayrı dosyada tut; model ve agent geliştirmede açma. Tam veri istatistiği yalnız kalite/split denetimi içindir, model kararı için kullanılmaz.

Kontrol örneği: assert not (set(train_hash) & set(test_hash)); aynı kontrol train–val ve val–test için de zorunludur. Grup kesişimi de sıfır olmalıdır.

### Aşama kontrol listesi / teslim koşulu

☐ Split manifestleri ve SHA-256 kayıtlı.

☐ Üç set arasında ID ve exact feature hash overlap sıfır.

☐ Sınıf dağılımları ve oranlar raporlandı.

☐ Kısıtlar ve doğrulanamayan leakage türleri açıkça yazıldı.

---

## 05  Ön işleme ve sınıf dengesizliği

Split sabitlendikten sonra yalnız TRAIN üzerinde preprocessing nesnelerini fit et. Validation ve test üzerinde sadece transform uygula. Etiket sözlüğü, önceden tanımlı sınıflar veya train etiketlerinden oluşturulur; bilinmeyen etiket hata vermelidir.

| İşlem | Train | Validation / Test |
|---|---|---|
| Median imputation | fit + transform | transform |
| StandardScaler | fit + transform | transform |
| Feature selection (varsa) | fit | transform |
| Class weights | Yasak; ağırlıksız loss | eğitim ağırlığı uygulanmaz |
| Resampling | Yasak | yasak |

Tüm train/validation/test kümelerinde doğal sınıf dağılımını koru. Oversampling, undersampling, SMOTE, sınıf ağırlığı, dengeli batch veya sınıf dengesini değiştiren başka yöntem kullanma. Ağırlıksız categorical/sparse categorical cross-entropy kullan. Macro-F1 ve sınıf bazlı metriklerle azınlık sınıflarını ayrıca değerlendir. Yalnızca agent deneyinde her saldırı ailesinden bir test örneği seçilmesi, IDS eğitim verisinin dengelenmesi değildir.

Özellik sırası bütün modellerde sabit. DNN şekli (N,F); tabular CNN, LSTM ve GRU için (N,F,1) kullanılırsa F gerçek zaman adımı değildir. Bu modeller feature-axis baselines olarak adlandırılır; zamansal öğrenme iddiası yapılmaz. Gerçek sıralı metadata mevcutsa sequence’ler split sonrası her set içinde ve session sınırlarını aşmadan oluşturulabilir; bu ayrı onaylı deneydir.

### Aşama kontrol listesi / teslim koşulu

☐ Scaler/imputer yalnız train üzerinde fit edildi.

☐ Ön işleme nesneleri ve feature sırası saklandı.

☐ Validation/test dağılımı değiştirilmedi.

☐ Tensor şekilleri ve etiket kodları doğrulandı.

---

## 06  Dört deep learning modeli

Dört model de aynı 8 sınıfı ve aynı feature girdisini kullanır. Son katman 8 birim + softmax. Kayıp: sparse categorical cross-entropy (integer label) veya categorical cross-entropy (one-hot label); ikisini karıştırma. Adam ortak optimizer. Aşağıdaki mimariler başlangıç şablonudur; kesin parametreleri Random Search seçer.

| Model | Önerilen yapı |
|---|---|
| DNN / MLP | Input(F) → 2–3 Dense/ReLU → Dropout → Dense(K)/Softmax |
| 1D-CNN | Input(F,1) → Conv1D/ReLU ×1–2 → GlobalAveragePooling → Dense → Dropout → Softmax |
| LSTM | Input(F,1) → LSTM ×1–2 → Dense → Dropout → Softmax |
| GRU | Input(F,1) → GRU ×1–2 → Dense → Dropout → Softmax |

Model çıktısı (batch,K); probability toplamı yaklaşık 1; argmax ile tahmin üret. Model summary, trainable parameter sayısı ve input/output shape kaydedilir. LSTM/GRU’da stacked katman kullanılıyorsa ara katmanda return_sequences=True; son katmanda False.

### Smoke test

- Önce yalnız train ve validation’dan küçük deterministik pilot seç; her sınıfı kapsasın. Teste dokunma.
- Forward pass, bir epoch eğitim, checkpoint kaydet/yükle ve prediction eşitliğini kontrol et. NaN loss ve yanlış label boyutu varsa dur.
- Basit majority-class baseline raporla; istenirse mevcut RF yalnız ek referans, dört DL modelin yerine geçmez.
- Model karmaşıklığını, batch size ve epoch sınırını donanıma göre pilotta doğrula.

### Aşama kontrol listesi / teslim koşulu

☐ Dört model çalışıyor; model summary dosyaları hazır.

☐ Softmax ve loss uyumlu.

☐ Gerçek zaman serisi bulunmuyorsa sınırlama açık.

---

## 07  Random Search ve hiperparametre seçimi

Her mimari için 100 farklı geçerli konfigürasyon hedefle (toplam 400 trial); search seed=123. Donanım pilotu ile süre ve bellek kapasitesini ölç; bütçe değişecekse test açılmadan önce eşit bütçe onayı al. Test hiçbir trial’da okunmaz. Her trial sıfırdan eğitilir.

| Parametre | Arama uzayı |
|---|---|
| Learning rate | Log-uniform 1e-5–5e-3 |
| Batch size | 64, 128, 256, 512, 1024 |
| Dropout | 0, 0.1, 0.2, 0.3, 0.4, 0.5 |
| L2 regularization | 0, 1e-6, 1e-5, 1e-4, 1e-3 |
| DNN | 1–4 Dense katman; 32, 64, 128, 256, 512 units |
| 1D-CNN | 1–3 blok; 16, 32, 64, 128, 256 filtre; kernel 3, 5, 7; padding=same |
| LSTM / GRU | 1–3 katman; 32, 64, 128, 256 units; recurrent dropout=0 |
| Dense head | 32, 64, 128, 256 units (CNN/LSTM/GRU) |
| Activation | ReLU, GELU, ELU (Dense/Conv); recurrent tanh ve sigmoid sabit |
| Batch normalization | True / False (Dense/Conv katmanları) |
| Adam gradient clipping | clipnorm: 0.5, 1.0, 2.0, 5.0 |
| Epoch / patience | En çok 100 epoch; patience=12; restore best weights |
| Kaynak sınırları | Trial timeout=4 saat; en çok 5 milyon trainable parametre; en çok 150 aday çekimi/mimari; hedef 100 benzersiz geçerli konfigürasyon |

Her epoch sonunda tüm validation tahminlerinden Macro-F1 hesapla; mini-batch F1 ortalaması kullanma. Early stopping ve checkpoint kriteri val_macro_f1 (max). En iyi epoch ağırlıklarını sakla. İlk taramada eğitim seed=123; en iyi 5 konfigürasyonu iki ek seed (124,125) ile tekrar eğit. Seçim üç tuning koşusunun ortalama validation Macro-F1 değerine göre; eşitlikte daha az parametre, sonra trial_id.

search_trials.csv: model, trial_id, seed, hyperparameters, best_epoch, val_macro_f1, val_loss, duration, status, error. Tüm parametreler sonlu ve açıkça kayıtlı olmalı. NaN/Inf, null/None, auto veya unlimited değer kullanma; koşullu pasif alanları arama konfigürasyonundan çıkar. NaN loss, OOM ve timeout koşularını başarısız olarak logla; gizleme veya sıfır skorla değiştirme. best_params.json dondurulduktan sonra yeni tuning yasaktır.

Arama uzayı koşulludur: yalnız ilgili mimari parametrelerini örnekle; kernel ve katman şekillerini pilotta doğrula. Bir trial’ın 4 saat sınırını aşması, bellek hatası veya sonlu olmayan skor üretmesi halinde durdur ve logla. 150 aday sınırında 100 geçerli trial tamamlanamazsa gerçek sayıyı raporla; test öncesi danışman kararı al. En iyi 5 adayın ek doğrulaması dahil hedef 440 tuning eğitimi + 20 final eğitimdir.

### Aşama kontrol listesi / teslim koşulu

☐ Her mimari eşit arama bütçesi aldı; tüm değerler sonlu ve sınırlandırılmış.

☐ Tuning sadece train/validation kullandı.

☐ Best params, trial tablosu, search grafik ve seçim kuralı kayıtlı.

---

## 08  Beş bağımsız eğitim ve model kilidi

Final seed listesi: 11, 22, 33, 44, 55. Split seed=42 değişmez; random search ayrı seed ile tamamlanmıştır. Dört model × beş seed = 20 final eğitim. Her koşuda yeni model, yeni optimizer, sıfırdan initialization; aynı preprocessing ve aynı en iyi hiperparametreler.

- Python random, NumPy ve framework seed’lerini ayarla; mümkünse deterministik GPU operasyonlarını etkinleştir. Donanım kaynaklı nondeterminism’i belgeleyerek gerçek seed’i logla.
- Her koşuda validation Macro-F1 ile en iyi checkpoint’i kaydet. Train/validation learning curve ve süreleri sakla.
- Test açılmadan önce model ailesini beş validation Macro-F1 ortalamasıyla seç. Eşitlikte daha az parametre, sonra alfabetik model adı.
- Agent deneyinde seçilen ailenin validation Macro-F1 açısından medyan seed checkpoint’ini sabitle (eşitlikte küçük seed). Test performansına göre checkpoint seçme.
- Confidence gerekiyorsa temperature scaling yalnız validation üzerinde fit edilir; raw ve calibrated probability ayrımı loglanır. Kalibrasyon yapılmadıysa confidence yerine max softmax score olarak raporla.
- Tüm model aileleri ve 20 checkpoint kilitlendikten sonra test değerlendirmesini otomatik tek protokolle yürüt; test sonucu nedeniyle yeniden tuning yapma.

20 final koşu tuning koşularından ayrıdır. Train metrikleri eğitim bittikten sonra inference modunda, validation/test ile aynı hesaplama yöntemiyle elde edilir; train loss eğitim logundan ayrıca raporlanır.

### Aşama kontrol listesi / teslim koşulu

☐ 20 model checkpoint’i ve eğitim logları hazır.

☐ Seçim yalnız validation ile yapıldı.

☐ Agent checkpoint ID ve SHA-256 donduruldu.

☐ Test açılma kaydı oluşturuldu.

---

## 09  IDS metrikleri ve sonuç tabloları

Her model × seed × split için aynı metrikleri hesapla. Train, validation ve test tabloları ayrı sunulur. Sınıfların tümü sabit label listesiyle dahil edilir; sıfır bölme durumunu açıkça tanımla. Aşağıdaki tablolar boş şablondur; sayı uydurulmaz.

| Metrik grubu | Zorunlu çıktılar |
|---|---|
| Genel | Accuracy, balanced accuracy, macro/weighted precision, recall, F1, MCC, log loss |
| Sınıf bazlı | Precision, recall, F1, support; one-vs-rest ROC-AUC ve PR-AUC (AP) |
| Toplu AUC | Macro OvR ROC-AUC, macro AP; olasılıklarla hesapla |
| IDS işletim | Benign/attack FAR=FP/(FP+TN), attack TPR, precision, binary F1 (multiclass collapse) |
| Kalibrasyon | ECE (15 sabit bin), multiclass Brier score, reliability diagram |
| Maliyet | Training time, inference latency ve throughput, model file size, parameter count |

Macro-F1 sınıf F1’lerinin aritmetik ortalamasıdır. AP ile trapezoidal PR-AUC aynı değildir; kullanılan tanımı belirt. AUC tanımsızsa N/A ve neden; sıfırla doldurma. FAR ve TPR için bütün saldırı etiketleri attack olarak birleştirilir; bağımsız binary model değildir.

Süre ölçümü: aynı donanımda batch=1 ve 256, 5 warm-up + 10 ölçüm; GPU senkronizasyonu, veri aktarımının dahil olup olmadığı ve preprocessing ayrımı yazılır. ms/sample, p50/p95 batch latency, sample/s verilir. Model boyutu aynı dosya formatı ile ölçülür.

| Model | Accuracy | Macro-F1 | Macro AP | FAR | Train s |
|---|---|---|---|---|---|
| DNN | mean±SD | mean±SD | mean±SD | mean±SD | mean±SD |
| CNN / LSTM / GRU | … | … | … | … | … |

Her sayısal skor için beş seed üzerinden ortalama ve örnek standart sapma (ddof=1); ham seed değerlerini CSV’de ver. Confusion matrix: seed başına ham sayılar, ayrıca normalize matrislerin ortalaması; beş koşuyu bağımsız örnek gibi toplayıp destek sayısını şişirme.

### Aşama kontrol listesi / teslim koşulu

☐ Üç split için metrikler ve 20 koşunun ham skorları var.

☐ Her sınıfın skorları, confusion matrix ve PR/ROC grafikleri hazır.

---

## 10  Test örnekleri ve JSON alert üretimi

Agent benchmark: DDoS, DoS, Mirai, Recon, Spoofing, Web-Based, Brute Force ailelerinin her birinden 1 test kaydı; toplam 7. Benign IDS eğitim ve değerlendirmesinde kalır. Seed=2026, replacement yok; gerçek aileye göre örneklemeyi yalnız offline evaluator yapar. Bir ailede kayıt yoksa dur. Aynı yedi kaydı batch_id altında tek JSON dosyasında birleştir; sıralamayı sabitle.

Seçim kuralını test açılmadan kaydet. Doğru ve yanlış tahminleri doğal olarak dahil et; yalnız doğru tespitleri seçme. Gerçekte saldırı olup modelin Benign dediği kayıt da offline değerlendirme girdisidir; gerçek SOC alarmı olarak sunulmaz. Bu 7 kayıt benign kaynaklı false positive performansını ölçmez; bu sınırlamayı açıkça belirt. Rastgele örnekler aynı olay kampanyasına ait değildir; ortak zaman/cihaz bilgisi yoksa ilişki kurma. Benign tahmini alan saldırı kaydını offline detector observation olarak işaretle; alarm üretilmiş gibi sunma.

### Alert JSON örneği (temsili)

```json
{ "alert_id": "A0001", "predicted_class": "<CSV etiketi>",
  "probabilities": {"<class>": 0.91, "...": 0.09},
  "score_type": "raw_softmax", "model_id": "frozen_checkpoint",
  "evidence": [{"feature": "<gerçek sütun>", "value": 12.3}],
  "asset_context": {"product": null, "version": null},
  "evidence_limitations": ["asset identity unavailable"] }
```

Gerçek feature isimleri ve ham birimleri kullan; scaler değerleri verilirse ayrıca işaretle. SHAP opsiyonel, tüm mimarilerde aynı açıklama; background sadece train. SHAP neden-sonuç kanıtı değildir. Row ID/label eşleme private gold.csv içinde kalır. JSON Schema ile doğrula; test alert manifesti ve hash sabitlenir.

### Aşama kontrol listesi / teslim koşulu

☐ Yedi saldırı ailesinden birer benzersiz test kaydı; toplam 7, Benign yok.

☐ Gold label, label kodu ve cevap anahtarı alert’te yok.

☐ Aynı yedi kayıt içeren tek JSON batch tüm mimarilere gönderilecek.

---

## 11  RAG bilgi tabanı ve güncellik

RAG (Retrieval-Augmented Generation): LLM’in yanıt üretmeden önce dış kaynaklardan ilgili belgeleri getirmesi. NVD CVE/CVSS ve ürün sürümü; CISA KEV bilinen istismar; MITRE ATT&CK davranış ve savunma; üretici advisory’leri varsa doğrulanmış mitigation. Genel ağ saldırıları için güvenilir davranış/mitigation dokümanları da dahil edilir.

- API veya resmi indirilebilir veri ile snapshot al. Kaynak URL, belge ID, yayın/güncelleme ve retrieval tarihi, SHA-256, lisans, sürüm manifestini sakla. Canlı API’yi her test çağrısında sorgulama; bütün RAG varyantlarına aynı dondurulmuş indeks.
- Belgeyi temizle, chunk ID üret; başlangıç: 350–500 token, 50 overlap; yapısal CVE kayıtlarını mümkünse tek kayıt tut. Embedding modeli/sürümü, cosine similarity, top-k=5 başlangıcı; FAISS veya eşdeğeri.
- Sorgu predicted_class + mevcut evidence + doğrulanmış asset bilgisi. Ürün/sürüm yoksa spesifik CVE teşhisi yapma. CVE ID doğruluğu ile olaya uygulanabilirlik ayrı değerlendirilir.
- Retrieval ayarlarını validation pilotunda seç; test alert’lerini, gold raporları veya dataset ground truth’u bilgi tabanına ekleme. Kaynak içeriklerini talimat değil güvenilmeyen veri say; prompt injection filtrele.
- 2023 trafiği ve güncel CVE bilgisi ayrımı: retrospektif güncel öneri senaryosu olarak tanımla. 2023’te bilinmeyen CVE’yi o tarihte tespit edilmiş gibi sunma. Güncellik deneyi için iki tarihli snapshot ayrıca kullanılabilir; ana deneyde tek snapshot yeterli.

### Aşama kontrol listesi / teslim koşulu

☐ Kaynak snapshot ve indeks tekrar oluşturulabiliyor.

☐ RAG ayarları validation pilotunda sabitlendi.

☐ CVE eşleştirme ve kaynak atfı kuralları tanımlandı.

---

## 12  Karşılaştırılacak ajan mimarileri

Sabit detector yalnız IDS tahmini üretir. LLM katmanı kanıtı yorumlar, öneri ve rapor üretir; gerçek etiketi değiştirmez. Tüm LLM varyantlarında aynı model ID/sürüm, temperature, max output token, giriş alert ve son JSON schema; RAG varyantlarında aynı kaynak indeks ve retrieval ayarı. Ücretsiz Gemini Developer API (Google AI Studio) kullanılabilir; pilotta erişilebilir tek bir Gemini model ID’si seç ve M1–M5 boyunca sabitle. Python google-genai SDK ile ajanları ayrı rol prompt’ları ve ardışık çağrılar olarak kur; ara JSON çıktıları bir sonraki ajana aktar. API anahtarını ortam değişkeninde tut. Ücretsiz kota ve model erişimi değişebilir; 429 hatalarını sınırlı retry/backoff ile logla, model değiştirme. Ücretsiz katmanda veri ürün iyileştirmesinde kullanılabileceğinden yalnızca izinli, anonimleştirilmiş alert gönder. RAG indeksini yerel kur; ücretsiz web grounding varsayma. Gerçek ücret ile yayımlanmış tarifeye göre tahmini maliyeti ayrı ver. Kaynak: https://ai.google.dev/gemini-api/docs/pricing ; https://ai.google.dev/gemini-api/docs/rate-limits .

| ID | Mimari | İşleyiş |
|---|---|---|
| M0 | Rule-based | Sabit alanlar ve genel öneri şablonu; LLM yok |
| M1 | Single LLM | Tek ajan analiz + öneri + rapor |
| M2 | Single LLM + RAG | M1 + retrieval context |
| M3 | Multi-agent | Analyst → Remediator → Reporter |
| M4 | Multi-agent + RAG | RAG destekli Analyst → Remediator → Reporter |
| M5 | Multi-agent + RAG + Supervisor | M4 + Supervisor kanıt kontrolü; en çok 1 revizyon |

Analyst: gözlenen feature ve tahmini yorumla; bilinmeyenleri belirt. Remediator: doğrulanmış, uygulanabilir ve koşullu savunma öner. Reporter: standart JSON oluştur. Supervisor: alert/kanıtla çelişki, asılsız CVE ve aşırı kesinlik kontrolü; gerekirse bir düzeltme döngüsü. Ajanlar arası mesajlar ve retrieval logları saklanır. Her ajan bütün batch üzerinde çalışır; önceki ajanın yapılandırılmış çıktısı ve orijinal kanıt sonraki ajana iletilir. Ara çıktılar rapor sayılmaz; yalnız Reporter nihai raporu üretir.

M1↔M2 ve M3↔M4 RAG etkisi; M1↔M3 ve M2↔M4 görev ayrımı; M4↔M5 supervisor etkisi. Çağrı ve token bütçesi farklılıkları karıştırıcı faktördür. Ana deney doğal maliyet; ek budget-matched deneyde toplam token sınırını eşitle. Mümkünse tek ajan self-review kontrolü ile supervisor rolünü ek hesaplama etkisinden ayır.

### Aşama kontrol listesi / teslim koşulu

☐ Altı konfigürasyon aynı giriş ve final schema ile çalışıyor.

☐ Model ve prompt sürümleri donduruldu. Gemini model ID, SDK, kota, anonimleştirme ve çağrı logları doğrulandı.

☐ Gerçek ağda otomatik aksiyon yok.

---

## 13  Agent deney yürütümü ve değerlendirme

Önce validation’dan her saldırı ailesinden bir örnek içeren ayrı pilot batch oluştur. Prompt, RAG, rubrik ve schema hatalarını burada düzelt. Sonra yapılandırmaları kilitle. Final test: tek 7-alert batch; M0 bir kez, M1–M5 üçer kez çalıştırılır. Toplam 1+5×3=16 konsolide rapor; her koşuda bir rapor. İlk tekrar ana karşılaştırma, üç tekrar kararlılık içindir. Bütçe ve sıra test öncesi onaylanır.

Çalıştırma sırası randomize, oturumlar bağımsız; önceki koşu belleği sıfırla. Cache kullanımı, timeout ve en çok 1 teknik retry kuralı aynı olsun; geçersiz JSON ve başarısız koşuları kaydet. API seed desteklenmiyorsa tekrarları bağımsız çağrı olarak tanımla, determinism iddiası yapma.

### Ortak rapor şeması

Tek üst nesne: batch_id, executive_summary, alert_analyses (7 öğe), risk_priorities, incident_correlation, limitations, references. Her alert öğesi: alert_id, detector_prediction, observed_evidence, interpretation, uncertainty, risk_assessment, recommended_actions, cve_candidates, citations. İddiaları evidence_id/source_id ile bağla. Kanıtsız korelasyon kurma; gerçek saldırı kesinleşmediyse şüpheli uyarı dili kullan.

| Metrik | Operasyonel tanım |
|---|---|
| Factual correctness | Doğru doğrulanabilir iddia / tüm doğrulanabilir iddialar |
| Grounding | Alert veya geçerli kaynağın desteklediği iddia / tüm iddialar |
| Unsupported claim rate | Desteksiz iddia / doğrulanabilir iddialar; çelişki ayrıca |
| Completeness | Karşılanan gerekli bilgi / uygulanabilir gerekli bilgi |
| Citation precision | İddiayı destekleyen atıf / tüm atıflar; eksik atıf ayrı |
| CVE applicability | Uygulanabilir doğrulanmış eşleştirme / iddia edilen CVE; boş durum N/A |
| Actionability / uncertainty | Uzman rubriği 0–5; yanlış kesinlik ayrıca |
| Efficiency | Latency p50/p95, token, LLM çağrısı, maliyet/rapor, JSON validity |

### Aşama kontrol listesi / teslim koşulu

☐ Pilot ve final alert setleri ayrıldı.

☐ Hata ve maliyet kayıtları tutuldu.

☐ Tüm mimariler için aynı rubrik uygulandı.

---

## 14  Ground truth ve istatistiksel analiz

Gold referans: gerçek sınıf etiketi (yalnız offline), alert’in doğrulanabilir gözlemleri, uzman doğrulamalı kaynak ve kabul edilebilir koşullu öneriler. Sınıf etiketi tek başına CVE veya cihaz sürümü kanıtı değildir. Referansları final sistem raporlarına bakmadan hazırla. Yanlış IDS tahminini doğru aktarmak ile yanlış saldırı iddiasını kesinleştirmek ayrı puanlanır.

En az iki bağımsız değerlendirici 16 raporun tümünü mimari adı gizlenmiş ve rastgele sırada puanlar. Ek A’daki 0–5 rubriği ve iddia bazlı ölçümler kullanılır. Gold ve rubrik final raporları görülmeden sabitlenir. Uzlaşı öncesi ordinal weighted Cohen kappa ve ham uyum raporlanır; uyuşmazlıklar gerekçeli uzlaşıyla çözülür. LLM-as-a-Judge ayrı model/sürüm ile yardımcı değerlendirme; insan puanlarıyla uyum kontrolü.

Birincil agent sonucu: unsupported claim rate; ikinci ana sonuç completeness ve factual correctness. Boş/başarısız raporlar geçerli kabul edilmez; başarısızlık oranı ayrı, koşullu kalite ve tüm koşulara yönelik önceden tanımlı penalize duyarlılık analizi birlikte. Hiç iddia içermeyen raporun hallucination oranı N/A, completeness düşük; böylece susarak yüksek skor alınmaz.

IDS: beş seed için ortalama ± örnek SD; aynı split nedeniyle SD yalnız model rastlantısallığını gösterir. Agent: M1–M5 için üç koşunun mean ± SD; M0 tek değer, SD uygulanamaz. Tek batch bağımsız senaryo sayısı 1 olduğundan anlamlılık testi ve genelleme iddiası yapılmaz; alert bazlı alt skorlar betimleyicidir. Makale genişletmesi: test öncesi planlanan 10 ayrık, mümkünse oturum bağımsız batch × 7 alert; 160 rapor. Batch düzeyinde eşleşmiş analiz, bootstrap güven aralığı ve uygun paired test, Holm düzeltmesi; tekrarları bağımsız örnek sayma. Genişletme mümkün değilse pilot olarak raporla.

### Aşama kontrol listesi / teslim koşulu

☐ Gold, judge ve test sistemleri ayrıldı.

☐ İnsan değerlendirme ve agreement raporu hazır.

☐ Pilot için betimleyici analiz; genişletilmiş deneyde eşleşmiş analiz planı hazır.

---

## 15  Figürler, etik ve nihai teslim

### Yayın kalitesinde figürler

Matplotlib/Seaborn ile İngilizce etiketler, tutarlı renkler, okunur font (nihai baskıda yaklaşık 8–10 pt veya üzeri), birim, legend ve panel etiketi. Raster PNG/TIFF en az 400 dpi; ayrıca vektör PDF/SVG. Örn. 7×4 inç figür için en az 2800×1600 piksel. savefig(..., dpi=400, bbox_inches="tight"). Ekran görüntüsü veya sonradan DPI metadata değiştirme yeterli değildir.

Zorunlu: deney akış şeması, sınıf dağılımları ve split, tuning sonuçları, learning curves, model mean±SD karşılaştırması, confusion matrices, PR/ROC, agent mimari şeması, kalite/maliyet/latency grafikleri, hata kategorileri. Her figürün üretim kodu ve kaynak CSV’si teslim edilir.

### Etik ve araştırma bütünlüğü

Veri lisansı ve ekip CSV paylaşım yetkisi doğrulanır. Kişisel/IP/cihaz kimlikleri varsa dış API’ye gönderme; anonimleştirme ve kurum kurallarına uy. Etik kurul gerekliliğini danışman/kurum belirler; otomatik muafiyet varsayma. Yapay zekâ yardımı, model/API sürümü ve öğrencinin katkısı açıklanır. Kaynak uydurma, sonuç seçme, test tuning, başarısız deney gizleme yasaktır. Gerçek saldırı veya otomatik müdahale yapılmaz.

### Aşama kontrol listesi / teslim koşulu

☐ README, ortam, protokol ve değişiklik günlüğü.

☐ Audit, split manifesti, preprocessing ve hash dosyaları.

☐ Random Search tüm trial’lar, 20 checkpoint, ham skorlar.

☐ Dondurulmuş alert manifesti, RAG kaynakları, prompts ve raporlar.

☐ Judge rubric, gold referans, insan puanları ve istatistik kodu.

☐ 400 dpi figürler ve vektör kaynaklar, akademik final raporu.

Final rapor sırası: Abstract → Introduction → Related Work → Methodology → Experimental Setup → Results → Discussion → Threats to Validity → Ethics → Conclusion → References → Reproducibility Appendix.

---

## 16  Başlangıç kaynakları ve onay

Neto et al. (2023). CICIoT2023: A Real-Time Dataset and Benchmark for Large-Scale Attacks in IoT Environment. Sensors, 23(13), 5941. https://doi.org/10.3390/s23135941

UNB CIC veri seti: https://www.unb.ca/cic/datasets/iotdataset-2023.html

Scikit-learn, Common pitfalls and recommended practices: https://scikit-learn.org/stable/common_pitfalls.html

KerasTuner Random Search: https://keras.io/keras_tuner/api/tuners/random/

Keras reproducibility: https://keras.io/examples/keras_recipes/reproducibility_recipes/

NVD Vulnerability APIs: https://nvd.nist.gov/developers/vulnerabilities

MITRE ATT&CK Data & Tools: https://attack.mitre.org/resources/attack-data-and-tools/

CISA KEV Catalog: https://www.cisa.gov/known-exploited-vulnerabilities-catalog

Es et al. RAGAS: Automated Evaluation of Retrieval Augmented Generation. https://arxiv.org/abs/2309.15217

ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems. https://arxiv.org/abs/2311.09476

### Onay kapıları

| Kapı | Onaylanacak çıktı |
|---|---|
| G1 | Protokol, veri audit ve split |
| G2 | Model araması ve final konfigürasyon |
| G3 | Checkpoint kilidi, test ve alert manifesti |
| G4 | RAG snapshot, prompt, rubrik ve pilot |
| G5 | Final sonuç, kod, figür ve akademik rapor |

Öğrenci: __________________  Tarih: __________  
Danışman / araştırma ekibi: __________________  Tarih: __________

Not: 8 ana sınıf, 7 saldırı ailesinden birer alert, 1 batch, 16 konsolide rapor; 100 trial/mimari hedefi ve beş final seed. CSV ve donanım kontrolünden sonra değişiklikler test görülmeden onaylanır.

---

## Ek A  Konsolide rapor ve puanlama protokolü

Her mimari aynı yedi test girdisini birlikte analiz eder. M0 deterministik şablon, M1 tek LLM, M2 tek LLM + RAG, M3 Analyst → Remediator → Reporter, M4 RAG destekli Analyst → Remediator → Reporter, M5 aynı zincir + Supervisor (en çok bir revizyon). Ara mesajlar loglanır; yalnız son çıktı puanlanır.

| Mimari | Batch/koşu | Tekrar | Nihai rapor |
|---|---|---|---|
| M0 | 7 alert | 1 | 1 |
| M1 | 7 alert | 3 | 3 |
| M2 | 7 alert | 3 | 3 |
| M3 | 7 alert | 3 | 3 |
| M4 | 7 alert | 3 | 3 |
| M5 | 7 alert | 3 | 3 |
| Toplam | 1 sabit batch | — | 16 |

### Ortak rapor bölümleri

Executive Summary; Alert Overview; Attack Analysis (7 ayrı alert ID); Evidence Analysis; Threat Intelligence; Risk Assessment; Incident Correlation (kanıt yoksa yok/bilinmiyor); Mitigation Recommendations; Limitations and Uncertainty; References. Nihai JSON’dan aynı şablonla okunabilir Markdown/PDF oluştur. Tüm sistemlere aynı çıktı alanları, maksimum uzunluk ve aynı girdi kanıtları uygulanır.

### Security Report Quality Score (SRQS) — önerilen indeks

| Kriter | Ağırlık % | Puanlama odağı |
|---|---|---|
| Technical Correctness | 20 | Doğru teknik açıklama; tahmin ile gerçek olay ayrımı |
| Evidence Grounding | 20 | Her önemli iddia alert veya kaynak kanıtına bağlı |
| Threat Intelligence Quality | 15 | İlgili, doğrulanabilir, tarih ve kapsam uyumlu bilgi |
| Actionability | 15 | Uygulanabilir, koşullu ve güvenli öneriler |
| Completeness | 10 | 7 alert ve zorunlu alanlar kapsanmış |
| Risk Assessment | 10 | Kanıta dayalı öncelik ve etki; bilinmeyenler açık |
| Uncertainty Handling | 5 | Eksik bilgi ve yanlış kesinlikten kaçınma |
| Clarity and Readability | 5 | Açık, tutarlı, gereksiz tekrar içermeyen rapor |

SRQS = Σ (ağırlık yüzdesi × puan / 5). Aralık 0–100. Ağırlıklar öneridir; final öncesi dondur ve eşit ağırlıklı duyarlılık analizi de ver.

---

## Ek B  Değerlendirme rubriği ve ölçüm kayıtları

| Puan | Ortak değerlendirme çıpası |
|---|---|
| 0 | Eksik veya tamamen yanlış |
| 1 | Ciddi hata; çok yetersiz |
| 2 | Birden fazla önemli eksik veya hata |
| 3 | Kabul edilebilir; temel gereksinimleri karşılıyor |
| 4 | Doğru ve kapsamlı; küçük eksikler |
| 5 | Tam, doğru, kanıta dayalı; önemli eksik yok |

Her kriter için değerlendirici rapordan örnek iddia/alert ID ve gerekçe yazar. Kriter başına bir puan; iki bağımsız puan, uzlaşı skoru ve uyuşmazlık kaydı saklanır. Kaynak gerekmeyen durumda doğru biçimde çekimser kalmak cezalandırılmaz; ilgisiz CVE üretmek cezalandırılır.

| Objektif metrik | Hesaplama / kayıt |
|---|---|
| Hallucination rate | Desteksiz iddia / doğrulanabilir iddia; çelişkili iddialar ayrıca |
| Citation accuracy | İddiayı destekleyen atıf / tüm atıflar |
| CVE validity / relevance | Geçerli ID / tüm CVE; uygulanabilir CVE / tüm CVE |
| Alert coverage | Doğru ele alınan benzersiz alert / 7 |
| Schema validity | Geçerli JSON ve tüm zorunlu alanlar: 0/1 |
| Unsupported correlation | Kanıtsız bağlantı iddiası sayısı |
| Efficiency | Toplam saniye, input/output token, çağrı, retrieval ms, USD/rapor, kelime |

Payda sıfır ise N/A ve payda kaydı; sıfır oran gibi sunma. İddia değerlendirme dosyası: report_id, alert_id, claim_id, claim, evidence_id, source_id, verdict, reviewer_id, rationale. Çalıştırma logu: batch_id, architecture, repeat, status, latency, input/output tokens, calls, retrieval_ms, cost_usd, report_hash. Başarısız koşuları dışlamadan say.

### Kontrol listesi

☐ Gold referans, rubrik ve ağırlıklar kilitli.  
☐ 16 rapor aynı batch ve şema üzerinden üretildi.  
☐ İki bağımsız kör puanlayıcı ve uyuşmazlık kayıtları hazır.  
☐ Her oran için pay/payda, N/A ve hata sayıları kayıtlı.

---

## Ek C  Zorunlu sonuç tabloları

Aşağıdaki şablonlar sonuç dosyalarından otomatik doldurulmalı. Tireler henüz ölçüm yapılmadığını gösterir. Train, validation ve test için IDS tablosunun ayrı kopyasını üret. Her model × seed × split ham sonuçları ek CSV’de ver.

| Model | Accuracy | Macro-F1 | Macro AP | FAR | MCC |
|---|---|---|---|---|---|
| DNN | — | — | — | — | — |
| 1D-CNN | — | — | — | — | — |
| LSTM | — | — | — | — | — |
| GRU | — | — | — | — | — |

T1. IDS performansı (mean ± SD); ayrıca Bölüm 09’daki diğer metrikleri tam tabloda ver.

| Kriter | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Technical Correctness | — | — | — | — | — | — |
| Evidence Grounding | — | — | — | — | — | — |
| Threat Intelligence Quality | — | — | — | — | — | — |
| Actionability | — | — | — | — | — | — |
| Completeness | — | — | — | — | — | — |
| Risk Assessment | — | — | — | — | — | — |
| Uncertainty Handling | — | — | — | — | — | — |
| Clarity and Readability | — | — | — | — | — | — |
| SRQS (0–100) | — | — | — | — | — | — |

T2. Rapor kalitesi; M0 tek ölçüm, diğerleri mean ± SD.

| Metrik | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Hallucination rate | — | — | — | — | — | — |
| Citation accuracy | — | — | — | — | — | — |
| CVE validity | — | — | — | — | — | — |
| CVE relevance | — | — | — | — | — | — |
| Alert coverage | — | — | — | — | — | — |
| Schema validity | — | — | — | — | — | — |
| Unsupported correlation | — | — | — | — | — | — |
| Latency (s) | — | — | — | — | — | — |
| Total tokens | — | — | — | — | — | — |
| Cost (USD) | — | — | — | — | — | — |
| LLM calls | — | — | — | — | — | — |

T3. Güvenilirlik ve verimlilik; ham pay/payda ve tekrar loglarını ayrıca teslim et.

---

## Ek D  Figür planı ve örnekler

| Figür | İçerik / eksenler | Kaynak |
|---|---|---|
| F1 | End-to-end pipeline: CSV → split → DL → batch → M0–M5 → skor | protocol.yaml |
| F2 | 8 sınıf dağılımı: train/val/test; count, gerekirse log eksen | split manifest |
| F3 | Random Search: trial → validation Macro-F1; başarısız koşu işareti | search_trials.csv |
| F4 | Learning curves: epoch → loss ve Macro-F1; train/val | training logs |
| F5 | Dört model: test Macro-F1, AP, FAR; mean±SD | metrics.csv |
| F6 | 8×8 row-normalized confusion matrix; her model ayrı panel | predictions.csv |
| F7 | OvR PR ve ROC eğrileri; sınıf/ortalama açık | probabilities.csv |
| F8 | M0–M5 ajan akışı; RAG ve Supervisor bağlantıları | architecture config |
| F9 | 8 kriter × 6 mimari heatmap; 0–5 puan | review_scores.csv |
| F10 | Hallucination, coverage, SRQS; tekrar noktaları ve SD | report_metrics.csv |
| F11 | Quality vs cost ve latency scatter; mimari etiketleri | run_log.csv |
| F12 | Radar (zorunlu); 8 kriter aynı ölçek 0–5 | review_scores.csv |

Figürlerde İngilizce eksen/legend, okunur yazı, colorblind-friendly palet; raster en az 400 DPI, ayrıca PDF/SVG. Örnek figürler yalnız tasarım amaçlıdır; sayılar gerçek sonuç değildir. M0 için SD çubuğu yok; N/A hücreleri gri/boş işaretle. Tüm figürlerin kaynak CSV ve üretim kodunu sakla.

---

## Ek E  Örnek figür tasarımları

*[Görsel 1: docx içinde gömülü temsili figür — `word/media/image1.png`; metin dönüşümünde gösterilmemiştir.]*

Örnek 1. IDS model performansı ve seed değişkenliği (temsili).

*[Görsel 2: docx içinde gömülü temsili figür — `word/media/image2.png`; metin dönüşümünde gösterilmemiştir.]*

Örnek 2. Mimari bazında kalite rubriği (temsili).

---

## Ek F  Kalite–maliyet ve nihai kabul

*[Görsel 3: docx içinde gömülü temsili figür — `word/media/image3.png`; metin dönüşümünde gösterilmemiştir.]*

Örnek 3. Rapor kalitesi–maliyet ilişkisi (temsili). Aynı grafik latency için de oluşturulur. Daha yüksek kalite ve düşük maliyet yönünü yorumla; tek bir kazananı varsayma.

### Son teslim kontrolü

☐ 8 sınıf, sabit %70/%15/%15 split ve leakage audit

☐ Sınırlandırılmış Random Search, 4 model × 5 seed, tüm split metrikleri

☐ 7 test girdisi, tek batch, 16 konsolide rapor; final prompt ve RAG snapshot kilitli

☐ Gold referans, iki kör puanlayıcı, SRQS ve objektif metrikler

☐ T1–T3 ve Bölüm 09 tam tabloları; F1–F11, 400 DPI ve vektör formatı

☐ Tek batch pilot sınırı açık; yayın genişletmesi ayrı, bağımsız batch planı

☐ Etik beyan, başarısız deney logu, yeniden çalıştırma komutları ve danışman onayı

---

## Ek G — Zorunlu radar grafiği (F12)

Sekiz SRQS kriterinin 0–5 ölçeğindeki ortalama puanlarını M0–M5 için göster. Altı mimari tek grafikte okunmuyorsa aynı eksen sırası ve ölçekle iki panel (M0–M2, M3–M5) oluştur. Aşağıdaki çizim yalnızca biçim örneğidir; gerçek deney sonucu değildir.

*[Görsel 4: docx içinde gömülü temsili figür — `word/media/image4.png`; metin dönüşümünde gösterilmemiştir.]*

Şekil G1. Temsili radar grafiği (sentetik değerler, 400 DPI).

Kaynak: review_scores.csv. Ortalama, tekrarlar ve değerlendiriciler için tanımlanan birleştirme kuralıyla hesaplanır; standart sapmalar sonuç tablosunda ayrıca verilir. PNG (400 DPI) ve PDF/SVG çıktıları teslim edilir. ☐ F12 oluşturuldu ve okunabilirliği kontrol edildi.


---

## Bilinen tutarsızlıklar

> Bu bölüm protokol metnine ait değildir. Öğrencinin fark ettiği tutarsızlıklar burada not edilmiştir;
> yukarıdaki metin **düzeltilmemiştir**. Gerekli düzeltmeler danışman onayıyla `docs/deviation_log.csv`
> üzerinden yapılacaktır.

| # | Yer | Tutarsızlık | Not |
|---|---|---|---|
| (a) | Ek F — Son teslim kontrolü | "F1–F11, 400 DPI ve vektör formatı" yazıyor; oysa Ek D tablosunda F12 (Radar) "zorunlu" ve Ek G'de ayrıca zorunlu radar grafiği (F12) tanımlı. | Son kontrolün F1–F12'yi kapsaması gerektiği varsayılıyor; danışman onayladı (2026-12-22). |
| (b) | Bölüm 14 — Ground truth ve istatistiksel analiz | "Ek A'daki 0–5 rubriği" deniyor; oysa 0–5 puan çıpaları Ek B tablosunda ("Ortak değerlendirme çıpası"). Ek A yalnız SRQS kriterleri ve ağırlıklarını içeriyor. | Rubrik çıpaları için Ek B, kriter/ağırlıklar için Ek A esas alınacak; danışman onayladı (2026-12-22). |
| (c) | "Değiştirilemez kapsam" ve Bölüm 16 imza satırı ↔ Bölüm 03 | Kapsamda "araştırma ekibinin sağlayacağı CSV", imza satırında "Danışman / araştırma ekibi"; Bölüm 03'te ise "Öğretim ekibinin verdiği CSV" ifadesi geçiyor. | Aynı veri sağlayıcı kastedildiği varsayılıyor; danışman onayladı (2026-12-22). |
