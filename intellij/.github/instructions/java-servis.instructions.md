---
applyTo: "**/*.java"
---

# Java servis kuralları

Yalnızca bir `.java` dosyasına dokunulduğunda yüklenir.

## Katmanlama

- `Controller` yalnızca `Service` çağırır; `Repository`'ye doğrudan erişmez.
- `Service` iş kuralını barındırır; HTTP tipleri buraya girmez.
- `Repository` yalnızca veri erişimi yapar; iş kuralı içermez.

## Poliçe ve prim

- Prim hesabı `PremiumCalculator` üzerinden geçer; serbest aritmetik yok.
- Zeyilname işlemleri idempotent olmalı; aynı istek iki kez işlenmemeli.
- Tarife sürümü her hesapta kayda geçer.

## Hata yönetimi

- İş kuralı ihlalleri `DomainException` türevleri ile bildirilir.
- Dış servis hataları yeniden denenir; hasar ihbarı asla kaybedilmez.
