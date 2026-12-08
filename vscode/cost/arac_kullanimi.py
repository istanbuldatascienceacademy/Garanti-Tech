"""Hangi araç kaç kere çağrıldı — ve hangisi hiç çağrılmadı.

    python cost/arac_kullanimi.py                      # örnek kayıt
    python cost/arac_kullanimi.py --kayit kendi.jsonl
    cat olaylar.jsonl | python cost/arac_kullanimi.py --kaynak stdin
    python cost/arac_kullanimi.py --listeleme-yok      # sunucu başlatma

NEDEN BU ARAÇ VAR
-----------------
Atölyenin en çok tekrarlanan tavsiyesi şu: *bugün kullanmadığınız
sunucuyu kapatın.* Araç şemaları, o sunucu bağlı olduğu SÜRECE yapılan
HER isteğe ekleniyor — o soruda kullanıp kullanmamanız fark etmiyor.

Ama tavsiye ölçülmeden veriliyor. "Kullanmadığınız" hangisi? Kimse
bilmiyor, çünkü kimse saymıyor.

Bu araç iki tarafı karşılaştırıyor:

    TANIMLI    yapılandırmadaki her sunucuya bağlanıp tools/list sorar
    ÇAĞRILAN   olay kaydındaki tool.execution_start olaylarını sayar

Aradaki fark, her istekte bedelini ödediğiniz ama hiç kullanmadığınız
şemalar. Bu, Lab 4.8'in aynı deseni: kurum ölçülen şeyi yönetiyor,
ölçülmeyen şey sessizce büyüyor.

SINIRLAR — dürüst olalım
------------------------
- Kayıt neyi kapsıyorsa o sayılır. Bir aracı geçen hafta kullandıysanız
  ve kayıt bugüne aitse, burada "kullanılmamış" görünür. Uzun bir
  pencereyi birleştirmek için birden fazla kaydı `cat` ile verin.
- `tool.execution_start` yalnızca GERÇEKTEN ÇAĞRILAN aracı gösterir.
  Modelin okuyup "bu değil" diye geçtiği şema da parayı yakar ama
  burada görünmez. Yani gerçek israf, buradaki rakamdan BÜYÜK.
- Token tahmini araç başına 90 token; `arac_maliyeti` ile aynı kaba
  tahmin, ölçüm değil.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
VARSAYILAN_KAYIT = KOK / "cost" / "ornek_kosu.jsonl"
ARAC_BASINA_TOKEN = 90

# kurulum.sh'ın yazdığı yerler; anahtar adı sürüme göre değişiyor
YAPILANDIRMA_YERLERI = [
    (KOK / ".mcp.json", "mcpServers"),
    (KOK / ".vscode" / "mcp.json", "servers"),
    (Path.home() / ".config" / "github-copilot" / "intellij" / "mcp.json", "servers"),
]
if os.environ.get("LOCALAPPDATA"):
    YAPILANDIRMA_YERLERI.append(
        (Path(os.environ["LOCALAPPDATA"]) / "github-copilot" / "intellij" / "mcp.json",
         "servers"))


# --------------------------------------------------------------- kayıt tarafı


def cagrilari_say(satirlar) -> Counter:
    """tool.execution_start olaylarını araç adına göre sayar."""
    sayac: Counter = Counter()
    for satir in satirlar:
        satir = satir.strip()
        if not satir:
            continue
        try:
            olay = json.loads(satir)
        except json.JSONDecodeError:
            continue
        if olay.get("type") != "tool.execution_start":
            continue
        ad = (olay.get("data") or {}).get("name")
        if ad:
            sayac[ad] += 1
    return sayac


# ------------------------------------------------------------ sunucu tarafı


def yapilandirma_bul(acik_yol: Path | None):
    """Okunabilen ilk MCP yapılandırmasını döndürür."""
    adaylar = [(acik_yol, None)] if acik_yol else YAPILANDIRMA_YERLERI
    for yol, anahtar in adaylar:
        if not yol or not yol.exists():
            continue
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except json.JSONDecodeError as hata:
            return yol, {}, f"JSON bozuk: {hata}"
        for a in ([anahtar] if anahtar else ["mcpServers", "servers"]):
            if isinstance(veri.get(a), dict) and veri[a]:
                return yol, veri[a], None
        return yol, {}, "dosyada sunucu tanımı yok"
    return None, {}, None


async def _sunucudan_listele(tanim: dict, zaman_asimi: float) -> list[str]:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    parametre = StdioServerParameters(
        command=tanim["command"],
        args=list(tanim.get("args") or []),
        env={**os.environ, **(tanim.get("env") or {})},
    )

    async def calis():
        async with stdio_client(parametre) as (oku, yaz):
            async with ClientSession(oku, yaz) as oturum:
                await oturum.initialize()
                sonuc = await oturum.list_tools()
                return [t.name for t in sonuc.tools]

    return await asyncio.wait_for(calis(), timeout=zaman_asimi)


def envanter_topla(sunucular: dict, zaman_asimi: float, atla: set[str]):
    """Her sunucuyu başlatıp tools/list sorar. (araçlar, hatalar) döner."""
    envanter: dict[str, list[str]] = {}
    hatalar: dict[str, str] = {}
    for ad, tanim in sunucular.items():
        if ad in atla:
            hatalar[ad] = "atlandı (--atla)"
            continue
        if not isinstance(tanim, dict) or not tanim.get("command"):
            hatalar[ad] = "tanımda command yok (uzak sunucu olabilir)"
            continue
        print(f"  … {ad} sorgulanıyor", file=sys.stderr)
        try:
            envanter[ad] = asyncio.run(_sunucudan_listele(tanim, zaman_asimi))
        except asyncio.TimeoutError:
            hatalar[ad] = f"{zaman_asimi:.0f} sn içinde cevap vermedi"
        except Exception as hata:  # sunucu çökebilir, komut bulunamayabilir
            hatalar[ad] = f"{type(hata).__name__}: {hata}"[:120]
    return envanter, hatalar


# ------------------------------------------------------------------- rapor


def rapor(sayac: Counter, envanter: dict[str, list[str]],
          hatalar: dict[str, str]) -> str:
    satirlar: list[str] = []
    tanimli = {(s, a) for s, araclar in envanter.items() for a in araclar}
    tanimli_adlar = {a for _, a in tanimli}

    if sayac:
        satirlar += ["KULLANILAN ARAÇLAR", ""]
        for ad, adet in sayac.most_common():
            nereden = next((s for s, a in tanimli if a == ad), None)
            etiket = f"{nereden} / {ad}" if nereden else ad
            satirlar.append(f"  {etiket:<44}{adet:>4} çağrı")
    else:
        satirlar.append("Kayıtta hiç araç çağrısı yok.")

    if envanter:
        kullanilmayan = sorted((s, a) for s, a in tanimli if a not in sayac)
        satirlar += ["", "KULLANILMAYAN ARAÇLAR "
                         "— şeması her isteğe gidiyor, çağrı yok", ""]
        if kullanilmayan:
            for sunucu, ad in kullanilmayan:
                satirlar.append(f"  {f'{sunucu} / {ad}':<44}{0:>4} çağrı")
        else:
            satirlar.append("  (yok — tanımlı her araç en az bir kez çağrılmış)")

        toplam = len(tanimli)
        kullanilan = len(tanimli_adlar & set(sayac))
        satirlar += ["",
                     f"  {toplam} araç tanımlı · {kullanilan} tanesi kullanıldı "
                     f"· {len(kullanilmayan)} tanesi hiç çağrılmadı"]
        if kullanilmayan:
            israf = len(kullanilmayan) * ARAC_BASINA_TOKEN
            satirlar.append(f"  Boşa giden şema: ~{israf:,} token "
                            f"— HER istekte, bu sunucular bağlı olduğu sürece")

        # sunucu başına özet: tamamen kullanılmayan sunucu = kapatılacak aday
        bos = [s for s, araclar in envanter.items()
               if araclar and not any(a in sayac for a in araclar)]
        if bos:
            satirlar += ["", "  KAPATMA ADAYI — bu sunuculardan hiçbir araç "
                             "çağrılmamış:"]
            for s in sorted(bos):
                satirlar.append(f"    {s}  ({len(envanter[s])} araç, "
                                f"~{len(envanter[s]) * ARAC_BASINA_TOKEN:,} token)")

    yabanci = sorted(set(sayac) - tanimli_adlar) if envanter else []
    if yabanci:
        satirlar += ["", "KAYITTA VAR, ENVANTERDE YOK", ""]
        for ad in yabanci:
            satirlar.append(f"  {ad:<44}{sayac[ad]:>4} çağrı")
        satirlar.append("  Yerleşik araç olabilir, ya da sonradan kaldırılmış "
                        "bir sunucudan gelmiş olabilir.")

    if hatalar:
        satirlar += ["", "SORGULANAMAYAN SUNUCULAR", ""]
        for ad, sebep in sorted(hatalar.items()):
            satirlar.append(f"  {ad:<24}{sebep}")
        satirlar.append("  Bu sunucuların araçları yukarıdaki sayıma GİRMEDİ.")

    if not envanter and not hatalar:
        satirlar += ["", "Sunucu envanteri alınmadı — yalnızca kayıt sayıldı.",
                     "Kullanılmayan araçları görmek için yapılandırmanızın "
                     "bulunduğu dizinde çalıştırın."]

    return "\n".join(satirlar)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Araç çağrılarını sayar, kullanılmayan şemaları bulur.")
    ap.add_argument("--kayit", type=Path, default=VARSAYILAN_KAYIT,
                    help="JSONL olay kaydı")
    ap.add_argument("--kaynak", choices=("dosya", "stdin"), default="dosya")
    ap.add_argument("--yapilandirma", type=Path, default=None,
                    help="MCP yapılandırma dosyası (otomatik aranır)")
    ap.add_argument("--listeleme-yok", action="store_true",
                    help="Sunucuları başlatma, yalnızca kaydı say")
    ap.add_argument("--atla", action="append", default=[],
                    help="Sorgulanmayacak sunucu adı (birden çok kez verilebilir)")
    ap.add_argument("--zaman-asimi", type=float, default=15.0)
    s = ap.parse_args(argv)

    if s.kaynak == "stdin":
        sayac = cagrilari_say(sys.stdin)
    else:
        if not s.kayit.exists():
            print(f"Kayıt bulunamadı: {s.kayit}", file=sys.stderr)
            return 2
        with s.kayit.open(encoding="utf-8") as d:
            sayac = cagrilari_say(d)

    envanter: dict[str, list[str]] = {}
    hatalar: dict[str, str] = {}
    if not s.listeleme_yok:
        yol, sunucular, sorun = yapilandirma_bul(s.yapilandirma)
        if yol is None:
            print("  MCP yapılandırması bulunamadı — yalnızca kayıt sayılıyor.",
                  file=sys.stderr)
        elif sorun:
            print(f"  {yol}: {sorun}", file=sys.stderr)
        else:
            print(f"  Yapılandırma: {yol}", file=sys.stderr)
            envanter, hatalar = envanter_topla(
                sunucular, s.zaman_asimi, set(s.atla))

    print(rapor(sayac, envanter, hatalar))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
