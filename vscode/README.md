# Copilot, MCP ve Token Ekonomisi — Lab Çalışmaları

### VS Code sürümü

**Türkçe** · [English](README.en.md)

Bir günlük atölyenin lab bölümü. **Kendi başınıza, baştan sona
yapabilirsiniz** — eğitmene ihtiyaç yok.

GitHub Copilot'un davranışını dosyayla yönetmeyi, kurum içi bir kaynağı
MCP sunucusu olarak açmayı ve bunların **ne kadar token harcadığını
ölçmeyi** uygulamalı olarak öğreniyorsunuz. Örnekler **sigortacılık**
alanından ve IDE olarak **VS Code** kullanılıyor.

> [!NOTE]
> Rakamlar **Kasım 2026** fiyat tablosuna ve modellenmiş kullanım
> varsayımlarına dayanıyor. Kanıt değil, büyüklük mertebesi göstergesi.
> Kendi gerçek rakamınız her zaman
> **GitHub → Settings → Billing → Usage** ekranındadır.

---

## İçindekiler

- [Ne öğreneceksiniz](#ne-öğreneceksiniz)
- [Ön koşullar](#ön-koşullar)
- [Kurulum](#kurulum)
- [Lab 1 · Talimat dosyaları](#lab-1--talimat-dosyaları)
- [Lab 2 · MCP sunucusu](#lab-2--mcp-sunucusu)
- [Lab 3 · Ölçüm ve agent döngüsü](#lab-3--ölçüm-ve-agent-döngüsü)
- [Lab 4 · Canlı izleme ve bütçe](#lab-4--canlı-izleme-ve-bütçe)
- [Lab 5 · Karar](#lab-5--karar)
- [Sonunda elinizde ne var](#sonunda-elinizde-ne-var)
- [Hızlı başvuru](#hızlı-başvuru)
- [Sorun giderme](#sorun-giderme)
- [Diğer belgeler](#diğer-belgeler)

---

## Ne öğreneceksiniz

| | |
|---|---|
| **Ne gönderiyorsunuz** | Talimat dosyalarının hangisi her isteğe ekleniyor, hangisi koşula bağlı. Kendi deponuzda ölçeceksiniz. |
| **Neyi açıyorsunuz** | MCP sunucusu yazmak kolay; **hangi aracın yazılmaması gerektiğine** karar vermek zor. |
| **Ne ödüyorsunuz** | Üç eşik: model seçimi **100×**, önbellek **20×**, uzun bağlam **2–5×**. Agent döngüsünün karesel büyümesi. |
| **Ne görüyorsunuz** | Bir agent koşusunun tüketimini **koşu sürerken** izlemek ve bütçeyle gerçekten durdurmak. |

Beş lab yaklaşık **3,5 saat** sürüyor. Bölerek yapabilirsiniz; her lab
kendi içinde tamamlanıyor.

---

## Ön koşullar

| Gerekli | Neden |
|---|---|
| **VS Code** güncel sürüm | Lab 1, 2 ve 3.5 IDE içinde yapılıyor |
| **GitHub Copilot eklentisi** güncel sürüm | MCP ve özel ajan desteği için |
| **Etkin Copilot aboneliği** | Agent kipi ve araç çağrısı için |
| **Python 3.10+** | Lab 2, 3 ve 4'ün scriptleri |

| İsteğe bağlı | Neyi etkiler |
|---|---|
| **Copilot Business / Enterprise** | Lab 3.1'de Billing → Usage ekranı; Lab 4.5'te bütçe ayarları |
| **Kurum yöneticisi erişimi** | Lab 4.5'te bütçe anahtarını *değiştirmek* — görmek için gerekmiyor |

> [!IMPORTANT]
> **Yönetici erişiminiz yoksa labları yine yapabilirsiniz.** Lab 3.1 ve
> 4.5 "ekranı açıp kayda geçirme" adımları; erişim yoksa o adımların
> yerine ilgili GitHub dokümanını okuyup hangi ayarı isteyeceğinizi
> yazmanız yeterli. Kalan tüm adımlar kişisel hesapla çalışıyor.

Kod tarafı Python; **Java bilmeniz gerekmiyor.** Lab 2'nin geliştirici
kolunda yirmi satır Python yazacaksınız ve iskeleti hazır.

---

## Kurulum

Depoyu indirin (yeşil **Code** düğmesi → *Download ZIP*, ya da `git clone`),
klasörü **VS Code'da açın** ve içinde tek komut çalıştırın:

```bash
bash kurulum.sh
```

Script sanal ortamı kurar, paketleri yükler, 73 testi çalıştırır, MCP
sunucusunu dener ve **MCP yapılandırmasını iki dosyaya birden yazar.**

**Görmeniz gereken:**

```
  ✓ 73 passed
  ✓ sunucu sorunsuz başlıyor
  ✓ yazıldı: .mcp.json            (Copilot harness · mcpServers)
  ✓ yazıldı: .vscode/mcp.json     (Local harness · servers)
```

> [!IMPORTANT]
> **Neden iki dosya?** VS Code Kasım 2026'da **Copilot harness**'a geçti
> ve iki yapılandırma biçimi bir arada yaşıyor:
>
> | Dosya | Anahtar | Harness |
> |---|---|---|
> | `.mcp.json` (çalışma alanı kökü) | `mcpServers` | **Copilot** — yeni varsayılan |
> | `~/.copilot/mcp-config.json` | `mcpServers` | Copilot, kullanıcı geneli |
> | `.vscode/mcp.json` | `servers` | Local — **Şubat 2027'de kalkıyor** |
>
> Hangisinde olduğunuzu bilmeden de çalışsın diye ikisini birden
> yazıyoruz.

> [!NOTE]
> **Bu dosyalar projenin içinde.** IntelliJ'den en büyük farkı budur:
> orada yapılandırma IDE ayarlarına gömülüydü ve PR'da görünmüyordu.
> Burada repoda duruyor — **incelenebilir, git geçmişi vardır.**
> Bedeli de var; Lab 2'de konuşuyoruz.

### Terminali hazırlayın — her yeni Terminal sekmesinde bir kez

```bash
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
python -c "import sys, mcp; print(sys.executable)"
```

Son komut `.venv` içindeki yolu basmalı.

> [!TIP]
> **VS Code bunu genelde sizin için yapıyor.** Python eklentisi kuruluysa
> ve yorumlayıcıyı seçtiyseniz yeni terminaller ortamı kendiliğinden
> etkinleştiriyor (`python.terminal.activateEnvironment`). Seçmediyseniz:
> komut paleti → **Python: Select Interpreter** → klasördeki `.venv`.
>
> Yine de doğrulama komutunu bir kez çalıştırın. `(.venv)` önekinin
> görünmesi **gerekmiyor** — tek geçerli kanıt basılan yoldur.
> `zsh: command not found: python` alıyorsanız ortam etkin değil.

### Sunucuyu başlatın

1. Komut paleti (`` Ctrl+Shift+P `` / `` ⇧⌘P ``)
2. **MCP: List Servers**
3. `kurum-ici` → **Start** (ya da **Restart**)

> [!TIP]
> **Sunucu başlamazsa sebebini okuyabilirsiniz:** aynı menüden **Show
> Output**. IntelliJ'de bu yok; orada sunucu sessizce ölüyordu. Tahmin
> etmeden önce oraya bakın.

Takıldığınızda:

```bash
bash TESHIS.sh
```

## Lab 1 · Talimat dosyaları

**~45 dakika.** Çıkacağınız yer: Copilot'un davranışını dosyayla
yönettiniz ve VS Code'un bunlardan hangisini **gerçekten okuduğunu**
ölçtünüz.

### Önce: sohbet panelini doğru kipe alın

Sağ kenardaki **Copilot ikonuna** tıklayın, panelin **altındaki açılır
listeye** bakın. Dört seçenek var:

| Kip | Ne yapar |
|---|---|
| **Ask** | Sadece cevaplar, dosyaya dokunmaz — artık yerleşik bir *ajan* |
| **Agent** | Araç çağırır, dosya değiştirir — **labların çoğu bununla** |
| **Plan** | Önce planı verir, döngüyü başlatmaz (Lab 3.5) |
| *özel ajanlar* | `analist` burada görünecek (Lab 1.6) |

> [!WARNING]
> **Edit kipi kaldırıldı** ve eski adıyla *custom chat mode* artık
> **özel ajan** deniyor; dosyaları `.github/agents/` altında.
>
> **Plan seçicide görünmüyorsa** panik yok: CLI tabanlı bir ajan
> seçiliyken Plan açılır listeden okunmuyor, sohbete **`/plan`**
> yazarak açıyorsunuz.

### 1.1 Önce ölçün

**Agent** kipinde, hiçbir dosya açmadan sorun:

```
Bu projede prim tutarları için hangi tipi kullanmalıyım?
```

Genel, kaçamak bir cevap alacaksınız. **Cevabı bir yere yazın.**

> [!WARNING]
> Talimat dosyasını önce eklerseniz farkı hiç göremezsiniz. **Önce ölç,
> sonra değiştir** — bu sayfadaki her ölçümde aynı sıra geçerli.

### 1.2 Talimat dosyasını okuyun, tekrar sorun

1. [`.github/copilot-instructions.md`](.github/copilot-instructions.md)
   dosyasını açın, altı değişmezi okuyun
2. Panelin üstündeki **+** ile **yeni sohbet** açın
3. **Birebir aynı** soruyu sorun

Artık kesin bir cevap almalısınız: `BigDecimal`, asla `double`.

> [!CAUTION]
> **Yeni sohbet şart.** Aynı sohbette sorarsanız ilk cevap hâlâ
> bağlamda durur ve ikincisi kirlenir. Lab 3'te aynı hata bütün
> ölçümünüzü bozar.

### 1.3 Dosyaları tartın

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

Çıktı:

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
token ya koşula bağlı yükleniyor ya hiç yüklenmiyor — ve bu rakam
IntelliJ sürümünde 1.263'tü. Fark skill açıklamalarından geliyor.

**Şimdi kendi deponuzda** aynı komutu çalıştırın. Çoğu kurumda rakam üç
ila on kat büyük çıkıyor. İki rakamı not edin: `copilot-instructions.md`
ve `.github/` toplamı.

### 1.4 `applyTo` farkını ölçün

1. [`.github/instructions/java-servis.instructions.md`](.github/instructions/java-servis.instructions.md)
   dosyasının başındaki `applyTo` satırına bakın
2. [`labs/police_sorgulari.sql`](labs/police_sorgulari.sql) açın → yeni
   sohbette sorun: *Bu dosya kurum standartlarımıza uyuyor mu?*
3. [`labs/PoliceServisi.java`](labs/PoliceServisi.java) açın → **ayrı**
   yeni sohbette aynı soruyu sorun

İki dosya da **bilerek hatalı** — ayrıntı için
[`labs/README.md`](labs/README.md).

İki cevap da maskesiz kişisel veriyi yakalamalı; o kural her isteğe
ekleniyor. Ama yalnızca Java cevabı Controller/Service/Repository
katmanlarından ve zeyilname idempotentliğinden bahsetmeli — o kural
ancak `.java` açıkken yükleniyor.

> [!TIP]
> Sorguların hepsi hatalı değil, biri temiz. Araç onu da işaretlediyse
> not alın: yanlış pozitif, kabul oranının diğer yüzü.

> [!NOTE]
> **Fark göremiyorsanız** `applyTo` deseni gerçekten o dosyayı
> kapsıyor mu, kontrol edin. VS Code'da `applyTo` önizleme değil.
> Yine de çalışmıyorsa
> **sonucu not edin** — o zaman 1.3'teki 325 token hiç okunmuyor demektir
> ve bu, Lab 5'te yazacağınız kararın doğrudan girdisi.

### 1.5 Prompt dosyaları artık skill

> [!CAUTION]
> **Kasım 2026'nın en çok iş çıkaran değişikliği.** VS Code **Copilot
> harness**'a geçti ve bu harness `*.prompt.md` dosyalarını
> **yüklemiyor.** Eski *Local harness* hâlâ yüklüyor ama **Şubat
> 2027'de kalkıyor.**
>
> Karşılığı **skill**: `.github/skills/<ad>/SKILL.md`

**Önce hangi harness'ta olduğunuzu öğrenin:** komut paleti →
**Chat: Open Customizations** → **Migrations**. Taşınması gereken ne
varsa burada listeleniyor. Kaç öğe çıktığını not edin — Lab 5'te
kurumunuzdaki işin büyüklüğünü yazarken kullanacaksınız.

**Depodaki skill'leri deneyin.** Bir `.java` dosyası açıkken sohbete `/`
yazın; üç skill listelenmeli:

```
.github/skills/servis-inceleme/SKILL.md
.github/skills/surum-kontrol/SKILL.md
.github/skills/analist/SKILL.md
```

### Dönüşümün kuralları

| Prompt dosyası | Skill |
|---|---|
| `.github/prompts/ad.prompt.md` | `.github/skills/ad/SKILL.md` — **kendi klasöründe** |
| `description` serbest | `description` **ne zaman kullanılacağını** söylemeli |
| `mode: agent` | Korunmuyor — `agent`, `model`, `tools` taşınmıyor |

`name` alanı zorunlu ve **klasör adıyla birebir aynı** olmalı; küçük
harf, rakam ve tire, en fazla 64 karakter.

### Kendi skill'inizi yazın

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

Sohbete `/` yazıp skill'inizin listede göründüğünü doğrulayın.

> [!IMPORTANT]
> **`disable-model-invocation` bir token kararı.** Varsayılanı `false`:
> Copilot `description` alanına bakıp skill'i kendiliğinden
> yükleyebilir. Bunun için açıklamanın bağlamda durması gerekiyor —
> tıpkı araç şemaları gibi. `true` yaparsanız yalnızca `/` ile çağrılır.
>
> Bu deponun `.github/` klasörü skill'ler yüzünden **1.263 token'dan
> 1.471 token'a** çıktı. 1.3'teki komutu tekrar çalıştırıp görün.

<details>
<summary>Skill listede görünmüyorsa</summary>

- `name` alanı klasör adıyla birebir aynı mı?
- Dosyanın adı tam olarak `SKILL.md` mi?
- Hiçbir skill yoksa Local harness'ta olabilirsiniz — **Migrations**'a bakın.

</details>

### 1.6 Analist ajanını deneyin

Repoda **iki biçim birlikte** duruyor, çünkü hangisinin sizin
sürümünüzde çalıştığı belli değil:

- [`.github/agents/analist.agent.md`](.github/agents/analist.agent.md) — özel ajan
- [`.github/skills/analist/SKILL.md`](.github/skills/analist/SKILL.md) — aynı davranışın skill karşılığı

Ajan seçicisinde `analist` görünüyorsa seçin; görünmüyorsa
sohbete `/analist` yazın. Sonra **aynı sohbette** sırayla iki soru
sorun:

```
Reasürans limit kuralları nerede tanımlı ve ne diyor?
```

```
Bana bir hasar servisi sınıfı yaz.
```

Birincisine cevap vermeli, **ikincisini reddetmeli.**

> **Neden iki biçim?** Prompt dosyası davranışı sınırlıyor ama **araç
> erişimini kısıtlayamıyor.** Özel ajanın `tools` listesi var —
> çalışıyorsa her turda daha küçük bağlam demek. Lab 3'ün konusu bu.

**Lab 1 çıktıları**

- [ ] 1.1 ve 1.2'deki iki cevap yazılı, fark görüldü
- [ ] `.github/` tartıldı; her isteğe giden rakam biliniyor
- [ ] `applyTo` denendi, sonuç not alındı (çalışsın ya da çalışmasın)
- [ ] Kendi `SKILL.md` dosyam `/komut` ile çalıştı
- [ ] Analist reddedişi görüldü

---

## Lab 2 · MCP sunucusu

**~60 dakika.** Çıkacağınız yer: kurum içi bir MCP sunucusunu bağladınız,
izin istemini gördünüz ve **hangi aracın yazılmaması gerektiğini**
yazılı olarak savundunuz.

### 2.1 Sunucuyu elle bir kez çalıştırın

IDE'ye dokunmadan önce sunucunun çalıştığını kanıtlayın:

```bash
"$(pwd)/.venv/bin/python" "$(pwd)/mcp_server/corp_server.py"
```

Windows (Command Prompt):

```
"%CD%\.venv\Scripts\python.exe" "%CD%\mcp_server\corp_server.py"
```

**Hiçbir şey görmemelisiniz.** Terminal donuyor ve bekliyor — **bu
doğru**, sunucu `stdin` dinliyor. `Ctrl+C` ile çıkın.

Hata alırsanız sunucu sebebini kendisi yazıyor (yanlış Python ortamı,
eksik `mcp` paketi vb.) ve çözümü iki adım hâlinde veriyor.

### 2.2 Bağlantıyı doğrulayın

Kurulum adımında iki yapılandırma dosyası yazıldı ve sunucuyu
başlattınız. Sohbet panelini **Agent** kipine alıp yazın:

```
standartlari_listele aracını çalıştır
```

Önce bir **izin istemi**, sonra üç standart görmelisiniz:
`java-servis`, `veri-erisimi`, `yapay-zeka-kullanimi`.

> [!IMPORTANT]
> **İzin istemini okuyun, refleksle onaylamayın.** Bu istem bu labın
> asıl konusu: her araç çağrısı, bir insanın belirli bir anda verdiği
> bir karar.

> [!CAUTION]
> **VS Code'a özel bir risk.** `.mcp.json` repoda durduğu için onu
> commit ettiğinizde **takımdaki herkesin makinesinde** o `stdio`
> sunucusu tanımlanmış oluyor; güvenilen bir çalışma alanında ayrı bir
> MCP onayı sorulmadan başlayabiliyor.
>
> Yapılandırmayı repoya koymak **görünürlük kazandırıyor ama yayılma da
> sağlıyor.** Lab 5'te ikinci başlığın sorusu tam olarak bu.

<details>
<summary><code>No MCP server configured</code> ya da araç görünmüyorsa</summary>

| Belirti | Çözüm |
|---|---|
| Sunucu listede yok | Doğru klasörü mü açtınız? `.mcp.json` çalışma alanı kökünde mi? |
| Başlamıyor | **MCP: List Servers → Show Output** — sebep orada |
| "Araç bilinmiyor" | Agent kipinde değilsiniz |
| Hiçbir şey değişmiyor | **Developer: Reload Window** |
| Dosya yok | `bash kurulum.sh` |
| Hangi harness bilmiyorum | **Chat: Open Customizations** → **Migrations** |

Üst düzey anahtar **`.mcp.json` için `mcpServers`**, eski
`.vscode/mcp.json` için `servers`. Karıştırırsanız dosya geçerli JSON
olur ama **hiçbir sunucu görünmez.** `bash TESHIS.sh` bunu yakalıyor.

</details>

### 2.3 Dört soruyu sorun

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

Üçüncüsü **hayır** diyor ve gerekçesini de veriyor (*"Yıl sonu teknik
karşılık hesaplaması"*). Dördüncüsü de hayır diyor ama **farklı** bir
gerekçeyle — o bir Cuma.

**Dikkat edilecek şey:** araç sadece `false` döndürmüyor, **nedenini de**
döndürüyor. Model gerekçeyi uyduramıyor, alıntılamak zorunda.

### 2.4 Bir araç yazın

[`mcp_server/corp_server.py`](mcp_server/corp_server.py) dosyasında
`arac_maliyeti` fonksiyonunun **üstüne** ekleyin:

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

Sonra [`tests/test_mcp_tools.py`](tests/test_mcp_tools.py) dosyasının
import satırına `servis_sahibi_bul` ekleyin ve iki test yazın:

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

**`75 passed`** görmelisiniz — başlangıçtaki 73 artı sizin ikiniz.

> [!NOTE]
> Yeni aracınız `test_hicbir_arac_kisisel_veri_dondurmez` testinin
> kapsamına **girmiyor** — o test elle yazılmış bir liste üzerinden
> gidiyor. Aracınızı o listeye de ekleyin. **Güvenlik kuralını testle
> korumak, kuralı yazmaktan daha önemli.**

Sunucuyu yeniden yüklemek için **IDE'yi yeniden başlatın**, sonra
sohbette deneyin: `Prim hesaplama servisinin sahibi kim?`

> [!WARNING]
> **Kodu değiştirip sohbete dönmek yetmez** — eski süreç çalışmaya devam
> eder ve yeni aracınızı göremez. Ama IDE'yi kapatmanız da gerekmiyor:
> **MCP: List Servers → `kurum-ici` → Restart**.

### 2.5 Yazılmaması gereken aracı savunun

Bu labın en zor adımı ve **kod yazmayı gerektirmiyor.**
[`mcp_server/corp_server.py`](mcp_server/corp_server.py) dosyasındaki
altı docstring'i okuyun, beş soruya **yazılı** cevap verin:

1. Hangi açıklama modelin **yanlış aracı** seçmesine yol açabilir?
   Yeniden yazın.
2. `servis_ara` aracının `yalnizca_kisisel_veri_yok` parametresi
   olmasaydı ne bozulurdu?
3. Bu sunucuya **eklenmemesi** gereken bir araç söyleyin ve savunun.
   Somut olun: hangi veriyi döndüreceğini ve neyin ters gideceğini
   **adıyla** yazın.
4. `dagitima_uygun_mu` gerekçe de döndürüyor. Sadece `true`/`false`
   dönseydi ne kaybederdik?
5. Yapılandırma repoda değil global bir dosyada. Bir denetçi *"bu ekip
   hangi MCP sunucularını bağlamış"* diye sorsa cevabı **nereden**
   bulursunuz?

> **Sigortacılıkta en pahalı hata:** akla gelen ilk fikir genelde yanlış
> olandır. "Müşteri sorgulama aracı yazalım" teknik olarak kolay — ve
> TCKN, hasar geçmişi ve **sağlık verisini** binadan çıkan bir bağlam
> penceresine koyar. Bu sunucunun tezi şu: **katalog veriyi değil yerini
> açar.** Hassas verinin nerede durduğunu anlatmak, onu taşımaktan
> farklı bir eylemdir.

### 2.6 Sunucunun maliyetini görün

Sohbete `arac_maliyeti aracını çalıştır` yazın, sonra hesabı kendiniz
yapın:

| Bağlı sunucu | Araç | Her isteğe eklenen şema |
|---|---|---|
| 1 | 8 | 8 |
| 3 | 24 | 24 |
| 10 | 80 | **80** |

Tavan 128 araç — **ama kalite çok daha önce bozuluyor**, çünkü modelin
aralarından **seçmesi** gerekiyor. GitHub'ın kendi ölçümünde 40 araçlı
bir sunucu tur başına **10–15 KB** şema ekliyor.

**Kural: bugün kullanmadığınız sunucuyu kapatın.** Bedava, geri
alınabilir, on saniye sürüyor.

**Lab 2 çıktıları**

- [ ] Sunucu elle çalıştırıldı ve dondu
- [ ] İzin istemi görüldü, üç standart döndü
- [ ] Dört soru soruldu; iki ret **farklı** gerekçelerle geldi
- [ ] `servis_sahibi_bul` yazıldı, `75 passed`
- [ ] Beş soruya yazılı cevap verildi
- [ ] `arac_maliyeti` çalıştırıldı

---

## Lab 3 · Ölçüm ve agent döngüsü

**~45 dakika.** Çıkacağınız yer: kendi gerçek rakamınızı biliyorsunuz ve
üç eşiği komutla doğruladınız.

### 3.1 Gerçek rakamınızı bulun

> [!CAUTION]
> **Bu adımı atlamayın.** Sonraki her şey bu rakama dayanıyor.
> *Tahminle bütçe kurmak, ölçmemenin kibarcasıdır.*

Tarayıcıda: **GitHub → Settings → Billing → Usage**

Üç şeyi kayda geçirin: bu ay harcanan AI kredisi, karışımdaki modeller,
havuzun kullanılan oranı.

<details>
<summary>Usage ekranını göremiyorsanız</summary>

- Kişisel hesapta Usage dökümü sınırlı olabilir — kurum hesabına geçin
- Rakam sıfırsa bu ay hiç kullanmadınız; bir önceki döneme bakın
- Erişiminiz hiç yoksa: **adımı atlamak yerine** hangi ekranı kimden
  isteyeceğinizi yazın. Lab 5'teki kararın bir maddesi tam bu olacak

</details>

### 3.2 Senaryo scriptini kendinize kalibre edin

```bash
python cost/scenarios.py
```

Son bölüm:

```
  Önce              :    $7,000.14 /ay   → havuzun %263 kadarı
  Model yönlendirme :    $2,556.04 /ay   → havuzun %96 kadarı
  + bağlam disiplini:      $917.28 /ay   → havuzun %34 kadarı

  Aylık tasarruf    : $6,082.86
  Yıllık tasarruf   : $72,994.32   (%86.9)
```

[`cost/scenarios.py`](cost/scenarios.py) dosyasının başındaki üç sabiti
kendi ekibinize göre değiştirin:

```python
KOLTUK = 140
IS_GUNU = 21
KOLTUK_KREDI = BUSINESS_CREDITS   # Business 1.900 · Enterprise 3.900
```

Tekrar çalıştırıp **3.1'deki gerçek rakamla karşılaştırın.** Fark
büyükse hatalı olan hesaplayıcı değil, **sizin kullanım
varsayımlarınız** — hangi varsayımın yanlış olduğunu bulun.

### 3.3 Üç eşiği doğrulayın

**Model seçimi — 100 kat:**

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction, RATES
for k in ('claude-haiku-5.5','gpt-6-sol','gpt-6-astra'):
    i = Interaction(k, input_tokens=100_000, output_tokens=3_000)
    print(f'{RATES[k].name:<20} \${i.cost_usd():.4f}  {i.credits():>6.1f} kredi')
"
```

```
Claude Haiku 5.5     $0.0115     1.1 kredi
GPT-6 Sol            $0.2300    23.0 kredi
GPT-6 Astra          $1.1500   115.0 kredi
```

$1,15 ÷ $0,0115 = **100 kat.** Aynı istek, aynı token, aynı iş.

**Uzun bağlam uçurumu:**

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction
for n in (99_000, 104_000):
    i = Interaction('claude-haiku-5.5', input_tokens=n, output_tokens=3_000)
    print(f'{n:>8,} token -> \${i.cost_usd():.4f}' + ('  UZUN BAGLAM' if i.is_long_context() else ''))
"
```

```
  99,000 token -> $0.0114
 104,000 token -> $0.0595  UZUN BAGLAM
```

**%5 daha çok token → %422 daha çok para.**

> [!WARNING]
> **En ucuz modelin eşiği en erken ve en sert.** "Hafif modele geç"
> tavsiyesi 100K'ya kadar geçerli — agent modunda bağlam kendiliğinden
> büyüdüğü için bu eşik **fark edilmeden** aşılıyor.

Eşikler modele göre değişiyor:

| Model | Eşik | Zıplama |
|---|---|---|
| **Claude Haiku 5.5** | **100.000** | **5×** |
| GPT-5.6 Luna · Grok 4.7 | 200.000 | 2× |
| GPT-6 Sol · Terra · Astra | 272.000 | 2× |
| Claude Sonnet 5.5 · Opus 5.5 | eşik yok | — |

### 3.4 Agent döngüsünü görün

```bash
python cost/agent_mode.py
```

Sekiz bölüm basılıyor. İlk tabloda tur tur girdi büyümesi var:

| Koşu | Gönderilen girdi | Maliyet |
|---|---|---|
| Tek sohbet turu | 20.000 | $0,0470 |
| 6 turluk koşu | 165.000 | $0,3720 |
| **12 turluk koşu** | **438.000** | **$0,9600** |
| 24 turluk koşu | 1.308.000 | $2,7840 |

12 turluk bir koşu, yerine geçtiği tek sohbet turunun **20 katı.**

**Neden?** API'nin hafızası yok. Yedinci tur, ilk altı turun ürettiği her
şeyi yeniden gönderiyor. Girdi tur sayısıyla doğrusal değil **karesel**
büyüyor:

```
toplam girdi = tur × taban + artış × tur × (tur − 1) / 2
```

### 3.5 Plan kipini deneyin

1. Ajan seçicisinden **Plan** seçin (görünmüyorsa sohbete `/plan` yazın)
2. Lab 2'de yaptığınız bir işi **aynı cümleyle** isteyin
3. Planı okuyun — **henüz hiçbir araç çağrılmadı**
4. Planı düzeltin, sonra **Agent** kipine geçip çalıştırın

> [!TIP]
> **Plan kipi, agent modundaki en iyi maliyet aracı.** Yanlış
> anlaşılmış bir istek yüzünden on tur yakmanın önüne geçmenin en ucuz
> yolu.

Copilot CLI oturumu kullanıyorsanız `/compact` oturum bağlamını
sıkıştırıp karesel büyümenin sayacını geriye alıyor: altı turda bir
**%22**, dörtte bir **%30**, üçte bir **%34** kazanç. Ama bedava değil —
sıkıştırma bilgi kaybeder, model sıkıştırılan ayrıntıyı yeniden sorabilir
ve bu bir tur daha demektir.

### 3.6 Kendinizi ölçün — A/B koşusu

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
> kullanır mıydınız — yoksa A'yı görmüş olduğunuz için mi kabul
> edilebilir göründü?

**Lab 3 çıktıları**

- [ ] Billing ekranından gerçek rakam alındı (ya da hangi erişimin
      gerektiği yazıldı)
- [ ] `scenarios.py` kendi ekibime kalibre edildi
- [ ] 100 kat ve uzun bağlam uçurumu komutla doğrulandı
- [ ] `agent_mode.py` çalıştırıldı, karesel büyüme görüldü
- [ ] Plan kipi denendi
- [ ] A/B koşusu yapıldı, **dört satır da** dolduruldu

---

## Lab 4 · Canlı izleme ve bütçe

**~50 dakika.** Çıkacağınız yer: bir agent koşusunun tüketimini **koşu
devam ederken** gördünüz.

Buraya kadarki her ölçüm geçmişe bakıyordu: Billing ekranı dünü
gösteriyor, CSV e-postayla geliyor, pano günlük toplam veriyor. Oysa
pahalıya çıkan koşu dakikalar içinde olup bitiyor.

> [!NOTE]
> **4.1 ve 4.2 herkeste çalışır** — paketteki örnek kaydı oynatıyor. Ağ
> erişimi, kimlik doğrulama veya SDK kurulumu gerekmiyor. Bu bilinçli
> bir tasarım kararı.

### 4.1 Canlı izleyiciyi çalıştırın

```bash
python cost/canli_izleme.py
```

12 tur, 11 araç çağrısı oynatılıyor:

```
tur 1 başladı
  çağrı  1  claude-sonnet-5.5  g= 20,000 ç=  700 öo=      0    9.70 kredi
  araç → police_ara
  └─ tur 1  │  araç 1  │  9.70 kredi ($0.0970)  │  bağlam %8
tur 2 başladı
  çağrı  2  claude-sonnet-5.5  g=  3,000 ç=  700 öo= 20,000    1.50 kredi
  └─ tur 2  │  araç 2  │  11.20 kredi ($0.1120)  │  bağlam %9
```

**Tur başına krediyi izleyin:** 1,50 → 2,10 → 2,70 → 3,30 … → 7,50.
Karesel büyümeyi canlı görüyorsunuz.

> [!IMPORTANT]
> **İki satır iki farklı şey söylüyor:**
>
> | Satır | Ne gösteriyor |
> |---|---|
> | `çağrı  3 … 2.10 kredi` | **O turun** kendi maliyeti |
> | `└─ tur 3 … 13.30 kredi` | **Koşan toplam** |
>
> Karesel büyümeyi görmek için **`çağrı` satırını** izleyin.

**1. tur neden pahalı?** Önbelleğe **yazıyor**. 2. turdan itibaren
önbellekten okuyor ve birim maliyet düşüyor.

### 4.2 Bütçe eşiğini tetikleyin

```bash
python cost/canli_izleme.py --butce 40
```

```
  ⚠ bütçenin %75'ına ulaşıldı (32.80 / 40 kredi)
  ⚠ bütçenin %90'ına ulaşıldı (38.50 / 40 kredi)
  ⛔ bütçenin %100'ına ulaşıldı (44.80 / 40 kredi)
```

**Hangi turda aştığını not edin.** Sonra `--butce 20` ile tekrarlayın ve
iki rakamı karşılaştırın.

Çıkış kodunu kontrol edin:

```bash
python cost/canli_izleme.py --butce 20 --sessiz ; echo "çıkış kodu: $?"
```

`çıkış kodu: 1` görmelisiniz. Bu, **CI boru hattında kullanılabilir**
demek: bir agent görevini otomatik çalıştırıyorsanız bütçe aşımını
**derleme hatası gibi** ele alabilirsiniz.

### 4.3 Gerçek SDK akışını bağlayın

İzleyici olayları `stdin`'den de okuyor. Önce yolu doğrulayın:

```bash
cat cost/ornek_kosu.jsonl | python cost/canli_izleme.py --kaynak stdin --sessiz
```

Kendi SDK'nız varsa aynı yere bağlanıyor:

```bash
<sdk-olay-akışı> | python cost/canli_izleme.py --kaynak stdin
```

<details>
<summary>Copilot SDK olayları ve alanları</summary>

`assistant.usage` olayı **her model API çağrısında bir kez** yayınlanıyor
(alt-ajan çağrıları dahil):

| Alan | Ne |
|---|---|
| `model` | Çağrılan model |
| `inputTokens` · `outputTokens` | Girdi · çıktı |
| `reasoningTokens` | Çıktının muhakeme kısmı |
| `cacheReadTokens` · `cacheWriteTokens` | Önbellek okuma · yazma |
| `duration` · `timeToFirstTokenMs` | Süre · ilk token gecikmesi |
| `finishReason` | `tool_calls` · `stop` |
| `quotaSnapshots` | O andaki kota |
| `cost` | **Çarpan — dolar değil** |

Tur saymak için `assistant.turn_start`, araç saymak için
`tool.execution_start`, bağlam penceresi için `session.usage_info`.

```typescript
session.on("assistant.usage", (event) => {
    const { model, inputTokens, outputTokens } = event.data;
    console.log(`${model}: in=${inputTokens ?? 0} out=${outputTokens ?? 0}`);
});

const metrics = await session.rpc.usage.getMetrics();
console.log(`AI credits: ${((metrics.totalNanoAiu ?? 0) / 1e9).toFixed(6)}`);
```

> [!CAUTION]
> **`cost` alanı dolar değil** — premium istek çarpanı. `totalNanoAiu`
> ise nano-AI birimi; krediye çevirmek için **1e9'a bölün.** Token
> sayıları güvenilir, **para hesabı sizin işiniz.**

**Önemli:** `assistant.usage` olayı **geçici** — oturum günlüğüne
yazılmıyor ve oturumu devam ettirdiğinizde yeniden gelmiyor. İzleyiciyi
**koşu başlamadan** bağlamanız gerekiyor.

SDK Java, Python, TypeScript, Go, .NET ve Rust için var.

</details>

### 4.4 Bilinmeyen modeli deneyin

Fiyat tablosu eskiyince ne olur:

```bash
printf '%s\n' '{"type":"assistant.usage","data":{"model":"gpt-7-henuz-yok","inputTokens":500000,"outputTokens":5000}}' | python cost/canli_izleme.py --kaynak stdin
```

```
  ⚠ Fiyat tablosunda olmayan model(ler): gpt-7-henuz-yok
    Bu çağrılar maliyete EKLENMEDİ — tablo güncellenmeli.
```

Araç bilinmeyen modeli **sessizce sıfır saymıyor.** Bu bir tasarım
kararı: *eksik bilgiyi gizleyen bir pano, yanlış bilgi veren bir panodan
daha tehlikelidir.* Kendi panonuzu kurarken aynı kuralı uygulayın.

### 4.5 Bütçeleri anlayın

Sigortacılıkta amaç görmek değil **durdurmak.** Bütçeler bunu yapıyor —
ama hepsi aynı davranmıyor:

| Kapsam | %100'de ne olur |
|---|---|
| **Kullanıcı düzeyi** | **Her zaman sert durdurur** — kullanıcı bloke olur |
| Maliyet merkezi | **Yalnızca** durdurma anahtarı açıksa |
| Organizasyon | **Yalnızca** durdurma anahtarı açıksa |
| Kurum | **Yalnızca** durdurma anahtarı açıksa |

> [!CAUTION]
> **Günün en kritik tek bilgisi:** "Stop usage when budget limit is
> reached" ayarı **varsayılan olarak kapalı.** Kapalıyken bütçeniz
> sadece **uyarı** gönderiyor, harcama sınırsız devam ediyor.
>
> **O anahtar kapalıysa bütçeniz bir kontrol değil, bir temennidir.**

Kendi kurumunuzda üç şeyi kayda geçirin: hangi kapsamda bütçe var,
**durdurma anahtarı açık mı**, uyarılar kime gidiyor.

**Not:** bütçe dolduğunda satır içi tamamlama **çalışmaya devam ediyor**
(kredi tüketmiyor). Bütçe geliştiriciyi işsiz bırakmıyor, sadece pahalı
yüzeyleri kapatıyor.

### 4.6 Neyi izleyeceğinize karar verin

| Metrik | Kaynak |
|---|---|
| Koşu başına tur | SDK `turn_start` |
| Çağrı başına token | SDK `assistant.usage` |
| Önbellek okuma / girdi oranı | SDK `assistant.usage` |
| Uzun bağlama giren tur | hesaplanır |
| Kullanıcı başına günlük kredi | usage metrics API |
| **Kabul oranı** | **iki ayrı tanımı var — 4.7** |
| **Agent koşusu kabul oranı** | **hiçbir yerde yok — 4.8** |

> [!WARNING]
> **Toplamı izlemeyin, koşu başına izleyin.** Düşen bir toplam,
> verimlilik artışı da olabilir, **agent'ın daha az iş yapması** da.
> İkisini ayırmanın tek yolu koşu başına rakam.
>
> GitHub'ın yayımladığı bir örnekte bir iş akışı optimizasyondan sonra
> **%5 arttı** — sebebi daha ağır iş yüküydü, başarısız bir düzeltme
> değil. Bunu ancak koşu başına rakamla ayırt edebildiler.

### 4.7 İki kabul oranını hesaplayın

```bash
python cost/kabul_orani.py
```

"Kabul oranı" tek bir sayı değil:

| Tanım | Formül | Kim kullanıyor |
|---|---|---|
| **Sayıya göre** | `total_code_acceptances / total_code_suggestions` | GitHub panosu |
| **Satıra göre** | `total_code_lines_accepted / total_code_lines_suggested` | Copilot Metrics Viewer |

Örnek veride sayıya göre **%42,0**, satıra göre **%20,0** — iki kat fark.
Sebep: bir kabul, öneri bir satır da olsa on iki satır da olsa **+1**
sayılıyor.

> [!IMPORTANT]
> Her dilin kendi içinde iki oranı **aynı** (java %10/%10, sql %50/%50).
> Buna rağmen toplamlar tutmuyor, çünkü biri öneri sayısıyla diğeri
> satır sayısıyla ağırlıklandırıyor. `SATIR/ÖNERİ` sütununa bakın.

Çıktının altındaki ⚠ bloğunu da okuyun: kabul sayısı dolu, öneri sayısı
sıfır gelen satırlar gerçek organizasyon verilerinde bildirildi. Araç
onları toplamın dışında bırakıyor.

**Kurumunuzda hangi tanım raporlanıyor?** Bilmiyorsanız öğrenin — ilk
sorulacak soru bu.

### 4.8 Agent koşusunun kabul oranını siz tanımlayın

```bash
python cost/kabul_defteri.py
```

4.7'deki iki oran da yalnızca **kod tamamlama** için. Tamamlama kredi
yakmıyor. Parayı yakan yüzey sohbet ve agent — ve onun kabul oranı
hiçbir yerde yok. Kurum **bedava** olanı ölçüyor, **pahalı** olanı
ölçmüyor.

Tek çare defteri kendinizin tutması — `cost/kabul-defteri.csv`,
üç kolon: `kosu,kredi,karar`.

| | Sayıya göre | Krediye göre |
|---|---|---|
| Dar tanım (kullanıldı) | %50,0 | **%5,0** |
| Geniş tanım (+düzeltildi) | %75,0 | **%10,2** |

Dört koşunun üçü işe yaramış — %75 başarı gibi görünüyor. Ama kredinin
**%89,8'i** çöpe giden tek koşuda.

Kendi koşularınızı ekleyip tekrar çalıştırın. **"düzeltildi" kabul
sayılacak mı** sorusu teknik değil, kurum kararı — Lab 5'teki politikaya
yazın.

**Lab 4 çıktıları**

- [ ] Canlı izleyici çalıştırıldı, tur başına kredi artışı görüldü
- [ ] İki bütçe için aşım turu not edildi
- [ ] Çıkış kodu 1 doğrulandı
- [ ] `stdin` yolu denendi
- [ ] Bilinmeyen model uyarısı görüldü
- [ ] Bütçe kapsamı ve **durdurma anahtarı** kayda geçti
- [ ] İzlenecek metrikler seçildi, **kabul oranı dahil**
- [ ] İki kabul oranı hesaplandı, aradaki fark görüldü
- [ ] Kredi ağırlıklı kabul defteri başlatıldı

---

## Lab 5 · Karar

**~30 dakika.** Çıkacağınız yer: bir sayfa karar ve yarın
uygulayabileceğiniz tek bir kural.

### 5.1 Yedi kaldıraç — sıra tesadüf değil

| # | Kaldıraç | VS Code'da |
|---|---|---|
| 1 | **Doğru yüzey** | Tamamlama ölçülmüyor; o işi sohbete taşımak bedavayı paralıya çevirir |
| 2 | **Model yönlendirme** | Aynı istekte **100 kata kadar** |
| 3 | **Bağlam disiplini** | Eklediğiniz her dosya **her turda** yeniden gönderiliyor |
| 4 | **Önbellek sırası** | Sabit kısmı sabit tutun — **20 kata kadar** |
| 5 | **Araç bütçesi** | *MCP: List Servers → Stop*; kullanmadığınızı kapatın |
| 6 | **Tur sayısı** | `/compact` · **Plan kipi** — agent modunda en güçlü |
| 7 | **Yeni sohbet refleksi** | Konu değiştiyse baştan başlayın |

**Altıncıyı atlamayın:** agent modunda tur sayısı diğer her kaldıraçla
çarpılıyor. Bağlam disiplini bir turda bir kez kazandırır, on iki turlu
bir koşuda on iki kez.

### 5.2 Always-on dosyanızı kesin

**Hedef: 500 token altı.** Her satıra şu testi uygulayın: *bu satır
soruların %80'inde gerekli mi?* Hayırsa taşıyın:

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

### 5.3 Model yönlendirme tablonuzu yazın

| İş türü | Model sınıfı | Gerekçe |
|---|---|---|
| Satır içi tamamlama | varsayılan | Hiç ölçülmüyor |
| Basit soru, kod okuma | hafif | Muhakeme gerekmiyor |
| Hata ayıklama, refactor | dengeli | Günlük işin dürüst ortası |
| Mimari, karmaşık agent işi | güçlü | Fiyatını hak ediyor |

> [!WARNING]
> **"Hafif" satırının yanına eşik notu yazın:** *"100K altı bağlam
> için"*. Haiku 5.5'te 100K'dan sonra fiyat 5 katına çıkıyor — notu
> yazmazsanız tavsiyeniz agent modunda **ters teper.**

> [!CAUTION]
> **Bu tabloyu `copilot-instructions.md`'ye koymayın.** Maliyeti
> düşürmek için yazdığınız tablo her isteğe eklenerek maliyeti
> **artırır.** Wiki'ye koyun.

### 5.4 Kural mı, alışkanlık mı?

Yanlış mekanizma ikisini birden kaybettirir:

| Kaldıraç | Mekanizma |
|---|---|
| **Bütçe sınırı** | **Teknik kontrol — tek gerçek yaptırım** |
| Model yönlendirme | Varsayılan ayar |
| Önbellek sırası | Politika |
| Araç bütçesi | Politika + onaylı liste |
| Yüzey ve bağlam | Eğitim + örnek |
| Tur sayısı, yeni sohbet | **Alışkanlık, başka bir şey değil** |

> "Yeni sohbet açın" maddesini politikaya yazarsanız iki şey olur:
> **kural işlemez** ve **yazan itibar kaybeder.**
> *Denetlenemeyen kural, kural değil temennidir.*

### 5.5 Bir sayfa yazın

Dört başlık, her birine **en çok iki madde**:

1. **Sahiplik** — talimat dosyalarını kim yazar, kim onaylar, ne zaman
   yeniden okunur?
2. **MCP onayı** — onaylı liste nerede durur? Global yapılandırmanın
   görünmezliğine ne cevap verilecek?
3. **Bütçe** — hangi kapsam, durdurma anahtarı açık mı, **blokeyi kim
   açar?**
4. **Ölçüm** — hangi metrikler izlenir, **kabul oranı nasıl ölçülür?**

> [!IMPORTANT]
> **İki madde yazın, yedi değil.** Yedi maddeyle çıkarsanız altı ay
> sonra kimse hatırlamaz. Her madde şu testten geçsin: **denetleyebilir
> miyiz?**

**Üçüncü başlık için uyarı:** bir hasar ihbarı akışında acil düzeltme
yapan geliştirici bloke olursa **kim, ne kadar sürede** sınırı
yükseltir? Bu sorunun cevabı yoksa bütçe politikanız sahada **ilk
krizde kaldırılır.**

### 5.6 İzin gerektirmeyen üç şey

1. **Doğru yüzey** — tamamlamanın halledeceği işi sohbete taşımayı
   bırakın. Ölçülmüyor, sınırsız, bedava.
2. **Plan kipiyle başlayın** — planı okuyun, düzeltin, sonra Agent'a
   geçin. On yanık turu önler.
3. **Konu değişince yeni sohbet**, uzun koşuda `/compact`. İkisi de tek
   tuş.

> [!CAUTION]
> **Dürüstlük teminatı:** işi yapamayan bir kurulum üreten optimizasyon,
> optimizasyon değildir. Başarısızlık sessiz olur — fatura düşer, kabul
> oranı da düşer, insanlar işi elle yapmaya döner ve kimse raporlamaz,
> çünkü bakılan metrik iyi görünür.
>
> Kontrol basit: **kabul edilebilirliği maliyetle aynı tabloya yazın.**

**Lab 5 çıktıları**

- [ ] Always-on dosya kesildi, **taşınan satırlar** belli
- [ ] Model yönlendirme tablosu yazıldı, eşik notu eklendi
- [ ] Bir sayfa karar yazıldı — **iki madde**, hepsi denetlenebilir
- [ ] Yarın uygulanacak tek kural seçildi

---

## Sonunda elinizde ne var

- **Kendi rakamınız** — Billing ekranından, tahmin değil
- **A/B koşunuzun dört satırı** — kabul edilebilirlik dahil
- **Bütçe kapsamınız ve durdurma anahtarının durumu**
- **Bir sayfa karar** — dört başlık, hepsi denetlenebilir
- **Yarın uygulayacağınız tek kural**

Bu beş şey kalıcı ürün. Geri kalan her şey bu sayfada durmaya devam
ediyor; bunlar sadece siz ölçtüğünüz için var.

---

## Hızlı başvuru

### Komutlar

| Komut | Ne yapar |
|---|---|
| `bash kurulum.sh` | Her şeyi kurar, MCP yapılandırmasını yazar |
| `bash TESHIS.sh` | Sekiz bölümlük teşhis — takıldığınızda |
| `source .venv/bin/activate` | **Her yeni terminal sekmesinde bir kez** |
| `python -m pytest tests -q` | 73 test |
| `python cost/scenarios.py` | Ekip ölçeğinde senaryo |
| `python cost/agent_mode.py` | Agent döngüsü, sekiz bölüm |
| `python cost/canli_izleme.py` | Canlı tüketim |
| `python cost/canli_izleme.py --butce 40` | Bütçe eşiği |

### VS Code

| Ne | Nerede |
|---|---|
| Kip seçimi | Sohbet panelinin **altındaki açılır liste** |
| MCP yapılandırma dosyası | `.mcp.json` — **repoda** · anahtar `mcpServers` |
| MCP başlat / durdur / yenile | Komut paleti → **MCP: List Servers** |
| MCP sorun teşhisi | **MCP: List Servers** → **Show Output** |
| Hangi harness | **Chat: Open Customizations** → **Migrations** |
| Üst düzey anahtar | **`mcpServers`** (eski `.vscode/mcp.json` → `servers`) |
| MCP yeniden yükleme | **MCP: List Servers → Restart** — IDE kapanmaz |
| Yeni sohbet | Panelin üstündeki **+** |
| Prompt çalıştırma | Sohbete `/` yazın |

### Kasım 2026 rakamları

| | |
|---|---|
| 1 AI kredisi | $0,01 |
| Business / Enterprise | 1.900 / 3.900 kredi · koltuk · ay |
| Havuz | **Faturalama birimi düzeyinde**, koltuk başına değil |
| Model aralığı | **100×** |
| Önbellek | **20×'e kadar** |
| Uzun bağlam eşiği | **modele göre** 100K / 200K / 272K |
| Haiku 5.5 uçurumu | 100K'da **5×** |
| `/compact` kazancı | %22 – %34 |
| Kod tamamlama | **Ölçülmüyor** |

---

## Sorun giderme

| Belirti | Sebep ve çözüm |
|---|---|
| `zsh: command not found: python` | Ortam etkin değil → `source .venv/bin/activate` |
| `ModuleNotFoundError: No module named 'mcp'` | **Yanlış Python'dasınız**, paket eksik değil |
| `ModuleNotFoundError: cost` | Depo kökünde değilsiniz → `cd` ile köke gidin |
| `No MCP server configured` | **MCP: List Servers → Start**; sebebi için **Show Output** |
| `cat: no such file` (.mcp.json) | `bash kurulum.sh` çalıştırın |
| Araç çağrısı "bilinmiyor" diyor | Agent kipinde değilsiniz |
| Kod değiştirdim, araç güncellenmedi | **MCP: List Servers → Restart** |
| Klasör adında boşluk var | **Sorun değil** — yollar tırnak içinde yazılıyor |

Hepsinden önce:

```bash
bash TESHIS.sh
```

Sekiz bölüm çıktı veriyor ve sekizincisi MCP yapılandırmasını denetleyip
sebebi söylüyor.

---

## Diğer belgeler

| Belge | Ne işe yarar |
|---|---|
| [`TOKEN-TASARRUFU.md`](TOKEN-TASARRUFU.md) | Token tasarrufu · en iyi uygulamalar. Kuruma dönünce elinizde kalacak başvuru belgesi. |
| [`Konu-Ozetleri.pdf`](Konu-Ozetleri.pdf) | **Basılabilir kitapçık** — konu anlatımı, 18 sayfa A4. Lab adımı içermez |
| [`CALISMA-KITABI.md`](CALISMA-KITABI.md) | Konu özetleri + aynı lablar anlatımlı hâlde. Sonradan dönmek için |
| [`LAB-KILAVUZU.md`](LAB-KILAVUZU.md) | Eğitmenli oturum için: adım adım süre bütçeleri ve zamanlama |

---

## Rakamlar hakkında

Fiyat tablosu: **GitHub Docs · Models and pricing · 24 Kasım 2026.**

Senaryo rakamları modellenmiş kullanım varsayımlarına dayanıyor — 140
koltuk, günde 4 istek, ayda 21 iş günü. **Kanıt değil, büyüklük
mertebesi göstergesi.** Kendi rakamınız her zaman
GitHub → Settings → Billing → Usage ekranındadır.

Fiyatlar ve eşikler değişiyor. `cost/calculator.py` içindeki `RATES`
tablosunu güncel tutun; araç bilinmeyen bir model görürse sessizce sıfır
saymak yerine sizi uyarır.

---

**Zekeriya Beşiroğlu** · [İstanbul Data Science Academy](https://istdsa.com)
· Zekeriya.besiroglu@istdsa.com

Soru ve düzeltmeler için bu deponun **Issues** sekmesini kullanabilirsiniz.
