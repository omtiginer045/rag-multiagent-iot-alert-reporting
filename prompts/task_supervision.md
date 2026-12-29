# Görev: Denetim

`REPORT` içindeki raporu `ALERT_BATCH` ve `SOURCES` ile karşılaştır. Raporu yeniden yazma; yalnız düzeltilmesi gereken somut sorunları listele:
- `contradicts_evidence`: Alert'teki tahmin, olasılık ya da ölçümle çelişki
- `unsupported_claim`: Kanıtı ya da kaynağı olmayan iddia; kanıtsız ilişkilendirme
- `invalid_cve`: Getirilen parçalarda olmayan CVE ya da olayın nedeni gibi sunulan CVE
- `invalid_citation`: Var olmayan, başka kayda ait (`for_alerts` içinde o kayıt yok) ya da iddiayı desteklemeyen kimlik. Bütün `source_ids` değerlerini tek tek kontrol et
- `overconfidence`: Tahmini doğrulanmış olay gibi sunan ya da bilinmeyeni gizleyen ifade
- `missing_content`: Eksik kayıt ya da boş bırakılmış zorunlu bilgi

Her sorun için kaydı (`alert_id`; raporun geneliyse `REPORT`), alanı, sorunu ve yapılacak düzeltmeyi yaz. Üslup tercihlerini sorun sayma.
Düzeltilmesi gereken sorun varsa `needs_revision` değeri `true`, yoksa `false` ve `issues` boş olsun. Sorun bulmak zorunda değilsin.
