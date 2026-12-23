# Aşama 03 — Veri denetimi: aşama raporu

> **ESKİ SÜRÜM (v1):** Azaltılmamış veriyle yapıldı. Geçerli sürüm v2'dir (`docs/dataset_versions.md`).

> AI yardımıyla yazıldı; tüm sayılar öğrencinin çalıştırdığı tam veri denetiminden alındı.
> Danışman altı önerinin tamamıyla devam edilmesini onayladı (öğrenci aktarımı, 2026-12-22). Aşama **tamamlandı**.

## Koşu bilgisi

| Alan | Değer |
|---|---|
| Run ID | `audit_20261221T211852Z` |
| Git commit | `a925b14b78ca0e0d5e81d82a82bd56662d377a9b` |
| Dosya | `CIC2023_FULL_MERGED.csv` (9.475.153.984 byte) |
| SHA-256 | `0306261f7a0626b6d22f2cc76b87f8c0f67930fd3deb361f9f492ff3d272ec10` |
| Boyut | 45.019.243 satır, 41 sütun (39 feature + 2 etiket sütunu) |
| Süre | 640 s |
| Donanım | `results/env_info.json` |
| Ayrıntılı çıktı | `results/audit/` |

## Zorunlu veri tablosu

| Etiket | Ham N | Geçerli N | Duplicate N | Çelişki N | Ham pay % | Çelişki % (sınıf içi) |
|---|---:|---:|---:|---:|---:|---:|
| Benign | 1.051.373 | 1.051.313 | 4.565 | 2.693 | 2,335 | 0,26 |
| DDoS | 32.536.197 | 32.535.697 | 20.585.984 | 9.588.172 | 72,272 | 29,47 |
| DoS | 7.746.554 | 7.746.340 | 3.845.692 | 3.660.066 | 17,207 | 47,25 |
| Mirai | 2.521.731 | 2.521.551 | 162.423 | 0 | 5,601 | 0,00 |
| Recon | 661.121 | 661.108 | 7.508 | 2.472 | 1,469 | 0,37 |
| Spoofing | 465.937 | 465.914 | 30.618 | 21.872 | 1,035 | 4,69 |
| Web-Based | 23.799 | 23.798 | 191 | 187 | 0,053 | 0,79 |
| Brute Force | 12.522 | 12.522 | 17 | 19 | 0,028 | 0,15 |
| Toplam | 45.019.234 | 45.018.243 | 24.636.998 | 13.275.481 | 100 | 29,49 |

Ham N toplamı, etiketi boş 9 satırı içermez. Geçerli N: etiketi dolu ve tüm feature'ları sonlu satırlar.

## Bulgular

1. **Etiketler:** 34 alt türün tamamı veride var ve 8 ana sınıfa eşlendi; eşlenemeyen etiket yok.
2. **Çelişkili etiketler:** 450.942 grupta (13.275.481 satır) aynı feature vektörü birden fazla ana sınıf taşıyor.
   Grupların %99,74'ü (449.767) DDoS + DoS. Alt tür bazında çelişkili satır payı: DDOS-TCP_FLOOD %63,7,
   DOS-TCP_FLOOD %61,4, DDOS-SYNONYMOUSIP_FLOOD %58,9, DDOS-SYN_FLOOD %53,6, DDOS-UDP_FLOOD %52,7,
   DOS-SYN_FLOOD %48,7, DOS-UDP_FLOOD %36,0.
3. **Duplicate:** 24.636.998 fazla kopya satır (%54,7); benzersiz feature vektörü sayısı 20.382.245.
4. **Etiketi boş 9 satır:** Eksik değer sayısı CSV sütun sırasıyla artıyor (1'den 8'e, etikette 9).
   Bu, yarıda kesilmiş satırlarla uyumlu; doğrudan satır içeriğiyle **henüz doğrulanmadı**.
   row_index: 15544839, 16145924, 16360318, 18598579, 19276907, 19342631, 20958197, 29283170, 29925906.
5. **Sonlu olmayan değer:** Etiketli 991 satır (%0,002); `Rate` = Inf 991 kez, `Std` ve `Variance` ağırlıklı NaN.
6. **Fiziksel olarak şüpheli değer:** `IAT` 2 satırda negatif (min -0,017818).
7. Sabit sütun, sayıya çevrilemeyen değer ve 64-bit hash çakışması bulunmadı.

## Danışman kararları

| # | Konu | Öneri | Karar |
|---|---|---|---|
| 1 | Etiket eşlemesi (34 → 8) | `label_mapping_DRAFT.csv` olduğu gibi onaylansın | Onaylandı |
| 2 | Çelişkili gruplar | Silmeden aynı split grubunda tut; testte ayrıca çelişkisiz alt kümede duyarlılık analizi ver. Karantina DoS'un %47,25'ini, DDoS'un %29,47'sini çıkarır | Onaylandı |
| 3 | Aynı etiketli duplicate'ler | Silme; aynı split grubuna ata (protokolün birincil tercihi) | Onaylandı |
| 4 | Etiketi boş 9 satır | Dışla; etiketsiz satır eğitim ve ölçümde kullanılamaz | Onaylandı |
| 5 | Inf/NaN içeren 991 satır | Tut; Inf → NaN, median imputation yalnız train'de fit | Onaylandı |
| 6 | Negatif `IAT` (2 satır) | Eksik değer say, 5. maddedeki gibi işle | Onaylandı |

Ham dosyada hiçbir satır silinmedi veya değiştirilmedi. Dışlama split aşamasında, diğer işlemler ön işlemede uygulanır.

## Kontrol listesi

- ☑ CSV, 8 ana sınıf ve alt tür eşlemesi doğrulandı. *(`configs/label_mapping.csv`)*
- ☑ Feature sözlüğü ve audit raporu var.
- ☑ Dışlanan kayıtların gerekçesi ve sayısı kayıtlı. *(9 satır; etiketi boş.)*
