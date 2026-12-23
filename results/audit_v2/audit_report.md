# Veri denetimi raporu (Aşama 03)

- Run ID: `audit_20261223T145217Z` | Git commit: `10a653364153de50572774bed260ef0017fd1d80` | Config SHA-256: `8deacef3e0257062…`
- Dosya: `CIC2023_REDUCED_V2.csv` | SHA-256: `ba479b6b15d5072785310839edf5ecab0a5645b52fdd66595a68557e4288717d`
- Boyut: 809,366,757 byte | Denetlenen satır: 3,714,761 | Sütun: 41
- Mapping: `configs/label_mapping.csv` (onaylı); eşleme büyük/küçük harf duyarsız
- Ham yazım: 35 | Normalize etiket: 34 | Boş etiket: 9
- Birden fazla yazımı olan etiket: yok
- Model feature sayısı: 39
- Sonlu olmayan (NaN/Inf) içeren satır: 157
- Duplicate grup: 110,933 | Fazla kopya satır: 381,171 | Çelişkili grup: 38,011 (262,220 satır) | 64-bit hash çakışması: 0
- Veride bulunmayan hedef sınıf: yok
- Mapping'de olup veride görülmeyen etiket: yok
- Süre: 49.9 s

## Zorunlu veri tablosu

| class       |   raw_n |   valid_n |   duplicate_n |   conflict_n |   n_raw_subtypes |
|:------------|--------:|----------:|--------------:|-------------:|-----------------:|
| Benign      | 1051373 |   1051313 |          4565 |         2693 |                1 |
| DDoS        |  500000 |    499994 |        169008 |        93064 |               12 |
| DoS         |  500000 |    499986 |        158971 |       141913 |                4 |
| Mirai       |  500000 |    499960 |         10293 |            0 |                3 |
| Recon       |  661121 |    661108 |          7508 |         2472 |                5 |
| Spoofing    |  465937 |    465914 |         30618 |        21872 |                2 |
| Web-Based   |   23799 |     23798 |           191 |          187 |                6 |
| Brute Force |   12522 |     12522 |            17 |           19 |                1 |
| Toplam      | 3714752 |   3714595 |        381171 |       262220 |               34 |

Not: duplicate_n = aynı feature vektörünün ilk görülme dışındaki kopyaları. conflict_n = farklı ana sınıf taşıyan gruplardaki tüm satırlar. Hiçbir satır silinmedi.

## Alt tür tablosu

| raw_label               | main_class   |   raw_n |   valid_n |   duplicate_n |   conflict_n |
|:------------------------|:-------------|--------:|----------:|--------------:|-------------:|
| BENIGN                  | Benign       | 1051373 |   1051313 |          4565 |         2693 |
| DICTIONARYBRUTEFORCE    | Brute Force  |   12522 |     12522 |            17 |           19 |
| DDOS-ICMP_FLOOD         | DDoS         |  105932 |    105928 |         40373 |            0 |
| DDOS-UDP_FLOOD          | DDoS         |   79620 |     79619 |         28607 |        24153 |
| DDOS-TCP_FLOOD          | DDoS         |   66174 |     66173 |         28556 |        32262 |
| DDOS-PSHACK_FLOOD       | DDoS         |   60246 |     60246 |         13777 |            0 |
| DDOS-SYN_FLOOD          | DDoS         |   59720 |     59720 |         20548 |        19853 |
| DDOS-RSTFINFLOOD        | DDoS         |   59515 |     59515 |         16745 |            0 |
| DDOS-SYNONYMOUSIP_FLOOD | DDoS         |   52951 |     52951 |         20402 |        16796 |
| DDOS-ICMP_FRAGMENTATION | DDoS         |    6657 |      6657 |             0 |            0 |
| DDOS-UDP_FRAGMENTATION  | DDoS         |    4225 |      4225 |             0 |            0 |
| DDOS-ACK_FRAGMENTATION  | DDoS         |    4192 |      4192 |             0 |            0 |
| DDOS-HTTP_FLOOD         | DDoS         |     424 |       424 |             0 |            0 |
| DDOS-SLOWLORIS          | DDoS         |     344 |       344 |             0 |            0 |
| DOS-UDP_FLOOD           | DoS          |  205080 |    205071 |         57221 |        44064 |
| DOS-TCP_FLOOD           | DoS          |  165122 |    165118 |         64738 |        58285 |
| DOS-SYN_FLOOD           | DoS          |  125357 |    125356 |         37010 |        39564 |
| DOS-HTTP_FLOOD          | DoS          |    4441 |      4441 |             2 |            0 |
| MIRAI-GREETH_FLOOD      | Mirai        |  188240 |    188227 |          3233 |            0 |
| MIRAI-UDPPLAIN          | Mirai        |  169069 |    169058 |          5659 |            0 |
| MIRAI-GREIP_FLOOD       | Mirai        |  142691 |    142675 |          1401 |            0 |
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
| DDoS + DoS                                          |      36836 |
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
| Rate            |       0 |         157 |           0 |               0 |            0 | False      |  0.000105512 |      1.04858e+07 |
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
| DHCP            |       4 |           0 |           0 |               0 |            0 | False      |  0           |      0.8         |
| ARP             |       6 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| ICMP            |       6 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| IGMP            |       6 |           0 |           0 |               0 |            0 | False      |  0           |      0.4         |
| IPv             |       7 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| LLC             |       7 |           0 |           0 |               0 |            0 | False      |  0           |      1           |
| Tot sum         |       7 |           0 |           0 |               0 |            0 | False      | 60           | 316492           |
| Min             |       7 |           0 |           0 |               0 |            0 | False      | 42           |  13583           |
| Max             |       7 |           0 |           0 |               0 |            0 | False      | 46           |  39162           |
| AVG             |       7 |           0 |           0 |               0 |            0 | False      | 46           |  13583           |
| Std             |     151 |           0 |           0 |               0 |            0 | False      |  0           |  11655.4         |
| Tot size        |       7 |           0 |           0 |               0 |            0 | False      | 46           |  13583           |
| IAT             |       7 |           0 |           0 |               0 |            0 | False      |  0           |   9477.63        |
| Number          |       8 |           0 |           0 |               0 |            0 | False      |  1           |    100           |
| Variance        |     153 |           0 |           0 |               0 |            0 | False      |  0           |      1.35848e+08 |

Not: medyan burada hesaplanmaz; median imputation Aşama 05'te yalnız train üzerinde fit edilir.

## Danışmana sorulacak kararlar

- [ ] label_mapping onayı (taslaktan `configs/label_mapping.csv`'ye)
- [ ] Çelişkili gruplar: karantina mı, aynı grupta tutma mı?
- [ ] Aynı etiketli duplicate'ler: aynı split grubuna atama (önerilen) mı, silme mi?
- [ ] NaN/Inf satırları: median imputation mı, dışlama mı?
- [ ] Negatif değer içeren sütunlar fiziksel olarak mümkün mü?
- [ ] Sabit sütunlar model girdisinden çıkarılsın mı?
