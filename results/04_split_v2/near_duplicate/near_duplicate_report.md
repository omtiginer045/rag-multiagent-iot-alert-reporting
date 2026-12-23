# Near-duplicate raporu (Aşama 04)

- Run ID: `neardup_20261223T150340Z` | Git commit: `8567c51a84ab792b6e86c4a826cc07fb16358971` | Commit edilmemiş değişiklik: yok
- Audit: `audit_20261223T145217Z` | Split: `split_20261223T150055Z` | Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67`
- Yöntem: [6, 4, 3, 2] anlamlı basamağa yuvarlama + çift hash | Ana seviye: 3 basamak
- Satır: 3,714,752 | Benzersiz vektör: 3,333,581 | Feature: 39
- İç kontroller: yuvarlamasız kesişim 0; CSV hash'leri Aşama 03 ile satır satır aynı
- Etiketler okunmadı; split değiştirilmedi
- Süre: 105.5 s

## Karşı sette yuvarlanmış eşi bulunan satır ve vektörler

| level        | primary   | query   | reference   |   n_rows |   n_rows_matched |   pct_rows |   n_vectors |   n_vectors_matched |   pct_vectors |
|:-------------|:----------|:--------|:------------|---------:|-----------------:|-----------:|------------:|--------------------:|--------------:|
| yuvarlamasız | False     | val     | train       |   557212 |                0 |     0      |      500023 |                   0 |        0      |
| yuvarlamasız | False     | test    | train       |   557214 |                0 |     0      |      500027 |                   0 |        0      |
| yuvarlamasız | False     | test    | val         |   557214 |                0 |     0      |      500027 |                   0 |        0      |
| 6 basamak    | False     | val     | train       |   557212 |              643 |     0.1154 |      500023 |                 602 |        0.1204 |
| 6 basamak    | False     | test    | train       |   557214 |              689 |     0.1237 |      500027 |                 653 |        0.1306 |
| 6 basamak    | False     | test    | val         |   557214 |              142 |     0.0255 |      500027 |                 139 |        0.0278 |
| 4 basamak    | False     | val     | train       |   557212 |            53830 |     9.6606 |      500023 |               27020 |        5.4038 |
| 4 basamak    | False     | test    | train       |   557214 |            54188 |     9.7248 |      500027 |               26999 |        5.3995 |
| 4 basamak    | False     | test    | val         |   557214 |            14793 |     2.6548 |      500027 |                7637 |        1.5273 |
| 3 basamak    | True      | val     | train       |   557212 |           138121 |    24.7879 |      500023 |               87908 |       17.5808 |
| 3 basamak    | True      | test    | train       |   557214 |           138074 |    24.7793 |      500027 |               87829 |       17.5649 |
| 3 basamak    | True      | test    | val         |   557214 |           109913 |    19.7255 |      500027 |               64393 |       12.8779 |
| 2 basamak    | False     | val     | train       |   557212 |           204433 |    36.6885 |      500023 |              148669 |       29.7324 |
| 2 basamak    | False     | test    | train       |   557214 |           204806 |    36.7554 |      500027 |              148554 |       29.7092 |
| 2 basamak    | False     | test    | val         |   557214 |           170750 |    30.6435 |      500027 |              117950 |       23.5887 |

query: eşi aranan set. reference: eşin arandığı set. pct_rows satırları, pct_vectors yuvarlama öncesi benzersiz vektörleri sayar.

## Seviye başına kalan benzersiz vektör

| level        |   n_unique_vectors |   pct_of_original |
|:-------------|-------------------:|------------------:|
| yuvarlamasız |            3333581 |          100      |
| 6 basamak    |            3330530 |           99.9085 |
| 4 basamak    |            3201161 |           96.0277 |
| 3 basamak    |            2815158 |           84.4485 |
| 2 basamak    |            2425119 |           72.7482 |

## Sınırlılık

Birbirine çok yakın iki değer yuvarlama sınırının iki yanına düşebilir; bu eşleşmeler sayılmaz. Anlamlı basamak göreli bir ölçüdür; sıfıra yakın değerlerde modelin ölçeklenmiş girdide gördüğü benzerlikten katıdır. Yüksek oran session sızıntısını kanıtlamaz, düşük oran dışlamaz.
