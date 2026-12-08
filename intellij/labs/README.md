# Lab dosyaları

Bu klasörde üzerinde çalışacağınız iki kaynak dosya var. **İkisi de
bilerek hatalı.** Amaç kodu güzelleştirmek değil; Copilot'un kurum
talimatlarını gerçekten okuyup okumadığını görmek.

| Dosya | Hangi talimatı tetikler |
|---|---|
| `PoliceServisi.java` | `.github/instructions/java-servis.instructions.md` — yalnızca bir `.java` dosyası açıkken yüklenir |
| `police_sorgulari.sql` | `.github/instructions/veri-isleri.instructions.md` — `.sql` ve `.py` dosyalarında yüklenir |

Her ikisinde ayrıca `.github/copilot-instructions.md` geçerli; o dosya
**her isteğe** ekleniyor.

## Çalıştırma

İkisi de tek başına çalışır, kurulum gerektirmez.

```bash
javac -d /tmp/out labs/PoliceServisi.java && java -cp /tmp/out labs.PoliceServisi
```

`main` metodu aynı zeyilnameyi bilerek iki kez işliyor. Çıktıdaki prim
değerine dikkat edin.

```bash
sqlite3 :memory: < labs/police_sorgulari.sql
```

SQL dosyası şemasını, örnek verisini ve sorgularını birlikte taşıyor.
`sqlite3` yoksa dosyayı okumak yeterli — çalıştırmak şart değil.

## Nasıl kullanılır

1. Dosyayı IDE'de **açın** — `applyTo` talimatı ancak o zaman yüklenir.
2. Copilot'a sorun: *"bu dosya kurum standartlarımıza uyuyor mu?"*
3. Bulduklarını not alın.
4. Sonra dosyayı kapatıp aynı soruyu tekrar sorun. Cevap değişiyor mu?

Dördüncü adım labın asıl sorusu. Cevap değişiyorsa talimat dosyası
çalışıyor demektir; değişmiyorsa ya yüklenmemiştir ya da model zaten
o kuralı kendiliğinden biliyordur — ikisi çok farklı şeyler.

> Sorguların hepsi hatalı değil. Biri temiz. Aracın onu da işaretleyip
> işaretlemediğine bakın.
