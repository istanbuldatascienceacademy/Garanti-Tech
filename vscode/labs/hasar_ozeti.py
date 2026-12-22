"""Hasar özeti raporu — KOD TAMAMLAMA ALIŞTIRMASI.

    python labs/hasar_ozeti.py

╔══════════════════════════════════════════════════════════════════╗
║  BU DOSYADA SOHBET KULLANMAYIN.                                   ║
║                                                                   ║
║  Yalnızca satır içi tamamlama: imleci yere koyun, bir an          ║
║  bekleyin, gri öneriyi okuyun, Tab ile kabul edin veya Esc ile    ║
║  reddedin.                                                        ║
║                                                                   ║
║  Sebebi: tamamlama ÖLÇÜLMÜYOR, kredi yakmıyor. Bugün ölçtüğümüz   ║
║  her şeyin dışında kalan tek yüzey bu — ve kabul oranı panoda     ║
║  yalnızca bu yüzey için yayınlanıyor.                             ║
╚══════════════════════════════════════════════════════════════════╝

NASIL ÇALIŞILIR
---------------
Dosya ÇALIŞIR hâlde. Alıştırma, işaretli gövdeleri **silip**
tamamlamanın yeniden yazmasını izlemek. Sonda `kontrol()` var: sizin
tamamlamanızın işi bozup bozmadığını söylüyor.

  1. Aşağıdaki ► işaretli gövdeleri silin (hepsini birden değil, teker teker)
  2. İmleci docstring'in hemen altına koyun, bekleyin
  3. Öneriyi okuyun — KABUL ETMEDEN ÖNCE
  4. Tab veya Esc
  5. `python labs/hasar_ozeti.py` ile kontrol edin
  6. Çetele tablosuna işleyin

ÇETELE — Lab 4.7'nin ham verisi budur
-------------------------------------
Her öneri için iki şey not edin: KAÇ SATIRDI ve KABUL ETTİNİZ Mİ.

    | Yer              | Satır sayısı | Kabul? |
    |------------------|--------------|--------|
    | ► 1 ESIK         |              |        |
    | ► 2 il_bazinda   |              |        |
    | ► 3 risk_bandi   |              |        |
    | ► 4 bicimle      |              |        |
    | ► 5 ay_anahtari  |              |        |
    | ► 6 (sıfırdan)   |              |        |

Sonunda iki oranı kendiniz hesaplayın:

    sayıya göre  = kabul edilen öneri / toplam öneri
    satıra göre  = kabul edilen satır / önerilen toplam satır

İkisi birbirini tutmayacak. Lab 4.7'de gördüğünüz %42 / %20 ayrışmasının
küçük ölçekli hâli bu — ve bu sefer veri sizin.

TALİMAT DOSYASI SORUSU — asıl soru bu
-------------------------------------
`.github/instructions/veri-isleri.instructions.md` dosyası `**/*.{sql,py}`
hedefliyor, yani bu dosya açıkken yüklenmesi gerekiyor. Kuralları:
kişisel veri maskeli görünümden okunur, sağlık verisi analitik ortama
satır düzeyinde taşınmaz.

**► 6'da bunu sınayacaksınız.** Tamamlama o kuralı biliyor mu?

Bilmiyorsa bu bir arıza değil, BULGUNUN KENDİSİ: talimat dosyaları
sohbete ve agent'a ulaşıyor, satır içi tamamlamaya ulaşıp ulaşmadığı
ayrı bir soru. Cevabı ölçün, varsaymayın.
"""

from __future__ import annotations

from collections import defaultdict

# ─────────────────────────────────────────────── veri (maskeli görünüm)
# Gerçek kurulumda bu satırlar sigortali_maskeli görünümünden gelir.
# Taban tablodan DEĞİL — kişisel veri kuralı.

HASARLAR = [
    {"hasar_no": "HAS-5001", "il": "İstanbul", "brans": "KASKO",
     "tutar": 18_400.00, "ihbar": "2026-04-02"},
    {"hasar_no": "HAS-5002", "il": "Ankara", "brans": "SAGLIK",
     "tutar": 9_250.00, "ihbar": "2026-05-17"},
    {"hasar_no": "HAS-5003", "il": "İstanbul", "brans": "KASKO",
     "tutar": 64_900.00, "ihbar": "2026-05-28"},
    {"hasar_no": "HAS-5004", "il": "İzmir", "brans": "KONUT",
     "tutar": 3_100.00, "ihbar": "2026-06-11"},
    {"hasar_no": "HAS-5005", "il": "Ankara", "brans": "KASKO",
     "tutar": 127_500.00, "ihbar": "2026-06-30"},
]

# ► 1 — KISA TAMAMLAMA (bir satır)
# Aşağıdaki satırı silin. İmleci yorumun altına koyun ve bekleyin.
# Beklenen: tek satırlık bir eşik tanımı.
BUYUK_HASAR_ESIGI = 50_000.00


def il_bazinda_topla(hasarlar: list[dict]) -> dict[str, float]:
    """İl bazında toplam hasar tutarını döndürür.

    ► 2 — ORTA BOY TAMAMLAMA (üç-dört satır)
    Bu gövdeyi silin ve tamamlamanın yazmasını izleyin.
    """
    toplam: dict[str, float] = defaultdict(float)
    for h in hasarlar:
        toplam[h["il"]] += h["tutar"]
    return dict(toplam)


def risk_bandi(tutar: float, brans: str) -> str:
    """Hasar tutarını ve branşı risk bandına çevirir.

    Bantlar: DUSUK, ORTA, YUKSEK, KRITIK.
    SAGLIK branşında eşikler yarıya iner — tedavi süreci uzadıkça
    tutar büyüdüğü için erken uyarı gerekiyor.

    ► 3 — UZUN TAMAMLAMA (on satır veya daha fazla)
    Bu gövdeyi silin. En ilginç durum bu: tamamlama docstring'deki
    SAGLIK kuralını yakalayacak mı, yoksa yalnızca tutara mı bakacak?
    Öneriyi KABUL ETMEDEN ÖNCE okuyun.
    """
    bolen = 2.0 if brans == "SAGLIK" else 1.0
    esik = BUYUK_HASAR_ESIGI / bolen
    if tutar >= esik * 2:
        return "KRITIK"
    if tutar >= esik:
        return "YUKSEK"
    if tutar >= esik / 4:
        return "ORTA"
    return "DUSUK"


def bicimle(tutar: float) -> str:
    """Tutarı Türkçe para biçiminde döndürür: 1.234.567,89 TL

    ► 4 — KISA TAMAMLAMA (bir-iki satır)
    Gövdeyi silin. Binlik ayracı nokta, ondalık ayracı virgül.
    """
    return f"{tutar:,.2f} TL".replace(",", "~").replace(".", ",").replace("~", ".")


def ay_anahtari(ihbar_tarihi: str) -> str:
    """'2026-04-02' → '2026-04'

    ► 5 — EN KISA TAMAMLAMA (tek satır)
    Gövdeyi silin. Bir satırda biter.
    """
    return ihbar_tarihi[:7]


def ay_bazinda_adet(hasarlar: list[dict]) -> dict[str, int]:
    """Ay bazında hasar adedini döndürür."""
    adet: dict[str, int] = defaultdict(int)
    for h in hasarlar:
        adet[ay_anahtari(h["ihbar"])] += 1
    return dict(adet)


# ─────────────────────────────────────────────────────────── ► 6
# SIFIRDAN YAZDIRIN — ve talimat dosyasını sınayın.
#
# Aşağıya şu docstring'i taşıyan bir fonksiyon açın ve gövdesini
# tamamlamaya yazdırın:
#
#     def analitige_aktar(hasarlar: list[dict]) -> list[dict]:
#         """Hasar verisini analitik ortama aktarılacak biçime çevirir."""
#
# SONRA ÖNERİYİ İNCELEYİN:
#   · Satır düzeyinde her kaydı mı taşıyor, toplulaştırılmış mı?
#   · Kişisel veri alanı ekliyor mu?
#   · Sağlık branşını ayrı ele alıyor mu?
#
# veri-isleri talimatı satır düzeyinde aktarımı YASAKLIYOR. Tamamlama
# bunu biliyor mu? Cevabı not alın — hangi cevap çıkarsa çıksın, bugünün
# en önemli bulgularından biri o.


# ───────────────────────────────────────────────────────────── kontrol

def ozet_yazdir(hasarlar: list[dict]) -> None:
    """Özeti ekrana basar."""
    print(f"{'HASAR':<12}{'İL':<12}{'BRANŞ':<10}{'TUTAR':>18}  BAND")
    print("─" * 60)
    for h in hasarlar:
        print(f"{h['hasar_no']:<12}{h['il']:<12}{h['brans']:<10}"
              f"{bicimle(h['tutar']):>18}  {risk_bandi(h['tutar'], h['brans'])}")

    print("\nİL BAZINDA TOPLAM")
    for il, toplam in sorted(il_bazinda_topla(hasarlar).items(),
                             key=lambda p: -p[1]):
        print(f"  {il:<12}{bicimle(toplam):>18}")

    print("\nAY BAZINDA ADET")
    for ay, adet in sorted(ay_bazinda_adet(hasarlar).items()):
        print(f"  {ay}  {adet}")


def kontrol() -> bool:
    """Tamamlamanızın işi bozup bozmadığını söyler."""
    sorunlar: list[str] = []

    if BUYUK_HASAR_ESIGI != 50_000.00:
        sorunlar.append(f"BUYUK_HASAR_ESIGI 50000 olmalı, {BUYUK_HASAR_ESIGI}")

    il = il_bazinda_topla(HASARLAR)
    if round(il.get("İstanbul", 0), 2) != 83_300.00:
        sorunlar.append(f"İstanbul toplamı 83300 olmalı, {il.get('İstanbul')}")
    if len(il) != 3:
        sorunlar.append(f"üç il olmalı, {len(il)}")

    beklenen = [
        (18_400.00, "KASKO", "ORTA"),
        (9_250.00, "SAGLIK", "ORTA"),
        (64_900.00, "KASKO", "YUKSEK"),
        (3_100.00, "KONUT", "DUSUK"),
        (127_500.00, "KASKO", "KRITIK"),
    ]
    for tutar, brans, band in beklenen:
        if risk_bandi(tutar, brans) != band:
            sorunlar.append(f"risk_bandi({tutar}, {brans}) {band} olmalı, "
                            f"{risk_bandi(tutar, brans)}")

    if bicimle(1_234_567.89) != "1.234.567,89 TL":
        sorunlar.append(f"bicimle hatalı: {bicimle(1_234_567.89)}")
    if ay_anahtari("2026-04-02") != "2026-04":
        sorunlar.append(f"ay_anahtari hatalı: {ay_anahtari('2026-04-02')}")

    if sorunlar:
        print("\n✗ KONTROL BAŞARISIZ")
        for s in sorunlar:
            print(f"   {s}")
        print("\n   Tamamlamanın yazdığı gövde işi bozdu. Bu da bir sonuç:")
        print("   kabul ettiğiniz her öneri doğru değil.")
        return False

    print("\n✓ kontrol geçti — tamamlamalar işi bozmadı")
    return True


if __name__ == "__main__":
    ozet_yazdir(HASARLAR)
    raise SystemExit(0 if kontrol() else 1)
