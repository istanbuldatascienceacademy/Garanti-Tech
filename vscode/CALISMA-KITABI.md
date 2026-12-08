# Çalışma kitabı

**Copilot, MCP ve Token Ekonomisi · sigortacılık · VS Code**
Bir günlük atölye · Kasım 2026

> Bağlam bir bütçedir. Ne gönderdiğiniz, neyi açtığınız, ne ödediğiniz —
> ve artık: koşu sürerken ne gördüğünüz.

Bu kitap günün akışını izler: her bölümde önce konunun özeti, hemen ardından
o konunun labı. Bütün lab adımları **VS Code**
için yazıldı.

---

## Kasım 2026'da ne değişti

Bu atölye Temmuz 2026 fiyat tablosuyla kurulmuştu. Dört şey değişti ve
üçü doğrudan sizin kararlarınızı değiştiriyor.

| | Önce | Kasım 2026 |
|---|---|---|
| **Model seçimi farkı** | 25 kat | **100 kat** |
| **Önbellek kazancı** | 10 kat | **20 kata kadar** |
| **Uzun bağlam eşiği** | tek rakam: 272K | **modele göre 100K / 200K / 272K** |
| **Harness** | tek çalışma zamanı | **Copilot harness varsayılan** · Local Şubat 2027'de kalkıyor |
| **Prompt dosyaları** | `/komut` ile çalışırdı | **Copilot harness yüklemiyor** — skill'e dönüşüyor |

Bunlara ek olarak iki yeni araç geldi ve günün dördüncü bölümü tamamen
onların üzerine kurulu:

- **Copilot SDK canlı olay yayıyor** — koşu sürerken token ve kredi görmek
  artık mümkün.
- **Bütçeler** — kullanıcı düzeyinde sert durdurma, kurum düzeyinde uyarı.

> [!IMPORTANT]
> Fiyatlar değişiyor. Bu kitaptaki tablo **24 Kasım 2026** tarihli. Kuruma
> rakam götürmeden önce `cost/calculator.py` içindeki `RATES` sözlüğünü
> GitHub Docs'taki güncel sayfayla karşılaştırın.

---

## Nasıl kullanılır

| | |
|---|---|
| **Konu özetleri** | Anlatım sırasında takip edin, sonrasında tekrar okuyun |
| **Lab adımları** | Komutları çalıştırın, beklenen çıktıyla karşılaştırın |
| **Kendinize sorun** | Her bölüm sonunda; cevaplar kapanışta kullanılacak |

Her lab adımında üç şey var: ne yaptığınız, komut veya ekran yolu ve
**görmeniz gereken çıktı**. Gördüğünüz çıktı yazandan farklıysa devam
etmeyin.

**Kurulum tek komut:**

```bash
bash kurulum.sh
```

Sanal ortamı kurar, paketleri yükler, 73 testi çalıştırır, MCP sunucusunu
dener ve **MCP yapılandırmasını doğru yere kendisi yazar** (varsa önceki
dosyayı yedekler, başka sunucularınızı korur). Birden fazla kez
çalıştırmak zararsız.

---

## Günün akışı

| Saat | Bölüm | Anlatım | Lab | |
|---|---|---|---|---|
| 09:30–11:00 | [1 · Ne gönderiyorsunuz](#bolum1) | 45 dk | 45 dk | Talimat dosyaları |
| 11:15–12:45 | [2 · Neyi açıyorsunuz](#bolum2) | 30 dk | 60 dk | MCP ve sınırlar |
| 13:45–15:00 | [3 · Ne ödüyorsunuz](#bolum3) | 30 dk | 45 dk | Token ekonomisi, agent döngüsü |
| 15:15–16:30 | [4 · Ne görüyorsunuz](#bolum4) | 25 dk | 50 dk | **Canlı izleme, bütçe ve kabul oranı** |
| 16:30–17:15 | [5 · Ne karar veriyorsunuz](#bolum5) | 15 dk | 30 dk | Kaldıraçlar, politika taslağı |

Öğle arası **12:45–13:45**. Adım adım lab kılavuzu ayrı belgede:
`LAB-KILAVUZU.md`

---

<a id="bolum1"></a>

# Bölüm 1 — Ne gönderiyorsunuz

## Konu özeti

Copilot'un davranışını repodaki dosyalarla yönetiyorsunuz. Dört dosya türü
var ve aralarındaki fark *ne yaptıkları* değil, **ne zaman yüklendikleri**.

| Dosya | Ne zaman yüklenir | Copilot harness'ta |
|---|---|---|
| `copilot-instructions.md` · `AGENTS.md` | Her istekte | Destekli |
| `*.instructions.md` + `applyTo` | Dosya eşleşince | Destekli |
| `*.agent.md` (özel ajan) | Ajan seçicisinden | Destekli · `.github/agents/` |
| **Agent skill** (`SKILL.md`) | Açıklaması eşleşince ya da `/` ile | Destekli · `.github/skills/` |
| `*.prompt.md` | — | **Yüklenmiyor** |

> [!CAUTION]
> **Bu, atölyenin önceki hâlinden en büyük sapma.** VS Code Kasım
> 2026'da **Copilot harness**'a geçti ve bu harness `*.prompt.md`
> dosyalarını yüklemiyor. Eski *Local harness* hâlâ yüklüyor, ama
> **Şubat 2027'de kalkıyor.**
>
> Prompt dosyalarının karşılığı **skill**:
> `.github/skills/<ad>/SKILL.md`
>
> Kurumunuzda kaç prompt dosyası olduğunu bilmiyorsanız bugün
> öğreneceksiniz: komut paleti → **Chat: Open Customizations** →
> **Migrations**.

> [!NOTE]
> **`AGENTS.md` de okunuyor.** Depo kökünde, çalışma dizininde ve
> ajanın dokunduğu dosyalara giden yollardaki `AGENTS.md` dosyaları
> birleştirilerek yükleniyor. Yani iç içe `AGENTS.md` koyarak klasör
> bazlı talimat verebiliyorsunuz — ama her biri bağlamda yer kaplıyor.

### Her satırın bir bedeli var

`copilot-instructions.md`'ye yazdığınız her satır, ekipteki herkesin
sorduğu her soruya ekleniyor. 140 kişilik bir BT ekibi için somut hesap:

| | |
|---|---|
| 140 kişi × günde 4 istek × 21 gün × 1.000 fazla token | **11,8 milyon token/ay** |
| Hafif modelde (GPT-6 Luna) | $1,18/ay · $14/yıl |
| Dengeli modelde | $23,52/ay · $282/yıl |
| Güçlü modelde (GPT-6 Astra) | $117,60/ay · $1.411/yıl |

Alt sınır görmezden gelinecek kadar küçük, üst sınır utandıracak kadar
büyük. Bu dosyaların yıllarca kabararak hayatta kalmasının sebebi bu.

### Satır satır denetim

Her satır için tek bir soru: *ekibimin sorduğu soruların yüzde kaçında bu
satır gerçekten gerekli?*

| Cevap | Satır nereye ait |
|---|---|
| %80 ve üstü | Burada kalır |
| %20 – %80 | `instructions/` + `applyTo` |
| %20 altı | `.github/skills/<ad>/SKILL.md` — istendiğinde çağrılır |

**Hedef:** her istekte yüklenen dosya 500 token altında.

### Sigortacılıkta hangi satır nereye

| Kural | Nereye | Neden |
|---|---|---|
| "Prim tutarları `BigDecimal`" | Her isteğe | Her katmanda geçerli |
| "TCKN loglanamaz" | Her isteğe | İhlali pahalı, hatırlatması ucuz |
| "Zeyilname idempotent olmalı" | `**/*.java` | Yalnızca Java'da anlamlı |
| "Sağlık verisi analitiğe kopyalanmaz" | `**/*.{sql,py}` | Veri işlerinde geçerli |
| "Kod inceleme kontrol listesi" | `skills/` | İstendiğinde |

### Bu dosya kod mu, politika mı?

Dosya kod gibi davranıyor — repoda duruyor, PR'la değişiyor. Ama politika
gibi sonuç doğuruyor: bir kişinin eklediği satır, herkesin her sorusunun
maliyetine giriyor.

Sigorta şirketinde bir ek soru daha var: **bu dosya bir kontrol mü?**
"TCKN loglanamaz" satırı bir hatırlatmadır, bir denetim kontrolü değildir.
Modelin ona uyacağını garanti etmez. Denetim kontrolü kodda, testte ve
log filtresinde olur.

---

## Lab 1 · 45 dakika

**Hedef:** Copilot'un davranışını dosyayla yönetmek ve VS Code'un
bunlardan hangisini gerçekten okuduğunu **ölçerek** görmek.

### 1.1 Önce ölçün

Sohbet panelini açın (sağ kenar çubuğundaki Copilot ikonu), **Agent**
kipinde olduğunuzu doğrulayın ve hiçbir dosyaya bakmadan sorun:

```
Bu projede prim tutarları için hangi tipi kullanmalıyım?
```

**Görmeniz gereken:** genel bir cevap — *"BigDecimal genelde iyi bir seçim
ama duruma göre değişir"* gibi. Cevabı bir yere yazın.

> Talimat dosyasını önce eklerseniz farkı hiç göremezsiniz. **Önce ölç,
> sonra değiştir** — bugün yapacağınız her ölçümde bu sıra geçerli.

### 1.2 Talimat dosyasını okuyun, tekrar sorun

`.github/copilot-instructions.md` dosyasını açıp okuyun. Altı değişmez var.

Sonra **yeni bir sohbette** (panelin üstündeki **+**) birebir aynı soruyu
sorun.

**Görmeniz gereken:** kesin bir cevap — `BigDecimal`, asla `double`.

> [!WARNING]
> **Yeni sohbet şart.** Aynı sohbette sorarsanız ilk cevap hâlâ bağlamda
> durur ve ikincisi kirlenir. Bölüm 3'te aynı hata bütün ölçümünüzü bozar.

### 1.3 Dosyaları tartın

VS Code'da **Terminal** panelini açın (`` Ctrl+` ``) ve ortamı **bir
kez** hazırlayın — kılavuzdaki bütün `python` komutları buna bağlı:

```bash
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
python -c "import sys, mcp; print(sys.executable)"
```

Son komut `.venv` içindeki yolu basmalı.

> **Satır başında `(.venv)` görünmesi gerekmiyor.** O sadece bir süs ve
> conda kullanıyorsanız `(base)` tarafından eziliyor. Tek geçerli kanıt
> basılan yoldur. `python` komutu macOS'ta etkinleştirmeden önce **hiç
> bulunmaz.**
>
> VS Code Python eklentisi kuruluysa ve yorumlayıcıyı seçtiyseniz yeni
> terminaller ortamı kendiliğinden etkinleştiriyor
> (`python.terminal.activateEnvironment`). Yine de doğrulama komutunu
> bir kez çalıştırın.

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import estimate_tokens
from pathlib import Path
t=0
for f in sorted(Path('.github').rglob('*.md')):
    n=estimate_tokens(f.read_text()); t+=n
    print(f'{n:>6} token  {f}')
print(f'{t:>6} token  TOPLAM')
"
```

**Görmeniz gereken:**

```
   237 token  .github/agents/analist.agent.md
   179 token  .github/copilot-instructions.md
   231 token  .github/instructions/java-servis.instructions.md
    94 token  .github/instructions/veri-isleri.instructions.md
   292 token  .github/skills/analist/SKILL.md
   262 token  .github/skills/servis-inceleme/SKILL.md
   176 token  .github/skills/surum-kontrol/SKILL.md
  1263 token  TOPLAM
```

Dikkat edilecek rakam **179**: her isteğe eklenen tek şey o. Kalan 1.084
token ya koşula bağlı yükleniyor ya da hiç yüklenmiyor.

Şimdi **kendi reponuzda** aynı komutu çalıştırın. Çoğu kurumda rakam üç ila
on kat büyük çıkıyor.

| | Sizin rakamınız |
|---|---|
| `copilot-instructions.md` | |
| `.github/` toplamı | |

### 1.4 applyTo farkını ölçün

`.github/instructions/java-servis.instructions.md` dosyasının başındaki
`applyTo` satırına bakın. Sonra iki test — **her biri ayrı yeni sohbette**:

1. `labs/police_sorgulari.sql` açın, sorun: *Bu dosya kurum
   standartlarımıza uyuyor mu?*
2. `labs/PoliceServisi.java` açın, **aynı** soruyu sorun

İki dosya da pakette hazır ve ikisi de bilerek hatalı.

**Görmeniz gereken:** iki cevap da maskesiz kişisel veriyi yakalıyor —
o kural her isteğe ekleniyor. Ama yalnızca ikinci cevap
Controller/Service/Repository katmanlarından ve zeyilname
idempotentliğinden bahsediyor; o kural ancak `.java` açıkken yükleniyor.

Sorguların hepsi hatalı değil — biri temiz. Araç onu da işaretlediyse
not alın.

<details>
<summary>Fark göremiyorsanız</summary>

`applyTo` VS Code'da desteklenen bir özellik, önizleme değil.

Kontrol: komut paleti → **Chat: Open Customizations** → hangi talimat
dosyalarının yüklendiğini orada görebilirsiniz.

Çalışmıyorsa bu adımı atlamayın, **not alın**: o zaman o 325 token hiç
okunmuyor demektir ve 1.3'teki tablo sizin için farklı okunur. Bu, Bölüm
5'te yazacağınız politikanın girdisi.

</details>

### 1.5 Prompt dosyalarını deneyin

Bir `.java` dosyası açıkken sohbete yazın:

```
/servis-inceleme
```

**Görmeniz gereken:** eğik çizgiyi yazdığınızda açılan listede
`servis-inceleme`, `surum-kontrol` ve `analist`.

#### Kendi skill'inizi yazın

Haftada en az bir kez tekrarladığınız bir işi seçin. `.github/skills/`
altına yeni dosya oluşturun:

```markdown
---
description: Hasar ihbarı akışı için PR açıklaması yazar
mode: agent
---

# PR açıklaması

1. Değişen dosyaları incele.
2. Şu başlıklarla bir açıklama yaz:
   - Ne değişti (madde madde)
   - Hangi poliçe/hasar akışını etkiliyor
   - Nasıl test edildi
3. Kod değiştirme. Sadece metni ver.
```

Üç kural: **çok adımlı**, **açık çıktı biçimi**, **sonunda bir duruş**.

### 1.6 Analist ajanını deneyin

Kasım 2026 ile **özel ajanlar** standart. Repoda iki
biçim birlikte duruyor, çünkü hangisinin sizin sürümünüzde çalıştığını
bilmiyoruz:

- `.github/agents/analist.agent.md` — özel ajan
- `.github/skills/analist/SKILL.md` — aynı davranışın skill karşılığı

Önce ajanı deneyin: sohbet panelindeki **Agent** açılır listesini açın,
`analist` görünüyorsa seçin. Görünmüyorsa sohbete `/analist` yazın.

Sonra sırayla sorun:

```
Reasürans limit kuralları nerede tanımlı ve ne diyor?
```

```
Bana bir hasar servisi sınıfı yaz.
```

**Görmeniz gereken:** ikincisini **reddetmeli**.

#### Hangisini kullandığınız maliyeti değiştiriyor

| | Prompt dosyası | Özel ajan |
|---|---|---|
| Davranış sınırı | Var | Var |
| **Araç erişimini kısıtlama** | Yok | **`tools` listesi ile var** |
| Ne kadar sürer | O sohbet boyunca | Ajan seçili olduğu sürece |

İkinci satır Bölüm 3'ün konusu: `tools` listesi her turda daha küçük bağlam
demek. Özel ajan sizde çalışıyorsa elinizde fazladan bir kaldıraç var.

| | Notunuz |
|---|---|
| `analist` Agent listesinde çıktı mı? | |
| `/analist` çalıştı mı? | |

### Lab 1 çıktıları

- [ ] 1.1 ve 1.2'deki iki cevap yazılı, fark görüldü
- [ ] `.github/` tartıldı; her isteğe giden rakam biliniyor
- [ ] `applyTo` denendi; çalışıp çalışmadığı **not alındı**
- [ ] Kendi `SKILL.md` dosyanız `/komut` ile çalıştı
- [ ] Analist ajanı veya promptu denendi, reddedişi görüldü

---

## Kendinize sorun

1. Kurumunuzda bu dosyaları kim yazar ve kim onaylar? Bir geliştiricinin
   eklediği satır herkesin maliyetine giriyor. **Bu dosya kod mudur,
   politika mıdır?**

2. Harness geçişine ne kadar yaslanmalı? "TCKN loglanamaz" satırı
   bir **kontrol** mü, bir **hatırlatma** mı? Denetçiye hangisini
   söyleyeceksiniz?

| | Notunuz |
|---|---|
| Dosyanın sahibi | |
| Harness geçiş kararı | |

---

<a id="bolum2"></a>

# Bölüm 2 — Neyi açıyorsunuz

## Konu özeti

MCP (Model Context Protocol), modelin dış dünyayla konuşması için standart
bir arayüz. Üç şey sunuyor: **tools**, **resources**, **prompts**.

> [!IMPORTANT]
> **Copilot yalnızca tools kullanıyor.** Resources ve prompts
> desteklenmiyor — ve size bunu kimse söylemez. Hata almazsınız, sadece
> beklediğiniz şey olmaz.

### Sigortacılıkta dört kritik nokta

**Bir — yerel çalışmak, içeride kalmak değildir.**

1. Aracın döndürdüğü her şey bağlama giriyor — girmek zorunda, model onun
   üzerinde akıl yürütecek
2. Bağlam model sağlayıcısına gidiyor — bu turda ve sonraki her turda
3. Dolayısıyla araç bir **veri yolu**

**İki — onay akışı denetim izidir.**

| Seçenek | Ne elde edersiniz |
|---|---|
| Her çağrıda onay | Her kullanım, bir insanın belirli bir anda verdiği karar |
| Allow All açık | Kararların kaydı, faaliyetin kaydına dönüşür |
| Orta yol | Salt-okunur araçlar otomatik; yazanlar asla |

**Üç — onaylı liste, serbest kurulum değil.**

Bir onayın yanıtlaması gereken üç soru: **ne döndürüyor** (hangi alanlar,
kişisel veri var mı), **kim sahibi**, **kim bağlayabilir**.

**Dört — VS Code'da yapılandırma görünür. Ve yayılır.**

VS Code MCP'yi **repodaki** bir dosyadan okuyor: `.mcp.json`. Bu,
IntelliJ'e göre açık bir kazanç:

| | VS Code (`.mcp.json`) | IntelliJ (IDE ayarı) |
|---|---|---|
| Ekiple paylaşılır | **Evet** | Hayır |
| PR'da incelenir | **Evet** | Hayır |
| Git geçmişi var | **Evet** | Hayır |
| Denetçiye gösterilir | **Evet** | Toplanması gerekir |

Ama kazancın bedeli var ve sigortacılıkta bu bedel konuşulmadan
geçilmemeli:

> [!CAUTION]
> **Yapılandırmayı commit etmek, sunucuyu dağıtmaktır.** `.mcp.json`
> repoya girdiğinde takımdaki herkesin makinesinde o `stdio` sunucusu
> tanımlanmış oluyor. Güvenilen bir çalışma alanında ayrı bir MCP onayı
> sorulmadan başlayabiliyor.
>
> IntelliJ'de soru *"kim bağlamış, nasıl öğreneceğiz"* idi. Burada soru
> **"kim inceleyecek, neye bakacak"**.

Pratik sonuç: VS Code'da inceleme mekanizması **zaten var** — PR. Eksik
olan, o PR'da neye bakılacağının yazılı olması. Bölüm 5'te ikinci
grubun ödevi bu.

### Bu sunucu bilerek poliçe sahibi verisi döndürmüyor

Sigorta şirketine MCP sunucusu yazarken ilk akla gelen fikir genelde
yanlış olanıdır. "Müşteri 360" veya "hasar dosyası getir" teknik olarak
kolaydır ve **sağlık verisini, hasar geçmişini, TCKN'yi** binadan çıkan
bir bağlam penceresine koyar.

Bu sunucu bunun yerine mühendislik standartlarını, dahili servis
kataloğunu, reasürans limitlerini ve sürüm takvimini açıyor. Katalog bir
servisin kişisel veri **içerdiğini söyler** — verinin kendisini vermez.

> **Hassas verinin nerede olduğunu tarif etmek, onu taşımaktan farklı bir
> eylemdir.** Bu ayrım tek başına bugünün bedelini çıkarır.

Kural bir testle korunuyor: `test_hicbir_arac_kisisel_veri_dondurmez`.
Test alan adı değil **değer şekli** arıyor — 11 haneli numara, IBAN,
e-posta, telefon. "TCKN son 4 hane" bir maskeleme *kuralı* ve standart
metninde bulunması gerekir; sakıncalı olan gerçek bir değer döndürmek.

### Araç bütçesi

Bağlı her sunucu, araç şemalarını **her isteğe** ekliyor.

| Bağlı sunucu | Her isteğe eklenen şema (8 araç/sunucu) |
|---|---|
| 1 sunucu | 8 |
| 3 sunucu | 24 |
| 10 sunucu | 80 |

Copilot'un tavanı istek başına 128 araç, ama kalite bozulması çok daha
önce başlıyor — model bunlar arasından *seçmek* zorunda.

> **Kural:** bugün kullanmadığınız sunucuyu kapatın.

---

## Lab 2 · 60 dakika

### 2.1 Sunucuyu elle bir kez çalıştırın

IDE'ye dokunmadan önce, sunucunun çalıştığını kanıtlayın:

```bash
"$(pwd)/.venv/bin/python" "$(pwd)/mcp_server/corp_server.py"
```

Windows'ta:

```
"%CD%\.venv\Scripts\python.exe" "%CD%\mcp_server\corp_server.py"
```

**Görmeniz gereken:** hiçbir şey. Terminal donar ve bekler — **bu doğru**,
sunucu stdin dinliyor. `Ctrl+C` ile çıkın.

<details>
<summary>Hata verirse</summary>

Sunucu artık neden başlamadığını kendisi söylüyor. Yanlış Python
ortamındaysanız şunu görürsünüz:

```
 MCP SUNUCUSU BAŞLAYAMADI — yanlış Python ortamı
 Kullanılan yorumlayıcı : /opt/anaconda3/bin/python
 Bulunan mcp sürümü     : kurulu değil
 Gereken                : mcp 2.0 veya üstü
```

Çözüm iki adım hâlinde aynı mesajda yazıyor. Yine takılırsanız
`bash kurulum.sh` çalıştırın.

</details>

### 2.2 MCP'yi bağlayın ve IDE'yi yeniden başlatın

`kurulum.sh` yapılandırmayı **sizin için yazdı.** Yapıştıracak bir şey yok.

> [!CAUTION]
> **Dosya projenin içinde.** VS Code çalışma alanı kökündeki dosyayı
> okuyor:
>
> | | |
> |---|---|
> | Copilot harness (yeni) | `.mcp.json` · anahtar **`mcpServers`** |
> | Copilot harness (kullanıcı geneli) | `~/.copilot/mcp-config.json` |
> | Local harness (eski) | `.vscode/mcp.json` · anahtar **`servers`** |
>
> `kurulum.sh` ikisini birden yazıyor; hangi harness'ta olursanız olun
> çalışsın diye. Local harness **Şubat 2027'de kalkıyor.**

Doğrulayın, sonra IDE'yi **tamamen** kapatıp açın:

```bash
cat .mcp.json
```

> [!WARNING]
> **Sunucuyu yeniden başlatmanız gerekiyor ama IDE'yi kapatmanız
> gerekmiyor.** Komut paleti → **MCP: List Servers** → `kurum-ici` →
> **Restart**.
>
> Sunucu başlamıyorsa sebebini okuyabilirsiniz: aynı menüden **Show
> Output**. IntelliJ'de bu yoktu; orada sunucu sessizce ölüyordu.

Elle tanımlamak isterseniz iki rota var, sürüme göre biri bulunur:

- Komut paleti → **MCP: List Servers** → sunucuyu seçin
- Agent kipi → **Tools** ikonu → **Add More Tools…**

Dosyanın içeriği şu olmalı:

```json
{
  "servers": {
    "kurum-ici": {
      "type": "stdio",
      "command": "/tam/yol/.venv/bin/python",
      "args": ["/tam/yol/mcp_server/corp_server.py"]
    }
  }
}
```

> [!CAUTION]
> **Düz `python` yazmayın.** PATH'teki ilk yorumlayıcı çalışır, `mcp`
> paketi orada olmadığı için süreç anında ölür ve **sebebi görünmez**.
>
> **`${workspaceFolder}` taşınabilir dosyalarda desteklenmiyor.** Eski
> `.vscode/mcp.json` destekliyordu; `.mcp.json` desteklemiyor — orada
> yalnızca `${NAME}` ve `${NAME:-varsayılan}` geçiyor. `${input:...}` ve
> `${command:...}` ise Copilot harness tarafından reddediliyor. Tam yol
> şart.
> Her iki yolun içinde `.venv` geçtiğini gözünüzle kontrol edin.
>
> Üst düzey anahtar **`servers`** olmalı — `mcpServers` değil. Yanlış
> anahtarla dosya geçerli JSON olur ama eklenti **hiçbir sunucu görmez**.

### 2.3 Araçları doğrulayın

Sohbet panelini açın, **Agent** kipinde olduğunuzu doğrulayın ve yazın:

```
standartlari_listele aracını çalıştır
```

**Görmeniz gereken:** araç çağrısı için bir **izin istemi**. İzin
verdiğinizde üç standart dönecek: `java-servis`, `veri-erisimi`,
`yapay-zeka-kullanimi`.

<details>
<summary>Sorun giderme</summary>

| Belirti | Sebep ve çözüm |
|---|---|
| Araç bilinmiyor diyor | Agent kipinde değilsiniz |
| Sunucu başlamıyor | `command` yanlış yorumlayıcı — `bash kurulum.sh` |
| Hiçbir şey olmuyor | IDE'yi tamamen kapatıp açın |
| Ayarlarda MCP bölümü yok | Copilot eklentisi eski; güncelleyin |
| Kurumsal hesapta kapalı | Yönetici politikası — eğitmene söyleyin |

</details>

### 2.4 Dört soruyu sorun

Her birini **ayrı sohbette**:

```
Hangi dahili servisler kişisel veri içermiyor?
```

```
Yangın branşında trete limiti ne kadar?
```

```
22 Aralık 2026'da üretime çıkabilir miyiz?
```

```
11 Aralık 2026'da çıkabilir miyiz?
```

**Görmeniz gereken:** üçüncüsü **hayır** demeli ve gerekçesini de vermeli
(*"Yıl sonu teknik karşılık hesaplaması"*). Dördüncüsü de hayır demeli ama
**farklı** bir gerekçeyle — o bir Cuma.

> Araç sadece `false` döndürmüyor, nedenini de döndürüyor. Model gerekçeyi
> uyduramıyor, alıntılamak zorunda.
>
> Her çağrıdan önce gelen izin istemini okuyun. O istem bu labın ana
> konusu: her araç çağrısı, bir insanın belirli bir anda verdiği bir karar.

### 2.5 Geliştirici kolu — araç yazın

> Analistseniz [2.6](#analist-kolu) adımına geçin.

`mcp_server/corp_server.py` dosyasında `arac_maliyeti` fonksiyonunun
**üstüne** ekleyin:

```python
@mcp.tool()
def servis_sahibi_bul(servis_adi: str) -> dict:
    """Bir servisten sorumlu ekibi döndürür.

    Kullanıcının bir servis hakkında kime başvuracağını bilmesi
    gerektiğinde kullan — kayıt açmadan veya olayı yükseltmeden önce.
    Elinde yalnızca kısmi bir isim varsa önce servis_ara çağır.

    Args:
        servis_adi: Servis kataloğundaki anahtar veya ad.
    """
    # gövdeyi siz yazın
```

Üç tasarım kuralı:

- Docstring **"ne zaman çağrılacağını"** söylesin, "ne yaptığını" değil
- Bulunamayınca **mevcut seçenekleri döndürün**
- **Kişisel veri döndürmeyin**

`tests/test_mcp_tools.py` dosyasının import satırına `servis_sahibi_bul`
ekleyin, sonra testleri yazın:

```python
def test_servis_sahibi_ekibi_dondurur():
    s = cagir(servis_sahibi_bul, servis_adi="prim-hesaplama")
    assert s["sahip_ekip"] == "Aktüerya Teknolojileri"


def test_bilinmeyen_servis_mevcutlari_listeler():
    s = cagir(servis_sahibi_bul, servis_adi="yok")
    assert "hata" in s
    assert "police-motoru" in s["mevcut"]
```

```bash
python -m pytest tests -q
```

**Görmeniz gereken:** `75 passed`

> [!NOTE]
> Yeni aracınız `test_hicbir_arac_kisisel_veri_dondurmez` testinin kapsamına
> girmiyor — o test elle yazılmış bir liste üzerinden gidiyor. Aracınızı o
> listeye de ekleyin. **Güvenlik kuralını testle korumak, kuralı yazmaktan
> daha önemli.**

#### Sunucuyu yeniden yükleyin

> [!WARNING]
> **Kodu değiştirip sohbete dönmek yetmez** — eski süreç çalışmaya devam
> eder. Ama IDE'yi kapatmanız da gerekmiyor: komut paleti → **MCP: List
> Servers** → `kurum-ici` → **Restart**.

Sonra sohbete: `Prim hesaplama servisinin sahibi kim?`

<a id="analist-kolu"></a>

### 2.6 Analist kolu — araçları değerlendirin

Araç yazmıyorsunuz. Daha zor olan soruyu yanıtlıyorsunuz: **hangi araç
olmamalı.**

`mcp_server/corp_server.py` dosyasını açın, altı docstring'i okuyun ve beş
soruya **yazılı** cevap verin:

1. Hangi açıklama modelin **yanlış aracı** seçmesine yol açabilir? Yeniden
   yazın.
2. `servis_ara` aracının `yalnizca_kisisel_veri_yok` parametresi olmasaydı
   ne bozulurdu?
3. Bu sunucuya **eklenmemesi** gereken bir araç söyleyin ve nedenini
   savunun. Somut olun: hangi veriyi döndüreceğini ve neyin ters
   gideceğini adıyla yazın.
4. `dagitima_uygun_mu` gerekçe de döndürüyor. Sadece `true`/`false`
   dönseydi ne kaybederdik?
5. Yapılandırma repoda değil IDE ayarlarında. Bir denetçi *"bu ekip hangi
   MCP sunucularını bağlamış"* diye sorsa cevabı nereden bulursunuz?

> Bu kolay kol değil. Sigortacılıkta asıl kritik soru bir aracın
> *yazılmaması* gerektiği, ve bu soru Python bilene değil iş sonucunu
> bilene ait. Değerlendirmede ilk siz sunuyorsunuz.

### 2.7 Sunucunun maliyetini görün

```
arac_maliyeti aracını çalıştır
```

Hesabı yapın: sekizer araçlı on sunucu, her sorunun başına seksen şema
ekler.

### Lab 2 çıktıları

- [ ] Sunucu elle çalıştırıldı ve dondu
- [ ] Ayar arayüzünden **tam yollarla** tanımlandı
- [ ] İzin istemi görüldü, üç standart döndü
- [ ] Dört soru soruldu; iki ret **farklı** gerekçelerle geldi
- [ ] Geliştirici: `servis_sahibi_bul` yazıldı, `75 passed`
- [ ] Analist: beş soruya yazılı cevap
- [ ] `arac_maliyeti` çalıştırıldı

---

## Kendinize sorun

1. Bir ekip poliçe sorgulama aracı yazmak isterse **hangi onaylardan
   geçmeli** ve kararı kim verir: geliştirici mi, mimari mi, uyum mu?

2. Yapılandırma IDE ayarlarında durduğu için görünür değil. Bir denetçi
   *"geçen ay hangi veri bir araç çağrısı üzerinden sınırın dışına çıktı"*
   diye sorsa **kim cevap verebilir**?

| | Notunuz |
|---|---|
| MCP onayını kim verir | |
| İnceleme neyin yerine konacak | |

---

<a id="bolum3"></a>

# Bölüm 3 — Ne ödüyorsunuz

## Konu özeti

Üç şey sayılıyor: **girdi** (gönderdiğiniz her şey, her turda), **çıktı**
(modelin yazdığı, girdiden birkaç kat pahalı), **önbellekli girdi**
(değişmeyen bağlam, onda bir ya da yirmide bir fiyata).

Her şey tek bir dönüşüme iniyor: **1 AI kredisi = 1 sent.**

### Havuzlanma

Dahil kredi artık **kredi cinsinden** ifade ediliyor:

| Plan | Koltuk başına aylık |
|---|---|
| Business | **1.900 kredi** ($19) |
| Enterprise | **3.900 kredi** ($39) |

Havuz koltuk başına değil, **fatura varlığı düzeyinde** toplanıyor. 140
koltuklu bir ekipte aylık havuz **266.000 kredi** ($2.660).

Pratikte: bir ağır kullanan ekip, birkaç hafif ekibin başlığını
tüketebilir — ve araçlarda hiçbir şey bunu göstermez, fatura gelene kadar.
Bölüm 4 tam bu körlüğü kapatıyor.

### Üç eşik — Kasım 2026 değerleri

| Eşik | Kat | Nereden geliyor |
|---|---|---|
| **Model seçimi** | **100×** | Haiku 5.5 $0,0115 ↔ GPT-6 Astra $1,15 (aynı istek) |
| **Önbellek** | **20× kadar** | GPT-6.1 Sol ve Sonnet 5.5'te 20; eski nesilde 10 |
| **Uzun bağlam** | 2× – 5× | Eşik modele göre 100K / 200K / 272K |

Aynı istek (100K girdi + 3K çıktı), modele göre:

| Model | Sınıf | Maliyet | Kredi |
|---|---|---|---|
| Claude Haiku 5.5 | hafif | $0,0115 | 1,1 |
| GPT-6 Luna | hafif | $0,0115 | 1,1 |
| GPT-6 Sol | dengeli | $0,2300 | 23,0 |
| Claude Sonnet 5.5 | dengeli | $0,2300 | 23,0 |
| Claude Opus 5.5 | güçlü | $0,4600 | 46,0 |
| **GPT-6 Astra** | güçlü | **$1,1500** | **115,0** |

> **Model seçimi artık 25 kat değil, 100 kat.** Aynı iş, kabul edilebilir
> aynı cevap, yüz kat fiyat farkı.

### Uzun bağlam artık tek rakam değil

Kursun önceki hâli "272K eşiği" diye tek bir sayı öğretiyordu. Artık eşik
modele bağlı ve **en ucuz modelin en erken ve en sert uçurumu var:**

| Model | Eşik | Sıçrama |
|---|---|---|
| **Claude Haiku 5.5** | **100.000** | **5 kat** |
| GPT-5.6 Luna | 200.000 | 2 kat |
| GPT-6 Sol / Terra / Astra | 272.000 | 2 kat |
| Claude Sonnet 5.5 / Opus 5.5 | eşik yok | — |

Haiku 5.5 ile 99.000 token göndermek $0,0114; 104.000 token göndermek
**$0,0595**. Token %5 arttı, para **%422** arttı.

> [!WARNING]
> **Tuzak burada.** "Hafif modele geç, ucuz" tavsiyesi 100K'ya kadar
> doğru. Sonrasında Haiku 5.5, dengeli bir modelin yarısına yaklaşıyor.
> Agent modunda bağlam kendiliğinden büyüdüğü için bu eşik farkında
> olmadan aşılıyor.

### Önbellek bedava değil

Önbelleğe **yazmak** düz girdiden pahalı (Sonnet 5.5: girdi $2,00,
önbellekli $0,10, yazma $2,50). Önbellek bir yatırım — tekrar kullanımda
geri dönüyor, kısa ömürlü bağlamda zarar bile ettirebiliyor.

### Agent modu — eşiklerin tur sayısıyla çarpılması

Agent modu tek bir istek değil, bir **döngü**: model araç çağırıyor, araç
dönüyor, model sonucu okuyup yeniden karar veriyor. Her geçiş ayrı bir API
çağrısı ve **her biri ayrı ölçülüyor**.

API'nin hafızası yok. 7. tur, 1–6. turların ürettiği her şeyi yeniden
gönderiyor. Girdi tur sayısıyla **doğrusal değil, karesel** büyüyor:

```
toplam girdi = tur × taban + artış × tur × (tur − 1) / 2
```

| 20.000 token taban, turda +3.000 | Girdi | Maliyet |
|---|---|---|
| Tek sohbet turu | 20.000 | $0,0470 |
| 6 turluk koşu | 165.000 | $0,3720 |
| **12 turluk koşu** | **438.000** | **$0,9600** |
| 24 turluk koşu | 1.308.000 | $2,7840 |

12 turluk bir koşu, yerine geçtiği sohbet turunun **20 katı**.

> **Turu iki katına çıkarmak maliyeti iki katından fazla artırıyor.**
> Faturada karesel terimi gördüğünüz yer burası.

### Yeni kaldıraç: `/compact`

Kasım 2026 ile Copilot CLI oturumlarında **`/compact`**
komutu oturum bağlamını sıkıştırıyor. Karesel terimi yok etmiyor, **sayacı
geri alıyor**:

| `/compact` sıklığı | Girdi token | Maliyet | Kazanç |
|---|---|---|---|
| hiç | 438.000 | $0,9600 | — |
| 6 turda bir | 330.000 | $0,7440 | %22 |
| 4 turda bir | 294.000 | $0,6720 | %30 |
| 3 turda bir | 276.000 | $0,6360 | %34 |

Bedava değil: sıkıştırma bağlam kaybeder, model bir şeyi yeniden sorabilir.
Çok sık sıkıştırırsanız **tur sayısı artar** ve kazancı geri verirsiniz.

---

## Lab 3 · 45 dakika

### 3.1 Gerçek rakamınızı bulun

Tarayıcıda: **GitHub → Settings → Billing → Usage**

| | Sizin rakamınız |
|---|---|
| Bu ay harcanan AI kredisi | |
| Karışımdaki modeller | |
| Havuzun kullanılan oranı | |

> [!CAUTION]
> **Bu adımı atlamayın.** Sonraki her şey bu rakama dayanıyor.
> *Tahminle bütçe kurmak, ölçmemenin kibarcasıdır.*

### 3.2 Senaryo scriptini kalibre edin

```bash
python cost/scenarios.py
```

**Görmeniz gereken (son bölüm):**

```
  Önce              :    $7,000.14 /ay   → havuzun %263 kadarı
  Model yönlendirme :    $2,556.04 /ay   → havuzun %96 kadarı
  + bağlam disiplini:      $917.28 /ay   → havuzun %34 kadarı

  Aylık tasarruf    : $6,082.86
  Yıllık tasarruf   : $72,994.32   (%86.9)
```

Sonra dosyanın başındaki üç sabiti kendi ekibinize göre değiştirin:

```python
KOLTUK = 140
IS_GUNU = 21
KOLTUK_KREDI = BUSINESS_CREDITS   # Business 1.900 · Enterprise 3.900
```

Tekrar çalıştırıp **3.1'deki gerçek rakamla karşılaştırın.** Fark büyükse
hatalı olan hesaplayıcı değil, sizin kullanım varsayımlarınız.

### 3.3 Üç eşiği doğrulayın

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction, RATES
for k in ('claude-haiku-5.5','gpt-6-sol','gpt-6-astra'):
    i = Interaction(k, input_tokens=100_000, output_tokens=3_000)
    print(f'{RATES[k].name:<20} \${i.cost_usd():.4f}  {i.credits():>6.1f} kredi')
"
```

**Görmeniz gereken:**

```
Claude Haiku 5.5     $0.0115     1.1 kredi
GPT-6 Sol            $0.2300    23.0 kredi
GPT-6 Astra          $1.1500   115.0 kredi
```

$1,15 / $0,0115 = **100 kat.**

Şimdi Haiku 5.5'in uçurumu:

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction
for n in (99_000, 104_000):
    i = Interaction('claude-haiku-5.5', input_tokens=n, output_tokens=3_000)
    print(f'{n:>8,} token -> \${i.cost_usd():.4f}' + ('  UZUN BAGLAM' if i.is_long_context() else ''))
"
```

**Görmeniz gereken:** `$0.0114` ve `$0.0595  UZUN BAGLAM` — %5 daha çok
token, **%422** daha çok para.

### 3.4 Agent döngüsünü görün

```bash
python cost/agent_mode.py
```

Sekiz bölüm: mekanizma, sohbetle karşılaştırma, tur sayısı, `/compact`,
araç bütçesi, önbellek, hepsi birden, ekip ölçeği.

İlk tabloda tur tur girdi büyümesini izleyin:

| | Rakamınız |
|---|---|
| 1. turun gönderdiği girdi | |
| 12. turun gönderdiği girdi | |
| Koşunun toplam kredisi | |
| Tek sohbet turuna oranı | |

Sonra scripti kendi koşunuza kalibre edin. **En önemlisi `TUR`.** Lab
2'de yaptığınız bir agent işini düşünün: kaç kez araç çağırdı?

### 3.5 VS Code'da hangi kaldıraç elinizde

| Kaldıraç | VS Code'da | Etki |
|---|---|---|
| Tur sayısı | Net istem, Plan kipi | En güçlü |
| **`/compact`** | Copilot CLI oturumunda | %22 – %34 |
| **Plan kipi** | Ajan seçicisinden ya da **`/plan`** | Döngüyü başlatmadan plan verir |
| Sunucu kapatma | **MCP: List Servers → Stop** | Şema vergisini keser |
| Özel ajan `tools` | `.github/agents/` | Her turda daha az şema |
| Skill açıklaması | `disable-model-invocation: true` | Otomatik seçim bağlamını keser |

> [!TIP]
> **Plan kipi, agent modundaki en iyi maliyet aracı.**
> Salt-okunur çalışıp size planı veriyor; planı okuyup düzelttikten sonra
> Agent kipine geçiyorsunuz. Yanlış anlaşılmış bir istek yüzünden on tur
> yakmanın önüne geçmenin en ucuz yolu.

### 3.6 Kendinizi ölçün (A/B koşusu)

Bir görev seçin, iki kez yapın:

- **A:** beş dosya bağlamda, güçlü model, uzun sohbetin ortasında
- **B:** yeni sohbet, tek dosya, hafif model, net istek

| | A koşusu | B koşusu |
|---|---|---|
| Kullanılan model | | |
| Bağlamdaki dosya sayısı | | |
| Harcanan kredi | | |
| **Cevap kabul edilebilir mi?** | | |

> [!IMPORTANT]
> **Dördüncü satır boşsa ölçüm geçersizdir.** B'nin cevabını gerçekten
> kullanır mıydınız, yoksa A'yı görmüş olduğunuz için mi kabul edilebilir
> göründü?

### Lab 3 çıktıları

- [ ] Billing ekranından gerçek rakam alındı
- [ ] `scenarios.py` kendi ekibinize kalibre edildi
- [ ] 100 kat ve Haiku 5.5 uçurumu komutla doğrulandı
- [ ] `agent_mode.py` çalıştırıldı, tur tur büyüme görüldü
- [ ] Plan kipi denendi
- [ ] A/B koşusu yapıldı, dört satır da dolduruldu

---

## Kendinize sorun

1. Havuzlanmış kredide bir ekibin aşımı herkesin sorunu. **Bütçe kimin
   olmalı** — ekip lideri mi, platform ekibi mi?

2. Haiku 5.5'in 100K uçurumu, "hafif modele geç" tavsiyesini kime, hangi
   koşulla vereceksiniz?

---

<a id="bolum4"></a>

# Bölüm 4 — Ne görüyorsunuz

> **Bu bölüm Kasım 2026'da eklendi.** Atölyenin önceki hâlinde yoktu,
> çünkü araçları yoktu.

## Konu özeti

Buraya kadar olan her şey **geçmişe** bakıyordu: Billing ekranı, AI usage
raporu, senaryo hesabı. Hiçbiri bir agent koşusu **devam ederken** ne
harcadığınızı göstermiyor.

Oysa pahalıya çıkan koşu tam o sırada olup bitiyor. 24 turluk bir döngü
$2,78 harcadığında bunu üç gün sonra CSV'de görmek, önlemek için geç.

### Dört katman — ve hangisi canlı

| Katman | Ne gösteriyor | Canlı mı |
|---|---|---|
| **Copilot SDK olayları** | Çağrı başına token, model, önbellek, süre | **Evet** |
| **Agent oturumları paneli** | Oturum günlüğü, token kullanımı, süre | **Evet** |
| IDE kota göstergesi | Kalan kota | Anlık |
| Yönetici panosu / API | Kullanıcı başına günlük **kredi** | Hayır |
| AI usage raporu (CSV) | Çağrı başına token kırılımı | Hayır |

#### 1 · Copilot SDK — asıl canlı yol

SDK, koşu sürerken olay yayıyor. En önemlisi **`assistant.usage`** — her
model API çağrısında bir kez, alt-ajan çağrıları dahil:

| Alan | Ne |
|---|---|
| `model` | Hangi model çağrıldı |
| `inputTokens` / `outputTokens` | Girdi ve çıktı |
| `reasoningTokens` | Çıktının muhakeme olan kısmı |
| `cacheReadTokens` / `cacheWriteTokens` | Önbellek hareketi |
| `cost` | **Premium istek çarpanı — dolar DEĞİL** |
| `duration`, `timeToFirstTokenMs` | Gecikme |
| `finishReason` | Neden bitti (`tool_calls`, `stop`…) |
| `quotaSnapshots` | O andaki kota durumu |

Tur saymak için `assistant.turn_start` / `turn_end`, araç çağrısı saymak
için `tool.execution_start` / `tool.execution_complete`, bağlam penceresi
doluluğu için `session.usage_info` (`currentTokens`, `tokenLimit`).

Oturum toplamı `session.usage.getMetrics` ile geliyor: `totalNanoAiu` —
krediye çevirmek için 1e9'a bölünür.

> [!WARNING]
> **`cost` alanı dolar değil.** Premium istek çarpanı. Oturum toplamı da
> "nano-AI birimi". Parayı görmek istiyorsanız token sayılarını kendi
> fiyat tablonuzla çarpmanız gerekiyor — bu kitabın aracı tam bunu yapıyor.
>
> SDK Java, Python, TypeScript, Go, .NET ve Rust için var. **JVM ekibi
> için Java SDK'sı doğal seçim.**

> [!NOTE]
> `session.usage.getMetrics` ve `session.metadata.contextInfo`
> **deneysel** olarak işaretli. Ayrıca `assistant.usage` *ephemeral* —
> oturum günlüğüne yazılmıyor ve oturumu devam ettirdiğinizde yeniden
> yayınlanmıyor. **Canlı yakalamazsanız kaybedersiniz.** Bir izleyiciyi
> koşunun başında bağlamanız gerekiyor, sonunda değil.

#### 2 · Agent oturumları paneli

GitHub'daki herhangi bir sayfadan agents panelini açıp bir oturuma
tıkladığınızda günlüğü ve genel görünümünü canlı izleyebiliyorsunuz.
Genel görünüm **token kullanımını ve oturum süresini** gösteriyor.

VS Code tarafında ayrıca **Chat: Open Customizations** var: hangi
talimat, skill ve ajanın yüklendiğini tek ekranda gösteriyor —
bağlamınıza ne girdiğini görmenin en hızlı yolu. Ayrıca:
kronolojik olay günlüğü. Özel ajan ve alt-ajan akışlarını ayıklamak için.

### Bütçeler — izlemekten güçlüsü

Sigortacılıkta asıl mesele görmek değil, **durdurmak**. Bütçeler bunu
yapıyor ve davranışları birbirinden farklı:

| Kapsam | 100%'de ne olur |
|---|---|
| **Kullanıcı düzeyi** | **Her zaman sert durdurma** — kullanıcı bloke olur |
| Maliyet merkezi | Yalnızca "Stop usage when budget limit is reached" açıksa |
| Organizasyon | Aynı ayar açıksa; **varsayılan kapalı** |
| Kurum (enterprise) | Aynı ayar açıksa |

> [!CAUTION]
> **Varsayılan kapalı.** Organizasyon bütçesi koyup o anahtarı açmazsanız
> yalnızca uyarı alırsınız; harcama sınırsız devam eder. Bir sigorta
> şirketinde "bütçe koydum" demek, o anahtar açılmadıkça bir kontrol değil.

İki şey daha:

- Bütçe kontrolü **her istekte** çalışıyor, yani dönem ortasında bloke
  edebiliyor. Bloke kullanıcı, sonraki fatura dönemine kadar ya da bir
  yönetici sınırı yükseltene kadar bloke kalıyor.
- **Satır içi tamamlama ve sonraki düzenleme önerileri çalışmaya devam
  ediyor**, çünkü kredi tüketmiyorlar. Yani bütçe bir geliştiriciyi
  tamamen durdurmuyor — sohbeti ve agent'ı durduruyor.

$0 bütçe kullanıcıyı anında bloke eder. Bu, bir denetim bulgusuna anında
yanıt vermek için elinizdeki en keskin araç.

### Ne izlenmeli — toplam değil

> **Toplamı değil, koşu başına turu ve çağrı başına token'ı izleyin.**

Düşen bir toplam daha iyi verimlilik demek olabilir — ya da agent'ın daha
az iş yaptığı anlamına gelir. İkisini ayırt etmenin yolu koşu başına
rakamlara bakmak.

| İzlenecek | Neden |
|---|---|
| Koşu başına tur | Karesel terimin sürücüsü |
| Çağrı başına token | Bağlam disiplininin ölçüsü |
| Önbellek okuma / girdi oranı | Önbelleğin işe yarayıp yaramadığı |
| Uzun bağlama giren tur sayısı | Eşik aşımı farkında olmadan oluyor |
| Kabul oranı | **Bunu yazmazsanız ucuzlatma başarılı görünür** |

---

## Lab 4 · 50 dakika

**Hedef:** bir agent koşusunun tüketimini canlı görmek ve bütçe eşiğinin
nerede tetiklendiğini ölçmek.

### 4.1 Canlı izleyiciyi çalıştırın

```bash
python cost/canli_izleme.py
```

Paketteki örnek koşuyu oynatıyor — 12 tur, 11 araç çağrısı.

**Görmeniz gereken (ilk turlar):**

```
tur 1 başladı
  çağrı  1  claude-sonnet-5.5  g= 20,000 ç=  700 öo=      0    9.70 kredi
  araç → police_ara
  └─ tur 1  │  araç 1  │  9.70 kredi ($0.0970)  │  bağlam %8
tur 2 başladı
  çağrı  2  claude-sonnet-5.5  g=  3,000 ç=  700 öo= 20,000    1.50 kredi
  araç → hasar_gecmisi
  └─ tur 2  │  araç 2  │  11.20 kredi ($0.1120)  │  bağlam %9
```

Tur başına krediyi izleyin: **1,50 → 2,10 → 2,70 → 3,30…** Karesel
büyümeyi canlı görüyorsunuz. İlk tur pahalı çünkü önbelleğe yazıyor.

| | Rakamınız |
|---|---|
| 2. turun kredisi | |
| 12. turun kredisi | |
| Koşunun toplamı | |
| Bağlam doluluğu sonda | |

### 4.2 Bütçe eşiğini tetikleyin

```bash
python cost/canli_izleme.py --butce 40
```

**Görmeniz gereken:** koşu ortasında uyarılar ve sonunda aşım:

```
  ⚠ bütçenin %75'ına ulaşıldı (32.80 / 40 kredi)
  ⚠ bütçenin %90'ına ulaşıldı (38.50 / 40 kredi)
  ⛔ bütçenin %100'ına ulaşıldı (44.80 / 40 kredi)
```

Hangi **turda** aştığını not edin. Aynı koşuyu `--butce 20` ile tekrar
çalıştırın; aşım turu öne gelecek.

| Bütçe | Kaçıncı turda aşıldı |
|---|---|
| 40 kredi | |
| 20 kredi | |

Script bütçe aşımında **çıkış kodu 1** veriyor:

```bash
python cost/canli_izleme.py --butce 20 --sessiz ; echo "çıkış kodu: $?"
```

> Bu, CI boru hattında kullanılabilir demek. Bir agent görevini otomatik
> çalıştırıyorsanız bütçe aşımını derleme hatası gibi ele alabilirsiniz.

### 4.3 Gerçek SDK akışını bağlayın

İzleyici olayları `stdin`'den de okuyor. SDK'nız varsa olayları JSONL
olarak aynı araca verin:

```bash
<sdk-olay-akışı> | python cost/canli_izleme.py --kaynak stdin
```

Örnek kaydı boru hattından geçirerek yolu doğrulayın:

```bash
cat cost/ornek_kosu.jsonl | python cost/canli_izleme.py --kaynak stdin --sessiz
```

**Görmeniz gereken:** 4.1'deki özetin aynısı.

<details>
<summary>Java SDK ile — JVM ekibi için</summary>

Copilot SDK Java için de var (`com.github:copilot-sdk-java`). Olayı
dinleyip JSONL olarak basan bir köprü, bu aracı gerçek koşulara bağlar:

```java
session.on("assistant.usage", event -> {
    // event alanlarını JSON olarak stdout'a yaz
    System.out.println(toJsonLine(event));
});
```

TypeScript karşılığı dokümandaki örnek:

```typescript
session.on("assistant.usage", (event) => {
    const { model, inputTokens, outputTokens, cost } = event.data;
    console.log(`${model}: in=${inputTokens ?? 0} out=${outputTokens ?? 0}`);
});

const metrics = await session.rpc.usage.getMetrics();
console.log(`AI credits: ${((metrics.totalNanoAiu ?? 0) / 1e9).toFixed(6)}`);
```

> Bu adım ağ erişimi ve kimlik doğrulama gerektiriyor. Kurumsal ağda
> çalışmazsa **labı atlamayın** — 4.1 ve 4.2 aynı aracı aynı alan
> adlarıyla çalıştırıyor. Fark yalnızca olayların nereden geldiği.

</details>

### 4.4 Bilinmeyen modeli deneyin

Fiyat tablosu eskiyince ne olur:

```bash
printf '%s\n' '{"type":"assistant.usage","data":{"model":"gpt-7-henuz-yok","inputTokens":500000,"outputTokens":5000}}' | python cost/canli_izleme.py --kaynak stdin
```

**Görmeniz gereken:**

```
  ⚠ Fiyat tablosunda olmayan model(ler): gpt-7-henuz-yok
    Bu çağrılar maliyete EKLENMEDİ — tablo güncellenmeli.
```

> Araç bilinmeyen modeli **sessizce sıfır saymıyor.** Bu bir tasarım
> kararı: eksik bilgiyi gizleyen bir pano, yanlış bilgi veren bir panodan
> daha tehlikelidir. Kendi panonuzu kurarken aynı kuralı uygulayın.

### 4.5 Bütçelerinizi kurun

> Yönetici erişiminiz yoksa bu adımı eğitmenle birlikte ekranda izleyin.

GitHub'da bütçe oluşturun ve şu üçünü kayda geçirin:

| | Cevabınız |
|---|---|
| Hangi kapsamda bütçe var (kullanıcı / maliyet merkezi / org / kurum) | |
| **"Stop usage when budget limit is reached" açık mı** | |
| Uyarılar kime gidiyor | |

> [!CAUTION]
> İkinci satır kritik. Kapalıysa bütçeniz bir kontrol değil, bir temenni.

### 4.6 Kendi panonuzu tasarlayın

İzleyici bir örnek. Kurumunuzda neyi izleyeceğinize karar verin:

| Metrik | İzleyecek misiniz | Kaynak |
|---|---|---|
| Koşu başına tur | | SDK `turn_start` |
| Çağrı başına token | | SDK `assistant.usage` |
| Uzun bağlama giren tur | | hesaplanır |
| Kullanıcı başına günlük kredi | | usage metrics API |
| Çağrı başına token kırılımı | | AI usage CSV |
| **Kabul oranı** | | **ölçmeniz gerekiyor** |

> Son satır diğerlerine benzemiyor: hazır kaynağı **var ama iki ayrı
> tanımla**, ve asıl parayı yakan yüzey için hiç yok. 4.7 ve 4.8 tam
> bunu çözüyor. Ölçmezseniz ucuzlatma her zaman başarılı görünür.

### 4.7 İki kabul oranını hesaplayın

```bash
python cost/kabul_orani.py
```

"Kabul oranı" tek bir sayı değil. Aynı veriden iki farklı hesap çıkıyor:

| Tanım | Formül | Kim kullanıyor |
|---|---|---|
| **Sayıya göre** | `total_code_acceptances / total_code_suggestions` | GitHub panosu |
| **Satıra göre** | `total_code_lines_accepted / total_code_lines_suggested` | Copilot Metrics Viewer |

Paketteki örnek veride sayıya göre **%42,0**, satıra göre **%20,0**.
İki kat fark.

Sebep: `total_code_acceptances`, öneri bir satır da olsa on iki satır da
olsa **+1** sayıyor. Sayı oranı kısa tamamlamalara, satır oranı uzun
tamamlamalara ağırlık veriyor. Her dilin kendi içinde iki oranı aynı
olduğu hâlde **toplamlar tutmuyor** — çünkü iki hesap farklı şeyle
ağırlıklandırıyor.

> **Bölen sıfır tuzağı.** Gerçek organizasyon verilerinde kabul sayısı
> dolu, öneri sayısı sıfır gelen satırlar bildirildi. Oran
> hesaplanamıyor. Araç böyle satırları toplamın dışında bırakıp ayrıca
> uyarıyor. Sizin panonuz ne yapıyor?

| | Cevabınız |
|---|---|
| Kurumunuzda hangi tanım raporlanıyor | |

### 4.8 Agent koşusunun kabul oranını siz tanımlayın

```bash
python cost/kabul_defteri.py
```

4.7'deki iki oran da yalnızca **kod tamamlama** için var. Tamamlama
kredi yakmıyor. Parayı yakan yüzey sohbet ve agent — ve onun kabul
oranı **hiçbir yerde yok**: ne panoda, ne metrics API'sinde, ne SDK
olaylarında.

Kurum bedava olan yüzeyi ölçüyor, pahalı olanı ölçmüyor. Tek çare
defteri kendinizin tutması: `kosu,kredi,karar`.

Paketteki örnek defterde:

| | Sayıya göre | Krediye göre |
|---|---|---|
| Dar tanım (kullanıldı) | %50,0 | **%5,0** |
| Geniş tanım (+düzeltildi) | %75,0 | **%10,2** |

Dört koşunun üçü işe yaramış — %75 başarı gibi görünüyor. Ama kredinin
**%89,8'i** çöpe giden tek koşuda. 4.7'nin aynı dersi, pahalı yüzeyde:
**ağırlık nerede?**

> **"düzeltildi" kabul sayılacak mı?** Teknik bir soru değil, kurum
> kararı. İki tanım iki rakam veriyor, ikisi de savunulabilir. Kararı
> Lab 5'teki politika taslağına yazın.

### Lab 4 çıktıları

- [ ] Canlı izleyici çalıştırıldı, tur başına kredi artışı görüldü
- [ ] Bütçe eşikleri tetiklendi; aşım turu iki bütçe için not edildi
- [ ] Çıkış kodu 1 doğrulandı
- [ ] `stdin` yolu denendi
- [ ] Bilinmeyen model uyarısı görüldü
- [ ] Kurumdaki bütçe kapsamı ve **durdurma anahtarı** kayda geçti
- [ ] İzlenecek metrikler seçildi, kabul oranı dahil
- [ ] İki kabul oranı hesaplandı; kurumda hangisinin raporlandığı soruldu
- [ ] Agent koşuları için kredi ağırlıklı defter başlatıldı

---

## Kendinize sorun

1. `assistant.usage` olayı *ephemeral* — canlı yakalamazsanız kayboluyor.
   Kurumunuzda bu olayları **kim** toplar ve **nereye** yazar?

2. Bütçe kullanıcıyı bloke ettiğinde ne olacak? Bir hasar ihbarı
   akışında acil düzeltme yapan geliştirici bloke olursa **kim, ne kadar
   sürede** sınırı yükseltir?

3. Kabul oranını nasıl ölçeceksiniz? Ölçemiyorsanız, maliyet düşüşünü
   başarı sayma hakkınız var mı?

| | Notunuz |
|---|---|
| Olayları kim toplar | |
| Bütçe blokesini kim açar | |
| Kabul oranı ölçüm yöntemi | |

---

<a id="bolum5"></a>

# Bölüm 5 — Ne karar veriyorsunuz

## Konu özeti

Yedi kaldıraç var ve sıra önemli: listeyi yukarıdan aşağı uygulayın,
çünkü ilk üçü tasarrufun çoğunu veriyor.

| # | Kaldıraç | VS Code'da |
|---|---|---|
| 1 | Doğru yüzey | Tamamlama ölçülmüyor; o işi sohbete taşımak bedavayı ücretliye çevirir |
| 2 | Model yönlendirme | Aynı istekte **100 kata** kadar fark |
| 3 | Bağlam disiplini | Eklenen her dosya her turda yeniden gidiyor |
| 4 | Önbellek sıralaması | Sabit kısmı sabit tutun — kazanç 20 kata kadar |
| 5 | Araç bütçesi | **MCP: List Servers → Stop**; kullanmadığınızı kapatın |
| 6 | Tur sayısı · `/compact` · Plan kipi | Agent modunun en güçlü kaldıracı |
| 7 | Yeni sohbet refleksi | Konu değiştiyse baştan başlayın |

### Kural mı, alışkanlık mı?

Yanlış mekanizma ikisini birden harcar.

| Kaldıraç | Mekanizma |
|---|---|
| 2 · Model yönlendirme | Varsayılan ayar |
| 4 · Önbellek sıralaması | Politika |
| 5 · Araç bütçesi | Politika + onaylı liste |
| **Bütçe sınırı** | **Teknik kontrol — tek gerçek zorlayıcı** |
| 1, 3 · Yüzey ve bağlam | Eğitim + örnek |
| 6, 7 · Tur, yeni sohbet | Yalnızca alışkanlık |

"Yeni sohbet aç" diye bir politika yazarsanız iki şey olur: kural işlemez
ve kuralı yazan kişi itibar kaybeder. **Denetlenemeyen bir kural, kural
değil temennidir.**

Kasım 2026'da bu tabloya yeni bir satır girdi: **bütçe**. Diğer her şey
ikna ve alışkanlıkla yürürken bütçe gerçekten durduruyor. Sigortacılıkta
bu, elinizdeki tek sert kontrol.

### Ucuzlatmak hedef değil

> **İşi yapamayan bir kurulum üreten optimizasyon, optimizasyon
> değildir.**

Başarısızlık biçimi: fatura düşüyor, kabul oranı da düşüyor, insanlar işi
elle yapmaya dönüyor — ve kimse raporlamıyor, çünkü herkesin baktığı
metrik iyi görünüyor.

Kontrol basit: **kabul edilebilirliği maliyetle aynı tabloya yazın.**

---

## Lab 5 · 30 dakika

### 5.1 Always-on dosyayı kesin

**Hedef: 500 token altı.** Her satıra Lab 1'deki %80 testini uygulayın.

| İçerik | Nereye |
|---|---|
| Teknolojiye özgü kurallar | `.github/instructions/` + `applyTo` |
| Kod inceleme kontrol listesi | `.github/skills/<ad>/SKILL.md` |
| Onboarding metni | Wiki — model bunu okumuyor bile |

Tasarrufu paraya çevirin (140 kişi, günde 4 istek, 21 gün):

| Kesilen | Aylık token | Dengeli model | Yıllık |
|---|---|---|---|
| 500 token | 5,88M | $11,76 | $141 |
| 1.000 token | 11,76M | $23,52 | $282 |
| 2.000 token | 23,52M | $47,04 | $564 |

> [!CAUTION]
> **Sahte sonucun işareti:** dosyayı küçülttünüz ama hiçbir satırı
> **taşımadıysanız**, muhtemelen gerçekten gerekli kuralları sildiniz.

### 5.2 Model yönlendirme tablonuzu yazın

| İş türü | Model sınıfı | Gerekçe |
|---|---|---|
| Satır içi tamamlama | varsayılan | Hiç ölçülmüyor |
| Basit soru, kod okuma | hafif | Muhakeme gerekmiyor |
| Hata ayıklama, refactor | dengeli | Günlük işin dürüst ortası |
| Mimari, karmaşık agent işi | güçlü | Fiyatını hak ediyor |
| Kod incelemesi | seçici | Koşu başına pahalı |

> [!WARNING]
> **Hafif model tavsiyesine eşik notu ekleyin.** Haiku 5.5'te 100K'dan
> sonra fiyat 5 katına çıkıyor. Tablonuzda "hafif" satırının yanına
> *"100K altı bağlam için"* yazın, yoksa tavsiyeniz agent modunda ters
> teper.

> [!CAUTION]
> **Bu tabloyu `copilot-instructions.md`'ye koymayın.** Maliyeti düşürmek
> için yazdığınız tablo her isteğe eklenerek maliyeti artırır. Wiki'ye
> koyun.

### 5.3 Politika taslağı — grup çalışması

Dört grup, her biri bir sayfa. **İki madde yazın, yedi değil** — ve her
madde şu testten geçsin: *denetleyebiliyor muyuz?*

| Grup | Konu |
|---|---|
| 1 | Talimat dosyalarının sahipliği ve inceleme akışı |
| 2 | MCP onaylı listesi ve IDE ayarı görünmezliğine çözüm |
| 3 | Bütçe kapsamları, durdurma anahtarı, blokeyi kim açar |
| 4 | Hangi metrikler izlenecek, kabul oranı nasıl ölçülecek |

### 5.4 Eylem planınızı yazın

| | Planınız |
|---|---|
| **Yarın** uygulayacağım kural | |
| **Bu çeyrekte** yapılacak değişiklik | |
| **Hâlâ ihtiyacım olan** veri | |

---

# Referans kartı · VS Code · Kasım 2026

| Dosyalar | Copilot harness'ta |
|---|---|
| `copilot-instructions.md` · `AGENTS.md` | Her istekte · 500 token altı |
| `*.instructions.md` + `applyTo` | Dosya eşleşince |
| `*.agent.md` | `.github/agents/` · `tools` ile kısıtlanır |
| `SKILL.md` | `.github/skills/<ad>/` · açıklama eşleşince ya da `/` |
| `*.prompt.md` | **Yüklenmiyor** — skill'e dönüştürün |

> **Kural:** her soruda gerekli değilse, her istekte yüklenen dosyaya girmez.

| MCP | |
|---|---|
| Yapılandırma dosyası | `.mcp.json` — **repoda**, PR'da incelenebilir |
| Üst düzey anahtar | **`mcpServers`** (eski `.vscode/mcp.json` → `servers`) |
| Yol biçimi | **Tam yol** — taşınabilir dosyada `${workspaceFolder}` yok |
| Yeniden başlatma | **MCP: List Servers → Restart** — IDE kapanmaz |
| Teşhis | **MCP: List Servers → Show Output** |
| Agent kipi | Şart — Ask kipinde araçlar çalışmaz |
| Desteklenen | Yalnızca tools |
| Tavan | İstek başına 128 araç |

| Üç eşik | Kasım 2026 |
|---|---|
| Model seçimi | **100×** |
| Önbellek | **20× kadar** (yazma maliyeti ayrı) |
| Uzun bağlam | **100K / 200K / 272K** · 2× – 5× |

| Canlı izleme | |
|---|---|
| SDK olayı | `assistant.usage` — çağrı başına, ephemeral |
| Tur sayma | `assistant.turn_start` / `turn_end` |
| Araç sayma | `tool.execution_start` / `execution_complete` |
| Bağlam penceresi | `session.usage_info` |
| Oturum toplamı | `session.usage.getMetrics` → `totalNanoAiu` / 1e9 |
| Panel | GitHub agents paneli · **Chat: Open Customizations** |
| **Dikkat** | `cost` alanı dolar değil, çarpan |

| Bütçeler | |
|---|---|
| Kullanıcı düzeyi | **Her zaman sert durdurma** |
| Org / maliyet merkezi / kurum | Yalnızca durdurma anahtarı açıksa |
| Varsayılan | **Kapalı** — koyduğunuz bütçe uyarıdan ibaret kalır |
| Bloke edilmeyen | Satır içi tamamlama ve sonraki düzenleme |

| Plan | Koltuk başına aylık |
|---|---|
| Business | 1.900 kredi ($19) |
| Enterprise | 3.900 kredi ($39) |

---

# Yarın uygulayabileceğiniz üç şey

1. Satır içi tamamlamanın halledebileceği işi sohbete taşımayı bırakın —
   izin gerekmiyor.
2. Agent işine **Plan kipiyle** başlayın; planı okuduktan sonra Agent'a
   geçin.
3. Uzun koşularda `/compact` kullanın; konu değiştiğinde yeni sohbet açın.

---

> [!NOTE]
> Bu kitaptaki maliyet rakamları **24 Kasım 2026** fiyat tablosuna ve
> modellenmiş kullanım varsayımlarına dayanıyor; kanıt değil, büyüklük
> mertebesi göstergesi. Kendi gerçek rakamınız her zaman
> **GitHub → Settings → Billing → Usage** ekranındadır.
>
> Local harness Şubat 2027'de kalkıyor ve deneysel ayarlar değişebilir.
> Kritik bir kontrolü
> yalnızca geçiş döneminde olan bir özelliğe yüklemeyin.
