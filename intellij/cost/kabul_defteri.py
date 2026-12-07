"""Agent koşuları için kabul oranı — kimsenin size vermediği metrik.

    python cost/kabul_defteri.py                        # paketteki defter
    python cost/kabul_defteri.py --defter kendi.csv     # kendi defteriniz

NEDEN BU ARAÇ VAR
-----------------
cost/kabul_orani.py'nin hesapladığı iki oran da yalnızca KOD TAMAMLAMA
için var. Tamamlama ölçülmüyor — kredi yakmıyor. Parayı yakan yüzey
sohbet ve agent, ve onun kabul oranı diye bir şey yok: ne GitHub'ın
panosunda, ne metrics API'sinde, ne SDK olaylarında.

Yani kurum BEDAVA olan yüzeyi ölçüyor, PAHALI olanı ölçmüyor. Bu
boşluğu kapatmanın tek yolu defteri kendinizin tutması.

Defter üç kolondan ibaret:

    kosu    koşuyu tanıyacağınız kısa ad
    kredi   o koşunun yaktığı kredi (canli_izleme.py'nin son satırı)
    karar   kullanildi | duzeltildi | atildi

İKİ AĞIRLIK
-----------
kabul_orani.py'de ders şuydu: aynı veriyi sayıya göre ağırlıklandırmak
ile satıra göre ağırlıklandırmak farklı sonuç verir. Burada aynı ders,
pahalı yüzeyde ve daha sert hâliyle geçerli:

    SAYIYA GÖRE    kabul edilen koşu / toplam koşu
    KREDİYE GÖRE   kabul edilen koşuların kredisi / toplam kredi

Ucuz koşular genelde işe yarıyor, pahalı agent koşuları genelde çöpe
gidiyor. Sayıya göre bakarsanız tablo iyi görünür; krediye göre
bakarsanız paranın nereye gittiğini görürsünüz. Rapora yazılacak olan
ikincisidir.

BİR POLİTİKA KARARI
-------------------
"duzeltildi" kabul mü değil mi? Bu teknik bir soru değil, kurum kararı.
Araç ikisini de hesaplıyor; hangisini raporlayacağınıza siz karar verin
ve kararı yazılı hâle getirin — Lab 5'teki politika taslağının içine.
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path

VARSAYILAN_DEFTER = Path(__file__).with_name("kabul-defteri.csv")

KARARLAR = {
    "kullanildi": "kullanıldı",
    "duzeltildi": "düzeltildi",
    "atildi": "atıldı",
}


@dataclass
class Kosu:
    ad: str
    kredi: float
    karar: str


def oku(yol: Path) -> list[Kosu]:
    """Defteri okur; tanınmayan karar değerinde hata verir."""
    kosular: list[Kosu] = []
    with yol.open(encoding="utf-8", newline="") as dosya:
        for no, satir in enumerate(csv.DictReader(dosya), start=2):
            karar = (satir.get("karar") or "").strip().lower()
            if karar not in KARARLAR:
                raise ValueError(
                    f"{yol}:{no} tanınmayan karar {karar!r}. "
                    f"Beklenen: {', '.join(KARARLAR)}")
            try:
                kredi = float((satir.get("kredi") or "").strip())
            except ValueError:
                raise ValueError(f"{yol}:{no} kredi sayı değil: "
                                 f"{satir.get('kredi')!r}") from None
            if kredi < 0:
                raise ValueError(f"{yol}:{no} kredi negatif olamaz: {kredi}")
            kosular.append(Kosu((satir.get("kosu") or "?").strip(), kredi, karar))
    return kosular


def _yuzde(pay: float, payda: float) -> str:
    return "—" if payda == 0 else f"{pay / payda * 100:.1f}%"


def rapor(kosular: list[Kosu]) -> str:
    toplam_kredi = sum(k.kredi for k in kosular)
    dar = [k for k in kosular if k.karar == "kullanildi"]
    genis = [k for k in kosular if k.karar in ("kullanildi", "duzeltildi")]
    atilan = [k for k in kosular if k.karar == "atildi"]

    cikti = [f"{'KOŞU':<28}{'KREDİ':>10}   KARAR", "─" * 52]
    for k in kosular:
        cikti.append(f"{k.ad:<28}{k.kredi:>10.2f}   {KARARLAR[k.karar]}")
    cikti += ["─" * 52,
              f"{'TOPLAM':<28}{toplam_kredi:>10.2f}   {len(kosular)} koşu", ""]

    cikti += [f"{'':<28}{'SAYIYA GÖRE':>14}{'KREDİYE GÖRE':>15}",
              f"{'Dar tanım (kullanıldı)':<28}"
              f"{_yuzde(len(dar), len(kosular)):>14}"
              f"{_yuzde(sum(k.kredi for k in dar), toplam_kredi):>15}",
              f"{'Geniş tanım (+düzeltildi)':<28}"
              f"{_yuzde(len(genis), len(kosular)):>14}"
              f"{_yuzde(sum(k.kredi for k in genis), toplam_kredi):>15}"]

    if atilan:
        atilan_kredi = sum(k.kredi for k in atilan)
        cikti += ["",
                  f"Atılan koşulara giden kredi: {atilan_kredi:.2f} / "
                  f"{toplam_kredi:.2f} = {_yuzde(atilan_kredi, toplam_kredi)}"]
        en_pahali = max(atilan, key=lambda k: k.kredi)
        if toplam_kredi and en_pahali.kredi / toplam_kredi > 0.5:
            cikti.append("Çöpe giden tek bir koşu toplamın büyük kısmını "
                         f"yaktı: {en_pahali.ad}, "
                         f"{_yuzde(en_pahali.kredi, toplam_kredi)}.")

    cikti += ["",
              "Hangi sütunu rapora yazacaksınız? Sayıya göre sütun ucuz "
              "koşuların başarısını",
              "sayar; krediye göre sütun paranın nereye gittiğini gösterir. "
              "Maliyetle aynı",
              "tabloya yazılması gereken ikincisidir."]
    return "\n".join(cikti)


def main(argv: list[str] | None = None) -> int:
    ayristirici = argparse.ArgumentParser(
        description="Agent koşuları için kredi ağırlıklı kabul oranı.")
    ayristirici.add_argument("--defter", type=Path, default=VARSAYILAN_DEFTER,
                             help="kosu,kredi,karar kolonlu CSV")
    secenekler = ayristirici.parse_args(argv)

    if not secenekler.defter.exists():
        print(f"Defter bulunamadı: {secenekler.defter}", file=sys.stderr)
        return 2
    try:
        kosular = oku(secenekler.defter)
    except ValueError as hata:
        print(hata, file=sys.stderr)
        return 2
    if not kosular:
        print("Defter boş. En az bir koşu girin.", file=sys.stderr)
        return 2

    print(rapor(kosular))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
