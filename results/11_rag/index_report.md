# Aşama 11 - RAG indeks raporu

Run `rag_index_20261227T011034Z` · snapshot `rag_snapshot_20261227T005347Z` · model `BAAI/bge-small-en-v1.5` (revision `5c38ec7c405e`)

| | Boyut 350 | Boyut 450 |
|---|---|---|
| Parça sayısı | 3,826 | 3,677 |
| Medyan token | 256 | 258 |
| Talimat süzgecine takılan | 1 | 1 |
| Çok kısa olduğu için atılan | 19 | 19 |
| Embedding'i 512 token'da kesilen CVE | 174 | 174 |
| Embedding süresi (sn) | 458.4 | 461.8 |

## Kaynağa göre parça sayısı

| Kaynak | Boyut 350 | Boyut 450 |
|---|---|---|
| attack | 1414 | 1339 |
| kev + nvd | 1867 | 1867 |
| cisa-ddos | 21 | 20 |
| cisa-mirai | 8 | 8 |
| nist-800-61r3 | 85 | 63 |
| nist-8259a | 40 | 33 |
| rfc2827 | 14 | 11 |
| rfc4732 | 65 | 58 |
| rfc4987 | 29 | 24 |
| rfc5452 | 30 | 27 |
| rfc8576 | 66 | 53 |
| owasp-dos | 18 | 16 |
| owasp-sqli | 17 | 17 |
| owasp-xss | 33 | 31 |
| owasp-cmdi | 16 | 14 |
| owasp-upload | 20 | 17 |
| owasp-auth | 51 | 48 |
| owasp-stuffing | 17 | 16 |
| owasp-segmentation | 15 | 15 |

KEV kaydı: 1,867 · NVD kaydı: 1,869 · NVD karşılığı olmayan KEV: 0
