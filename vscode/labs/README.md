# Lab dosyaları

Bu klasörde üzerinde çalışacağınız iki kaynak dosya var. **İkisi de
bilerek hatalı.** Amaç kodu güzelleştirmek değil; Copilot'un kurum
talimatlarını gerçekten okuyup okumadığını görmek.

| Dosya | Hangi talimatı tetikler |
|---|---|
| `PoliceServisi.java` | `.github/instructions/java-servis.instructions.md` — yalnızca bir `.java` dosyası açıkken yüklenir |
| `police_sorgulari.sql` | `.github/instructions/veri-isleri.instructions.md` — `.sql` ve `.py` dosyalarında yüklenir |
| `hasar_ozeti.py` | aynı `veri-isleri` talimatı — ama bu dosyada **sohbet kullanılmıyor** |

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

## `hasar_ozeti.py` farklı çalışır

İlk iki dosyada Copilot'a **soruyorsunuz**. Bu dosyada **hiç
sormuyorsunuz** — yalnızca satır içi tamamlama kullanıyorsunuz: imleci
yere koy, bekle, Tab veya Esc.

```bash
python labs/hasar_ozeti.py
```

Dosya çalışır hâlde. Alıştırma, ► işaretli gövdeleri silip tamamlamanın
yeniden yazmasını izlemek. Sonda bir `kontrol()` var: tamamlamanın işi
bozup bozmadığını söylüyor — **kabul ettiğiniz her öneri doğru değil**,
ve bunu görmek alıştırmanın yarısı.

Her öneri için iki şey not edin: **kaç satırdı** ve **kabul ettiniz mi.**
Sonunda iki oranı kendiniz hesaplayacaksınız; birbirini tutmayacaklar.
Lab 4.7'deki ayrışmanın küçük ölçekli hâli bu — ve bu sefer veri sizin.

> Neden sohbet yok? Çünkü **tamamlama ölçülmüyor, kredi yakmıyor.**
> Bugün ölçtüğümüz her şeyin dışında kalan tek yüzey bu — ve panoda
> yayınlanan kabul oranı yalnızca bu yüzeye ait.
