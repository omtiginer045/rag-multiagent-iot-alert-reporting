# Görev: Risk ve öneri

Her kayıt için:
- `risk_assessment`: Kanıta dayalı seviye (`low`, `medium`, `high`; değerlendirilemiyorsa `undetermined`) ve kısa gerekçe. Varlık bilgisi olmadığından
  gerçek etkinin bilinmediğini dikkate al.
- `recommended_actions`: En az 1, en çok $actions_per_alert uygulanabilir adım; önce doğrulama, sonra savunma. `condition` alanına adımın hangi koşulda uygulanacağını
  ya da önce neyin doğrulanması gerektiğini yaz. Hizmeti kesebilecek adımları koşulsuz önerme.
- `cve_candidates`: Ortak kurallara uyan CVE adayları. `applicability` alanına hangi ürün ya da sürümün doğrulanması gerektiğini yaz.

Batch için:
- `risk_priorities`: Yedi kaydın inceleme sırası; `rank` 1'den 7'ye kadar tam sayıdır, 1 en önceliklidir ve her sıra bir kez kullanılır.
