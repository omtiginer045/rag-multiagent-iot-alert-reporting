# Random Search raporu (Aşama 07)

- Run ID: `search_20261223T161434Z` | Git commit: `253c536e16f71d614c301bd2f475b1e6e7a2957f` | Commit edilmemiş değişiklik: yok
- Ön işleme: `preprocess_20261223T150846Z` | Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67` | Arama seed: 123, ek seed'ler: [124, 125]
- Cihaz: NVIDIA GeForce RTX 3050 Laptop GPU | PyTorch 2.16.0+cu132 | Oturum sayısı: 1
- Arama verisi: train 520,065, validation 557,212 satır; test okunmadı
- Toplam deneme süresi: 21.47 saat

## Bütçe ve başarısız denemeler

| model   |   drawn |   valid |   invalid |   non_finite |   oom |   timeout |   rerun_failed |   hit_max_epochs |   hours |
|:--------|--------:|--------:|----------:|-------------:|------:|----------:|---------------:|-----------------:|--------:|
| DNN     |      20 |      20 |         0 |            0 |     0 |         0 |              0 |               19 |    0.64 |
| 1D-CNN  |      20 |      20 |         0 |            0 |     0 |         0 |              0 |                8 |    9.51 |
| LSTM    |      20 |      20 |         0 |            0 |     0 |         0 |              0 |               14 |    5.78 |
| GRU     |      20 |      20 |         0 |            0 |     0 |         0 |              0 |               19 |    5.55 |

drawn: çekilen aday; valid: geçerli deneme; invalid: eğitilmeyen aday. non_finite, oom, timeout: başarısız ilk tarama denemeleri. hit_max_epochs: early stopping olmadan epoch sınırına ulaşan eğitimler.

## En iyi adaylar (üç eğitim seed'i)

| model   |   trial_id |   n_params |   ok_runs | eligible   |   mean_val_macro_f1 |   sd_val_macro_f1 | best_epochs   |
|:--------|-----------:|-----------:|----------:|:-----------|--------------------:|------------------:|:--------------|
| DNN     |          7 |      79176 |         3 | True       |              0.6943 |            0.003  | [30, 18, 29]  |
| DNN     |          2 |      18440 |         3 | True       |              0.6828 |            0.0015 | [23, 21, 21]  |
| DNN     |          5 |      12360 |         3 | True       |              0.682  |            0.0033 | [29, 29, 27]  |
| DNN     |         11 |      36936 |         3 | True       |              0.6809 |            0.0024 | [30, 26, 26]  |
| DNN     |          1 |       4104 |         3 | True       |              0.6736 |            0.001  | [30, 29, 29]  |
| 1D-CNN  |         15 |     184520 |         3 | True       |              0.6662 |            0.0083 | [30, 13, 23]  |
| 1D-CNN  |         20 |      41048 |         3 | True       |              0.6597 |            0.0064 | [16, 14, 14]  |
| 1D-CNN  |         12 |      16360 |         3 | True       |              0.6476 |            0.0124 | [18, 21, 6]   |
| 1D-CNN  |          4 |     211112 |         3 | True       |              0.6333 |            0.0001 | [22, 20, 24]  |
| 1D-CNN  |         18 |       8872 |         3 | True       |              0.6323 |            0.0086 | [15, 15, 3]   |
| LSTM    |         13 |     808520 |         3 | True       |              0.7    |            0.0058 | [23, 18, 23]  |
| LSTM    |          3 |     825736 |         3 | True       |              0.6906 |            0.0004 | [26, 28, 27]  |
| LSTM    |         15 |     273704 |         3 | True       |              0.6825 |            0.0006 | [23, 28, 23]  |
| LSTM    |         14 |     825480 |         3 | True       |              0.671  |            0.0109 | [29, 19, 21]  |
| LSTM    |          4 |      52776 |         3 | True       |              0.6633 |            0.016  | [30, 18, 19]  |
| GRU     |          2 |     216008 |         3 | True       |              0.6998 |            0.0019 | [23, 22, 21]  |
| GRU     |         16 |     996968 |         3 | True       |              0.6994 |            0.0015 | [29, 28, 28]  |
| GRU     |         20 |     266248 |         3 | True       |              0.6976 |            0.0011 | [30, 30, 21]  |
| GRU     |         14 |     207400 |         3 | True       |              0.6968 |            0.0024 | [23, 17, 23]  |
| GRU     |          8 |    1022344 |         3 | True       |              0.6874 |            0.0029 | [29, 30, 29]  |

Seçim kuralı: üç eğitimin ortalama validation Macro-F1'i; eşitlikte az parametre, sonra küçük trial_id.

## Seçilen ayarlar

| model   |   trial_id |   n_params | hyperparameters                                                                                                                                                                                |
|:--------|-----------:|-----------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DNN     |          7 |      79176 | {"activation": "gelu", "batch_norm": false, "dropout": 0.2, "units": [512, 64, 128, 128], "learning_rate": 0.000938161, "batch_size": 1024, "l2": 1e-05, "clipnorm": 1.0}                      |
| 1D-CNN  |         15 |     184520 | {"activation": "gelu", "batch_norm": true, "dropout": 0.5, "filters": [64, 256, 64], "kernel": 5, "dense": 256, "learning_rate": 0.000162549, "batch_size": 512, "l2": 1e-06, "clipnorm": 5.0} |
| LSTM    |         13 |     808520 | {"activation": "relu", "batch_norm": false, "dropout": 0.1, "layers": 2, "units": 256, "dense": 64, "learning_rate": 0.00207002, "batch_size": 512, "l2": 1e-06, "clipnorm": 2.0}              |
| GRU     |          2 |     216008 | {"activation": "elu", "batch_norm": true, "dropout": 0.1, "layers": 1, "units": 256, "dense": 64, "learning_rate": 0.00313014, "batch_size": 512, "l2": 1e-06, "clipnorm": 5.0}                |

## Arama verisinin sınıf sayıları

| class       |   train |    val |
|:------------|--------:|-------:|
| Benign      |  147192 | 157706 |
| DDoS        |   70000 |  75000 |
| DoS         |   70000 |  75000 |
| Mirai       |   70000 |  75000 |
| Recon       |   92557 |  99168 |
| Spoofing    |   65231 |  69890 |
| Web-Based   |    3332 |   3570 |
| Brute Force |    1753 |   1878 |

Bu skorlar seçim için kullanılan validation skorlarıdır; test başarımı değildir.
