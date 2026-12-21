# Split raporu (Aşama 04)

- Run ID: `split_20261221T221344Z` | Git commit: `4d25a0fb80aabab9e689a40fa78b4fc66817ab81` | Commit edilmemiş değişiklik: yok
- Audit: `audit_20261221T211852Z` | Kaynak CSV SHA-256: `0306261f7a0626b6d22f2cc76b87f8c0f67930fd3deb361f9f492ff3d272ec10`
- Seed: 42 | Yöntem: stratified_group_holdout | Grup: feature_hash
- Split hash: `d4e919bae7db4870c0b72c41febbc40538dc977af040fd32fc90b003596f37ab`
- Satır: 45,019,234 | Dışlanan (boş etiket): 9 | Grup: 20,382,236
- Süre: 337.7 s

## Set özeti

| split   |   n_rows |   actual_pct |   target_pct |   n_groups |   largest_group |   n_conflict_rows |   conflict_pct |   n_non_finite_rows |
|:--------|---------:|-------------:|-------------:|-----------:|----------------:|------------------:|---------------:|--------------------:|
| train   | 31513461 |           70 |           70 |   14267593 |            1110 |           9292834 |        29.4885 |                 730 |
| val     |  6752887 |           15 |           15 |    3057320 |            1156 |           1991324 |        29.4885 |                 177 |
| test    |  6752886 |           15 |           15 |    3057323 |            1024 |           1991323 |        29.4885 |                  84 |

## Sınıf dağılımı

| split   | class       |   n_rows |   pct_of_class |   target_pct |   pct_within_split |   n_unique_vectors |   n_conflict_rows |   conflict_pct |   n_non_finite_rows |   deviation_pp |
|:--------|:------------|---------:|---------------:|-------------:|-------------------:|-------------------:|------------------:|---------------:|--------------------:|---------------:|
| train   | Benign      |   735961 |        70      |           70 |             2.3354 |             733167 |              1885 |         0.2561 |                  41 |         0      |
| train   | DDoS        | 22775338 |        70      |           70 |            72.2718 |            8485654 |           6711721 |        29.4692 |                 360 |         0      |
| train   | DoS         |  5422588 |        70      |           70 |            17.2072 |            2924950 |           2562046 |        47.2477 |                 159 |         0      |
| train   | Mirai       |  1765211 |        70      |           70 |             5.6015 |            1651517 |                 0 |         0      |                 143 |         0      |
| train   | Recon       |   462785 |        70      |           70 |             1.4685 |             457862 |              1730 |         0.3738 |                  10 |         0      |
| train   | Spoofing    |   326153 |        69.9994 |           70 |             1.035  |             304988 |             15308 |         4.6935 |                  17 |        -0.0006 |
| train   | Web-Based   |    16659 |        69.9987 |           70 |             0.0529 |              16591 |               131 |         0.7864 |                   0 |        -0.0013 |
| train   | Brute Force |     8766 |        70.0048 |           70 |             0.0278 |               8765 |                13 |         0.1483 |                   0 |         0.0048 |
| val     | Benign      |   157706 |        15      |           15 |             2.3354 |             157101 |               404 |         0.2562 |                   9 |         0      |
| val     | DDoS        |  4880429 |        15      |           15 |            72.2717 |            1818349 |           1438225 |        29.4692 |                 110 |         0      |
| val     | DoS         |  1161983 |        15      |           15 |            17.2072 |             626770 |            549010 |        47.2477 |                  34 |         0      |
| val     | Mirai       |   378260 |        15      |           15 |             5.6015 |             353895 |                 0 |         0      |                  17 |         0      |
| val     | Recon       |    99168 |        15      |           15 |             1.4685 |              98107 |               371 |         0.3741 |                   1 |         0      |
| val     | Spoofing    |    69893 |        15.0005 |           15 |             1.035  |              65350 |              3283 |         4.6972 |                   6 |         0.0005 |
| val     | Web-Based   |     3570 |        15.0006 |           15 |             0.0529 |               3555 |                28 |         0.7843 |                   0 |         0.0006 |
| val     | Brute Force |     1878 |        14.9976 |           15 |             0.0278 |               1877 |                 3 |         0.1597 |                   0 |        -0.0024 |
| test    | Benign      |   157706 |        15      |           15 |             2.3354 |             157099 |               404 |         0.2562 |                  10 |         0      |
| test    | DDoS        |  4880430 |        15      |           15 |            72.2718 |            1818349 |           1438226 |        29.4692 |                  30 |         0      |
| test    | DoS         |  1161983 |        15      |           15 |            17.2072 |             626770 |            549010 |        47.2477 |                  21 |         0      |
| test    | Mirai       |   378260 |        15      |           15 |             5.6015 |             353896 |                 0 |         0      |                  20 |         0      |
| test    | Recon       |    99168 |        15      |           15 |             1.4685 |              98106 |               371 |         0.3741 |                   2 |         0      |
| test    | Spoofing    |    69891 |        15.0001 |           15 |             1.035  |              65347 |              3281 |         4.6945 |                   0 |         0.0001 |
| test    | Web-Based   |     3570 |        15.0006 |           15 |             0.0529 |               3555 |                28 |         0.7843 |                   1 |         0.0006 |
| test    | Brute Force |     1878 |        14.9976 |           15 |             0.0278 |               1878 |                 3 |         0.1597 |                   0 |        -0.0024 |

Hedeften 0.1 yüzde puandan fazla sapan hücre: 0

## Kesişim kontrolleri

| pair       |   row_id_overlap |   feature_hash_overlap |   group_overlap |
|:-----------|-----------------:|-----------------------:|----------------:|
| train-val  |                0 |                      0 |               0 |
| train-test |                0 |                      0 |               0 |
| val-test   |                0 |                      0 |               0 |

## En büyük 20 grup

|   group_id |   n_rows | split   | classes                               |
|-----------:|---------:|:--------|:--------------------------------------|
|   19938152 |     1156 | val     | Benign + Recon + Spoofing + Web-Based |
|     706608 |     1110 | train   | Benign + Recon + Spoofing + Web-Based |
|   18536214 |     1044 | train   | DDoS                                  |
|   13555863 |     1030 | val     | DDoS                                  |
|    4260297 |     1024 | test    | DDoS                                  |
|   14468679 |     1023 | train   | DDoS                                  |
|    1595509 |     1007 | train   | DDoS                                  |
|   19150565 |     1006 | train   | DDoS                                  |
|     364128 |     1001 | train   | DDoS                                  |
|   18122575 |     1001 | test    | DDoS                                  |
|   20118747 |      999 | val     | DDoS                                  |
|   17895709 |      998 | train   | DDoS                                  |
|   16178597 |      997 | train   | DDoS                                  |
|    1689816 |      996 | test    | DDoS                                  |
|   16807950 |      996 | train   | DDoS                                  |
|   17856280 |      996 | train   | DDoS                                  |
|   20293569 |      996 | train   | DDoS                                  |
|     129577 |      993 | train   | DDoS                                  |
|    4364779 |      993 | val     | DDoS                                  |
|   18256699 |      993 | train   | DDoS                                  |

## Sınırlılık

Bu split yalnız birebir aynı feature vektörlerinin setler arasında paylaşılmasını önler. CSV'de kaynak bilgisi olmadığı için session, cihaz ve zaman sızıntısı dışlanamaz; near-duplicate denetimi yapılmadı.
