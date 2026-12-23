# Split raporu (Aşama 04)

- Run ID: `split_20261223T150055Z` | Git commit: `8567c51a84ab792b6e86c4a826cc07fb16358971` | Commit edilmemiş değişiklik: yok
- Audit: `audit_20261223T145217Z` | Kaynak CSV SHA-256: `ba479b6b15d5072785310839edf5ecab0a5645b52fdd66595a68557e4288717d`
- Seed: 42 | Yöntem: stratified_group_holdout | Grup: feature_hash
- Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67`
- Satır: 3,714,752 | Dışlanan (boş etiket): 9 | Grup: 3,333,581
- Süre: 15.0 s

## Set özeti

| split   |   n_rows |   actual_pct |   target_pct |   n_groups |   largest_group |   n_conflict_rows |   conflict_pct |   n_non_finite_rows |
|:--------|---------:|-------------:|-------------:|-----------:|----------------:|------------------:|---------------:|--------------------:|
| train   |  2600326 |           70 |           70 |    2333531 |            1110 |            183552 |         7.0588 |                 111 |
| val     |   557212 |           15 |           15 |     500023 |            1156 |             39333 |         7.0589 |                  27 |
| test    |   557214 |           15 |           15 |     500027 |             810 |             39335 |         7.0592 |                  19 |

## Sınıf dağılımı

| split   | class       |   n_rows |   pct_of_class |   target_pct |   pct_within_split |   n_unique_vectors |   n_conflict_rows |   conflict_pct |   n_non_finite_rows |   deviation_pp |
|:--------|:------------|---------:|---------------:|-------------:|-------------------:|-------------------:|------------------:|---------------:|--------------------:|---------------:|
| train   | Benign      |   735960 |        69.9999 |           70 |            28.3026 |             733166 |              1884 |         0.256  |                  42 |        -0.0001 |
| train   | DDoS        |   350000 |        70      |           70 |            13.4599 |             246009 |             65144 |        18.6126 |                   5 |         0      |
| train   | DoS         |   350001 |        70.0002 |           70 |            13.4599 |             250199 |             99340 |        28.3828 |                  12 |         0.0002 |
| train   | Mirai       |   350000 |        70      |           70 |            13.4599 |             342797 |                 0 |         0      |                  28 |         0      |
| train   | Recon       |   462785 |        70      |           70 |            17.7972 |             457871 |              1730 |         0.3738 |                   6 |         0      |
| train   | Spoofing    |   326155 |        69.9998 |           70 |            12.5429 |             304986 |             15310 |         4.6941 |                  18 |        -0.0002 |
| train   | Web-Based   |    16659 |        69.9987 |           70 |             0.6407 |              16593 |               131 |         0.7864 |                   0 |        -0.0013 |
| train   | Brute Force |     8766 |        70.0048 |           70 |             0.3371 |               8765 |                13 |         0.1483 |                   0 |         0.0048 |
| val     | Benign      |   157706 |        15      |           15 |            28.3027 |             157100 |               404 |         0.2562 |                  10 |         0      |
| val     | DDoS        |    75000 |        15      |           15 |            13.4599 |              52714 |             13960 |        18.6133 |                   1 |         0      |
| val     | DoS         |    75000 |        15      |           15 |            13.4599 |              53611 |             21287 |        28.3827 |                   1 |         0      |
| val     | Mirai       |    75000 |        15      |           15 |            13.4599 |              73455 |                 0 |         0      |                   6 |         0      |
| val     | Recon       |    99168 |        15      |           15 |            17.7972 |              98106 |               371 |         0.3741 |                   5 |         0      |
| val     | Spoofing    |    69890 |        14.9999 |           15 |            12.5428 |              65347 |              3280 |         4.6931 |                   4 |        -0.0001 |
| val     | Web-Based   |     3570 |        15.0006 |           15 |             0.6407 |               3554 |                28 |         0.7843 |                   0 |         0.0006 |
| val     | Brute Force |     1878 |        14.9976 |           15 |             0.337  |               1877 |                 3 |         0.1597 |                   0 |        -0.0024 |
| test    | Benign      |   157707 |        15.0001 |           15 |            28.3028 |             157101 |               405 |         0.2568 |                   8 |         0.0001 |
| test    | DDoS        |    75000 |        15      |           15 |            13.4598 |              52713 |             13960 |        18.6133 |                   0 |         0      |
| test    | DoS         |    74999 |        14.9998 |           15 |            13.4596 |              53611 |             21286 |        28.3817 |                   1 |        -0.0002 |
| test    | Mirai       |    75000 |        15      |           15 |            13.4598 |              73455 |                 0 |         0      |                   6 |         0      |
| test    | Recon       |    99168 |        15      |           15 |            17.7971 |              98098 |               371 |         0.3741 |                   2 |         0      |
| test    | Spoofing    |    69892 |        15.0003 |           15 |            12.5431 |              65352 |              3282 |         4.6958 |                   1 |         0.0003 |
| test    | Web-Based   |     3570 |        15.0006 |           15 |             0.6407 |               3554 |                28 |         0.7843 |                   1 |         0.0006 |
| test    | Brute Force |     1878 |        14.9976 |           15 |             0.337  |               1878 |                 3 |         0.1597 |                   0 |        -0.0024 |

Hedeften 0.1 yüzde puandan fazla sapan hücre: 0

## Kesişim kontrolleri

| pair       |   row_id_overlap |   feature_hash_overlap |   group_overlap |
|:-----------|-----------------:|-----------------------:|----------------:|
| train-val  |                0 |                      0 |               0 |
| train-test |                0 |                      0 |               0 |
| val-test   |                0 |                      0 |               0 |

## En büyük 20 grup

|   group_id |   n_rows | split   | classes                                             |
|-----------:|---------:|:--------|:----------------------------------------------------|
|    3260763 |     1156 | val     | Benign + Recon + Spoofing + Web-Based               |
|     115670 |     1110 | train   | Benign + Recon + Spoofing + Web-Based               |
|    2645248 |      810 | test    | Benign + Recon + Spoofing + Web-Based + Brute Force |
|      99449 |      795 | train   | Benign + Recon + Spoofing + Web-Based + Brute Force |
|    1013977 |      508 | train   | Benign + Recon + Spoofing + Web-Based + Brute Force |
|    2237199 |      504 | train   | Benign + Recon + Spoofing + Web-Based + Brute Force |
|    1466635 |      454 | train   | Benign + Recon + Spoofing + Web-Based               |
|    3025310 |      450 | train   | Benign + Recon + Spoofing + Web-Based               |
|     292953 |      336 | test    | Benign + Recon + Spoofing                           |
|     292640 |      300 | train   | Benign + Recon + Spoofing                           |
|     719088 |      298 | train   | Benign + Recon + Spoofing                           |
|     773118 |      297 | train   | Benign + Recon + Spoofing + Web-Based + Brute Force |
|    1073635 |      289 | train   | Benign + Recon + Spoofing + Web-Based               |
|    1690600 |      286 | train   | Benign + Spoofing                                   |
|     485374 |      277 | test    | Benign + Spoofing                                   |
|     386434 |      275 | train   | Benign + Recon + Spoofing                           |
|    1527321 |      273 | train   | Benign + Spoofing                                   |
|    1674672 |      269 | val     | Benign + Recon + Spoofing                           |
|    2905528 |      262 | train   | Benign + Recon + Spoofing + Web-Based               |
|    2164315 |      253 | train   | Benign + Recon + Spoofing                           |

## Sınırlılık

Bu split yalnız birebir aynı feature vektörlerinin setler arasında paylaşılmasını önler. CSV'de kaynak bilgisi olmadığı için session, cihaz ve zaman sızıntısı dışlanamaz; near-duplicate denetimi yapılmadı.
