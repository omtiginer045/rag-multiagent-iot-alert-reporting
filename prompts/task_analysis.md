# Görev: Analiz

Her kayıt için:
- `detector_prediction`: IDS'in tahmin ettiği sınıf ve bu sınıfın olasılığı, alert'teki gibi.
- `observed_evidence`: Tahmini değerlendirmek için en önemli ölçümler, en az 1, en çok $evidence_per_alert tane. Tahmini desteklemeyen ölçüm varsa onu da al.
- `interpretation`: Ölçümlerin ne anlama geldiği ve tahminle uyumu, en az 1, en çok $claims_per_alert iddia. Her `statement` tek bir iddia içersin.
- `uncertainty`: Neyin bilinmediği, yakın olasılıklı başka sınıflar ve doğrulamak için hangi bilginin gerektiği.

Batch için:
- `incident_correlation`: Kayıtlar arasında ilişki ancak alert'teki kanıt gösteriyorsa `supported` olur. Aynı batch'te bulunmak ya da benzer tahmin almak
  ilişki kanıtı değildir. Bilgi yetersizse `unknown` yaz.
