"""Kabul oranı — aynı adı taşıyan İKİ ayrı sayı.

    python cost/kabul_orani.py                       # paketteki örnek veri
    python cost/kabul_orani.py --veri kendi.json     # kendi org veriniz

NEDEN BU ARAÇ VAR
-----------------
"Acceptance rate" tek bir metrik değil. Aynı isimle dolaşan iki farklı
hesap var ve ikisi aynı veriden farklı sayılar üretiyor:

    SAYIYA GÖRE   total_code_acceptances / total_code_suggestions
    SATIRA GÖRE   total_code_lines_accepted / total_code_lines_suggested

GitHub'ın kendi panosundaki "Code completion acceptance rate" birincisi.
Yaygın kullanılan açık kaynak Copilot Metrics Viewer ikincisini
hesaplıyor ve ona da "Acceptance Rate" diyor.

Fark nereden çıkıyor? total_code_acceptances, öneri BİR satır da olsa
ON İKİ satır da olsa +1 sayıyor. Yani sayıya göre oran kısa
tamamlamalara, satıra göre oran uzun tamamlamalara ağırlık veriyor.

Bu veride her dilin kendi içinde iki oranı AYNI. Buna rağmen TOPLAM
oranlar birbirini tutmuyor. Sebebi basit ve önemli: iki hesap farklı
şeyle ağırlıklandırıyor. Bir metriğin bileşenleri uyuşurken toplamının
uyuşmaması, ağırlığın nerede olduğunu sormanız gerektiği anlamına gelir.

BÖLEN SIFIR TUZAĞI
------------------
Gerçek organizasyon verilerinde total_code_acceptances dolu gelirken
total_code_suggestions sıfır gelen satırlar bildirildi. Oran
hesaplanamaz. Bu araç böyle satırları toplamın DIŞINDA bırakıp ayrıca
listeler — çünkü sessizce sıfır saymak ya da sessizce atmak, panodaki
rakamın neden tuhaf olduğunu gizler.

Kaynak: docs.github.com/en/copilot/reference/copilot-usage-metrics
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

VARSAYILAN_VERI = Path(__file__).with_name("ornek_metrics.json")


@dataclass
class Satir:
    """Tek bir dilin bir haftalık tamamlama sayıları."""

    dil: str
    oneri: int
    kabul: int
    satir_oneri: int
    satir_kabul: int

    @property
    def sayiya_gore(self) -> float | None:
        return self.kabul / self.oneri if self.oneri else None

    @property
    def satira_gore(self) -> float | None:
        return self.satir_kabul / self.satir_oneri if self.satir_oneri else None

    @property
    def satir_basina(self) -> float | None:
        """Öneri başına kaç satır — iki oranın neden ayrıştığının sebebi."""
        return self.satir_oneri / self.oneri if self.oneri else None

    @property
    def saglam(self) -> bool:
        return self.oneri > 0 and self.satir_oneri > 0


def oku(yol: Path) -> list[Satir]:
    """Metrics gövdesini düzleştirip dil satırlarına indirger."""
    veri = json.loads(yol.read_text(encoding="utf-8"))
    satirlar: list[Satir] = []
    tamamlama = veri.get("copilot_ide_code_completions") or {}
    for editor in tamamlama.get("editors") or []:
        for model in editor.get("models") or []:
            for dil in model.get("languages") or []:
                satirlar.append(
                    Satir(
                        dil=dil.get("name", "?"),
                        oneri=int(dil.get("total_code_suggestions") or 0),
                        kabul=int(dil.get("total_code_acceptances") or 0),
                        satir_oneri=int(dil.get("total_code_lines_suggested") or 0),
                        satir_kabul=int(dil.get("total_code_lines_accepted") or 0),
                    )
                )
    return satirlar


def _yuzde(deger: float | None) -> str:
    return "—" if deger is None else f"{deger * 100:.1f}%"


def _sayi(deger: float | None) -> str:
    return "—" if deger is None else f"{deger:.1f}"


def rapor(satirlar: list[Satir]) -> str:
    saglam = [s for s in satirlar if s.saglam]
    bozuk = [s for s in satirlar if not s.saglam]

    basliklar = ("DİL", "ÖNERİ", "KABUL", "SATIR ÖNERİ", "SATIR KABUL",
                 "SATIR/ÖNERİ", "SAYIYA GÖRE", "SATIRA GÖRE")
    genis = (14, 8, 8, 13, 13, 13, 13, 13)

    def hizala(hucreler) -> str:
        bas, *kalan = ((str(h), g) for h, g in zip(hucreler, genis))
        return bas[0].ljust(bas[1]) + "".join(h.rjust(g) for h, g in kalan)

    cikti = [hizala(basliklar), "─" * sum(genis)]
    for s in saglam:
        cikti.append(hizala((s.dil, f"{s.oneri:,}", f"{s.kabul:,}",
                             f"{s.satir_oneri:,}", f"{s.satir_kabul:,}",
                             _sayi(s.satir_basina), _yuzde(s.sayiya_gore),
                             _yuzde(s.satira_gore))))

    toplam = Satir(
        dil="TOPLAM",
        oneri=sum(s.oneri for s in saglam),
        kabul=sum(s.kabul for s in saglam),
        satir_oneri=sum(s.satir_oneri for s in saglam),
        satir_kabul=sum(s.satir_kabul for s in saglam),
    )
    cikti += ["─" * sum(genis),
              hizala((toplam.dil, f"{toplam.oneri:,}", f"{toplam.kabul:,}",
                      f"{toplam.satir_oneri:,}", f"{toplam.satir_kabul:,}",
                      _sayi(toplam.satir_basina), _yuzde(toplam.sayiya_gore),
                      _yuzde(toplam.satira_gore)))]

    cikti += ["", "İKİ RAKAM, İKİ HİKÂYE",
              f"  Sayıya göre : {_yuzde(toplam.sayiya_gore)}"
              "   → GitHub panosunun gösterdiği",
              f"  Satıra göre : {_yuzde(toplam.satira_gore)}"
              "   → Copilot Metrics Viewer'ın hesapladığı"]

    if toplam.sayiya_gore and toplam.satira_gore:
        kat = toplam.sayiya_gore / toplam.satira_gore
        cikti.append(f"  Aradaki fark: {kat:.1f} kat")

    if bozuk:
        cikti += ["", f"⚠  {len(bozuk)} satır toplamın DIŞINDA bırakıldı "
                      "(bölen sıfır):"]
        for s in bozuk:
            cikti.append(f"   {s.dil}: total_code_acceptances={s.kabul} ama "
                         f"total_code_suggestions={s.oneri}")
        cikti.append("   Panodaki oran bu satırları nasıl sayıyor? "
                     "Raporlamadan önce sorun.")

    return "\n".join(cikti)


def main(argv: list[str] | None = None) -> int:
    ayristirici = argparse.ArgumentParser(
        description="Kabul oranını iki tanımla birden hesaplar.")
    ayristirici.add_argument("--veri", type=Path, default=VARSAYILAN_VERI,
                             help="Copilot metrics JSON dosyası")
    secenekler = ayristirici.parse_args(argv)

    if not secenekler.veri.exists():
        print(f"Dosya bulunamadı: {secenekler.veri}", file=sys.stderr)
        return 2

    satirlar = oku(secenekler.veri)
    if not satirlar:
        print("Veride copilot_ide_code_completions altında dil satırı yok.",
              file=sys.stderr)
        return 2

    print(rapor(satirlar))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
