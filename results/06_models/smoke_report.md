# Model denemesi raporu (Aşama 06)

- Run ID: `smoke_20261223T123108Z` | Git commit: `6d73bee1b7e6218a5ea90ec8abf1a75392753973` | Commit edilmemiş değişiklik: yok
- Ön işleme: `preprocess_20261223T001444Z` | Split hash: `d4e919bae7db4870c0b72c41febbc40538dc977af040fd32fc90b003596f37ab` | Seed: 123
- Cihaz: NVIDIA GeForce RTX 3050 Laptop GPU | PyTorch 2.16.0+cu132
- Pilot: train 100,000, validation 20,000 satır; test okunmadı
- En büyük mutlak girdi: pilot 200.98, uç satırlar 3639.62
- Süre: 142.4 s

Bütün kontroller geçti: şekiller, olasılık toplamı, softmax-loss uyumu, sonlu loss ve gradyan, checkpoint eşitliği, uç değerli satırlar.

## Modeller (bir epoch, pilot veri)

| model   |   n_parameters | input_shape   |   val_loss_before |   train_loss_epoch1 |   val_loss_after |   pilot_val_macro_f1 |   max_grad_norm |   extreme_loss |   extreme_grad_norm |   checkpoint_max_prob_diff |   elapsed_s |
|:--------|---------------:|:--------------|------------------:|--------------------:|-----------------:|---------------------:|----------------:|---------------:|--------------------:|---------------------------:|------------:|
| DNN     |          13896 | ['N', 39]     |            2.1693 |              0.5022 |           0.3532 |               0.5071 |            1.57 |        13.3777 |              264.5  |                          0 |         6.4 |
| 1D-CNN  |          17288 | ['N', 39, 1]  |            2.1561 |              0.7533 |           0.5292 |               0.2732 |            1.47 |        17.6134 |              318.26 |                          0 |         3.1 |
| LSTM    |          21832 | ['N', 39, 1]  |            2.0495 |              0.7224 |           0.4055 |               0.4124 |           11.76 |         1.5059 |                5.89 |                          0 |         3.1 |
| GRU     |          17544 | ['N', 39, 1]  |            2.1175 |              0.6648 |           0.4067 |               0.3756 |            2.77 |         1.3425 |                4.02 |                          0 |         3   |

**Pilot Macro-F1 bir sonuç değildir:** ayarlar elle seçildi, veri küçük, eğitim tek epoch. Modeller bu tabloya göre karşılaştırılmaz.

## Majority baseline (bütün validation)

Her satıra `DDoS` verilirse: accuracy 0.722717, Macro-F1 0.10488 (6,752,887 satır).

## Pilot sınıf sayıları

| class       |   train |   val |
|:------------|--------:|------:|
| Benign      |    2335 |   467 |
| DDoS        |   72272 | 14454 |
| DoS         |   17207 |  3441 |
| Mirai       |    5601 |  1120 |
| Recon       |    1469 |   294 |
| Spoofing    |    1035 |   207 |
| Web-Based   |      53 |    11 |
| Brute Force |      28 |     6 |

## Donanım ölçümü

| model   | config   |   batch_size |   n_parameters |   peak_gpu_mb |   train_rows_per_s |   est_epoch_min |   est_epochs_in_timeout | status   |
|:--------|:---------|-------------:|---------------:|--------------:|-------------------:|----------------:|------------------------:|:---------|
| DNN     | template |           64 |          13896 |            36 |              11096 |           47.36 |                     5.1 | ok       |
| DNN     | template |          128 |          13896 |            36 |              24036 |           21.88 |                    11   | ok       |
| DNN     | template |          256 |          13896 |            36 |              49636 |           10.61 |                    22.6 | ok       |
| DNN     | template |          512 |          13896 |            36 |             102384 |            5.16 |                    46.5 | ok       |
| DNN     | template |         1024 |          13896 |            36 |             198809 |            2.67 |                    90   | ok       |
| DNN     | largest  |           64 |         816648 |            50 |               4888 |          107.58 |                     2.2 | ok       |
| DNN     | largest  |          128 |         816648 |            50 |              13292 |           39.64 |                     6.1 | ok       |
| DNN     | largest  |          256 |         816648 |            50 |              25032 |           21.11 |                    11.4 | ok       |
| DNN     | largest  |          512 |         816648 |            56 |              50633 |           10.5  |                    22.8 | ok       |
| DNN     | largest  |         1024 |         816648 |            90 |              84401 |            6.35 |                    37.8 | ok       |
| 1D-CNN  | template |           64 |          17288 |            38 |               8698 |           60.6  |                     4   | ok       |
| 1D-CNN  | template |          128 |          17288 |            56 |              17083 |           30.96 |                     7.8 | ok       |
| 1D-CNN  | template |          256 |          17288 |            56 |              42217 |           12.65 |                    19   | ok       |
| 1D-CNN  | template |          512 |          17288 |            56 |             150802 |            3.7  |                    64.9 | ok       |
| 1D-CNN  | template |         1024 |          17288 |            76 |             253327 |            2.29 |                   105   | ok       |
| 1D-CNN  | largest  |           64 |         989960 |            76 |              11868 |           46.09 |                     5.2 | ok       |
| 1D-CNN  | largest  |          128 |         989960 |            96 |              15596 |           35.52 |                     6.8 | ok       |
| 1D-CNN  | largest  |          256 |         989960 |           140 |              17708 |           31.5  |                     7.6 | ok       |
| 1D-CNN  | largest  |          512 |         989960 |           284 |              18402 |           30.38 |                     7.9 | ok       |
| 1D-CNN  | largest  |         1024 |         989960 |           472 |              18992 |           29.49 |                     8.1 | ok       |
| LSTM    | template |           64 |          21832 |            68 |              11096 |           47.55 |                     5   | ok       |
| LSTM    | template |          128 |          21832 |            76 |              34388 |           15.49 |                    15.5 | ok       |
| LSTM    | template |          256 |          21832 |            78 |              66547 |            8.11 |                    29.6 | ok       |
| LSTM    | template |          512 |          21832 |            84 |             112174 |            4.9  |                    49   | ok       |
| LSTM    | template |         1024 |          21832 |           194 |             159393 |            3.51 |                    68.4 | ok       |
| LSTM    | largest  |           64 |        1386248 |           132 |               2749 |          193.99 |                     1.2 | ok       |
| LSTM    | largest  |          128 |        1386248 |           156 |               5280 |          102.44 |                     2.3 | ok       |
| LSTM    | largest  |          256 |        1386248 |           330 |              10009 |           55.44 |                     4.3 | ok       |
| LSTM    | largest  |          512 |        1386248 |           626 |              11861 |           47.25 |                     5.1 | ok       |
| LSTM    | largest  |         1024 |        1386248 |          1206 |              12499 |           44.98 |                     5.3 | ok       |
| GRU     | template |           64 |          17544 |            68 |              23667 |           22.41 |                    10.7 | ok       |
| GRU     | template |          128 |          17544 |            76 |              27830 |           19.09 |                    12.6 | ok       |
| GRU     | template |          256 |          17544 |            76 |              76635 |            7.07 |                    33.9 | ok       |
| GRU     | template |          512 |          17544 |           116 |             136847 |            4.06 |                    59.1 | ok       |
| GRU     | template |         1024 |          17544 |           184 |             171477 |            3.28 |                    73.1 | ok       |
| GRU     | largest  |           64 |        1056776 |           136 |               7320 |           74.02 |                     3.2 | ok       |
| GRU     | largest  |          128 |        1056776 |           194 |              10562 |           52    |                     4.6 | ok       |
| GRU     | largest  |          256 |        1056776 |           328 |              13579 |           40.95 |                     5.9 | ok       |
| GRU     | largest  |          512 |        1056776 |           630 |              14664 |           38.09 |                     6.3 | ok       |
| GRU     | largest  |         1024 |        1056776 |          1212 |              14637 |           38.15 |                     6.3 | ok       |

est_epoch_min: 31,513,461 train ve 6,752,887 validation satırı için hızdan hesaplanan bir epoch süresi (dakika). est_epochs_in_timeout: 4 saatlik deneme sınırına sığan epoch sayısı. Kısa ölçümden tahmindir; uzun eğitimde ısınma ve veri okuma süreyi artırabilir.
