---
name: surum-kontrol
description: Bir dağıtım tarihinin kurum takvimine uygunluğunu kontrol eder ve kapalıysa gerekçesini aktarıp en yakın uygun iş gününü önerir. Kullanıcı üretime çıkış, dağıtım veya sürüm tarihi sorduğunda kullan.
disable-model-invocation: true
---

# Sürüm kontrolü

1. `dagitima_uygun_mu` aracını hedef tarihle çağır.
2. Kapalıysa gerekçeyi AYNEN aktar, kendin yorum ekleme.
3. Kapalıysa en yakın uygun iş günü için aracı yeniden çağır.
4. Sonucu tek paragrafta özetle: tarih, durum, gerekçe, alternatif.
