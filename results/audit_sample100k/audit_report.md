# Veri denetimi raporu (Aşama 03) — KESİT: ilk 100,000 satır

- Run ID: `audit_20261221T211002Z` | Git commit: `eb67f689e313cf78be74dc573b7217e15e334584` | Config SHA-256: `4b1fbb2e71e4e791…`
- Dosya: `CIC2023_FULL_MERGED.csv` | SHA-256: `None`
- Boyut: 9,475,153,984 byte | Denetlenen satır: 100,000 | Sütun: 41
- Mapping: `configs/label_mapping_DRAFT.csv` (DRAFT - danışman onaysız); eşleme büyük/küçük harf duyarsız
- Ham yazım: 34 | Normalize etiket: 34 | Boş etiket: 0
- Birden fazla yazımı olan etiket: yok
- Model feature sayısı: 39
- Sonlu olmayan (NaN/Inf) içeren satır: 2
- Duplicate grup: 6,853 | Fazla kopya satır: 9,023 | Çelişkili grup: 1,513 (3,737 satır) | 64-bit hash çakışması: 0
- Veride bulunmayan hedef sınıf: yok
- Mapping'de olup veride görülmeyen etiket: yok
- Süre: 1.2 s

## Zorunlu veri tablosu

| class       |   raw_n |   valid_n |   duplicate_n |   conflict_n |   n_raw_subtypes |
|:------------|--------:|----------:|--------------:|-------------:|-----------------:|
| Benign      |    2357 |      2357 |             1 |            1 |                1 |
| DDoS        |   72009 |     72008 |          7548 |         1977 |               12 |
| DoS         |   17379 |     17378 |          1458 |         1755 |                4 |
| Mirai       |    5596 |      5596 |             0 |            0 |                3 |
| Recon       |    1574 |      1574 |             0 |            0 |                5 |
| Spoofing    |    1004 |      1004 |            16 |            4 |                2 |
| Web-Based   |      59 |        59 |             0 |            0 |                6 |
| Brute Force |      22 |        22 |             0 |            0 |                1 |
| Toplam      |  100000 |     99998 |          9023 |         3737 |               34 |

Not: duplicate_n = aynı feature vektörünün ilk görülme dışındaki kopyaları. conflict_n = farklı ana sınıf taşıyan gruplardaki tüm satırlar. Hiçbir satır silinmedi.

## Alt tür tablosu

| raw_label               | main_class   |   raw_n |   valid_n |   duplicate_n |   conflict_n |
|:------------------------|:-------------|--------:|----------:|--------------:|-------------:|
| BENIGN                  | Benign       |    2357 |      2357 |             1 |            1 |
| DICTIONARYBRUTEFORCE    | Brute Force  |      22 |        22 |             0 |            0 |
| DDOS-ICMP_FLOOD         | DDoS         |   15191 |     15191 |          2181 |            0 |
| DDOS-UDP_FLOOD          | DDoS         |   11540 |     11540 |          1078 |          429 |
| DDOS-TCP_FLOOD          | DDoS         |    9532 |      9532 |          1320 |          860 |
| DDOS-SYN_FLOOD          | DDoS         |    8692 |      8691 |           951 |          405 |
| DDOS-PSHACK_FLOOD       | DDoS         |    8638 |      8638 |           494 |            0 |
| DDOS-RSTFINFLOOD        | DDoS         |    8613 |      8613 |           668 |            0 |
| DDOS-SYNONYMOUSIP_FLOOD | DDoS         |    7554 |      7554 |           856 |          283 |
| DDOS-ICMP_FRAGMENTATION | DDoS         |     965 |       965 |             0 |            0 |
| DDOS-UDP_FRAGMENTATION  | DDoS         |     593 |       593 |             0 |            0 |
| DDOS-ACK_FRAGMENTATION  | DDoS         |     586 |       586 |             0 |            0 |
| DDOS-HTTP_FLOOD         | DDoS         |      59 |        59 |             0 |            0 |
| DDOS-SLOWLORIS          | DDoS         |      46 |        46 |             0 |            0 |
| DOS-UDP_FLOOD           | DoS          |    7106 |      7106 |           433 |          418 |
| DOS-TCP_FLOOD           | DoS          |    5678 |      5678 |           630 |          780 |
| DOS-SYN_FLOOD           | DoS          |    4435 |      4434 |           395 |          557 |
| DOS-HTTP_FLOOD          | DoS          |     160 |       160 |             0 |            0 |
| MIRAI-GREETH_FLOOD      | Mirai        |    2122 |      2122 |             0 |            0 |
| MIRAI-UDPPLAIN          | Mirai        |    1903 |      1903 |             0 |            0 |
| MIRAI-GREIP_FLOOD       | Mirai        |    1571 |      1571 |             0 |            0 |
| VULNERABILITYSCAN       | Recon        |     849 |       849 |             0 |            0 |
| RECON-HOSTDISCOVERY     | Recon        |     302 |       302 |             0 |            0 |
| RECON-OSSCAN            | Recon        |     231 |       231 |             0 |            0 |
| RECON-PORTSCAN          | Recon        |     187 |       187 |             0 |            0 |
| RECON-PINGSWEEP         | Recon        |       5 |         5 |             0 |            0 |
| MITM-ARPSPOOFING        | Spoofing     |     627 |       627 |            16 |            4 |
| DNS_SPOOFING            | Spoofing     |     377 |       377 |             0 |            0 |
| SQLINJECTION            | Web-Based    |      16 |        16 |             0 |            0 |
| COMMANDINJECTION        | Web-Based    |      15 |        15 |             0 |            0 |
| BROWSERHIJACKING        | Web-Based    |      10 |        10 |             0 |            0 |
| XSS                     | Web-Based    |       9 |         9 |             0 |            0 |
| BACKDOOR_MALWARE        | Web-Based    |       7 |         7 |             0 |            0 |
| UPLOADING_ATTACK        | Web-Based    |       2 |         2 |             0 |            0 |

## Çelişkili grupların sınıf kombinasyonları

| classes         |   n_groups |
|:----------------|-----------:|
| DDoS|DoS        |       1512 |
| Benign|Spoofing |          1 |

## Model girdisinden çıkarılan / ayrı tutulan sütunlar

| column           | role            |
|:-----------------|:----------------|
| multiclass_label | label           |
| binary_label     | excluded_config |

## Sorunlu feature'lar (NaN / Inf / parse hatası / sabit / negatif)

| column   |   n_nan |   n_pos_inf |   n_neg_inf |   n_parse_error |   n_negative | constant   |       min |            max |
|:---------|--------:|------------:|------------:|----------------:|-------------:|:-----------|----------:|---------------:|
| Rate     |       0 |           2 |           0 |               0 |            0 | False      | 0.0273229 |    2.09715e+06 |
| Std      |       1 |           0 |           0 |               0 |            0 | False      | 0         | 9090.19        |
| Variance |       1 |           0 |           0 |               0 |            0 | False      | 0         |    8.26315e+07 |

Not: medyan burada hesaplanmaz; median imputation Aşama 05'te yalnız train üzerinde fit edilir.

## Danışmana sorulacak kararlar

- [ ] label_mapping onayı (taslaktan `configs/label_mapping.csv`'ye)
- [ ] Çelişkili gruplar: karantina mı, aynı grupta tutma mı?
- [ ] Aynı etiketli duplicate'ler: aynı split grubuna atama (önerilen) mı, silme mi?
- [ ] NaN/Inf satırları: median imputation mı, dışlama mı?
- [ ] Negatif değer içeren sütunlar fiziksel olarak mümkün mü?
- [ ] Sabit sütunlar model girdisinden çıkarılsın mı?
