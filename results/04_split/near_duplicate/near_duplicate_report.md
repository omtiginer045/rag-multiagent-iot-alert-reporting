# Near-duplicate raporu (Aşama 04)

- Run ID: `neardup_20261221T235655Z` | Git commit: `ab678cb7b6209e7b310878bfd2318653ddc110b1` | Commit edilmemiş değişiklik: yok
- Audit: `audit_20261221T211852Z` | Split: `split_20261221T221344Z` | Split hash: `d4e919bae7db4870c0b72c41febbc40538dc977af040fd32fc90b003596f37ab`
- Yöntem: [6, 4, 3, 2] anlamlı basamağa yuvarlama + çift hash | Ana seviye: 3 basamak
- Satır: 45,019,234 | Benzersiz vektör: 20,382,236 | Feature: 39
- İç kontroller: yuvarlamasız kesişim 0; CSV hash'leri Aşama 03 ile satır satır aynı
- Etiketler okunmadı; split değiştirilmedi
- Süre: 1,028.5 s

## Karşı sette yuvarlanmış eşi bulunan satır ve vektörler

| level        | primary   | query   | reference   |   n_rows |   n_rows_matched |   pct_rows |   n_vectors |   n_vectors_matched |   pct_vectors |
|:-------------|:----------|:--------|:------------|---------:|-----------------:|-----------:|------------:|--------------------:|--------------:|
| yuvarlamasız | False     | val     | train       |  6752887 |                0 |     0      |     3057320 |                   0 |        0      |
| yuvarlamasız | False     | test    | train       |  6752886 |                0 |     0      |     3057323 |                   0 |        0      |
| yuvarlamasız | False     | test    | val         |  6752886 |                0 |     0      |     3057323 |                   0 |        0      |
| 6 basamak    | False     | val     | train       |  6752887 |            81353 |     1.2047 |     3057320 |               73594 |        2.4071 |
| 6 basamak    | False     | test    | train       |  6752886 |            80650 |     1.1943 |     3057323 |               72880 |        2.3838 |
| 6 basamak    | False     | test    | val         |  6752886 |            31945 |     0.4731 |     3057323 |               26953 |        0.8816 |
| 4 basamak    | False     | val     | train       |  6752887 |          3095086 |    45.8335 |     3057320 |              572275 |       18.7182 |
| 4 basamak    | False     | test    | train       |  6752886 |          3071546 |    45.4849 |     3057323 |              572189 |       18.7154 |
| 4 basamak    | False     | test    | val         |  6752886 |          1151868 |    17.0574 |     3057323 |              226015 |        7.3926 |
| 3 basamak    | True      | val     | train       |  6752887 |          5121359 |    75.8395 |     3057320 |             1453772 |       47.5505 |
| 3 basamak    | True      | test    | train       |  6752886 |          5122709 |    75.8596 |     3057323 |             1453538 |       47.5428 |
| 3 basamak    | True      | test    | val         |  6752886 |          4638797 |    68.6935 |     3057323 |             1105109 |       36.1463 |
| 2 basamak    | False     | val     | train       |  6752887 |          5699383 |    84.3992 |     3057320 |             2005273 |       65.5892 |
| 2 basamak    | False     | test    | train       |  6752886 |          5698949 |    84.3928 |     3057323 |             2004712 |       65.5708 |
| 2 basamak    | False     | test    | val         |  6752886 |          5454819 |    80.7776 |     3057323 |             1766559 |       57.7812 |

query: eşi aranan set. reference: eşin arandığı set. pct_rows satırları, pct_vectors yuvarlama öncesi benzersiz vektörleri sayar.

## Seviye başına kalan benzersiz vektör

| level        |   n_unique_vectors |   pct_of_original |
|:-------------|-------------------:|------------------:|
| yuvarlamasız |           20382236 |          100      |
| 6 basamak    |           20009407 |           98.1708 |
| 4 basamak    |           17435181 |           85.5411 |
| 3 basamak    |           11678721 |           57.2985 |
| 2 basamak    |            7713988 |           37.8466 |

## Sınırlılık

Birbirine çok yakın iki değer yuvarlama sınırının iki yanına düşebilir; bu eşleşmeler sayılmaz. Anlamlı basamak göreli bir ölçüdür; sıfıra yakın değerlerde modelin ölçeklenmiş girdide gördüğü benzerlikten katıdır. Yüksek oran session sızıntısını kanıtlamaz, düşük oran dışlamaz.
