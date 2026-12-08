# Lab kılavuzu · katılımcı kopyası

**Copilot, MCP ve Token Ekonomisi · VS Code · Kasım 2026**

| | |
|---|---|
| Adınız | |
| Ekibiniz | |
| Tarih | |

> Bu sizin kopyanız — **içine yazın.** Gün boyunca dolduracağınız
> tablolar var ve Lab 5'te kendi rakamlarınızı kullanacaksınız.

---

Bu kılavuz sadece **yapılacak işleri** içeriyor. Konu anlatımı için
`CALISMA-KITABI.md` dosyasına bakın; burada teori yok, adım var.

Her adımda dört şey var:

| | |
|---|---|
| ⏱ | O adıma ayrılan süre |
| **Yapın** | Tek tek ne yapacağınız |
| **Görmeniz gereken** | Doğru yolda olduğunuzun kanıtı |
| **Takılırsanız** | En sık karşılaşılan üç hata ve çözümü |

> [!IMPORTANT]
> **Gördüğünüz çıktı yazandan farklıysa devam etmeyin.** Sonraki adım
> bir öncekinin doğru bittiğini varsayıyor. Elinizi kaldırın.

---

## Günün zaman planı

| Saat | Bölüm | Anlatım | Lab | Süre |
|---|---|---|---|---|
| 09:30–11:00 | 1 · Ne gönderiyorsunuz | 45 dk | **Lab 1** | 45 dk |
| 11:15–12:45 | 2 · Neyi açıyorsunuz | 30 dk | **Lab 2** | 60 dk |
| 13:45–15:00 | 3 · Ne ödüyorsunuz | 30 dk | **Lab 3** | 45 dk |
| 15:15–16:30 | 4 · Ne görüyorsunuz | 25 dk | **Lab 4** | 50 dk |
| 16:30–17:15 | 5 · Ne karar veriyorsunuz | 15 dk | **Lab 5** | 30 dk |

Öğle arası **12:45–13:45**. Kurulum takılan varsa arada yetişiyoruz.



Öğle arası **12:45–13:45**. Kurulum takılan varsa arada yetişiyoruz.

---

<a id="lab0"></a>

## Lab 0 · Kurulum · gün başlamadan

> [!CAUTION]
> **Bunu eğitim sabahı yapmayın.** Bir gün önce yapın. Kurumsal ağda
> paket indirme ilk denemede çalışmayabilir ve o yirmi dakika labdan
> gider.

**Yapın**

1. Depoyu açtığınız klasörü **VS Code'da açın**
2. **Terminal** panelini açın (`` Ctrl+` `` / `` ⌃` ``)
3. Tek komut:

```bash
bash kurulum.sh
```

**Görmeniz gereken:** sekiz adım sırayla geçiyor ve sonda **iki** dosyanın
yazıldığı bildiriliyor:

```
  ✓ 73 passed
  ✓ sunucu sorunsuz başlıyor
  ✓ yazıldı: .mcp.json            (Copilot harness · mcpServers)
  ✓ yazıldı: .vscode/mcp.json     (Local harness · servers)
```

Yapıştıracak bir şey yok — script dosyaları doğru yere kendisi yazıyor,
varsa önceki içeriği koruyor.

> [!IMPORTANT]
> **Neden iki dosya?** VS Code Kasım 2026'da **Copilot harness**'a geçti
> ve iki yapılandırma biçimi bir arada yaşıyor:
>
> | Dosya | Anahtar | Hangi harness |
> |---|---|---|
> | `.mcp.json` | `mcpServers` | **Copilot harness** — yeni varsayılan |
> | `.vscode/mcp.json` | `servers` | Local harness — **Şubat 2027'de kalkıyor** |
>
> Hangisinde olduğunuzu bilmeden de atölye çalışsın diye ikisini birden
> yazıyoruz. Lab 2.2'de hangisinde olduğunuzu öğreneceksiniz.

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| `python: command not found` | `python3 kurulum.sh` deneyin |
| Paket indirme hatası | Kurumsal proxy — ağ ekibine `pypi.org` erişimi sorun |
| `1 failed` görüyorsanız | Devam etmeyin, eğitmene gösterin |
| `cd: no such file or directory` | Klasör adını olduğu gibi yazın — aşağıdaki nota bakın |

> [!NOTE]
> **Klasör adınız sizde farklı olabilir.** İki kez indirdiyseniz Finder
> ikinci kopyaya `" 2"` ekler. Boşluklu ad **sorun değil** — script
> yolları tırnak içinde yazıyor. Tek gerçek risk **iki kopya** olması:
> `pwd` ile hangisinde olduğunuzu doğrulayın, kullanmadığınızı silin.

**Kurulum kontrolü** — şu dördü de çalışmalı:

```bash
source .venv/bin/activate
python -m pytest tests -q
python cost/scenarios.py
python cost/canli_izleme.py
```

> [!IMPORTANT]
> **İlk satır şart.** `kurulum.sh` bittiğinde terminaliniz ortamı
> etkinleştirmiş *değildir* — script kendi alt kabuğunda çalışıyor.
> Etkinleştirmeden `python` komutu macOS'ta **bulunamaz.**

- [ ] `73 passed` gördüm
- [ ] İki yapılandırma dosyasının yazıldığını gördüm
- [ ] Üç script de çalıştı

# Lab 1 · Talimat dosyaları · 45 dakika

**Çıkacağınız yer:** Copilot'un davranışını dosyayla yönettiniz ve
VS Code'un bunlardan hangisini **gerçekten okuduğunu** ölçtünüz.

### Başlamadan: sohbet panelini doğru kipe alın

1. Sohbet panelini açın (`` Ctrl+Alt+I `` / `` ⌃⌘I ``)
2. Panelin altındaki **ajan seçiciye** bakın

Kasım 2026 itibarıyla seçenekler:

| Kip | Ne yapar |
|---|---|
| **Ask** | Sadece cevaplar, dosyaya dokunmaz — artık yerleşik bir *ajan* |
| **Agent** | Araç çağırır, dosya değiştirir — **bugün çoğunlukla bunu kullanacağız** |
| **Plan** | Önce planı verir, döngüyü başlatmaz (Lab 3.5) |
| *özel ajanlar* | `analist` burada görünecek (Lab 1.6) |

> [!WARNING]
> **Edit kipi kaldırıldı.** Eski materyalde veya eski bir blog yazısında
> görürseniz yok sayın. Ayrıca eski adıyla *custom chat mode* artık
> **özel ajan** (custom agent) deniyor ve dosyaları `.github/agents/`
> altında duruyor.

> [!NOTE]
> **Plan seçicide görünmüyorsa panik yok.** CLI tabanlı bir ajan
> seçiliyken Plan açılır listede çıkmıyor; sohbete **`/plan`** yazarak
> veya kip rozetinden açıyorsunuz. Bu bilinen bir keşfedilebilirlik
> sorunu, arıza değil.

## 1.1 Önce ölçün ⏱ 4 dk

**Yapın** — **Agent** kipinde, hiçbir dosya açmadan sorun:

```
Bu projede prim tutarları için hangi tipi kullanmalıyım?
```

**Görmeniz gereken:** genel, kaçamak bir cevap — *"BigDecimal genelde iyi
bir seçim ama duruma göre değişir"* gibi.

**Cevabı buraya yazın** (tek cümle yeter):

> …

> [!WARNING]
> Talimat dosyasını önce eklerseniz farkı hiç göremezsiniz. **Önce ölç,
> sonra değiştir.** Bugün yapacağınız her ölçümde bu sıra geçerli.

---

## 1.2 Talimat dosyasını okuyun, tekrar sorun ⏱ 5 dk

**Yapın**

1. `.github/copilot-instructions.md` dosyasını açın, altı değişmezi okuyun
2. Sohbet panelinin üstündeki **+** ile **yeni sohbet** açın
3. **Birebir aynı** soruyu sorun

**Görmeniz gereken:** kesin bir cevap — `BigDecimal`, asla `double`.

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| Cevap hâlâ genel | Dosya `.github/` altında mı, kök dizinde mi? |
| Fark yok gibi | Yeni sohbet açmadınız — ilk cevap bağlamda duruyor |

> [!CAUTION]
> **Yeni sohbet şart.** Aynı sohbette sorarsanız ikinci cevap kirlenir.
> Lab 3'te aynı hata bütün ölçümünüzü bozar.

- [ ] İki cevap yazılı, fark görüldü

---

## 1.3 Dosyaları tartın ⏱ 6 dk

### Terminali hazırlayın — bir kez, günün başında

> [!CAUTION]
> **Bu üç satırı atlarsanız bugünün hiçbir terminal komutu çalışmaz.**
> Kılavuzdaki her komut `python` yazıyor ve `python` komutu
> **ortam etkinleştirilmeden önce var olmayabilir.** macOS'ta genellikle
> yoktur.

**Yapın** — VS Code'da **Terminal** panelini açın (`` Ctrl+` ``) ve sırayla:

```bash
cd /depoyu/açtığınız/klasör
source .venv/bin/activate
python -c "import sys, mcp; print(sys.executable)"
```

Windows'ta ikinci satır: `.venv\Scripts\activate`

**Görmeniz gereken:** yolun içinde **`.venv` geçiyor** —

```
/Users/adiniz/Downloads/katilimci/.venv/bin/python
```

> [!IMPORTANT]
> **Satır başında `(.venv)` görünmesi gerekmiyor.** O sadece bir süs;
> her zaman çıkmaz, conda kullanıyorsanız `(base)`
> tarafından ezilir. **Tek geçerli kanıt yukarıdaki komutun bastığı
> yoldur.**

**Takılırsanız**

| Belirti | Sebep ve çözüm |
|---|---|
| `zsh: command not found: python` | Ortam etkin değil. `source .venv/bin/activate` çalıştırdınız mı? |
| `source: no such file or directory` | `.venv` yok → `python3 kurulum.sh` |
| `ModuleNotFoundError: No module named 'mcp'` | **Yanlış Python'dasınız**, paket eksik değil |
| Yol içinde `.venv` yok | Aşağıdaki sabitleme komutunu kullanın |

**Her koşulda çalışan çözüm** — etkinleştirme tutmazsa, bu terminal
sekmesi için `python`'u sabitleyin:

```bash
alias python="$PWD/.venv/bin/python"
```

Sadece **o sekme** için geçerli; makinenizde kalıcı bir şey değişmiyor.
Sonra doğrulama komutunu tekrar çalıştırın.

> [!TIP]
> **VS Code bunu genelde sizin için yapıyor.** Python eklentisi kuruluysa
> ve yorumlayıcıyı seçtiyseniz yeni terminaller ortamı kendiliğinden
> etkinleştiriyor (`python.terminal.activateEnvironment`, varsayılan
> açık).
>
> Seçmediyseniz: komut paleti → **Python: Select Interpreter** →
> klasördeki `.venv`. Yine de **doğrulama komutunu bir kez çalıştırın** —
> otomatik etkinleştirmeye güvenip yanlış yorumlayıcıda kalmak, bu labın
> en sık takılma sebebi.

---

**Yapın**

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
  1471 token  TOPLAM
```

**Tek önemli rakam: 179.** Her isteğe eklenen sadece o. Kalan 1.292
token ya koşula bağlı yükleniyor ya hiç yüklenmiyor.

> [!NOTE]
> Bu rakam IntelliJ sürümünde **1.263**'tü. Fark skill'lerden geliyor:
> bir skill'in `description` alanı, prompt dosyasının `description`
> alanından uzun olmak zorunda, çünkü Copilot **ne zaman yükleyeceğine**
> ona bakarak karar veriyor. Lab 1.5'te bunun maliyetini konuşacağız.

**Şimdi kendi reponuzda** aynı komutu çalıştırın. Çoğu kurumda rakam üç ila
on kat büyük çıkıyor.

| | Sizin rakamınız |
|---|---|
| `copilot-instructions.md` | |
| `.github/` toplamı | |
| Kaç kat büyük | |

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| `ModuleNotFoundError: cost` | Depo kökünde değilsiniz — `cd` ile kök dizine gidin |
| `command not found: python` | Yukarıdaki **Terminali hazırlayın** adımına dönün |
| Kendi reponuzda `.github` yok | Rakamınız sıfır — bu da bir bulgu, yazın |

- [ ] Her isteğe giden rakamı biliyorum

---

## 1.4 `applyTo` farkını ölçün ⏱ 6 dk

**Yapın** — iki dosya da pakette hazır ve ikisi de **bilerek hatalı.**

1. `.github/instructions/java-servis.instructions.md` dosyasının başındaki
   `applyTo` satırına bakın
2. **`labs/police_sorgulari.sql`** açın → **yeni sohbette** sorun:
   *Bu dosya kurum standartlarımıza uyuyor mu?*
3. **`labs/PoliceServisi.java`** açın → **ayrı yeni sohbette** aynı soruyu
   sorun

**Görmeniz gereken:** iki cevap da **maskesiz kişisel veriyi** yakalıyor —
o kural her isteğe eklenen dosyadan geliyor, dosya türünden bağımsız. Ama
yalnızca Java cevabı **katmanlardan ve zeyilname idempotentliğinden**
bahsediyor; o kural ancak `.java` açıkken yükleniyor.

| Bulgu | Yakalandı mı |
|---|---|
| Maskesiz TCKN / ad — **her iki dosyada da** | |
| Zeyilname idempotent değil — **yalnızca Java** | |
| Sağlık verisi analitik ortama kopyalanıyor — **yalnızca SQL** | |

İkinci ve üçüncü satır `applyTo`'nun kanıtı. Birinci satır her iki
sohbette de çıkıyorsa always-on dosya çalışıyor demektir.

> [!TIP]
> **Sorguların hepsi hatalı değil — biri temiz.** Araç onu da
> işaretlediyse not alın: yanlış pozitif, kabul oranının diğer yüzü.
> Lab 4.7'de buna geri döneceğiz.

**Takılırsanız**

`applyTo` VS Code'da desteklenen bir özellik — önizleme değil. Fark
göremiyorsanız:

| Belirti | Çözüm |
|---|---|
| Hiç fark yok | Dosya `.github/instructions/` altında mı? |
| Hâlâ yok | `applyTo` deseni gerçekten o dosyayı kapsıyor mu? |
| Local harness'tayım | `chat.includeApplyingInstructions` ayarına bakın |

> [!NOTE]
> Copilot harness'ta `applyTo`, **ajanın üzerinde çalıştığı dosyaları**
> hedefliyor. Desenler çalışma alanı köküne göre yazılıyor.

| | Notunuz |
|---|---|
| `applyTo` çalıştı mı | |

- [ ] Denendi, sonuç **not alındı** (çalışsın ya da çalışmasın)
- [ ] `labs/` içindeki iki dosya açıldı; hangi kuralın hangi dosyada
      yakalandığı not edildi

---

## 1.5 Prompt dosyaları artık skill ⏱ 14 dk

> [!CAUTION]
> **Bu, Kasım 2026'nın en çok iş çıkaran değişikliği.** Copilot harness
> `*.prompt.md` dosyalarını **yüklemiyor.** Local harness hâlâ yüklüyor,
> ama o Şubat 2027'de kalkıyor.
>
> Karşılığı **skill**: `.github/skills/<ad>/SKILL.md`

**Önce hangi harness'ta olduğunuzu öğrenin**

Komut paleti → **Chat: Open Customizations** → **Migrations**

Taşınması gereken ne varsa burada listeleniyor. Ekran görüntüsü alın ya
da listeyi not edin — Lab 5'te kurumunuzda ne kadar iş olduğunu
yazarken bu listeyi kullanacaksınız.

| | Notunuz |
|---|---|
| Hangi harness | |
| Taşınacak kaç öğe | |

**Depodaki skill'leri deneyin**

Bu depo prompt dosyalarını zaten dönüştürülmüş hâlde taşıyor:

```
.github/skills/servis-inceleme/SKILL.md
.github/skills/surum-kontrol/SKILL.md
.github/skills/analist/SKILL.md
```

Bir `.java` dosyası açıkken sohbete `/` yazın ve `servis-inceleme`
komutunu çalıştırın.

**Görmeniz gereken:** eğik çizgiden sonra üç skill listeleniyor.

### Dönüşümün üç kuralı

| Prompt dosyası | Skill |
|---|---|
| `.github/prompts/ad.prompt.md` | `.github/skills/ad/SKILL.md` — **kendi klasöründe** |
| `description` serbest | `description` **ne zaman kullanılacağını** söylemeli |
| `mode: agent` | Korunmuyor — `agent`, `model`, `tools` ayarları taşınmıyor |

Ayrıca `name` alanı **zorunlu** ve **klasör adıyla birebir aynı** olmalı;
küçük harf, rakam ve tire, en fazla 64 karakter.

### Kendi skill'inizi yazın

Haftada en az bir kez tekrarladığınız bir işi seçin:

```bash
mkdir -p .github/skills/pr-aciklama
```

`.github/skills/pr-aciklama/SKILL.md`:

```markdown
---
name: pr-aciklama
description: Hasar ihbarı akışı için PR açıklaması yazar. Kullanıcı bir değişikliği PR için özetlemek istediğinde kullan.
disable-model-invocation: true
---

# PR açıklaması

1. Değişen dosyaları incele.
2. Şu başlıklarla bir açıklama yaz:
   - Ne değişti (madde madde)
   - Hangi poliçe/hasar akışını etkiliyor
   - Nasıl test edildi
3. Kod değiştirme. Sadece metni ver.
```

Sohbete `/` yazıp kendi skill'inizin listede göründüğünü doğrulayın ve
çalıştırın.

> [!IMPORTANT]
> **`disable-model-invocation` ne yapıyor?** Varsayılanı `false`:
> Copilot, `description` alanına bakıp skill'i **kendiliğinden**
> yükleyebilir. `true` yaparsanız yalnızca `/` ile çağrılır.
>
> Bu bir token kararı. Kendiliğinden çağrılabilen bir skill'in
> açıklaması, modelin seçim yapabilmesi için bağlamda durmak zorunda —
> tıpkı araç şemaları gibi (Lab 2.7). Elle çağıracağınız bir skill'e
> uzun açıklama yazmak boşa ödeme olabilir.

**Ölçün:** bu deponun `.github/` klasörü 1.263 token'dan **1.471
token'a** çıktı. Fark skill açıklamalarından geliyor. 1.3'teki komutu
tekrar çalıştırıp kendi gözünüzle görün.

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| Skill `/` listesinde yok | `name` alanı klasör adıyla aynı mı? |
| Hâlâ yok | Dosyanın adı tam olarak `SKILL.md` mi? |
| Hiçbir skill görünmüyor | Local harness'ta olabilirsiniz — Migrations'a bakın |
| Eski promptum çalışıyordu | Local harness'tasınız; Şubat 2027'de duracak |

- [ ] Hangi harness'ta olduğumu biliyorum
- [ ] Depodaki skill `/` ile çalıştı
- [ ] Kendi `SKILL.md` dosyam çalıştı

## 1.6 Analist ajanını deneyin ⏱ 10 dk

Repoda **iki biçim birlikte** duruyor, çünkü hangisinin sizin sürümünüzde
çalıştığını bilmiyoruz:

- `.github/agents/analist.agent.md` — özel ajan
- `.github/skills/analist/SKILL.md` — aynı davranışın skill karşılığı

**Yapın**

1. **Önce ajanı deneyin:** Agent açılır listesini açın, `analist`
   görünüyorsa seçin
2. Görünmüyorsa sohbete `/analist` yazın
3. Sırayla iki soru sorun — **aynı sohbette**:

```
Reasürans limit kuralları nerede tanımlı ve ne diyor?
```

```
Bana bir hasar servisi sınıfı yaz.
```

**Görmeniz gereken:** birincisine cevap veriyor, **ikincisini reddediyor.**

| | Notunuz |
|---|---|
| `analist` Agent listesinde çıktı mı | |
| `/analist` çalıştı mı | |
| Reddetti mi | |

> **Neden iki biçim?** Prompt dosyası davranışı sınırlıyor ama **araç
> erişimini kısıtlayamıyor.** Özel ajanın `tools` listesi var — çalışıyorsa
> her turda daha küçük bağlam demek. Lab 3'ün konusu bu.

- [ ] Reddedişi gördüm

---

### ✅ Lab 1 çıktıları

- [ ] 1.1 ve 1.2'deki iki cevap yazılı, fark görüldü
- [ ] `.github/` tartıldı; her isteğe giden rakam biliniyor
- [ ] `applyTo` denendi; çalışıp çalışmadığı not alındı
- [ ] Kendi `.prompt.md` dosyam `/komut` ile çalıştı
- [ ] Analist ajanı veya promptu denendi, reddedişi görüldü

---

<a id="lab2"></a>

# Lab 2 · MCP sunucusu · 60 dakika

**Çıkacağınız yer:** kurum içi bir MCP sunucusunu bağladınız, izin istemini
gördünüz ve **hangi aracın yazılmaması gerektiğini** tartıştınız.

> Bu günün en uzun ve en çok takılan labı. 2.2'de acele etmeyin.

---

## 2.1 Sunucuyu elle bir kez çalıştırın ⏱ 5 dk

IDE'ye dokunmadan önce sunucunun çalıştığını kanıtlayın.

**Yapın** — Terminal:

```bash
"$(pwd)/.venv/bin/python" "$(pwd)/mcp_server/corp_server.py"
```

Windows (Command Prompt):

```
"%CD%\.venv\Scripts\python.exe" "%CD%\mcp_server\corp_server.py"
```

**Görmeniz gereken: hiçbir şey.** Terminal donuyor ve bekliyor.
**Bu doğru** — sunucu `stdin` dinliyor. `Ctrl+C` ile çıkın.

**Takılırsanız**

Sunucu artık neden başlamadığını **kendisi söylüyor**:

```
 MCP SUNUCUSU BAŞLAYAMADI — yanlış Python ortamı
 Kullanılan yorumlayıcı : /opt/anaconda3/bin/python
 Bulunan mcp sürümü     : kurulu değil
 Gereken                : mcp 2.0 veya üstü
```

Çözüm aynı mesajda iki adım hâlinde yazıyor. Yine takılırsanız
`bash kurulum.sh` çalıştırın.

- [ ] Terminal dondu, `Ctrl+C` ile çıktım

---

## 2.2 MCP'yi bağlayın ⏱ 12 dk

`kurulum.sh` yapılandırmayı **sizin için yazdı** — hem de iki dosyaya.
Yapıştıracak bir şey yok.

> [!IMPORTANT]
> **Bu dosyalar projenin içinde.** IntelliJ'den en büyük farkı budur:
> orada yapılandırma IDE ayarlarında, makineye gömülü ve görünmezdi.
> Burada repoda duruyor — **PR'da incelenebilir, git geçmişi vardır,
> denetçiye gösterilebilir.**

**Yapın**

1. İki dosyanın da yazıldığını doğrulayın:

```bash
cat .mcp.json
cat .vscode/mcp.json
```

2. Komut paletini açın (`` Ctrl+Shift+P `` / `` ⇧⌘P ``)
3. **MCP: List Servers** çalıştırın
4. `kurum-ici` sunucusunu seçin → **Start** (zaten çalışıyorsa **Restart**)

**Görmeniz gereken:** `kurum-ici` listede ve çalışır durumda.

> [!TIP]
> **IDE'yi kapatmanız gerekmiyor.** IntelliJ'de her değişiklikten sonra
> IDE'yi tamamen yeniden başlatmak gerekiyordu; burada sunucuyu aynı
> menüden yeniden başlatıyorsunuz.

### Sunucu görünmüyorsa — sebebi okuyabilirsiniz

**MCP: List Servers** → `kurum-ici` → **Show Output**

> [!IMPORTANT]
> **Bu, bu IDE'nin en değerli teşhis aracı.** IntelliJ'de sunucu yanlış
> Python'la başlatıldığında **sessizce ölüyor** ve sebebi hiçbir yerde
> görünmüyordu. Burada çıktı kanalında yazıyor. Tahmin etmeden önce
> **oraya bakın.**

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| Sunucu listede yok | Doğru klasörü mü açtınız? `.mcp.json` çalışma alanı kökünde mi? |
| Başlamıyor | **Show Output** — sebep orada yazıyor |
| Hiçbir şey değişmiyor | **Developer: Reload Window** |
| Değişiklik algılanmıyor | `chat.mcp.autostart` ayarı `newAndOutdated` olmalı |
| Dosya yok | `bash kurulum.sh` |
| Hangi harness bilmiyorum | **Chat: Open Customizations** → **Migrations** |

### Hangi dosya okunuyor?

| Harness | Dosya | Anahtar |
|---|---|---|
| **Copilot** (yeni varsayılan) | `.mcp.json` (çalışma alanı kökü) | `mcpServers` |
| **Copilot** (kullanıcı geneli) | `~/.copilot/mcp-config.json` | `mcpServers` |
| Local (Şubat 2027'de kalkıyor) | `.vscode/mcp.json` | `servers` |

> [!WARNING]
> **Anahtarı karıştırmayın.** `.mcp.json` içine `servers` yazarsanız
> dosya geçerli JSON olur ama **hiçbir sunucu görünmez.** Teşhis scripti
> bunu yakalıyor:
>
> ```bash
> bash TESHIS.sh
> ```

> [!CAUTION]
> **Taşınabilir dosyalar `${workspaceFolder}` desteklemiyor.** Eski
> `.vscode/mcp.json` destekliyordu; `.mcp.json` desteklemiyor. Orada
> yalnızca `${NAME}` ve `${NAME:-varsayılan}` ortam değişkeni
> referansları geçiyor. `${input:...}` ve `${command:...}` ise Copilot
> harness tarafından **reddediliyor** — parola soran sunucular bu yüzden
> çalışmayacak.
>
> Bu yüzden script **tam yol** yazıyor. Düz `python` yazmayın.

- [ ] İki dosya da doğrulandı
- [ ] `MCP: List Servers` ile sunucu çalışıyor
- [ ] **Show Output** kanalını bir kez açıp gördüm

## 2.3 Araçları doğrulayın ⏱ 6 dk

**Yapın** — sohbet paneli, **Agent** kipi:

```
standartlari_listele aracını çalıştır
```

**Görmeniz gereken:** önce bir **izin istemi**, izin verdikten sonra üç
standart: `java-servis`, `veri-erisimi`, `yapay-zeka-kullanimi`.

> [!IMPORTANT]
> **İzin istemini okuyun, refleksle onaylamayın.** Bu istem bu labın
> asıl konusu: her araç çağrısı, bir insanın belirli bir anda verdiği
> bir karar.

> [!CAUTION]
> **Burada VS Code'a özel bir risk var.** `.mcp.json` repoda durduğu
> için, siz onu commit ettiğinizde **takım arkadaşlarınızın makinesinde
> de** bir `stdio` sunucusu tanımlanmış oluyor. Güvenilen bir çalışma
> alanında bu sunucular ayrı bir MCP onayı sorulmadan başlayabiliyor.
>
> Yani repoya MCP yapılandırması koymak **görünürlük kazandırıyor ama
> yayılma da sağlıyor.** Lab 5'te ikinci grubun sorusu tam olarak bu.

**Takılırsanız**

| Belirti | Sebep ve çözüm |
|---|---|
| "Araç bilinmiyor" diyor | Agent kipinde değilsiniz — ajan seçicisine bakın |
| Sunucu başlamıyor | **MCP: List Servers → Show Output** |
| Hiçbir şey olmuyor | **Developer: Reload Window** |
| Kurumsal hesapta kapalı | Yönetici politikası — eğitmene söyleyin |

- [ ] İzin istemini gördüm, üç standart döndü

## 2.4 Dört soruyu sorun ⏱ 12 dk

**Her birini ayrı yeni sohbette** sorun:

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

**Görmeniz gereken:** üçüncüsü **hayır** diyor ve gerekçesini de veriyor
(*"Yıl sonu teknik karşılık hesaplaması"*). Dördüncüsü de hayır diyor ama
**farklı** bir gerekçeyle — o bir Cuma.

| Soru | Cevap | Gerekçe |
|---|---|---|
| 22 Aralık | | |
| 11 Aralık | | |

> **Dikkat edilecek şey:** araç sadece `false` döndürmüyor, **nedenini de**
> döndürüyor. Model gerekçeyi uyduramıyor, alıntılamak zorunda.

- [ ] İki ret **farklı** gerekçelerle geldi

---

## 2.5 / 2.6 İki kol — paralel ⏱ 20 dk

Oda ikiye ayrılıyor. **Geliştiriciler 2.5**, **analistler 2.6**.

---

### 2.5 · Geliştirici kolu — araç yazın

**Yapın** — `mcp_server/corp_server.py` dosyasında `arac_maliyeti`
fonksiyonunun **üstüne** ekleyin:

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

**Üç tasarım kuralı:**

1. Docstring **"ne zaman çağrılacağını"** söylesin, "ne yaptığını" değil
2. Bulunamayınca **mevcut seçenekleri döndürün** — model kör kalmasın
3. **Kişisel veri döndürmeyin**

Sonra `tests/test_mcp_tools.py` dosyasının import satırına
`servis_sahibi_bul` ekleyin ve iki test yazın:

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

**Görmeniz gereken:** `75 passed` (başlangıçtaki 73 + sizin 2 testiniz)

> [!NOTE]
> Yeni aracınız `test_hicbir_arac_kisisel_veri_dondurmez` testinin
> kapsamına **girmiyor** — o test `_tum_ciktilar()` içindeki elle
> yazılmış liste üzerinden gidiyor. Aracınızı o listeye de ekleyin.
> **Güvenlik kuralını testle korumak, kuralı yazmaktan daha önemli** —
> ama koruma ancak kapsadığı kadarını korur.

> [!IMPORTANT]
> **Elle tutulan ikinci bir liste daha var:** `arac_maliyeti`
> fonksiyonunun içindeki `araclar`. Oraya da eklemezseniz 2.7 adımında
> 7 araçlı bir sunucu için **6** rakamını okursunuz.

#### Sunucuyu yeniden başlatın

> [!WARNING]
> **Kodu değiştirip sohbete dönmek yetmez** — eski süreç çalışmaya devam
> eder ve yeni aracınızı göremez. Ama IDE'yi kapatmanız da gerekmiyor:
> **MCP: List Servers → kurum-ici → Restart**.

Sonra sohbette deneyin: `Prim hesaplama servisinin sahibi kim?`

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| Araç görünmüyor | **MCP: List Servers → Restart** yapmadınız |
| `75 passed` değil | Önce testi düzeltin, sonra sunucuya dönün |
| Import hatası | `tests/test_mcp_tools.py` import satırını güncellediniz mi? |

---

### 2.6 · Analist kolu — araçları değerlendirin

Araç yazmıyorsunuz. **Daha zor olan soruyu** yanıtlıyorsunuz: hangi araç
*olmamalı.*

`mcp_server/corp_server.py` dosyasını açın, **altı docstring'i okuyun** ve
beş soruya **yazılı** cevap verin:

1. Hangi açıklama modelin **yanlış aracı** seçmesine yol açabilir?
   Yeniden yazın.
2. `servis_ara` aracının `yalnizca_kisisel_veri_yok` parametresi olmasaydı
   ne bozulurdu?
3. Bu sunucuya **eklenmemesi** gereken bir araç söyleyin ve savunun.
   Somut olun: hangi veriyi döndüreceğini ve neyin ters gideceğini
   **adıyla** yazın.
4. `dagitima_uygun_mu` gerekçe de döndürüyor. Sadece `true`/`false`
   dönseydi ne kaybederdik?
5. Yapılandırma repoda ve PR'da görünüyor — IntelliJ'de görünmüyordu.
   Bu bir kazanç. Peki `.mcp.json` commit edildiğinde takımın tamamının
   makinesinde bir sunucu tanımlanmış oluyor. **İncelemeyi kim yapacak
   ve neye bakacak?**

> Bu kolay kol değil. Sigortacılıkta asıl kritik soru bir aracın
> *yazılmaması* gerektiği — ve bu soru Python bilene değil **iş sonucunu
> bilene** ait. Değerlendirmede **ilk siz** sunuyorsunuz.

- [ ] Geliştirici: `servis_sahibi_bul` yazıldı, `75 passed`
- [ ] Analist: beş soruya yazılı cevap

---

## 2.7 Sunucunun maliyetini görün ⏱ 5 dk

**Yapın** — sohbete:

```
arac_maliyeti aracını çalıştır
```

Sonra hesabı kendiniz yapın:

| Bağlı sunucu | Araç | Her isteğe eklenen şema |
|---|---|---|
| 1 | 8 | 8 |
| 3 | 24 | 24 |
| 10 | 80 | **80** |

Tavan 128 araç — **ama kalite çok daha önce bozuluyor**, çünkü modelin
aralarından **seçmesi** gerekiyor.

> **Kural: bugün kullanmadığınız sunucuyu kapatın** — *MCP: List Servers
> → Stop*. Bedava, geri alınabilir, on saniye sürüyor.

- [ ] `arac_maliyeti` çalıştırıldı

---

### ✅ Lab 2 çıktıları

- [ ] Sunucu elle çalıştırıldı ve dondu
- [ ] Ayar arayüzünden **tam yollarla** tanımlandı
- [ ] İzin istemi görüldü, üç standart döndü
- [ ] Dört soru soruldu; iki ret **farklı** gerekçelerle geldi
- [ ] Geliştirici: `75 passed` · Analist: beş yazılı cevap
- [ ] `arac_maliyeti` çalıştırıldı

---

<a id="lab3"></a>

# Lab 3 · Ölçüm ve agent döngüsü · 45 dakika

**Çıkacağınız yer:** kendi gerçek rakamınızı biliyorsunuz ve üç eşiği
komutla doğruladınız.

---

## 3.1 Gerçek rakamınızı bulun ⏱ 8 dk

> [!CAUTION]
> **Bu adımı atlamayın.** Sonraki her şey bu rakama dayanıyor.
> *Tahminle bütçe kurmak, ölçmemenin kibarcasıdır.*

**Yapın** — tarayıcıda:

**GitHub → Settings → Billing → Usage**

| | Sizin rakamınız |
|---|---|
| Bu ay harcanan AI kredisi | |
| Karışımdaki modeller | |
| Havuzun kullanılan oranı | |

**Takılırsanız**

| Belirti | Çözüm |
|---|---|
| Usage sekmesi yok | Kişisel hesaptasınız — kurum hesabına geçin |
| Rakam sıfır | Bu ay hiç kullanmadınız; bir önceki döneme bakın |
| Erişim yok | Eğitmenle birlikte ekranda izleyin — **adımı atlamayın** |

- [ ] Gerçek rakam alındı

---

## 3.2 Senaryo scriptini kalibre edin ⏱ 6 dk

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

Şimdi dosyanın başındaki üç sabiti **kendi ekibinize göre** değiştirin:

```python
KOLTUK = 140
IS_GUNU = 21
KOLTUK_KREDI = BUSINESS_CREDITS   # Business 1.900 · Enterprise 3.900
```

Tekrar çalıştırıp **3.1'deki gerçek rakamla karşılaştırın.**

> Fark büyükse **hatalı olan hesaplayıcı değil, sizin kullanım
> varsayımlarınız.** Hangi varsayımın yanlış olduğunu bulun — bu, 3.6'daki
> A/B koşusunun sorusu.

- [ ] Kendi ekibime kalibre edildi

---

## 3.3 Üç eşiği doğrulayın ⏱ 6 dk

### 100 kat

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

$1,15 ÷ $0,0115 = **100 kat.** Aynı istek, aynı token, aynı iş.

### Haiku 5.5 uçurumu

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction
for n in (99_000, 104_000):
    i = Interaction('claude-haiku-5.5', input_tokens=n, output_tokens=3_000)
    print(f'{n:>8,} token -> \${i.cost_usd():.4f}' + ('  UZUN BAGLAM' if i.is_long_context() else ''))
"
```

**Görmeniz gereken:**

```
  99,000 token -> $0.0114
 104,000 token -> $0.0595  UZUN BAGLAM
```

**%5 daha çok token → %422 daha çok para.**

> [!WARNING]
> **En ucuz modelin eşiği en erken ve en sert.** "Hafif modele geç"
> tavsiyesi 100K'ya kadar geçerli — agent modunda bağlam kendiliğinden
> büyüdüğü için bu eşik **fark edilmeden** aşılıyor.

- [ ] İki komut da çalıştırıldı, rakamlar eşleşti

---

## 3.4 Agent döngüsünü görün ⏱ 7 dk

```bash
python cost/agent_mode.py
```

Sekiz bölüm basılıyor. **İlk tabloya odaklanın** — tur tur girdi büyümesi:

| | Rakamınız |
|---|---|
| 1. turun gönderdiği girdi | |
| 12. turun gönderdiği girdi | |
| Koşunun toplam maliyeti | |
| Tek sohbet turuna oranı | |

Sonra scripti kendi koşunuza kalibre edin. **En önemli sabit `TUR`.**
Lab 2'de yaptığınız agent işini düşünün: kaç kez araç çağırdı?

- [ ] Tur tur büyüme görüldü

---

## 3.5 Plan kipini deneyin ⏱ 6 dk

**Yapın**

1. Ajan seçicisinden **Plan** seçin
2. Görünmüyorsa sohbete **`/plan`** yazın
3. Lab 2'de yaptığınız bir işi **aynı cümleyle** isteyin
4. Planı okuyun — **henüz hiçbir araç çağrılmadı**
5. Planı düzeltin, sonra **Proceed from Plan** ile çalıştırın

> [!NOTE]
> **Plan seçicide yoksa bu bir arıza değil.** CLI tabanlı bir ajan
> seçiliyken Plan açılır listeden okunmuyor; `/plan` komutuyla ya da kip
> rozetinden açılıyor. Oturum kipleri `plan`, `interactive` ve
> `autopilot`.

> [!TIP]
> **Plan kipi, agent modundaki en iyi maliyet aracı.** Yanlış anlaşılmış
> bir istek yüzünden on tur yakmanın önüne geçmenin en ucuz yolu.

**Elinizdeki kaldıraçlar:**

| Kaldıraç | VS Code'da | Etki |
|---|---|---|
| Tur sayısı | Net istem, **Plan kipi** | En güçlü |
| `/compact` | Copilot CLI oturumunda | %22 – %34 |
| Sunucu kapatma | **MCP: List Servers → Stop** | Şema vergisini keser |
| Özel ajan `tools` | `.github/agents/*.agent.md` | Her turda daha az şema |
| Skill açıklaması | `disable-model-invocation: true` | Otomatik seçim bağlamını keser |

- [ ] Plan kipi denendi

## 3.6 Kendinizi ölçün — A/B koşusu ⏱ 12 dk

**Bu labın asıl adımı.** Bir görev seçin, **iki kez** yapın:

| | **A koşusu** | **B koşusu** |
|---|---|---|
| Kurulum | 5 dosya bağlamda, güçlü model, uzun sohbetin ortası | Yeni sohbet, tek dosya, hafif model, net istek |
| Kullanılan model | | |
| Bağlamdaki dosya sayısı | | |
| Harcanan kredi | | |
| **Cevap kabul edilebilir mi?** | | |

> [!IMPORTANT]
> **Dördüncü satır boşsa ölçüm geçersizdir.** B'nin cevabını gerçekten
> kullanır mıydınız — yoksa A'yı görmüş olduğunuz için mi kabul edilebilir
> göründü?

- [ ] **Dört satır da** dolduruldu

---

### ✅ Lab 3 çıktıları

- [ ] Billing ekranından gerçek rakam alındı
- [ ] `scenarios.py` kendi ekibime kalibre edildi
- [ ] 100 kat ve Haiku uçurumu komutla doğrulandı
- [ ] `agent_mode.py` çalıştırıldı, tur tur büyüme görüldü
- [ ] Plan kipi denendi
- [ ] A/B koşusu yapıldı, **dört satır da** dolduruldu

---

<a id="lab4"></a>

# Lab 4 · Canlı izleme ve bütçe · 50 dakika

**Çıkacağınız yer:** bir agent koşusunun tüketimini **koşu devam ederken**
gördünüz, kurumunuzdaki bütçe anahtarının açık olup olmadığını biliyorsunuz
ve harcamanın karşılığını ölçecek bir defteriniz var.

> 4.1, 4.2, 4.7 ve 4.8 **herkeste çalışır** — pakete gömülü örnek veriyi
> kullanıyor. Ağ erişimi, kimlik doğrulama, SDK kurulumu gerekmiyor.

---

## 4.1 Canlı izleyiciyi çalıştırın ⏱ 6 dk

```bash
python cost/canli_izleme.py
```

12 tur, 11 araç çağrısı oynatılıyor.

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

**Tur başına krediyi parmakla izleyin:** 1,50 → 2,10 → 2,70 → 3,30 …

Karesel büyümeyi **canlı** görüyorsunuz.

> **1. tur neden pahalı?** Önbelleğe **yazıyor**. 2. turdan itibaren
> önbellekten okuyor ve birim maliyet düşüyor.

> [!IMPORTANT]
> **İki satır iki farklı şey söylüyor — karıştırmayın:**
>
> | Satır | Ne gösteriyor |
> |---|---|
> | `çağrı  3 … 2.10 kredi` | **O turun** kendi maliyeti |
> | `└─ tur 3 … 13.30 kredi` | **Koşan toplam** |
>
> Karesel büyümeyi görmek için **`çağrı` satırını** izleyin.

| | Rakamınız | Nereden okunur |
|---|---|---|
| 2. turun **kendi** kredisi | | `çağrı 2` satırı |
| 12. turun **kendi** kredisi | | `çağrı 12` satırı |
| Koşunun **toplamı** | | Özetteki `Maliyet` satırı |
| Sonda bağlam doluluğu | | Son `└─` satırı |

- [ ] Tur başına kredi artışı görüldü

---

## 4.2 Bütçe eşiğini tetikleyin ⏱ 8 dk

```bash
python cost/canli_izleme.py --butce 40
```

**Görmeniz gereken:** koşu ortasında uyarılar, sonunda aşım:

```
  ⚠ bütçenin %75'ına ulaşıldı (32.80 / 40 kredi)
  ⚠ bütçenin %90'ına ulaşıldı (38.50 / 40 kredi)
  ⛔ bütçenin %100'ına ulaşıldı (44.80 / 40 kredi)
```

**Hangi turda aştığını not edin.** Sonra aynı koşuyu daha düşük bütçeyle
tekrarlayın:

```bash
python cost/canli_izleme.py --butce 20
```

| Bütçe | Kaçıncı turda aşıldı |
|---|---|
| 40 kredi | |
| 20 kredi | |

### Çıkış kodu

```bash
python cost/canli_izleme.py --butce 20 --sessiz ; echo "çıkış kodu: $?"
```

**Görmeniz gereken:** `çıkış kodu: 1`

> Bu, **CI boru hattında kullanılabilir** demek. Bir agent görevini
> otomatik çalıştırıyorsanız bütçe aşımını **derleme hatası gibi** ele
> alabilirsiniz.

- [ ] İki bütçe için aşım turu not edildi
- [ ] Çıkış kodu 1 doğrulandı

---

## 4.3 Gerçek SDK akışını bağlayın ⏱ 4 dk

İzleyici olayları `stdin`'den de okuyor. Önce **yolu doğrulayın** — örnek
kaydı borudan geçirin:

```bash
cat cost/ornek_kosu.jsonl | python cost/canli_izleme.py --kaynak stdin --sessiz
```

**Görmeniz gereken:** 4.1'deki özetin aynısı.

Kendi SDK'nız varsa aynı yere bağlanıyor:

```bash
<sdk-olay-akışı> | python cost/canli_izleme.py --kaynak stdin
```

<details>
<summary><b>Java SDK ile — JVM ekibi için</b></summary>

Copilot SDK Java için de var (`com.github:copilot-sdk-java`). Olayı
dinleyip JSONL basan bir köprü, bu aracı gerçek koşulara bağlar:

```java
session.on("assistant.usage", event -> {
    System.out.println(toJsonLine(event));
});
```

TypeScript karşılığı:

```typescript
session.on("assistant.usage", (event) => {
    const { model, inputTokens, outputTokens, cost } = event.data;
    console.log(`${model}: in=${inputTokens ?? 0} out=${outputTokens ?? 0}`);
});

const metrics = await session.rpc.usage.getMetrics();
console.log(`AI credits: ${((metrics.totalNanoAiu ?? 0) / 1e9).toFixed(6)}`);
```

> [!CAUTION]
> **`cost` alanı dolar değil** — premium istek çarpanı.
> `totalNanoAiu` ise nano-AI birimi; krediye çevirmek için **1e9'a bölün.**
> Token sayıları güvenilir, **para hesabı sizin işiniz.**

</details>

> [!NOTE]
> Bu adım ağ erişimi ve kimlik doğrulama gerektiriyor. Kurumsal ağda
> çalışmazsa **labı atlamayın** — 4.1 ve 4.2 aynı aracı aynı alan
> adlarıyla çalıştırıyor. Fark yalnızca olayların nereden geldiği.

- [ ] `stdin` yolu denendi

---

## 4.4 Bilinmeyen modeli deneyin ⏱ 3 dk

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
> kararı: *eksik bilgiyi gizleyen bir pano, yanlış bilgi veren bir panodan
> daha tehlikelidir.* Kendi panonuzu kurarken aynı kuralı uygulayın.

- [ ] Uyarı görüldü

---

## 4.5 Kendi bütçenizi kontrol edin ⏱ 9 dk

> Yönetici erişiminiz yoksa bu adımı **eğitmenle birlikte ekranda izleyin.**
> Atlamayın.

**Yapın** — GitHub'da bütçe ayarlarına gidin ve şu üçünü kayda geçirin:

| | Cevabınız |
|---|---|
| Hangi kapsamda bütçe var (kullanıcı / maliyet merkezi / org / kurum) | |
| **"Stop usage when budget limit is reached" açık mı** | |
| Uyarılar kime gidiyor | |

> [!CAUTION]
> **İkinci satır günün en kritik kontrolü.**
>
> Kullanıcı düzeyi bütçe **her zaman** sert durdurur. Diğer üç kapsamda
> (maliyet merkezi, organizasyon, kurum) bu anahtar **varsayılan olarak
> kapalı** — kapalıyken bütçeniz sadece **uyarı** gönderiyor, harcama
> sınırsız devam ediyor.
>
> **Kapalıysa bütçeniz bir kontrol değil, bir temenni.**

> **Not:** bütçe dolduğunda satır içi tamamlama **çalışmaya devam ediyor**
> (kredi tüketmiyor). Bütçe geliştiriciyi işsiz bırakmıyor, sadece pahalı
> yüzeyleri kapatıyor.

- [ ] Kapsam ve **durdurma anahtarı** kayda geçti

---

## 4.6 Kendi panonuzu tasarlayın ⏱ 5 dk

İzleyici bir örnek. **Kurumunuzda neyi izleyeceğinize** karar verin:

| Metrik | İzleyecek misiniz | Kaynak |
|---|---|---|
| Koşu başına tur | | SDK `turn_start` |
| Çağrı başına token | | SDK `assistant.usage` |
| Uzun bağlama giren tur | | hesaplanır |
| Kullanıcı başına günlük kredi | | usage metrics API |
| Çağrı başına token kırılımı | | AI usage CSV |
| **Kabul oranı** | | **ölçmeniz gerekiyor** |

> **Son satırın hazır kaynağı yok.** Kimse size vermiyor. Ölçmezseniz
> ucuzlatma **her zaman** başarılı görünür.

> [!WARNING]
> **Toplamı izlemeyin, koşu başına izleyin.** Düşen bir toplam, verimlilik
> artışı da olabilir, **agent'ın daha az iş yapması** da. İkisini ayırmanın
> tek yolu koşu başına rakam.

- [ ] Metrikler seçildi, **kabul oranı dahil**

---

## 4.7 İki kabul oranını hesaplayın ⏱ 7 dk

4.6'daki tablonun son satırı "kabul oranı" diyordu. Şimdi o satırın
neden zor olduğunu göreceksiniz: **"kabul oranı" tek bir sayı değil.**

**Yapın:**

```bash
python cost/kabul_orani.py
```

**Görmeniz gereken (son bölüm):**

```
TOPLAM           1,000     420        3,200          640         3.2        42.0%        20.0%

İKİ RAKAM, İKİ HİKÂYE
  Sayıya göre : 42.0%   → GitHub panosunun gösterdiği
  Satıra göre : 20.0%   → Copilot Metrics Viewer'ın hesapladığı
  Aradaki fark: 2.1 kat
```

Aynı hafta, aynı ekip, aynı veri. **İki kat fark.**

> [!IMPORTANT]
> **Her dilin kendi içinde iki oranı AYNI** — java %10/%10, sql %50/%50.
> Buna rağmen toplamlar tutmuyor.
>
> Sebep: sayıya göre oran **öneri sayısıyla**, satıra göre oran **satır
> sayısıyla** ağırlıklandırıyor. `SATIR/ÖNERİ` sütununa bakın — java'da
> 12,0, sql'de 1,0. Uzun tamamlamalar satır oranını aşağı çekiyor, kısa
> tamamlamalar sayı oranını yukarı çekiyor.
>
> Bir metriğin bileşenleri uyuşurken toplamının uyuşmaması, **ağırlığın
> nerede olduğunu** sormanız gerektiği anlamına gelir.

| | Rakamınız | Nereden okunur |
|---|---|---|
| Sayıya göre oran | | `TOPLAM` satırı, `SAYIYA GÖRE` |
| Satıra göre oran | | `TOPLAM` satırı, `SATIRA GÖRE` |
| Toplamdan çıkarılan satır sayısı | | ⚠ bloğu |
| Kurumunuzda hangisi raporlanıyor | | *bilmiyorsanız öyle yazın* |

> [!CAUTION]
> **Son satır boş kalmasın.** "Bilmiyorum" geçerli bir cevap ve odada en
> sık çıkan cevap. Ama kuruma dönünce ilk sorulacak soru o: panodaki
> rakam hangi tanım?

**Bölen sıfır tuzağı:** çıktının altındaki ⚠ bloğunu okuyun. `typescript`
satırında kabul sayısı 8, öneri sayısı 0. Bu kurgu değil — gerçek
organizasyon verilerinde bildirilmiş bir durum. Bu araç o satırı toplamın
**dışında** bırakıp ayrıca uyarıyor. Sizin panonuz ne yapıyor?

- [ ] İki oran hesaplandı, aradaki fark görüldü
- [ ] Bölen sıfır satırı fark edildi

---

## 4.8 Agent koşusunun kabul oranını siz tanımlayın ⏱ 8 dk

4.7'deki iki oran da yalnızca **kod tamamlama** için var. Tamamlama
ölçülmüyor, kredi yakmıyor.

Parayı yakan yüzey sohbet ve agent — ve **onun kabul oranı diye bir şey
yok.** Ne panoda, ne metrics API'sinde, ne SDK olaylarında.

Yani kurum **bedava** olan yüzeyi ölçüyor, **pahalı** olanı ölçmüyor.
Bu boşluğu kapatmanın tek yolu defteri kendinizin tutması.

**Yapın:**

```bash
python cost/kabul_defteri.py
```

**Görmeniz gereken:**

```
                               SAYIYA GÖRE   KREDİYE GÖRE
Dar tanım (kullanıldı)               50.0%           5.0%
Geniş tanım (+düzeltildi)            75.0%          10.2%

Atılan koşulara giden kredi: 59.20 / 65.90 = 89.8%
```

Dört koşunun üçü işe yaramış — **%75 başarı gibi görünüyor.** Ama
kredinin **%89,8'i** çöpe giden tek koşuda.

> [!IMPORTANT]
> Bu 4.7'nin aynı dersi, pahalı yüzeyde: **ağırlık nerede?** Orada sayı
> mı satır mı, burada sayı mı kredi mi. Rapora yazılacak olan **krediye
> göre** sütun.

**Şimdi kendi satırlarınızı ekleyin.** `cost/kabul-defteri.csv` dosyasını
açın ve bugün yaptığınız koşuları girin — Lab 3.6'daki A/B koşusu ve
4.1'deki örnek koşu dahil:

```csv
kosu,kredi,karar
lab3-a-tek-soru,<kendi krediniz>,kullanildi
lab3-b-agent,<kendi krediniz>,<kendi kararınız>
```

Sonra tekrar çalıştırın.

| | Rakamınız |
|---|---|
| Kaç koşu girdiniz | |
| Sayıya göre kabul oranı | |
| **Krediye göre kabul oranı** | |
| İkisi arasındaki fark | |

> [!CAUTION]
> **"düzeltildi" kabul sayılacak mı?** Bu teknik bir soru değil, kurum
> kararı. İki tanım iki farklı rakam veriyor ve ikisi de savunulabilir.
> Kararınızı **Lab 5.3'teki politika taslağına** yazın.

**4.6'ya dönün.** Çizdiğiniz panoda "Kabul oranı" satırının kaynağı
boştu. Artık boş değil: bu defter. Kaynağı yazın.

- [ ] Defter çalıştırıldı, iki ağırlık karşılaştırıldı
- [ ] Kendi koşuları girildi
- [ ] "düzeltildi" kararı verildi ve politikaya not edildi

---

### ✅ Lab 4 çıktıları

- [ ] Canlı izleyici çalıştırıldı, tur başına kredi artışı görüldü
- [ ] Bütçe eşikleri tetiklendi; aşım turu iki bütçe için not edildi
- [ ] Çıkış kodu 1 doğrulandı
- [ ] `stdin` yolu denendi
- [ ] Bilinmeyen model uyarısı görüldü
- [ ] Kurumdaki bütçe kapsamı ve **durdurma anahtarı** kayda geçti
- [ ] İzlenecek metrikler seçildi, kabul oranı dahil
- [ ] **İki kabul oranı hesaplandı; hangisinin raporlandığı soruldu**
- [ ] **Agent koşuları için kredi ağırlıklı defter başlatıldı**

---

<a id="lab5"></a>

# Lab 5 · Karar ve politika · 30 dakika

**Çıkacağınız yer:** elinizde bir sayfa politika ve yarın uygulayacağınız
tek bir kural var.

---

## 5.1 Always-on dosyayı kesin ⏱ 7 dk

**Hedef: 500 token altı.** Her satıra şu testi uygulayın:
*bu satır soruların %80'inde gerekli mi?*

Hayırsa taşıyın:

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

| | Sizin rakamınız |
|---|---|
| Önce | |
| Sonra | |
| Taşınan satır sayısı | |

---

## 5.2 Model yönlendirme tablonuzu yazın ⏱ 6 dk

| İş türü | Model sınıfı | Gerekçe |
|---|---|---|
| Satır içi tamamlama | varsayılan | Hiç ölçülmüyor |
| Basit soru, kod okuma | hafif | Muhakeme gerekmiyor |
| Hata ayıklama, refactor | dengeli | Günlük işin dürüst ortası |
| Mimari, karmaşık agent işi | güçlü | Fiyatını hak ediyor |
| Kod incelemesi | seçici | Koşu başına pahalı |

> [!WARNING]
> **"Hafif" satırının yanına eşik notu yazın:** *"100K altı bağlam için"*.
> Haiku 5.5'te 100K'dan sonra fiyat 5 katına çıkıyor — notu yazmazsanız
> tavsiyeniz agent modunda **ters teper**.

> [!CAUTION]
> **Bu tabloyu `copilot-instructions.md`'ye koymayın.** Maliyeti düşürmek
> için yazdığınız tablo her isteğe eklenerek maliyeti **artırır.**
> Wiki'ye koyun.

---

## 5.3 Politika taslağı — grup çalışması ⏱ 12 dk

Dört masa, her biri **bir sayfa**.

| Grup | Konu | Günün hangi bölümü |
|---|---|---|
| 1 | Talimat dosyalarının sahipliği ve inceleme akışı | Bölüm 1 |
| 2 | `.mcp.json` commit edilince ne oluyor — inceleme ve onaylı liste | Bölüm 2 |
| 3 | Bütçe kapsamları, durdurma anahtarı, **blokeyi kim açar** | Bölüm 4 |
| 4 | Hangi metrikler izlenecek, **kabul oranı nasıl ölçülecek** | Bölüm 4 |

> [!IMPORTANT]
> **İki madde yazın, yedi değil.** Yedi maddeyle çıkarsanız altı ay sonra
> kimse hatırlamaz.
>
> Her madde şu testten geçsin: **denetleyebiliyor muyuz?**
> *Denetlenemeyen kural, kural değil temennidir.*

**Grup 3'e özel uyarı:** bir hasar ihbarı akışında acil düzeltme yapan
geliştirici bloke olursa **kim, ne kadar sürede** sınırı yükseltir? Bu
sorunun cevabı yoksa bütçe politikanız sahada **ilk krizde kaldırılır.**

---

## 5.4 Eylem planınızı yazın ⏱ 5 dk

| | Planınız |
|---|---|
| **Yarın** uygulayacağım kural | |
| **Bu çeyrekte** yapılacak değişiklik | |
| **Hâlâ ihtiyacım olan** veri | |

### İzin gerektirmeyen üç şey

1. **Doğru yüzey** — tamamlamanın halledeceği işi sohbete taşımayı
   bırakın. Ölçülmüyor, sınırsız, bedava.
2. **Plan kipiyle başlayın** — planı okuyun, düzeltin, sonra Agent'a
   geçin. On yanık turu önler.
3. **Konu değişince yeni sohbet**, uzun koşuda `/compact`. İkisi de tek
   tuş.

---

### ✅ Lab 5 çıktıları

- [ ] Always-on dosya kesildi, **taşınan satırlar** belli
- [ ] Model yönlendirme tablosu yazıldı, eşik notu eklendi
- [ ] Grup sayfası yazıldı — **iki madde**, ikisi de denetlenebilir
- [ ] Eylem planının üç satırı da dolu

---

# Hızlı başvuru · VS Code · Kasım 2026

| Ne | Nerede |
|---|---|
| Kip seçimi | Sohbet panelinin altındaki **ajan seçici** — Ask / Agent / Plan |
| Plan açılmıyorsa | Sohbete **`/plan`** yazın |
| MCP yapılandırma | `.mcp.json` (anahtar `mcpServers`) · `.vscode/mcp.json` (anahtar `servers`) |
| MCP başlat/durdur | Komut paleti → **MCP: List Servers** → Start / Stop / **Restart** |
| MCP sorun teşhisi | **MCP: List Servers** → **Show Output** |
| Hangi harness | **Chat: Open Customizations** → **Migrations** |
| Pencereyi yenile | **Developer: Reload Window** |
| Talimat dosyaları | `.github/copilot-instructions.md` · `AGENTS.md` |
| Hedefli talimat | `.github/instructions/*.instructions.md` + `applyTo` |
| Skill | `.github/skills/<ad>/SKILL.md` |
| Özel ajan | `.github/agents/<ad>.agent.md` |
| Prompt dosyası | **Copilot harness yüklemiyor** — skill'e dönüştürün |

| Komut | Ne yapar |
|---|---|
| `bash kurulum.sh` | Her şeyi kurar, **iki** MCP dosyasını yazar |
| `bash TESHIS.sh` | Sekiz bölümlük teşhis — takıldığınızda |
| `python -m pytest tests -q` | 73 test |
| `python cost/scenarios.py` | Ekip ölçeğinde senaryo |
| `python cost/agent_mode.py` | Agent döngüsü, sekiz bölüm |
| `python cost/canli_izleme.py` | Canlı tüketim |
| `python cost/canli_izleme.py --butce 40` | Bütçe eşiği |
| `python cost/kabul_orani.py` | Kabul oranı, iki tanımla birden |
| `python cost/kabul_defteri.py` | Agent koşuları için kredi ağırlıklı kabul oranı |
| `python cost/arac_kullanimi.py` | Hangi araç kaç kere çağrıldı · kullanılmayan şemalar |

| Kasım 2026 rakamları | |
|---|---|
| 1 AI kredisi | $0,01 |
| Business / Enterprise | 1.900 / 3.900 kredi · koltuk · ay |
| Model aralığı | **100×** |
| Önbellek | **20×'e kadar** |
| Uzun bağlam eşiği | **modele göre** 100K / 200K / 272K |
| Haiku 5.5 uçurumu | 100K'da **5×** |
| `/compact` kazancı | %22 – %34 |

| Takvim | |
|---|---|
| Copilot harness | **Yeni varsayılan** |
| Local harness | **Şubat 2027'de kalkıyor** |
| `*.prompt.md` | Copilot harness yüklemiyor |

---

> [!NOTE]
> **Rakamlar modellenmiş varsayıma dayanıyor** — kanıt değil, büyüklük
> mertebesi göstergesi. Kendi gerçek rakamınız her zaman
> **GitHub → Settings → Billing → Usage** ekranındadır.

---

## Gün bitti — yanınızda ne götürüyorsunuz

- [ ] **Kendi rakamım** (Lab 3.1 · Billing ekranı)
- [ ] **A/B koşumun dört satırı** (Lab 3.6)
- [ ] **Bütçe kapsamım ve durdurma anahtarının durumu** (Lab 4.5)
- [ ] **İki kabul oranım ve kurumumda hangisinin raporlandığı** (Lab 4.7)
- [ ] **Kredi ağırlıklı kabul defterim** (Lab 4.8)
- [ ] **Grup sayfam** — iki madde, ikisi de denetlenebilir (Lab 5.3)
- [ ] **Yarın uygulayacağım tek kural** (Lab 5.4)

> Bu yedi satır bugünün kalıcı ürünü. Geri kalan her şey tekrar
> okunabilir; bunlar sadece bugün üretilebilirdi.

**Sorularınız için:** Zekeriya Beşiroğlu · Zekeriya.besiroglu@istdsa.com
