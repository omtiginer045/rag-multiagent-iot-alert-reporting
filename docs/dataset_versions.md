# Veri sürümleri

| | v1 (eski sürüm) | v2 (geçerli sürüm) |
|---|---|---|
| Veri | Azaltılmamış ham CSV, 45.019.243 satır | DDoS, DoS ve Mirai 500.000'er satır; beklenen 3.714.761 satır |
| CSV | `CIC2023_FULL_MERGED.csv` (Git dışında) | `data/reduced/CIC2023_REDUCED_V2.csv` (Git dışında) |
| Azaltma | — | `results/03_reduction_v2/` |
| Audit | `results/audit/` | `results/audit_v2/` |
| Split | `results/04_split/`, `data/splits/` | `results/04_split_v2/`, `data/splits_v2/` |
| Ön işleme | `results/05_preprocess/`, `artifacts/preprocess/`, `data/processed/` | `results/05_preprocess_v2/`, `artifacts/preprocess_v2/`, `data/processed_v2/` |
| Model denemesi | `results/06_models/` | `results/06_models_v2/` |
| Kodun son hâli | commit `dbaa675` | güncel dal |

**Neden:** Furkan Hoca'nın önerisi, danışman onayıyla (öğrenci aktarımı, 2026-12-23). Kayıt: `docs/deviation_log.csv`;
sınırlılık: `docs/limitations.md` L11.

## Kurallar
- v1 dosyaları silinmez, taşınmaz ve değiştirilmez; manifestlerindeki yollar geçerli kalır. v1 yalnız kayıt amaçlıdır.
- v1 testi hiç açılmadı ve açılmayacak. v1 ile eğitilen pilot modeller v2'de kullanılmaz: v1 train satırları v2 testine düşebilir.
- v2'nin test etiketleri `data/splits_v2/private/` altındadır ve G3 onayına kadar kapalıdır.
- Random Search v1 ile hiç çalıştırılmadı; `results/07_search/` yalnız v2 sonuçlarını içerecek.
- v2'de `row_id`, azaltılmış CSV'nin satır sırasıdır. Ham CSV'deki karşılığı `data/reduced/source_rows.parquet` içindedir.
