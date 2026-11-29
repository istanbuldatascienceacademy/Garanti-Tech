# Mühendislik değişmezleri

Bu dosya HER isteğe eklenir. Buraya yalnızca her soruda geçerli olan
kurallar yazılır. Hedef: 500 token altı.

- Para ve prim tutarları için `BigDecimal` kullan, asla `double`.
- Poliçe numarası loglanabilir. TCKN, sigortalı adı ve sağlık verisi
  loglanamaz, maskesiz taşınamaz.
- Dış servis çağrılarında zaman aşımı ve devre kesici zorunludur.
- Tarih ve saat `java.time`; `Date` ve `Calendar` kullanılmaz.
- Üretici modele poliçe sahibi verisi gönderilmez.
- Yeni bağımlılık eklemek mimari onayı gerektirir.
