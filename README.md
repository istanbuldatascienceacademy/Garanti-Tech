# Copilot, MCP ve Token Ekonomisi

**Türkçe** · [English](README.en.md)

Bir günlük atölyenin **katılımcı materyali**. Lab çalışmalarını kendi
başınıza, baştan sona yapabilirsiniz.

İki sürüm var. **IDE'nize uyan klasörü açın:**

| Klasör | Kimin için |
|---|---|
| **[`intellij/`](intellij/)** | IntelliJ IDEA ve diğer JetBrains IDE'leri |
| **[`vscode/`](vscode/)** | Visual Studio Code |

---

## Başlarken

> [!IMPORTANT]
> **Deponun kökünü değil, IDE'nize uyan klasörü çalışma alanı olarak
> açın.**
>
> Copilot talimat dosyalarını (`.github/`) ve MCP yapılandırmasını
> (`.mcp.json`) **çalışma alanının kökünde** arıyor. Depoyu kökünden
> açarsanız hiçbirini bulamaz ve lablar çalışmaz.

**VS Code:** `File → Open Folder…` → `vscode` klasörünü seçin
**IntelliJ:** `File → Open…` → `intellij` klasörünü seçin

Sonra o klasörün içindeki terminalde:

```bash
bash kurulum.sh
```

Gerisini klasörün kendi `README.md` dosyası anlatıyor.

---

## Klasörde ne var

| Dosya | Ne işe yarar |
|---|---|
| `README.md` | **Lab çalışmaları** — adım adım, kendi başınıza |
| `LAB-KILAVUZU.md` | Aynı labların yazdırılabilir kılavuzu, içine not alabileceğiniz tablolarla |
| `CALISMA-KITABI.md` | Konu anlatımı + lablar, sonradan dönmek için |
| `Konu-Ozetleri.pdf` | Konu anlatımının basılabilir kitapçığı (18–20 sayfa A4) |
| `kurulum.sh` | Tek komutluk kurulum |
| `TESHIS.sh` | Takıldığınızda sekiz bölümlük teşhis |
| `cost/` `mcp_server/` `tests/` | Lablarda çalıştıracağınız kod |

---

## Ön koşullar

| Gerekli | Neden |
|---|---|
| **VS Code** veya **IntelliJ IDEA** 2025.2+ | Lab 1, 2 ve 3.5 IDE içinde |
| **GitHub Copilot eklentisi**, güncel sürüm | MCP, özel ajan ve skill desteği |
| **Etkin Copilot aboneliği** | Agent kipi ve araç çağrısı |
| **Python 3.10+** | Lab 2, 3 ve 4'ün scriptleri |

Kod tarafı Python; **Java bilmeniz gerekmiyor.** Lab 2'nin bir adımında
yirmi satır Python yazacaksınız ve iskeleti hazır.

> [!NOTE]
> Billing ekranı ve bütçe ayarlarını gerektiren iki adım var (Lab 3.1 ve
> 4.5). Yönetici erişiminiz yoksa **labları yine yapabilirsiniz** —
> o adımlarda hangi ekranı kimden isteyeceğinizi yazmanız yeterli.

---

## İki sürüm neden farklı

Kod aynı; değişen, Copilot'un IDE'de nasıl davrandığı. Kasım 2026
itibarıyla:

| | IntelliJ | VS Code |
|---|---|---|
| MCP yapılandırması | `~/.config/github-copilot/intellij/mcp.json` — **global** | `.mcp.json` — **repoda, PR'da incelenebilir** |
| Üst düzey anahtar | `servers` | `mcpServers` |
| Sunucuyu yenileme | IDE'yi tamamen kapatıp açmak | **MCP: List Servers → Restart** |
| Sunucu başlamazsa | Sessizce ölür | **Show Output** ile sebebi okunur |
| Prompt dosyaları | `.prompt.md` çalışıyor | **Yüklenmiyor** → `.github/skills/<ad>/SKILL.md` |

Son satır Kasım 2026'nın en çok iş çıkaran değişikliği: VS Code
**Copilot harness**'a geçti ve bu harness prompt dosyalarını yüklemiyor.
Eski *Local harness* hâlâ yüklüyor ama **Şubat 2027'de kalkıyor.**

---

## Rakamlar hakkında

Fiyat tablosu: **GitHub Docs · Models and pricing · 24 Kasım 2026.**
Senaryo rakamları modellenmiş kullanım varsayımlarına dayanıyor —
**kanıt değil, büyüklük mertebesi göstergesi.** Kendi gerçek rakamınız
her zaman **GitHub → Settings → Billing → Usage** ekranındadır.

Fiyatlar ve eşikler değişiyor; `cost/calculator.py` içindeki `RATES`
tablosunu güncel tutun.

---

**Zekeriya Beşiroğlu** · [İstanbul Data Science Academy](https://istdsa.com)
· Zekeriya.besiroglu@istdsa.com

Soru ve düzeltmeler için bu deponun **Issues** sekmesini kullanabilirsiniz.
