# Final eğitim raporu (Aşama 08)

- Run ID: `final_20261225T004729Z` | Git commit: `88c63d0207a1b8b5d03cc17072c1e471df855bc2` | Commit edilmemiş değişiklik: yok
- Ön işleme: `preprocess_20261223T150846Z` | Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67` | Arama: `search_20261223T161434Z`
- Seed'ler: [11, 22, 33, 44, 55] | En çok 100 epoch, patience 12
- Cihaz: NVIDIA GeForce RTX 3050 Laptop GPU | PyTorch 2.16.0+cu132 | Oturum sayısı: 2
- Veri: train 2,600,326, validation 557,212 satır; test okunmadı
- Toplam eğitim süresi: 29.61 saat | Başarısız girişim: 0

## Model aileleri (validation)

| model   |   n_params |   n_seeds |   mean_val_macro_f1 |   sd_val_macro_f1 |      min |      max |
|:--------|-----------:|----------:|--------------------:|------------------:|---------:|---------:|
| GRU     |     216008 |         5 |            0.730463 |          0.003954 | 0.723566 | 0.733048 |
| LSTM    |     808520 |         5 |            0.729141 |          0.002227 | 0.726437 | 0.731711 |
| DNN     |      79176 |         5 |            0.721394 |          0.001655 | 0.718992 | 0.723534 |
| 1D-CNN  |     184520 |         5 |            0.704875 |          0.002133 | 0.701265 | 0.706617 |

Seçilen aile: **GRU**. Kural: beş validation Macro-F1'in ortalaması; eşitlikte az parametre, sonra alfabetik ad.

Ajan checkpoint'i: `artifacts/checkpoints/GRU_seed11.pt` (seed 11, validation Macro-F1 0.732456). Kural: seçilen ailenin medyan seed'i.

SHA-256: `7de65e08a02bcd31da05f593603e869f6df2d3206fac92e60ec83501ba009369`

## Eğitimler

| model   |   seed |   best_epoch |   epochs_run | stopped_by   |   val_macro_f1 |   val_loss |   val_accuracy |   train_macro_f1 |   train_loss |   resumes |
|:--------|-------:|-------------:|-------------:|:-------------|---------------:|-----------:|---------------:|-----------------:|-------------:|----------:|
| DNN     |     11 |           46 |           58 | patience     |       0.721511 |   0.379071 |       0.843535 |         0.723347 |     0.374659 |         0 |
| DNN     |     22 |           42 |           54 | patience     |       0.720926 |   0.383458 |       0.841753 |         0.723837 |     0.379176 |         0 |
| DNN     |     33 |           45 |           57 | patience     |       0.722006 |   0.383603 |       0.841719 |         0.724357 |     0.378834 |         0 |
| DNN     |     44 |           33 |           45 | patience     |       0.718992 |   0.383015 |       0.841525 |         0.720862 |     0.379446 |         0 |
| DNN     |     55 |           58 |           70 | patience     |       0.723534 |   0.38002  |       0.842611 |         0.726272 |     0.375432 |         0 |
| 1D-CNN  |     11 |           84 |           96 | patience     |       0.704754 |   0.392773 |       0.837602 |         0.706258 |     0.387821 |         0 |
| 1D-CNN  |     22 |           94 |          100 | max_epochs   |       0.706137 |   0.393168 |       0.838295 |         0.708128 |     0.387767 |         0 |
| 1D-CNN  |     33 |           90 |          100 | max_epochs   |       0.7056   |   0.390895 |       0.838453 |         0.708186 |     0.385685 |         1 |
| 1D-CNN  |     44 |           88 |          100 | patience     |       0.706617 |   0.393183 |       0.836883 |         0.707989 |     0.387945 |         0 |
| 1D-CNN  |     55 |           75 |           87 | patience     |       0.701265 |   0.394918 |       0.835788 |         0.703398 |     0.390067 |         0 |
| LSTM    |     11 |           55 |           67 | patience     |       0.731711 |   0.36893  |       0.84755  |         0.744516 |     0.351813 |         0 |
| LSTM    |     22 |           45 |           57 | patience     |       0.729388 |   0.370137 |       0.8468   |         0.739192 |     0.355523 |         0 |
| LSTM    |     33 |           51 |           63 | patience     |       0.730795 |   0.368331 |       0.84755  |         0.741832 |     0.354374 |         0 |
| LSTM    |     44 |           62 |           74 | patience     |       0.727374 |   0.372728 |       0.846371 |         0.745824 |     0.352854 |         0 |
| LSTM    |     55 |           23 |           35 | patience     |       0.726437 |   0.373445 |       0.845858 |         0.733733 |     0.363673 |         0 |
| GRU     |     11 |           50 |           62 | patience     |       0.732456 |   0.368933 |       0.847647 |         0.736754 |     0.362188 |         0 |
| GRU     |     22 |           54 |           66 | patience     |       0.733048 |   0.369728 |       0.848183 |         0.738409 |     0.362911 |         0 |
| GRU     |     33 |           21 |           33 | patience     |       0.723566 |   0.373358 |       0.845965 |         0.726359 |     0.368415 |         0 |
| GRU     |     44 |           46 |           58 | patience     |       0.732523 |   0.367614 |       0.848042 |         0.735332 |     0.361601 |         0 |
| GRU     |     55 |           42 |           54 | patience     |       0.730722 |   0.366928 |       0.849294 |         0.733288 |     0.361173 |         0 |

resumes: eğitimin duraklatılıp kayıttan devam etme sayısı. Train ve validation metrikleri kaydedilen checkpoint'ten, inference modunda hesaplandı.

## Sınıf bazında validation F1 (seed ortalaması)

| class       |    DNN |   1D-CNN |   LSTM |    GRU |
|:------------|-------:|---------:|-------:|-------:|
| Benign      | 0.8467 |   0.8393 | 0.8533 | 0.855  |
| DDoS        | 0.7777 |   0.7785 | 0.7756 | 0.7772 |
| DoS         | 0.8183 |   0.8187 | 0.8205 | 0.82   |
| Mirai       | 0.9989 |   0.9988 | 0.9987 | 0.9988 |
| Recon       | 0.7672 |   0.7624 | 0.7742 | 0.7767 |
| Spoofing    | 0.8862 |   0.871  | 0.8975 | 0.8974 |
| Web-Based   | 0.2426 |   0.1851 | 0.2828 | 0.2803 |
| Brute Force | 0.4335 |   0.3851 | 0.4304 | 0.4384 |

Early stopping ve seçim validation ile yapıldığı için bu skorlar iyimserdir; test başarımı değildir.
