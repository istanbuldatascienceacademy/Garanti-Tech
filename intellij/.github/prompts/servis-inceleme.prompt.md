---
description: Bir Java servis sınıfını kurum standartlarına göre inceler
mode: agent
---

# Servis incelemesi

1. Açık dosyadaki sınıfın hangi katmana ait olduğunu belirle.
2. `java-servis` standardına göre kontrol et:
   - Katman sınırı ihlali var mı?
   - Para tutarlarında `double` kullanılmış mı?
   - Dış çağrılarda zaman aşımı tanımlı mı?
   - Loglarda maskesiz kişisel veri var mı?
3. Bulguları şu biçimde ver:
   - **Bulgu** · dosya:satır · neden sorun · önerilen düzeltme
4. Kod DEĞİŞTİRME. Önce raporu ver ve onay bekle.
