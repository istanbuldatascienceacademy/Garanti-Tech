---
applyTo: "**/*.{sql,py}"
---

# Veri işleri kuralları

- Kişisel veri içeren tablolara sorgu maskeli görünüm üzerinden yapılır.
- Sağlık verisi analitik ortama kopyalanmaz; yalnızca toplulaştırılmış
  sonuç taşınır.
- Üretim verisiyle test yapılmaz; maskelenmiş kopya kullanılır.
