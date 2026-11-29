"""MCP sunucusu testleri — çevrimdışı, ağ erişimi gerekmez."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp_server.corp_server import (  # noqa: E402
    REASURANS_LIMITLERI,
    SERVISLER,
    STANDARTLAR,
    arac_maliyeti,
    dagitima_uygun_mu,
    reasurans_limiti,
    servis_ara,
    standart_getir,
    standartlari_listele,
)


def cagir(arac, **kw):
    """Araçları hem sarılmış hem düz hâlde çağırabilmek için."""
    f = getattr(arac, "fn", None) or getattr(arac, "func", None) or arac
    return f(**kw)


# ---------------------------------------------------------------------------
# Standartlar
# ---------------------------------------------------------------------------


def test_standartlari_listele_uc_standart_dondurur():
    s = cagir(standartlari_listele)["standartlar"]
    assert {x["anahtar"] for x in s} == set(STANDARTLAR)


def test_standart_getir_kurallari_dondurur():
    s = cagir(standart_getir, anahtar="java-servis")
    assert "BigDecimal" in " ".join(s["kurallar"])


def test_bilinmeyen_standart_mevcutlari_listeler():
    """Faydalı biçimde başarısız olmak: ne olmadığını değil, ne olduğunu söyle."""
    s = cagir(standart_getir, anahtar="yok")
    assert "hata" in s
    assert "java-servis" in s["mevcut"]


# ---------------------------------------------------------------------------
# Servis kataloğu
# ---------------------------------------------------------------------------


def test_servis_ara_tumunu_dondurebiliyor():
    s = cagir(servis_ara, anahtar_kelime="")
    assert s["adet"] == len(SERVISLER)


def test_kisisel_veri_suzgeci_calisiyor():
    s = cagir(servis_ara, anahtar_kelime="", yalnizca_kisisel_veri_yok=True)
    assert all(not x["kisisel_veri_icerir"] for x in s["servisler"])
    assert s["adet"] < len(SERVISLER)


def test_katalog_kisisel_veri_icerdigini_soyluyor():
    """Nerede olduğunu tarif etmek, onu taşımaktan farklı bir eylem."""
    s = cagir(servis_ara, anahtar_kelime="hasar")
    hasar = next(x for x in s["servisler"] if x["anahtar"] == "hasar-dosya")
    assert hasar["kisisel_veri_icerir"] is True
    assert hasar["sahip_ekip"]


def test_eslesmeyen_arama_mevcutlari_listeler():
    s = cagir(servis_ara, anahtar_kelime="zzzz")
    assert "hata" in s
    assert s["mevcut"]


# ---------------------------------------------------------------------------
# Reasürans
# ---------------------------------------------------------------------------


def test_reasurans_limiti_brans_bazinda():
    s = cagir(reasurans_limiti, brans="yangin")
    assert s["trete_limiti_try"] == REASURANS_LIMITLERI["yangin"]["trete_limiti_try"]
    assert s["para_birimi"] == "TRY"


def test_reasurans_brans_adi_buyuk_kucuk_harf_duyarsiz():
    assert cagir(reasurans_limiti, brans="  YANGIN ")["brans"] == "yangin"


def test_tanimsiz_brans_mevcutlari_listeler():
    s = cagir(reasurans_limiti, brans="uzay")
    assert "hata" in s
    assert "muhendislik" in s["mevcut"]


# ---------------------------------------------------------------------------
# Sürüm takvimi
# ---------------------------------------------------------------------------


def test_kapali_pencere_gerekceyle_reddediyor():
    """Model gerekçeyi uyduramaz, alıntılamak zorunda."""
    s = cagir(dagitima_uygun_mu, hedef_tarih="2026-12-22")
    assert s["dagitilabilir"] is False
    assert "karşılık" in s["sebep"].lower() or "yıl sonu" in s["sebep"].lower()
    assert s["pencere"]


def test_mutabakat_penceresi_kapali():
    s = cagir(dagitima_uygun_mu, hedef_tarih="2026-11-28")
    assert s["dagitilabilir"] is False


def test_cuma_dagitimi_yapilmaz():
    # 2026-12-11 bir Cuma
    s = cagir(dagitima_uygun_mu, hedef_tarih="2026-12-11")
    assert s["dagitilabilir"] is False
    assert "cuma" in s["sebep"].lower()


def test_uygun_gun_izin_veriyor():
    # 2026-12-15 bir Salı, kapalı pencerede değil
    s = cagir(dagitima_uygun_mu, hedef_tarih="2026-12-15")
    assert s["dagitilabilir"] is True


def test_bozuk_tarih_bicimi_aciklanir():
    s = cagir(dagitima_uygun_mu, hedef_tarih="22 Aralık")
    assert "hata" in s
    assert "YYYY-AA-GG" in s["hata"]


# ---------------------------------------------------------------------------
# Araç maliyeti
# ---------------------------------------------------------------------------


def test_arac_maliyeti_toplam_veriyor():
    s = cagir(arac_maliyeti)
    assert s["tahmini_toplam_token"] == s["arac_sayisi"] * s["tahmini_token_arac_basina"]
    assert s["arac_sayisi"] >= 5


# ---------------------------------------------------------------------------
# GÜVENLİK KURALI — bu test eğitimin tezini koruyor
# ---------------------------------------------------------------------------

# Kişisel veri DEĞERİ gibi görünen desenler.
#
# Alan adını anmak ile değer döndürmek farklı şeyler: "TCKN son 4 hane"
# bir maskeleme KURALI ve standart metninde bulunması gerekir. Asıl
# sakıncalı olan, bir aracın gerçek bir kimlik numarası, IBAN, telefon
# veya e-posta DÖNDÜRMESİ. Bu yüzden test alan adı değil değer şekli arıyor.
DEGER_DESENLERI = {
    "11 haneli kimlik numarası": r"(?<!\d)\d{11}(?!\d)",
    "IBAN": r"TR\d{20,}",
    "e-posta adresi": r"[\w\.\-]+@[\w\-]+\.\w{2,}",
    "telefon numarası": r"(?<!\d)(?:\+90|0)\s?5\d{2}[\s\-]?\d{3}[\s\-]?\d{2,4}",
    "kart numarası": r"(?<!\d)(?:\d{4}[\s\-]?){3}\d{4}(?!\d)",
}


def _tum_ciktilar() -> list:
    return [
        cagir(standartlari_listele),
        cagir(standart_getir, anahtar="java-servis"),
        cagir(standart_getir, anahtar="veri-erisimi"),
        cagir(standart_getir, anahtar="yapay-zeka-kullanimi"),
        cagir(servis_ara, anahtar_kelime=""),
        cagir(servis_ara, anahtar_kelime="hasar"),
        cagir(servis_ara, anahtar_kelime="", yalnizca_kisisel_veri_yok=True),
        cagir(reasurans_limiti, brans="saglik"),
        cagir(reasurans_limiti, brans="yangin"),
        cagir(dagitima_uygun_mu, hedef_tarih="2026-12-15"),
        cagir(dagitima_uygun_mu, hedef_tarih="2026-12-22"),
        cagir(arac_maliyeti),
    ]


def test_hicbir_arac_kisisel_veri_dondurmez():
    """Sunucunun bilinçli sınırı: hassas veriyi tarif eder, taşımaz.

    Bu test, Lab 2'de yeni araç yazan katılımcıyı da koruyor: kişisel
    veri döndüren bir araç eklenirse burada patlar.
    """
    import re

    for c in _tum_ciktilar():
        metin = repr(c)
        for ad, desen in DEGER_DESENLERI.items():
            bulunan = re.search(desen, metin)
            assert bulunan is None, (
                f"Bir araç çıktısında {ad} gibi görünen bir değer var: "
                f"{bulunan.group(0)!r}. Bu sunucu kişisel veri döndürmemeli."
            )


def test_police_sahibi_dondurecek_bir_arac_yok():
    """Araç adları da sınırı anlatıyor: kimse 'müşteri getir' aramasın."""
    adlar = cagir(arac_maliyeti)["araclar"]
    for yasak in ("musteri", "police_getir", "sigortali", "hasar_dosyasi"):
        assert not any(yasak in a for a in adlar), (
            f"'{yasak}' içeren bir araç adı var — bu sunucunun sınırı dışında."
        )


def test_saglik_bransi_limit_verir_ama_tani_vermez():
    """Sağlık branşı en hassas olan; yine de yalnızca limit dönüyor."""
    s = cagir(reasurans_limiti, brans="saglik")
    assert "trete_limiti_try" in s
    assert not any(k in repr(s).lower() for k in ("tani", "rapor", "hastalik"))
