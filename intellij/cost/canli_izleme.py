"""Agent tüketimini CANLI izleme.

    python cost/canli_izleme.py                 # örnek kaydı oynatır
    python cost/canli_izleme.py --kaynak stdin  # SDK olaylarını okur
    python cost/canli_izleme.py --kayit-uret    # örnek kaydı yeniden üretir

NEDEN BU ARAÇ VAR
-----------------
Faturalama ekranı ve AI usage raporu geçmişe bakar. Bir agent koşusu
devam ederken ne harcadığınızı göstermez. Oysa pahalıya çıkan koşu tam
o sırada olup bitiyor.

GitHub Copilot SDK bunu çözüyor: koşu sürerken olay yayıyor. En önemlisi
`assistant.usage` — her model API çağrısında bir kez, şu alanlarla:

    model, inputTokens, outputTokens, reasoningTokens,
    cacheReadTokens, cacheWriteTokens, cost, duration,
    timeToFirstTokenMs, finishReason, quotaSnapshots

Tur saymak için `assistant.turn_start` / `assistant.turn_end`, araç
çağrısı saymak için `tool.execution_start` / `tool.execution_complete`,
bağlam penceresi doluluğu için `session.usage_info` (currentTokens,
tokenLimit).

Kaynak: docs.github.com/en/copilot/how-tos/copilot-sdk/features/
        usage-and-billing  ve  .../streaming-events

ÖNEMLİ BİR AYRIM
----------------
SDK'nın `cost` alanı DOLAR DEĞİL — premium istek çarpanı. Oturum
toplamı `session.usage.getMetrics` içinde `totalNanoAiu` olarak geliyor
ve krediye çevirmek için 1e9'a bölünüyor (GitHub bu dönüşümü kendi
faturalama dokümanıyla doğrulamanızı söylüyor).

Bu araç parayı KENDİSİ hesaplıyor: token sayılarını cost/calculator.py
içindeki fiyat tablosuyla çarpıyor. SDK'nın kendi rakamı da geldiğinde
yanına ayrıca yazılıyor, böylece ikisini karşılaştırabilirsiniz.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cost.calculator import (  # noqa: E402
    CREDIT_USD,
    RATE_SOURCE,
    RATES,
    Interaction,
)

KAYIT = Path(__file__).resolve().parent / "ornek_kosu.jsonl"

# SDK model adları ile fiyat tablosu anahtarlarımız arasındaki köprü.
# Tanımadığı bir model gelirse araç bunu söylüyor, sessizce 0 saymıyor.
MODEL_ESLEME = {
    "claude-sonnet-5.5": "claude-sonnet-5.5",
    "claude-sonnet-5": "claude-sonnet-5.5",
    "claude-haiku-5.5": "claude-haiku-5.5",
    "claude-opus-5.5": "claude-opus-5.5",
    "gpt-6-luna": "gpt-6-luna",
    "gpt-6-sol": "gpt-6-sol",
    "gpt-6.1-sol": "gpt-6.1-sol",
    "gpt-6-astra": "gpt-6-astra",
    "gpt-5.6-luna": "gpt-5.6-luna",
    "gpt-5.6-terra": "gpt-5.6-terra",
    "gpt-5.6-sol": "gpt-5.6-sol",
}


def _alan(d: dict, *adlar, default=0):
    """SDK alan adları camelCase; bazı istemciler snake_case yazıyor."""
    for ad in adlar:
        if ad in d and d[ad] is not None:
            return d[ad]
    return default


@dataclass
class Izleyici:
    """Olay akışını okuyup koşan toplamları tutar."""

    butce_kredi: float | None = None

    turlar: int = 0
    arac_cagrilari: int = 0
    arac_basarisiz: int = 0
    girdi: int = 0
    cikti: int = 0
    muhakeme: int = 0
    onbellek_okuma: int = 0
    onbellek_yazma: int = 0
    cagrilar: int = 0
    sure_ms: float = 0.0
    bilinmeyen_model: set[str] = field(default_factory=set)
    model_dagilimi: dict[str, int] = field(default_factory=dict)
    sdk_nano_aiu: float | None = None
    baglam_simdi: int = 0
    baglam_limit: int = 0
    _maliyet: float = 0.0

    # ---------------------------------------------------------------- olaylar
    def olay(self, ev: dict) -> str | None:
        """Bir olayı işler. Ekrana yazılacak satırı döndürür (varsa)."""
        tur = ev.get("type") or ev.get("event") or ""
        d = ev.get("data") or ev

        if tur == "assistant.turn_start":
            self.turlar += 1
            return f"tur {self.turlar} başladı"

        if tur == "tool.execution_start":
            self.arac_cagrilari += 1
            ad = _alan(d, "name", "toolName", default="?")
            return f"  araç → {ad}"

        if tur == "tool.execution_complete":
            if _alan(d, "success", default=True) is False:
                self.arac_basarisiz += 1
                return "  araç ✗ başarısız"
            return None

        if tur == "session.usage_info":
            self.baglam_simdi = int(_alan(d, "currentTokens", "current_tokens"))
            self.baglam_limit = int(_alan(d, "tokenLimit", "token_limit"))
            return None

        if tur == "assistant.usage":
            return self._kullanim(d)

        if tur == "session.usage_metrics":  # getMetrics anlık görüntüsü
            nano = _alan(d, "totalNanoAiu", "total_nano_aiu", default=None)
            if nano is not None:
                self.sdk_nano_aiu = float(nano)
            return None

        return None

    def _kullanim(self, d: dict) -> str:
        self.cagrilar += 1
        model = str(_alan(d, "model", default="?"))
        g = int(_alan(d, "inputTokens", "input_tokens"))
        c = int(_alan(d, "outputTokens", "output_tokens"))
        m = int(_alan(d, "reasoningTokens", "reasoning_tokens"))
        oo = int(_alan(d, "cacheReadTokens", "cache_read_tokens"))
        oy = int(_alan(d, "cacheWriteTokens", "cache_write_tokens"))

        self.girdi += g
        self.cikti += c
        self.muhakeme += m
        self.onbellek_okuma += oo
        self.onbellek_yazma += oy
        self.sure_ms += float(_alan(d, "duration", default=0) or 0)
        self.model_dagilimi[model] = self.model_dagilimi.get(model, 0) + 1

        anahtar = MODEL_ESLEME.get(model)
        if anahtar is None:
            self.bilinmeyen_model.add(model)
            bu = 0.0
        else:
            bu = Interaction(
                anahtar,
                input_tokens=g,
                output_tokens=c,
                cached_input_tokens=oo,
                cache_write_tokens=oy,
            ).cost_usd()
            self._maliyet += bu

        uyari = ""
        if anahtar is None:
            uyari = "  ⚠ fiyatı bilinmiyor"
        elif Interaction(anahtar, input_tokens=g + oo).is_long_context():
            uyari = "  ⚠ UZUN BAĞLAM"

        return (f"  çağrı {self.cagrilar:>2}  {model:<18} "
                f"g={g:>7,} ç={c:>5,} öo={oo:>7,}  "
                f"{bu / CREDIT_USD:>6.2f} kredi{uyari}")

    # ---------------------------------------------------------------- raporlar
    def kredi(self) -> float:
        return self._maliyet / CREDIT_USD

    def butce_durumu(self) -> str | None:
        if self.butce_kredi is None or self.butce_kredi <= 0:
            return None
        oran = self.kredi() / self.butce_kredi * 100
        if oran >= 100:
            return f"BÜTÇE AŞILDI — %{oran:.0f}"
        if oran >= 90:
            return f"bütçenin %{oran:.0f}'ı"
        if oran >= 75:
            return f"bütçenin %{oran:.0f}'ı"
        return f"bütçenin %{oran:.0f}'ı"

    def satir(self) -> str:
        """Tek satırlık canlı durum çubuğu."""
        p = [f"tur {self.turlar}", f"araç {self.arac_cagrilari}",
             f"{self.kredi():.2f} kredi (${self._maliyet:.4f})"]
        if self.baglam_limit:
            p.append(f"bağlam %{self.baglam_simdi / self.baglam_limit * 100:.0f}")
        b = self.butce_durumu()
        if b:
            p.append(b)
        return "  │  ".join(p)

    def ozet(self) -> str:
        satirlar = ["", "=" * 70, "KOŞU ÖZETİ", "=" * 70]
        satirlar.append(f"  Tur sayısı            : {self.turlar}")
        satirlar.append(f"  Model API çağrısı     : {self.cagrilar}")
        satirlar.append(f"  Araç çağrısı          : {self.arac_cagrilari}"
                        + (f"  ({self.arac_basarisiz} başarısız)"
                           if self.arac_basarisiz else ""))
        satirlar.append("")
        satirlar.append(f"  Girdi token           : {self.girdi:>10,}")
        satirlar.append(f"  Önbellekten okunan    : {self.onbellek_okuma:>10,}")
        satirlar.append(f"  Önbelleğe yazılan     : {self.onbellek_yazma:>10,}")
        satirlar.append(f"  Çıktı token           : {self.cikti:>10,}"
                        + (f"  ({self.muhakeme:,} muhakeme)"
                           if self.muhakeme else ""))
        toplam = self.girdi + self.onbellek_okuma + self.cikti
        satirlar.append(f"  TOPLAM                : {toplam:>10,}")
        satirlar.append("")
        satirlar.append(f"  Maliyet               : ${self._maliyet:.4f}"
                        f"  =  {self.kredi():.2f} kredi")
        if self.sdk_nano_aiu is not None:
            satirlar.append(f"  SDK'nın kendi rakamı  : "
                            f"{self.sdk_nano_aiu / 1e9:.2f} kredi "
                            f"(totalNanoAiu / 1e9)")
        if self.cagrilar:
            satirlar.append(f"  Çağrı başına ortalama : "
                            f"{self.kredi() / self.cagrilar:.2f} kredi")
        if self.turlar:
            satirlar.append(f"  Tur başına ortalama   : "
                            f"{self.kredi() / self.turlar:.2f} kredi")
        if self.sure_ms:
            satirlar.append(f"  Model süresi          : "
                            f"{self.sure_ms / 1000:.1f} sn")
        b = self.butce_durumu()
        if b:
            satirlar.append("")
            satirlar.append(f"  Bütçe ({self.butce_kredi:g} kredi) : {b}")
        if self.bilinmeyen_model:
            satirlar.append("")
            satirlar.append("  ⚠ Fiyat tablosunda olmayan model(ler): "
                            + ", ".join(sorted(self.bilinmeyen_model)))
            satirlar.append("    Bu çağrılar maliyete EKLENMEDİ — tablo "
                            "güncellenmeli.")
        satirlar.append("=" * 70)
        return "\n".join(satirlar)


# ---------------------------------------------------------------------------
# Örnek kayıt
# ---------------------------------------------------------------------------
# Gerçek bir SDK akışına bağlanamadığınızda lab yine çalışsın diye, 12 turluk
# bir koşunun olay akışı buraya yazılabiliyor. Alan adları gerçek SDK ile
# aynı; tek fark olayların uydurulmuş olması.


def kayit_uret(yol: Path = KAYIT) -> int:
    """Örnek bir agent koşusunun olay akışını üretir."""
    taban, artis = 20_000, 3_000
    olaylar: list[dict] = [{"type": "session.created",
                            "data": {"sessionId": "ornek-kosu-1"}}]
    araclar = ["police_ara", "hasar_gecmisi", "standart_getir",
               "reasurans_limiti", "dosya_oku"]
    for i in range(12):
        olaylar.append({"type": "assistant.turn_start",
                        "data": {"turnId": f"t{i + 1}"}})
        gecmis = artis * i
        olaylar.append({"type": "assistant.usage", "data": {
            "model": "claude-sonnet-5.5",
            "inputTokens": taban + gecmis if i == 0 else gecmis,
            "cacheReadTokens": 0 if i == 0 else taban,
            "cacheWriteTokens": taban if i == 0 else 0,
            "outputTokens": 700,
            "reasoningTokens": 180,
            "duration": 4200,
            "timeToFirstTokenMs": 820,
            "finishReason": "tool_calls" if i < 11 else "stop",
            "cost": 1,
        }})
        olaylar.append({"type": "session.usage_info", "data": {
            "currentTokens": taban + gecmis + 700,
            "tokenLimit": 272_000,
        }})
        if i < 11:
            arac = araclar[i % len(araclar)]
            olaylar.append({"type": "tool.execution_start",
                            "data": {"toolCallId": f"c{i}", "name": arac}})
            olaylar.append({"type": "tool.execution_complete",
                            "data": {"toolCallId": f"c{i}", "success": True}})
        olaylar.append({"type": "assistant.turn_end",
                        "data": {"turnId": f"t{i + 1}"}})
    olaylar.append({"type": "session.usage_metrics",
                    "data": {"totalNanoAiu": 59_200_000_000}})
    olaylar.append({"type": "session.idle", "data": {}})

    yol.write_text("\n".join(json.dumps(o, ensure_ascii=False)
                             for o in olaylar) + "\n", encoding="utf-8")
    return len(olaylar)


# ---------------------------------------------------------------------------
# Çalıştırma
# ---------------------------------------------------------------------------


def akis(kaynak: str):
    if kaynak == "stdin":
        for satir in sys.stdin:
            satir = satir.strip()
            if satir:
                yield satir
        return
    if not KAYIT.exists():
        kayit_uret()
    for satir in KAYIT.read_text(encoding="utf-8").splitlines():
        if satir.strip():
            yield satir


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Agent koşusunun tüketimini canlı izler.")
    ap.add_argument("--kaynak", choices=("ornek", "stdin"), default="ornek",
                    help="ornek: paketteki kaydı oynatır (varsayılan). "
                         "stdin: SDK olaylarını satır satır okur.")
    ap.add_argument("--butce", type=float, default=None, metavar="KREDI",
                    help="Bu koşu için kredi bütçesi; aşımda uyarır.")
    ap.add_argument("--hiz", type=float, default=0.12, metavar="SN",
                    help="Örnek oynatmada satır arası bekleme (0 = anında).")
    ap.add_argument("--sessiz", action="store_true",
                    help="Satır satır akışı basmaz, yalnızca özeti verir.")
    ap.add_argument("--kayit-uret", action="store_true",
                    help="Örnek kaydı yeniden üretip çıkar.")
    a = ap.parse_args()

    if a.kayit_uret:
        n = kayit_uret()
        print(f"{KAYIT} yazıldı — {n} olay")
        return 0

    izl = Izleyici(butce_kredi=a.butce)
    print("=" * 70)
    print("CANLI AGENT TÜKETİMİ")
    print("=" * 70)
    print(f"  Kaynak      : {a.kaynak}")
    print(f"  Fiyat tablosu: {RATE_SOURCE}")
    if a.butce:
        print(f"  Bütçe       : {a.butce:g} kredi")
    print("-" * 70)

    bekle = a.hiz if a.kaynak == "ornek" else 0.0
    uyarildi: set[int] = set()

    for satir in akis(a.kaynak):
        try:
            ev = json.loads(satir)
        except json.JSONDecodeError:
            continue  # SDK akışında olay olmayan satırlar olabilir
        if not isinstance(ev, dict):
            continue

        msj = izl.olay(ev)
        if msj and not a.sessiz:
            print(msj)
            if bekle:
                time.sleep(bekle)

        # Bütçe eşikleri bir kez uyarır
        if izl.butce_kredi:
            oran = izl.kredi() / izl.butce_kredi * 100
            for esik in (75, 90, 100):
                if oran >= esik and esik not in uyarildi:
                    uyarildi.add(esik)
                    im = "⛔" if esik == 100 else "⚠"
                    print(f"  {im} bütçenin %{esik}'ına ulaşıldı "
                          f"({izl.kredi():.2f} / {izl.butce_kredi:g} kredi)")

        if (ev.get("type") or "") == "assistant.turn_end" and not a.sessiz:
            print(f"  └─ {izl.satir()}")

    print(izl.ozet())

    if izl.butce_kredi and izl.kredi() >= izl.butce_kredi:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
