# Aşama 02 — Çalışma ortamı ve dosya yapısı: aşama raporu

> AI yardımıyla yazıldı; ortam ve deneme sonuçları öğrencinin çalıştırdığı komutların çıktısından alındı. Aşama **tamamlandı**.

## Ortam

| Alan | Değer |
|---|---|
| İşletim sistemi / Python | Windows 11 / 3.12.6 |
| CPU / RAM | 20 thread / 16,78 GB |
| GPU / sürücü | RTX 3050 Laptop, 4096 MiB / 610.91 |
| PyTorch / CUDA | 2.16.0+cu132 / 13.2 |
| `torch.cuda.is_available()` | true |
| Sanal ortam | `.venv` (Git dışında) |
| Paket sürümleri | `requirements.txt` (doğrudan), `requirements-lock.txt` (tam liste) |

Kayıt: `results/env_info.json` (2026-12-22, 00:43 UTC). Yalnız GPU'nun PyTorch tarafından görüldüğü doğrulandı; GPU'da
hesaplama veya eğitim denemesi yapılmadı (Aşama 06 smoke test).

## Yapılan değişiklikler
- `requirements.txt`: `>=` yerine Aşama 03–04'te kullanılan sürümler sabitlendi.
- PyTorch notu cu124'ten cu132'ye güncellendi: cu124 index'i 2.6.0'da kaldı; güncel kararlı sürüm 2.16.0.
- `src/env_info.py`: pyarrow, PyYAML, psutil, tabulate ve scipy eklendi; TensorFlow/Keras çıkarıldı. CUDA bilgisi artık
  `nvcc` yerine PyTorch'tan okunuyor (`nvcc` kurulu değildi, alan boş kalıyordu).

## Temiz ortam denemesi (100k kesit)

| Kontrol | Beklenen | Sonuç |
|---|---|---|
| Kurulum | hatasız | hatasız |
| `data_audit.py` kesit | hatasız; 34 etiket, 39 feature, boş etiket 0 | aynı |
| `split_data.py` kesit: split hash | `bb8dcdf34628faf4…` | `bb8dcdf34628faf4…` |

Split hash'in aynı çıkması, aynı satırların aynı setlere atandığını gösterir. Deneme 100k kesitle yapıldı; tam veri
koşuları ve `near_duplicate.py` bu ortamda tekrarlanmadı (Aşama 03–04 aynı paket sürümleriyle, sanal ortam dışında çalıştı).

## Git dışında kalması gerekenler
2026-12-22'de dosya adları üzerinden kontrol edildi: Git geçmişinde `.env`, `.key`, Parquet, ID listesi veya gold dosyası yok.

## Kontrol listesi

- ☑ Ortam yeniden kurulabiliyor.
- ☑ Gizli anahtarlar ve veri Git dışında.
- ☑ Notebook veya script baştan sona yeniden çalışabiliyor. *(Audit ve split, 100k kesit.)*
