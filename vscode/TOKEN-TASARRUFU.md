# Token tasarrufu · en iyi uygulamalar

**Copilot, MCP ve token ekonomisi atölyesi · sigortacılık**

Bu belge atölyede ölçtüğümüz her şeyin eyleme dönmüş hâli. Her maddede
**kural**, **rakam** ve **nasıl doğrulanacağı** var. Rakamsız tavsiye
vermiyoruz — atölyenin tezi buydu.

---

## Otuz saniyeniz varsa

Etkisi büyükten küçüğe, beş kaldıraç:

| # | Kaldıraç | Mertebe |
|---|---|---|
| 1 | **Doğru modeli seçin** | **100×** |
| 2 | **Uzun bağlam eşiğini geçmeyin** | **2–5×** |
| 3 | **Önbelleği bozmayın** | **20×** |
| 4 | **Agent turunu kısaltın** | tur sayısıyla **karesel** |
| 5 | **İşi tamamlamaya taşıyın** | tamamlama **ölçülmüyor** |

Geri kalan her şey — talimat dosyaları, skill'ler, MCP şemaları — bu
beşinin yanında küçük kalır. Ama hepsi **her istekte** ödenir, o yüzden
birikir.

---

## Sıfırıncı kural: ölçmeden değiştirmeyin

Bu listedeki hiçbir madde, sizin kurumunuzda ölçülmeden uygulanmamalı.
Pakette dört ölçüm aracı var:

```bash
python cost/canli_izleme.py      # tur başına kredi, canlı
python cost/kabul_orani.py       # kabul oranı, iki tanımla birden
python cost/kabul_defteri.py     # agent koşuları için kredi ağırlıklı kabul
python cost/arac_kullanimi.py    # hangi araç kaç kere · kullanılmayan şemalar
```

> **Tasarruf tek başına başarı değildir.** Fatura düşerken kabul oranı
> da düşüyorsa tasarruf etmediniz, aracı kullanmayı bıraktınız. Her
> kesintinin yanına kabul oranını yazın.

---

## 1 · Model seçimi — 100×

**Kural:** işin zorluğuna göre model seçin, alışkanlığa göre değil.

**Rakam:** 100.000 girdi + 3.000 çıktı token'lık aynı iş için en ucuz ve
en pahalı model arasında **yüz kat** fark var ($0,0115 ↔ $1,1500).

**Pratik:**
- Biçim düzeltme, isim değiştirme, kalıp kod → en hafif model
- Mimari karar, çok dosyalı refaktör → güçlü model
- Varsayılanı hafif bırakın, ağırı **bilinçli** seçin

**Doğrulama:** `canli_izleme.py` çıktısındaki model adı ile krediyi
karşılaştırın. Aynı işi iki modelle koşturup farkı kendi gözünüzle görün.

> **Tuzak:** "Hep en güçlüyü kullanalım, garanti olsun" en pahalı
> varsayılandır ve çoğu işte fark yaratmaz.

---

## 2 · Uzun bağlam eşiği — 2–5×

**Kural:** eşiği bilin ve altında kalın.

**Rakam:** modele göre **100K / 200K / 272K** token eşikleri var; eşik
geçilince birim fiyat **2 ila 5 kat** zıplıyor. En sert örnek:

| Girdi | Maliyet |
|---|---|
| 99.000 token | **$0,0114** |
| 104.000 token | **$0,0595** |

**%5 daha çok token, %422 daha çok para.**

**Pratik:**
- **En ucuz modelin eşiği en erken ve en serttir.** "Hafif modele geç"
  tavsiyesi 100K'ya kadar doğrudur, sonrası tuzaktır.
- Agent modunda bağlam **kendiliğinden** büyüyüp eşiği aşar; kimse fark
  etmez. Tur sayısını sınırlayın.

**Doğrulama:** `canli_izleme.py` eşiği geçtiğinizde söylüyor.

---

## 3 · Önbellek — 20×

**Kural:** bağlamın baş kısmını sabit ve aynı sırada tutun.

**Rakam:** önbellekten okuma, normal girdinin **yirmide biri**
(Sonnet 5.5'te girdi $2,00 · önbellekli $0,10 · yazma $2,50).

**Başabaş noktası ikinci istektir:**

| İstek | Önbelleksiz | Önbellekli | |
|---|---|---|---|
| 1 | 1,00× | 1,25× | %25 zarar |
| 2 | 2,00× | 1,30× | %35 kazanç |
| 12 | 12,00× | 1,80× | %85 kazanç |

Tek zarar senaryosu: **yazıp hiç okumamak**, yani tek turluk sohbet.

**Önbelleği bozan şeyler — hepsi sahadan:**

| Ne | Etki |
|---|---|
| **BYOK (kendi API anahtarınız)** | Önbellek **sessizce kapanıyor**, ~5× maliyet |
| Oturum ortasında model değiştirmek | Yeni modelde soğuk başlangıç |
| MCP sunucu setini değiştirmek | Şemalar önek'te; sonrasının tamamı geçersiz |
| Yeni sohbet açmak | Önek soğur, yazma primi tekrar ödenir |
| Beş dakikadan uzun ara | Varsayılan TTL beş dakika — **çay molası önbelleği öldürür** |

**Pratik:**
- Sabit olan öne (talimatlar, araç şemaları), değişken sona (sorunuz)
- **Uzun ve pahalı bir oturumda** model, akıl yürütme seviyesi, yüklü
  skill'ler, MCP/araç seti ve ajan profilini **sabit tutun**
- Konu değişti → yeni sohbet (bağlam kirliliği önbellek kazancından ağır)
- Aynı iş üzerinde dönüyorsunuz → oturumda kalın

**Doğrulama:** SDK'nın `assistant.usage` olaylarındaki `cacheReadTokens`
ve `cacheWriteTokens`. Aynı soruyu iki kez sorun: ikincisinde
`cacheReadTokens` fırlamalı. Fırlamıyorsa önbellek çalışmıyor.

---

## 4 · Agent döngüsü — karesel

**Kural:** turu kısaltın; tur sayısı doğrusal değil **karesel** maliyet.

**Rakam:** her tur, kendisinden öncekilerin ürettiğini de taşıyor.

| Koşu | Gönderilen girdi | Maliyet |
|---|---|---|
| Tek sohbet turu | 20.000 | $0,0470 |
| 6 tur | 165.000 | $0,3720 |
| 12 tur | 438.000 | $0,9600 |
| 24 tur | 1.308.000 | $2,7840 |

**12 turluk bir koşu, tek sohbet turunun 20 katı.** Turu ikiye
katlıyorsunuz, maliyet üçe katlanıyor.

**Pratik:**

**`/compact` kullanın** — düzenli sıkıştırma ölçülmüş tasarruf veriyor:

| Her kaç turda bir | Toplam | Tasarruf |
|---|---|---|
| 6 | 330.000 | **%22** |
| 4 | 294.000 | **%30** |
| 3 | 276.000 | **%34** |

**Plan kipini kullanın.** Döngüyü başlatmadan planı görün. Yanlış planla
başlayan 12 turluk koşu, doğru planla başlayan 4 turluk koşudan beş kat
pahalı — ve sonucu da kötü.

**Araç sonuçlarını kısa tutun.** Bir aracın döndürdüğü her şey bağlama
giriyor ve **oturumun kalan her turunda** tekrar faturalanıyor. Gereksiz
ayrıntı döndüren bir araç, karesel büyümenin motorudur.

**Doğrulama:** `canli_izleme.py` tur başına artışı gösteriyor.
`kabul_defteri.py` ise o harcamanın karşılığını aldınız mı söylüyor.

---

## 5 · Yüzey seçimi — tamamlama ölçülmüyor

**Kural:** tamamlamanın yapacağı işi sohbete taşımayın.

**Rakam:** kod tamamlama **hiç ölçülmüyor** — kredi yakmıyor. Sohbet ve
agent yakıyor.

**Pratik:**
- Değişken adı, getter, kalıp kod, basit dönüşüm → tamamlama, bedava
- Çok dosyalı değişiklik, açıklama, karar → sohbet
- Bedavayı paralıya çevirmek, farkında olmadan yapılan en yaygın israf

> **Ama dikkat:** bu yüzey bedava **ve ölçülüyor**; pahalı yüzeyin kabul
> oranı ise **hiç ölçülmüyor.** Kurumların çoğu bedava olanı optimize
> edip pahalı olanı görmezden geliyor. `kabul_defteri.py` bu boşluğu
> kapatmak için var.

---

## 6 · Bağlam dosyaları

Üç mekanizmanın maliyeti **ne zaman** ödendiğine göre farklı:

| Mekanizma | Ne zaman ödenir |
|---|---|
| `copilot-instructions.md` · `AGENTS.md` | **Her istekte**, tamamı |
| `instructions/*.instructions.md` + `applyTo` | Eşleşen dosya bağlamdayken |
| `skills/<ad>/SKILL.md` | Her istekte **yalnızca açıklaması** |

**Kural:** always-on dosyayı acımasızca kısa tutun.

**Rakam:** bu paketteki `copilot-instructions.md` **179 token**;
`.github` toplamı IntelliJ'de 1.263, VS Code'da 1.471.

**Pratik:**
- Always-on dosyada yalnızca **her istekte geçerli olan** kurallar
  dursun. 2.000 token'ı aşan talimatlar zaten daha düşük dikkat ağırlığı
  alıyor — uzun yazmak etkiyi azaltıyor.
- Teknolojiye özgü kuralları `applyTo` dosyalarına taşıyın. Uzun tek bir
  dosya yerine **kısa bir kök dosya + yol bazlı talimatlar** daha iyi
  sonuç veriyor.
- `applyTo` **deponuzdaki dosyalarla değil, bağlamdaki dosyalarla**
  eşleşir. Depoda bin `.java` olması hiçbir şey yüklemez.
- `applyTo` JetBrains'te **önizleme**; kritik bir kuralı ona emanet
  etmeyin. Güvenlik kuralları always-on dosyada veya **testte** dursun.

> **En önemlisi:** talimat dosyası bir **hatırlatmadır**, kontrol değil.
> Kontrol kodda, testte, log filtresindedir.

---

## 7 · Skill'ler

Skill'ler **kademeli açılım** ile yükleniyor:

| Kademe | Ne | Ne zaman | Bedel |
|---|---|---|---|
| 1 · Keşif | `name` + `description` | **Her istekte** | ~100 token/skill |
| 2 · Etkinleşme | SKILL.md gövdesi | Tetiklenince | <5.000 önerilen |
| 3 · Çalıştırma | `references/`, scriptler | Okununca | okunana kadar 0 |

**Kural: gövde, açıklamanın en az 5 katı olmalı.**

Mekanizmanın tasarımı ~100 token açıklamaya karşı 5.000 token gövde
varsayıyor — **50 kat**. Gövdeniz açıklamanızdan küçükse, kademeli açılım
adına her istekte fazladan para ödüyorsunuz.

**Başabaş:** açıklama `d`, gövde `b`, tetiklenme oranı `p` ise skill,
içeriği always-on talimata koymaya göre `p < 1 − d/b` olduğunda kazanır.
Gövde açıklamadan küçükse (`d > b`) **hiçbir oranda kazanmaz.**

**Pratik:**
- Küçük bir kural skill olmaz → talimat dosyasına koyun
- 20 skill × ~100 token = **2.000 token her istekte**; bu paketin tüm
  `.github` toplamından büyük
- Açıklama en fazla 1.024 karakter; gövde için 500 satır önerilen tavan
- **Otomatik çağırma konusunda karar verin.** `disable-model-invocation:
  true` ise skill yalnızca `/skill-adi` ile yükleniyor ve açıklamadaki
  tetikleme dili işe yaramıyor. Ya satırı silin, ya açıklamayı birkaç
  kelimeye indirin. İkisi birden en kötü seçenek.
- Ağır bir skill için `context: fork` — yalıtılmış alt-ajan bağlamında
  çalışır, ana oturumun bağlamını şişirmez
- Aynı adda skill'lerde proje düzeyi, kişisel olanı **sessizce gölgeler**

---

## 8 · Ajanlar

İki ayrı şey aynı adla anılıyor, karıştırmayın:

| | `.agent.md` | `AGENTS.md` |
|---|---|---|
| Nerede | `.github/agents/` | Depo kökü veya klasör başına |
| Ne zaman yüklenir | **Seçilince veya çağrılınca** | **Her agent koşusunda** |
| Bağlam | **Ayrı bağlam penceresi** | Sistem bağlamının parçası |

**Kural: `AGENTS.md` acımasızca yalın olsun.**

**Rakam:** tipik bir agent koşusunda sistem istemi + `AGENTS.md` ~3.000
girdi token, ve bu **her koşuda** yükleniyor. Bir ekip `AGENTS.md`'yi 900
token'a indirince koşu başına maliyet gözle görülür düştü.

**Özel ajanlar (`*.agent.md`) aslında bir tasarruf aracı:** her istekte
değil, yalnızca seçilince yükleniyorlar ve **ayrı bağlam penceresinde**
çalışıyorlar. Yani ağır bir rolü ana oturumun bağlamından çıkarmanın yolu.

**Pratik:**
- Uzmanlaşmış ajan dosyası için önerilen tavan **~1.000 token**, tipik
  500–800
- Rolü ajan dosyasına, ayrıntıyı skill'e koyun — ajan dosyası yalın kalsın
- Agent kipinde **her model çağrısında büyüyen bağlam yeniden
  gönderiliyor**; ajanların pahalı olmasının sebebi bu
- Girdiyi 100.000'den 20.000'e indirmek girdi maliyetini **%80** kesiyor

---

## 9 · MCP sunucuları

**Kural: bağlı olmak kullanmakla aynı şey değil — ama aynı parayı ödüyor.**

**Rakam:** araç şemaları sunucu bağlı olduğu **sürece** her isteğe
ekleniyor:

| Bağlı sunucu | Şema | Her istekte |
|---|---|---|
| 1 | 8 | ~720 token |
| 3 | 24 | ~2.160 token |
| 10 | 80 | ~7.200 token |

Reasürans sorusu sormasanız bile reasürans aracının şeması o istekte
duruyor.

**Pratik:**
- **Bugün kullanmadığınız sunucuyu kapatın** — ve hangisi olduğunu
  `arac_kullanimi.py` ile ölçün, tahmin etmeyin
- Araç sonuçları kısa olsun; sonuç bağlama girer ve oturum boyunca kalır
- Az araç, kısa açıklama, derli toplu sonuç. **"Daha az döndür" bir üslup
  tercihi değil, maliyet kararıdır.**
- Sunucu setini oturum ortasında değiştirmek önbelleği bozar

**Ama tersi de doğru:** sunucu olmadan 2.000 token'lık belgeyi sohbete
yapıştırıyorsunuz; sunucuyla model 200 token'lık tam ihtiyacını çekiyor.
**Başabaş: bir sunucu, şemalarının maliyetinden fazla bağlam tasarrufu
sağlıyorsa kârdadır.**

---

## 10 · Bütçe ve görünürlük

**Kural: durdurma anahtarının açık olduğunu varsaymayın.**

- Kullanıcı düzeyi bütçe **her zaman** sert durdurur
- Maliyet merkezi / organizasyon / kuruluş bütçeleri yalnızca
  **"Stop usage when budget limit is reached"** açıksa durdurur —
  ve bu **varsayılan olarak KAPALI**
- Bütçe dolduğunda satır içi tamamlama çalışmaya devam eder

**Doğrulama:** kendi kurumunuzdaki kapsamı ve anahtarın durumunu
**bugün** kontrol edin. Lab 4.5 tam bunun için var.

---

## Yapmayın

| Anti-pattern | Neden |
|---|---|
| Her şeyi always-on talimata yığmak | Her istekte ödenir, 2.000 token üstü dikkat kaybeder |
| Küçük kuralı skill yapmak | Açıklama gövdeden pahalıysa daima zarar |
| Tüm MCP sunucularını bağlı bırakmak | Kullanmadığınız şemalar her istekte faturalanır |
| Tamamlamanın işini sohbete taşımak | Bedavayı paralıya çevirmek |
| Planı görmeden agent başlatmak | Yanlış planla 12 tur, doğru planla 4 turdan 5× pahalı |
| Oturum ortasında model/sunucu değiştirmek | Önbellek sonrasının tamamı için bozulur |
| BYOK'u habersiz açmak | Önbellek sessizce kapanır, ~5× |
| Kabul oranına bakmadan tasarruf ilan etmek | Fatura da kabul oranı da düşüyorsa kullanımı bıraktınız |
| Yalnızca sayıya göre kabul oranı raporlamak | Ucuz başarıları sayar, pahalı israfı gizler |

---

## Yarın yapacağınız beş şey

1. `arac_kullanimi.py` çalıştırın, **hiç çağrılmayan sunucuyu kapatın**
2. `copilot-instructions.md`'nizi okuyun; her istekte geçerli olmayan her
   satırı `applyTo` dosyasına taşıyın
3. Skill'lerinizin gövde/açıklama oranını ölçün; 5 katın altındakileri
   talimata çevirin
4. Kurumunuzdaki bütçe kapsamını ve **durdurma anahtarının** durumunu
   öğrenin
5. `kabul-defteri.csv`'yi açın ve **bugünden** doldurmaya başlayın —
   altı ay sonraki soruya cevap ancak bugün kaydetmeye başlarsanız var
   olur, çünkü `assistant.usage` olayları geçicidir

---

## Bir ölçüm uyarısı

SDK sürümüne göre `assistant.usage` olaylarındaki `inputTokens`,
`cacheReadTokens` ve `cacheWriteTokens` değerlerini **zaten içeriyor
olabilir.** İçeriyorsa ve siz ayrıca toplarsanız token'ları iki kez
sayarsınız: toplam şişer, maliyet şişer, uzun bağlam eşiği olması
gerekenden erken tetiklenir.

**Doğrulaması tek ölçüm:** bir tur koşturun ve `inputTokens` ile
`cacheReadTokens + cacheWriteTokens` toplamını karşılaştırın. İlki
ikinciden büyük veya eşitse içeriyor demektir.

---

**Sorularınız için:** Zekeriya Beşiroğlu · Zekeriya.besiroglu@istdsa.com
