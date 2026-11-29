---
name: servis-inceleme
description: Bir Java servis sınıfını kurum standartlarına göre inceler. Katman ihlali, para tipinde double kullanımı, eksik zaman aşımı ve loglarda maskesiz kişisel veri arar. Kullanıcı bir servisi incelemek, gözden geçirmek veya standartlara uygunluğunu sormak istediğinde kullan.
disable-model-invocation: true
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
