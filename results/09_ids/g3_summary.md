# G3 onay özeti

> Danışman onayı için hazırlandı (2026-12-26). AI yardımıyla yazıldı. Test seti henüz açılmadı.

## Onaylanması istenenler

1. **Model kilidi:** 20 checkpoint (4 model × 5 seed) ve ajanların kullanacağı model (GRU, seed 11) kesinleşti; test sonucuna göre
   değiştirilmeyecek.
2. **Testin açılması:** Kilitli 20 model test setinde bir kez ölçülecek. Yalnız teknik hata olursa yinelenecek ve kaydedilecek.
3. **Alert seçim kuralı:** Yedi saldırı ailesinin her birinden, sabit seed (2026) ile bir test kaydı seçilecek. Model kaydı yanlış
   sınıflandırsa da kayıt değiştirilmeyecek. Ayrıntı: `results/10_alerts/selection_rule.md`.

Alert dosyası ve manifesti ancak test açıldıktan sonra üretilebilir. Protokol manifesti de G3'e bağladığı için, üretilince ayrıca onaya
sunulacak.

## Validation sonuçları (5 seed, ortalama ± SS)

| Model | Macro-F1 | Accuracy | FAR | Tek kayıt süresi (p50) |
|---|---|---|---|---|
| GRU | 0,7305 ± 0,0040 | 0,8478 ± 0,0012 | 0,1201 ± 0,0152 | 2,90 ms |
| LSTM | 0,7291 ± 0,0022 | 0,8468 ± 0,0007 | 0,1148 ± 0,0083 | 4,66 ms |
| DNN | 0,7214 ± 0,0017 | 0,8422 ± 0,0008 | 0,1205 ± 0,0081 | 0,75 ms |
| 1D-CNN | 0,7049 ± 0,0021 | 0,8374 ± 0,0011 | 0,1240 ± 0,0057 | 1,77 ms |

Model seçimi validation ile yapıldığı için bu değerler iyimserdir.

## Bilinmesi gerekenler

- GRU ile LSTM arasındaki fark, seed'ler arası sapmadan küçüktür.
- Web-Based (F1 en çok 0,28) ve Brute Force (en çok 0,44) bütün modellerde zayıftır. Alert'lerin bir kısmı yanlış tahmin içerebilir.
- Ajan modeli GRU seed 11, önceden yazılan kurala göre (medyan Macro-F1) seçildi. FAR değeri 0,1439 ile 20 koşunun en yükseğidir.
- Protokolden sapmaların tamamı onaylıdır (`docs/deviation_log.csv`, 10 kayıt).

## Kilit bilgileri

- Final eğitim: `final_20261225T004729Z` · Değerlendirme: `ids_trainval_20261226T163402Z`
- Checkpoint listesi ve SHA-256 değerleri: `artifacts/checkpoint_manifest.json`

## Onay

| Alan | Değer |
|---|---|
| Onaylayan | Prof. Dr. Ayhan İstanbullu (öğrenci aktarımı) |
| Tarih | 2026-12-26 |
| Belge | Yazılı mesaj |
| Kapsam | Üç madde de değişiklik istenmeden onaylandı. Alert manifesti ayrıca sunuldu ve 2026-12-27'de onaylandı (`results/10_alerts/stage_report.md`). |
