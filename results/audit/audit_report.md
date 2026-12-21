# Veri denetimi raporu (Aşama 03)

- Run ID: `audit_20261221T211852Z` | Git commit: `a925b14b78ca0e0d5e81d82a82bd56662d377a9b` | Config SHA-256: `4b1fbb2e71e4e791…`
- Dosya: `CIC2023_FULL_MERGED.csv` | SHA-256: `0306261f7a0626b6d22f2cc76b87f8c0f67930fd3deb361f9f492ff3d272ec10`
- Boyut: 9,475,153,984 byte | Denetlenen satır: 45,019,243 | Sütun: 41
- Mapping: `configs/label_mapping_DRAFT.csv` (DRAFT - danışman onaysız); eşleme büyük/küçük harf duyarsız
- Ham yazım: 35 | Normalize etiket: 34 | Boş etiket: 9
- Birden fazla yazımı olan etiket: yok
- Model feature sayısı: 39
- Sonlu olmayan (NaN/Inf) içeren satır: 991
- Duplicate grup: 1,828,911 | Fazla kopya satır: 24,636,998 | Çelişkili grup: 450,942 (13,275,481 satır) | 64-bit hash çakışması: 0
- Veride bulunmayan hedef sınıf: yok
- Mapping'de olup veride görülmeyen etiket: yok
- Süre: 640.0 s

## Zorunlu veri tablosu

| class       |    raw_n |   valid_n |   duplicate_n |   conflict_n |   n_raw_subtypes |
|:------------|---------:|----------:|--------------:|-------------:|-----------------:|
| Benign      |  1051373 |   1051313 |          4565 |         2693 |                1 |
| DDoS        | 32536197 |  32535697 |      20585984 |      9588172 |               12 |
| DoS         |  7746554 |   7746340 |       3845692 |      3660066 |                4 |
| Mirai       |  2521731 |   2521551 |        162423 |            0 |                3 |
| Recon       |   661121 |    661108 |          7508 |         2472 |                5 |
| Spoofing    |   465937 |    465914 |         30618 |        21872 |                2 |
| Web-Based   |    23799 |     23798 |           191 |          187 |                6 |
| Brute Force |    12522 |     12522 |            17 |           19 |                1 |
| Toplam      | 45019234 |  45018243 |      24636998 |     13275481 |               34 |

Not: duplicate_n = aynı feature vektörünün ilk görülme dışındaki kopyaları. conflict_n = farklı ana sınıf taşıyan gruplardaki tüm satırlar. Hiçbir satır silinmedi.

## Alt tür tablosu

| raw_label               | main_class   |   raw_n |   valid_n |   duplicate_n |   conflict_n |
|:------------------------|:-------------|--------:|----------:|--------------:|-------------:|
| BENIGN                  | Benign       | 1051373 |   1051313 |          4565 |         2693 |
| DICTIONARYBRUTEFORCE    | Brute Force  |   12522 |     12522 |            17 |           19 |
| DDOS-ICMP_FLOOD         | DDoS         | 6893259 |   6893196 |       4985687 |            0 |
| DDOS-UDP_FLOOD          | DDoS         | 5181027 |   5180969 |       3263364 |      2730447 |
| DDOS-TCP_FLOOD          | DDoS         | 4306086 |   4305990 |       2819779 |      2743123 |
| DDOS-PSHACK_FLOOD       | DDoS         | 3920372 |   3920332 |       2278500 |           85 |
| DDOS-SYN_FLOOD          | DDoS         | 3886130 |   3886050 |       2244532 |      2084793 |
| DDOS-RSTFINFLOOD        | DDoS         | 3872808 |   3872779 |       2617015 |            2 |
| DDOS-SYNONYMOUSIP_FLOOD | DDoS         | 3445659 |   3445626 |       2372397 |      2029714 |
| DDOS-ICMP_FRAGMENTATION | DDoS         |  433157 |    433115 |          1976 |            0 |
| DDOS-UDP_FRAGMENTATION  | DDoS         |  274909 |    274879 |          1493 |            0 |
| DDOS-ACK_FRAGMENTATION  | DDoS         |  272793 |    272765 |          1237 |            0 |
| DDOS-HTTP_FLOOD         | DDoS         |   27597 |     27597 |             4 |            8 |
| DDOS-SLOWLORIS          | DDoS         |   22400 |     22399 |             0 |            0 |
| DOS-UDP_FLOOD           | DoS          | 3177323 |   3177217 |       1397888 |      1142774 |
| DOS-TCP_FLOOD           | DoS          | 2558256 |   2558194 |       1532499 |      1571766 |
| DOS-SYN_FLOOD           | DoS          | 1942176 |   1942134 |        914935 |       945508 |
| DOS-HTTP_FLOOD          | DoS          |   68799 |     68795 |           370 |           18 |
| MIRAI-GREETH_FLOOD      | Mirai        |  949381 |    949322 |         51742 |            0 |
| MIRAI-UDPPLAIN          | Mirai        |  852695 |    852628 |         85358 |            0 |
| MIRAI-GREIP_FLOOD       | Mirai        |  719655 |    719601 |         25323 |            0 |
| VULNERABILITYSCAN       | Recon        |  357583 |    357576 |          1579 |         1182 |
| RECON-HOSTDISCOVERY     | Recon        |  128677 |    128676 |          1060 |          928 |
| RECON-OSSCAN            | Recon        |   93970 |     93966 |          2346 |          214 |
| RECON-PORTSCAN          | Recon        |   78730 |     78729 |          2522 |          148 |
| RECON-PINGSWEEP         | Recon        |    2161 |      2161 |             1 |            0 |
| MITM-ARPSPOOFING        | Spoofing     |  294469 |    294451 |         25768 |        20611 |
| DNS_SPOOFING            | Spoofing     |  171468 |    171463 |          4850 |         1261 |
| BROWSERHIJACKING        | Web-Based    |    5630 |      5630 |           139 |          149 |
| COMMANDINJECTION        | Web-Based    |    5168 |      5168 |            22 |            5 |
| SQLINJECTION            | Web-Based    |    5022 |      5021 |             1 |            1 |
| XSS                     | Web-Based    |    3705 |      3705 |             8 |            8 |
| BACKDOOR_MALWARE        | Web-Based    |    3078 |      3078 |            21 |           24 |
| UPLOADING_ATTACK        | Web-Based    |    1196 |      1196 |             0 |            0 |

## Çelişkili grupların sınıf kombinasyonları

| classes                                             |   n_groups |
|:----------------------------------------------------|-----------:|
| DDoS + DoS                                          |     449767 |
| Benign + Spoofing                                   |        437 |
| Recon + Spoofing                                    |        286 |
| Benign + Recon                                      |        168 |
| Benign + Recon + Spoofing                           |        165 |
| Benign + Recon + Spoofing + Web-Based               |         54 |
| Spoofing + Web-Based                                |         17 |
| Recon + Spoofing + Web-Based                        |          9 |
| Benign + Spoofing + Web-Based                       |          9 |
| Benign + Brute Force + Recon + Spoofing + Web-Based |          8 |
| Benign + Web-Based                                  |          8 |
| Recon + Web-Based                                   |          5 |
| Benign + Brute Force                                |          4 |
| Brute Force + Recon                                 |          2 |
| Benign + Brute Force + Spoofing                     |          1 |
| Benign + Brute Force + Recon + Spoofing             |          1 |
| Benign + Brute Force + Spoofing + Web-Based         |          1 |

## Model girdisinden çıkarılan / ayrı tutulan sütunlar

| column           | role            |
|:-----------------|:----------------|
| multiclass_label | label           |
| binary_label     | excluded_config |

## Sorunlu feature'lar (NaN / Inf / parse hatası / sabit / negatif)

| column          |   n_nan |   n_pos_inf |   n_neg_inf |   n_parse_error |   n_negative | constant   |          min |              max |
|:----------------|--------:|------------:|------------:|----------------:|-------------:|:-----------|-------------:|-----------------:|
| Rate            |       0 |         991 |           0 |               0 |            0 | False      |  1.27207e-05 |      1.57286e+07 |
| fin_flag_number |       1 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| syn_flag_number |       1 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| rst_flag_number |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| psh_flag_number |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ack_flag_number |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ece_flag_number |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| cwr_flag_number |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ack_count       |       2 |           0 |           0 |               0 |            0 | False      |  0           |    100           |
| syn_count       |       2 |           0 |           0 |               0 |            0 | False      |  0           |    100           |
| fin_count       |       2 |           0 |           0 |               0 |            0 | False      |  0           |    100           |
| rst_count       |       2 |           0 |           0 |               0 |            0 | False      |  0           |    100           |
| HTTP            |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| HTTPS           |       2 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| DNS             |       3 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| Telnet          |       3 |           0 |           0 |               0 |            0 | False      |  0           |      0.6         |
| SMTP            |       3 |           0 |           0 |               0 |            0 | False      |  0           |      0.9         |
| SSH             |       3 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| IRC             |       3 |           0 |           0 |               0 |            0 | False      |  0           |      0.9         |
| TCP             |       4 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| UDP             |       4 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| DHCP            |       4 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ARP             |       6 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ICMP            |       6 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| IGMP            |       6 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| IPv             |       7 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| LLC             |       7 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| Tot sum         |       7 |           0 |           0 |               0 |            0 | False      | 60           | 316492           |
| Min             |       7 |           0 |           0 |               0 |            0 | False      | 42           |  13583           |
| Max             |       7 |           0 |           0 |               0 |            0 | False      | 46           |  52194           |
| AVG             |       7 |           0 |           0 |               0 |            0 | False      | 46           |  13583           |
| Std             |     677 |           0 |           0 |               0 |            0 | False      |  0           |  11655.4         |
| Tot size        |       7 |           0 |           0 |               0 |            0 | False      | 46           |  13583           |
| IAT             |       7 |           0 |           0 |               0 |            2 | False      | -0.017818    |  78612           |
| Number          |       8 |           0 |           0 |               0 |            0 | False      |  1           |    100           |
| Variance        |     679 |           0 |           0 |               0 |            0 | False      |  0           |      1.35848e+08 |

Not: medyan burada hesaplanmaz; median imputation Aşama 05'te yalnız train üzerinde fit edilir.

## Danışmana sorulacak kararlar

- [ ] label_mapping onayı (taslaktan `configs/label_mapping.csv`'ye)
- [ ] Çelişkili gruplar: karantina mı, aynı grupta tutma mı?
- [ ] Aynı etiketli duplicate'ler: aynı split grubuna atama (önerilen) mı, silme mi?
- [ ] NaN/Inf satırları: median imputation mı, dışlama mı?
- [ ] Negatif değer içeren sütunlar fiziksel olarak mümkün mü?
- [ ] Sabit sütunlar model girdisinden çıkarılsın mı?
