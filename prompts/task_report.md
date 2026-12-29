# Görev: Rapor

Bütün alanları içeren nihai raporu oluştur.
- Önceki ajanların çıktısı verildiyse onu kullan, ama her iddiayı `ALERT_BATCH` ve varsa `SOURCES` ile karşılaştır. Çelişen ya da desteksiz iddiayı düzelt
  veya çıkar; kanıtsız yeni iddia ekleme.
- `batch_id`: Alert batch'indeki değer.
- `executive_summary`: Yönetici için en çok $summary_words kelime: ne gözlendi, önce neye bakılmalı, neler bilinmiyor.
- `citations`: Kayıtta kullanılan bütün `evidence_id` ve `source_id` değerleri.
- `limitations`: Raporun tamamı için geçerli sınırlar, en az 1, en çok $limitations madde.
- `references`: Raporda atıf yapılan her `source_id` ve başlığı, bir kez.
- Raporun toplamı en çok $total_words kelime olsun.
