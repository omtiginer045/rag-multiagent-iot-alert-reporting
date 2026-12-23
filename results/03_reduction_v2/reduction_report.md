# Veri azaltma raporu (veri sürümü v2)

- Run ID: `reduce_20261223T143548Z` | Git commit: `eed759b75e4cd4bc0bdd5ef994ec3db43740b22f` | Commit edilmemiş değişiklik: yok
- Kaynak: `CIC2023_FULL_MERGED.csv` | SHA-256: `0306261f7a0626b6d22f2cc76b87f8c0f67930fd3deb361f9f492ff3d272ec10` | Denetim: `audit_20261221T211852Z`
- Yeni dosya: `data/reduced/CIC2023_REDUCED_V2.csv` | SHA-256: `ba479b6b15d5072785310839edf5ecab0a5645b52fdd66595a68557e4288717d`
- Seed: 42 | Sınırlar: {'DDoS': 500000, 'DoS': 500000, 'Mirai': 500000}
- Satır: 45,019,243 → 3,714,761 (etiketi boş 9 satır dahil)
- Süre: 135.9 s

Bütün kontroller geçti: kaynak sayıları v1 denetimiyle aynı, diğer sınıflar değişmedi, yeni dosyanın etiket dizisi seçilen satırlarla aynı.

## Ana sınıflar

| class       |   source_n |   kept_n |   source_pct_of_data |   kept_pct_of_data |
|:------------|-----------:|---------:|---------------------:|-------------------:|
| Benign      |    1051373 |  1051373 |               2.3354 |            28.3026 |
| DDoS        |   32536197 |   500000 |              72.2718 |            13.4598 |
| DoS         |    7746554 |   500000 |              17.2072 |            13.4598 |
| Mirai       |    2521731 |   500000 |               5.6015 |            13.4598 |
| Recon       |     661121 |   661121 |               1.4685 |            17.7972 |
| Spoofing    |     465937 |   465937 |               1.035  |            12.5429 |
| Web-Based   |      23799 |    23799 |               0.0529 |             0.6407 |
| Brute Force |      12522 |    12522 |               0.0278 |             0.3371 |

## Alt türler

| class       | subtype                 |   source_n |   kept_n |   kept_pct |   source_pct_in_class |   kept_pct_in_class |
|:------------|:------------------------|-----------:|---------:|-----------:|----------------------:|--------------------:|
| Benign      | BENIGN                  |    1051373 |  1051373 |   100      |              100      |            100      |
| DDoS        | DDOS-ICMP_FLOOD         |    6893259 |   105932 |     1.5367 |               21.1864 |             21.1864 |
| DDoS        | DDOS-UDP_FLOOD          |    5181027 |    79620 |     1.5368 |               15.9239 |             15.924  |
| DDoS        | DDOS-TCP_FLOOD          |    4306086 |    66174 |     1.5368 |               13.2348 |             13.2348 |
| DDoS        | DDOS-PSHACK_FLOOD       |    3920372 |    60246 |     1.5367 |               12.0493 |             12.0492 |
| DDoS        | DDOS-SYN_FLOOD          |    3886130 |    59720 |     1.5367 |               11.944  |             11.944  |
| DDoS        | DDOS-RSTFINFLOOD        |    3872808 |    59515 |     1.5367 |               11.9031 |             11.903  |
| DDoS        | DDOS-SYNONYMOUSIP_FLOOD |    3445659 |    52951 |     1.5367 |               10.5902 |             10.5902 |
| DDoS        | DDOS-ICMP_FRAGMENTATION |     433157 |     6657 |     1.5369 |                1.3313 |              1.3314 |
| DDoS        | DDOS-UDP_FRAGMENTATION  |     274909 |     4225 |     1.5369 |                0.8449 |              0.845  |
| DDoS        | DDOS-ACK_FRAGMENTATION  |     272793 |     4192 |     1.5367 |                0.8384 |              0.8384 |
| DDoS        | DDOS-HTTP_FLOOD         |      27597 |      424 |     1.5364 |                0.0848 |              0.0848 |
| DDoS        | DDOS-SLOWLORIS          |      22400 |      344 |     1.5357 |                0.0688 |              0.0688 |
| DoS         | DOS-UDP_FLOOD           |    3177323 |   205080 |     6.4545 |               41.016  |             41.016  |
| DoS         | DOS-TCP_FLOOD           |    2558256 |   165122 |     6.4545 |               33.0244 |             33.0244 |
| DoS         | DOS-SYN_FLOOD           |    1942176 |   125357 |     6.4545 |               25.0715 |             25.0714 |
| DoS         | DOS-HTTP_FLOOD          |      68799 |     4441 |     6.455  |                0.8881 |              0.8882 |
| Mirai       | MIRAI-GREETH_FLOOD      |     949381 |   188240 |    19.8277 |               37.648  |             37.648  |
| Mirai       | MIRAI-UDPPLAIN          |     852695 |   169069 |    19.8276 |               33.8139 |             33.8138 |
| Mirai       | MIRAI-GREIP_FLOOD       |     719655 |   142691 |    19.8277 |               28.5381 |             28.5382 |
| Recon       | VULNERABILITYSCAN       |     357583 |   357583 |   100      |               54.0874 |             54.0874 |
| Recon       | RECON-HOSTDISCOVERY     |     128677 |   128677 |   100      |               19.4635 |             19.4635 |
| Recon       | RECON-OSSCAN            |      93970 |    93970 |   100      |               14.2137 |             14.2137 |
| Recon       | RECON-PORTSCAN          |      78730 |    78730 |   100      |               11.9086 |             11.9086 |
| Recon       | RECON-PINGSWEEP         |       2161 |     2161 |   100      |                0.3269 |              0.3269 |
| Spoofing    | MITM-ARPSPOOFING        |     294469 |   294469 |   100      |               63.1993 |             63.1993 |
| Spoofing    | DNS_SPOOFING            |     171468 |   171468 |   100      |               36.8007 |             36.8007 |
| Web-Based   | BROWSERHIJACKING        |       5630 |     5630 |   100      |               23.6565 |             23.6565 |
| Web-Based   | COMMANDINJECTION        |       5168 |     5168 |   100      |               21.7152 |             21.7152 |
| Web-Based   | SQLINJECTION            |       5022 |     5022 |   100      |               21.1017 |             21.1017 |
| Web-Based   | XSS                     |       3705 |     3705 |   100      |               15.5679 |             15.5679 |
| Web-Based   | BACKDOOR_MALWARE        |       3078 |     3078 |   100      |               12.9333 |             12.9333 |
| Web-Based   | UPLOADING_ATTACK        |       1196 |     1196 |   100      |                5.0254 |              5.0254 |
| Brute Force | DICTIONARYBRUTEFORCE    |      12522 |    12522 |   100      |              100      |            100      |

Azaltma split'ten önce yapıldığı için validation ve test dağılımı da değişir (docs/limitations.md L11).
