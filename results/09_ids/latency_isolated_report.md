# Süre ölçümü (Aşama 09, yalıtılmış tekrar)

- Run ID: `latency_20261226T174841Z` | Git commit: `555d387ca4ae6c86cb6cd102b4da9d4f3294e2de` | Commit edilmemiş değişiklik: yok
- Checkpoint kilidi: `final_20261225T004729Z` | Split hash: `b86f4697cba428e7a99c9b55b6f0d6d933df594ce6d4e06e8a68bd669528da67` | Seed'ler: [11, 22, 33, 44, 55]
- Config SHA-256: `2061d43ff634c143a33f72adc398cef08bccf41ba52401ccfaf78b49cfe6e4f7`
- Cihaz: NVIDIA GeForce RTX 3050 Laptop GPU | PyTorch 2.16.0+cu132 | Donanım: {'os': 'Windows-11-10.0.26300-SP0', 'cpu': 'Intel64 Family 6 Model 154 Stepping 3, GenuineIntel', 'cpu_count': 20, 'ram_gb': 16.78}
- GPU saat hızı (ölçümden hemen sonra): 367–1942 MHz
- Test seti: okunmadı

| model   |   batch |   parametre |   dosya KB |   p50 ms/batch |   p95 ms/batch |   ms/örnek |   örnek/s | turların p50 aralığı   | en düşük–en yüksek p50   |
|:--------|--------:|------------:|-----------:|---------------:|---------------:|-----------:|----------:|:-----------------------|:-------------------------|
| DNN     |       1 |       79176 |      314.5 |          0.753 |          1.301 |     0.8461 |     1,392 | 0.579–0.950            | 0.232–1.323              |
| DNN     |     256 |       79176 |      314.5 |          0.792 |          1.196 |     0.0033 |   312,580 | 0.727–0.858            | 0.546–1.139              |
| 1D-CNN  |       1 |      184520 |      736.6 |          1.765 |          2.66  |     1.8265 |       618 | 1.526–2.024            | 0.615–3.045              |
| 1D-CNN  |     256 |      184520 |      736.6 |          2.427 |          2.948 |     0.0097 |   107,081 | 2.165–2.801            | 2.085–4.082              |
| LSTM    |       1 |      808520 |     3164.1 |          4.662 |          6.101 |     4.7157 |       237 | 4.382–4.896            | 1.940–7.069              |
| LSTM    |     256 |      808520 |     3164.1 |          5.892 |          7.716 |     0.0237 |    43,985 | 5.098–6.802            | 4.265–7.549              |
| GRU     |       1 |      216008 |      850.3 |          2.899 |          4.242 |     2.9613 |       364 | 2.215–3.726            | 1.815–6.177              |
| GRU     |     256 |      216008 |      850.3 |          3.13  |          3.914 |     0.0121 |    85,213 | 2.865–3.617            | 2.327–4.574              |

3 tur; her turda 2 saniye ön çalıştırma, 5 ısınma ve 10 ölçüm. Değerler seed ve turların ortalamasıdır. CPU-GPU veri aktarımı dahil, ön işleme hariç.

İlk ölçüm (`latency.csv`) uzun CPU hesaplarının arasında yapıldığı için kararsızdı; silinmedi, tezde bu tablo kullanılır.
