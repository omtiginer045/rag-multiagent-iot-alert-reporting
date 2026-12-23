# Model denemesi raporu (Aşama 06)

- Run ID: `smoke_20261223T152718Z` | Git commit: `fbf39e39608a1741a5d4943355c02df972f79c89` | Commit edilmemiş değişiklik: yok
- Ön işleme: `preprocess_20261223T150846Z` | Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67` | Seed: 123
- Cihaz: NVIDIA GeForce RTX 3050 Laptop GPU | PyTorch 2.16.0+cu132
- Pilot: train 100,000, validation 20,000 satır; test okunmadı
- En büyük mutlak girdi: pilot 207.61, uç satırlar 918.99
- Süre: 99.9 s

Bütün kontroller geçti: şekiller, olasılık toplamı, softmax-loss uyumu, sonlu loss ve gradyan, checkpoint eşitliği, uç değerli satırlar.

## Modeller (bir epoch, pilot veri)

| model   |   n_parameters | input_shape   |   val_loss_before |   train_loss_epoch1 |   val_loss_after |   pilot_val_macro_f1 |   max_grad_norm |   extreme_loss |   extreme_grad_norm |   checkpoint_max_prob_diff |   elapsed_s |
|:--------|---------------:|:--------------|------------------:|--------------------:|-----------------:|---------------------:|----------------:|---------------:|--------------------:|---------------------------:|------------:|
| DNN     |          13896 | ['N', 39]     |            2.0692 |              0.7416 |           0.5634 |               0.616  |            0.87 |         2.6664 |               15.19 |                          0 |         5.7 |
| 1D-CNN  |          17288 | ['N', 39, 1]  |            2.1192 |              1.4169 |           1.0025 |               0.3963 |            1.39 |         7.6804 |              103.68 |                          0 |         3.5 |
| LSTM    |          21832 | ['N', 39, 1]  |            2.0588 |              1.1465 |           0.7281 |               0.5103 |           36.61 |         1.078  |                5.55 |                          0 |         3.2 |
| GRU     |          17544 | ['N', 39, 1]  |            2.1061 |              1.0883 |           0.7661 |               0.4728 |            1.38 |         1.2569 |                5.55 |                          0 |         3   |

**Pilot Macro-F1 bir sonuç değildir:** ayarlar elle seçildi, veri küçük, eğitim tek epoch. Modeller bu tabloya göre karşılaştırılmaz.

## Majority baseline (bütün validation)

Her satıra `Benign` verilirse: accuracy 0.283027, Macro-F1 0.055148 (557,212 satır).

## Pilot sınıf sayıları

| class       |   train |   val |
|:------------|--------:|------:|
| Benign      |   28302 |  5661 |
| DDoS        |   13460 |  2692 |
| DoS         |   13460 |  2692 |
| Mirai       |   13460 |  2692 |
| Recon       |   17797 |  3559 |
| Spoofing    |   12543 |  2509 |
| Web-Based   |     641 |   128 |
| Brute Force |     337 |    67 |

## Donanım ölçümü

| model   | config   |   batch_size |   n_parameters |   peak_gpu_mb |   train_rows_per_s |   est_epoch_min |   est_epochs_in_timeout | status   |
|:--------|:---------|-------------:|---------------:|--------------:|-------------------:|----------------:|------------------------:|:---------|
| DNN     | template |           64 |          13896 |            36 |              12804 |            3.39 |                    70.9 | ok       |
| DNN     | template |          128 |          13896 |            36 |              21824 |            1.99 |                   120.7 | ok       |
| DNN     | template |          256 |          13896 |            36 |              47406 |            0.92 |                   261.9 | ok       |
| DNN     | template |          512 |          13896 |            36 |              96236 |            0.45 |                   530.2 | ok       |
| DNN     | template |         1024 |          13896 |            36 |             191278 |            0.23 |                  1048.7 | ok       |
| DNN     | largest  |           64 |         816648 |            50 |               5173 |            8.39 |                    28.6 | ok       |
| DNN     | largest  |          128 |         816648 |            50 |              13031 |            3.34 |                    71.9 | ok       |
| DNN     | largest  |          256 |         816648 |            50 |              25723 |            1.69 |                   141.6 | ok       |
| DNN     | largest  |          512 |         816648 |            56 |              51328 |            0.85 |                   280.9 | ok       |
| DNN     | largest  |         1024 |         816648 |            90 |             108163 |            0.41 |                   584.3 | ok       |
| 1D-CNN  | template |           64 |          17288 |            38 |               7877 |            5.52 |                    43.5 | ok       |
| 1D-CNN  | template |          128 |          17288 |            56 |              17535 |            2.49 |                    96.5 | ok       |
| 1D-CNN  | template |          256 |          17288 |            56 |              42159 |            1.04 |                   229.8 | ok       |
| 1D-CNN  | template |          512 |          17288 |            56 |              73029 |            0.61 |                   393.4 | ok       |
| 1D-CNN  | template |         1024 |          17288 |            76 |             154296 |            0.3  |                   806.9 | ok       |
| 1D-CNN  | largest  |           64 |         989960 |            76 |               7608 |            5.85 |                    41   | ok       |
| 1D-CNN  | largest  |          128 |         989960 |            96 |              11110 |            4.05 |                    59.2 | ok       |
| 1D-CNN  | largest  |          256 |         989960 |           140 |              16073 |            2.85 |                    84.3 | ok       |
| 1D-CNN  | largest  |          512 |         989960 |           284 |              17588 |            2.62 |                    91.7 | ok       |
| 1D-CNN  | largest  |         1024 |         989960 |           472 |              18738 |            2.47 |                    97.4 | ok       |
| LSTM    | template |           64 |          21832 |            68 |              14585 |            2.99 |                    80.3 | ok       |
| LSTM    | template |          128 |          21832 |            76 |              31884 |            1.38 |                   174.3 | ok       |
| LSTM    | template |          256 |          21832 |            78 |              71001 |            0.63 |                   382.1 | ok       |
| LSTM    | template |          512 |          21832 |            84 |             127050 |            0.36 |                   668.7 | ok       |
| LSTM    | template |         1024 |          21832 |           194 |             164670 |            0.28 |                   854.2 | ok       |
| LSTM    | largest  |           64 |        1386248 |           132 |               6960 |            6.47 |                    37.1 | ok       |
| LSTM    | largest  |          128 |        1386248 |           156 |               8782 |            5.18 |                    46.3 | ok       |
| LSTM    | largest  |          256 |        1386248 |           330 |              11860 |            3.9  |                    61.5 | ok       |
| LSTM    | largest  |          512 |        1386248 |           626 |              12055 |            3.84 |                    62.5 | ok       |
| LSTM    | largest  |         1024 |        1386248 |          1206 |              12353 |            3.75 |                    63.9 | ok       |
| GRU     | template |           64 |          17544 |            68 |               6979 |            6.23 |                    38.5 | ok       |
| GRU     | template |          128 |          17544 |            76 |              18133 |            2.41 |                    99.6 | ok       |
| GRU     | template |          256 |          17544 |            76 |              35837 |            1.23 |                   195.4 | ok       |
| GRU     | template |          512 |          17544 |           116 |              71556 |            0.62 |                   384.3 | ok       |
| GRU     | template |         1024 |          17544 |           184 |             134769 |            0.34 |                   704.9 | ok       |
| GRU     | largest  |           64 |        1056776 |           136 |               2400 |           18.25 |                    13.2 | ok       |
| GRU     | largest  |          128 |        1056776 |           194 |               5133 |            8.63 |                    27.8 | ok       |
| GRU     | largest  |          256 |        1056776 |           328 |               9773 |            4.62 |                    51.9 | ok       |
| GRU     | largest  |          512 |        1056776 |           630 |              14424 |            3.19 |                    75.2 | ok       |
| GRU     | largest  |         1024 |        1056776 |          1212 |              14610 |            3.15 |                    76.1 | ok       |

est_epoch_min: 2,600,326 train ve 557,212 validation satırı için hızdan hesaplanan bir epoch süresi (dakika). est_epochs_in_timeout: 4 saatlik deneme sınırına sığan epoch sayısı. Kısa ölçümden tahmindir; uzun eğitimde ısınma ve veri okuma süreyi artırabilir.
