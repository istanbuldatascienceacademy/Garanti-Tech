"""Kurum içi MCP sunucusu — sigortacılık atölyesi.

Beş araç. Hiçbiri kişisel veri döndürmüyor ve bu bilinçli bir karar.

NEDEN POLİÇE SAHİBİ VERİSİ YOK
-------------------------------
Sigorta şirketine MCP sunucusu yazarken ilk akla gelen fikir genelde
yanlış olanıdır: "müşteri 360" veya "hasar dosyası getir". Teknik olarak
kolaydır ve sağlık verisi, hasar geçmişi, TCKN gibi en hassas veriyi
binadan çıkan bir bağlam penceresine koyar.

Bu sunucu bunun yerine mühendislik standartlarını, dahili servis
kataloğunu, reasürans limitlerini ve sürüm takvimini açıyor. Katalog bir
servisin kişisel veri İÇERDİĞİNİ söyler — verinin kendisini vermez.
Hassas verinin nerede olduğunu tarif etmek, onu taşımaktan farklı bir
eylemdir.

Bu kural bir testle korunuyor: test_hicbir_arac_kisisel_veri_dondurmez
"""

from __future__ import annotations

from datetime import date

try:
    from mcp.server import MCPServer
except ImportError as exc:  # pragma: no cover - ortam hatası
    import sys

    try:
        import importlib.metadata as _md

        _bulunan = _md.version("mcp")
    except Exception:
        _bulunan = "kurulu değil"

    sys.stderr.write(
        "\n"
        "=====================================================================\n"
        " MCP SUNUCUSU BAŞLAYAMADI — yanlış Python ortamı\n"
        "=====================================================================\n"
        f" Kullanılan yorumlayıcı : {sys.executable}\n"
        f" Bulunan mcp sürümü     : {_bulunan}\n"
        f" Gereken                : mcp 2.0 veya üstü\n"
        "\n"
        " Bu hata neredeyse her zaman tek bir sebepten gelir: komut, sanal\n"
        " ortamın DIŞINDAKİ bir Python'a gidiyor (sistem Python'ı veya\n"
        " Anaconda). Çözüm:\n"
        "\n"
        "   1) Sanal ortamı kurun ve etkinleştirin\n"
        "        python3 -m venv .venv\n"
        "        source .venv/bin/activate      # Windows: .venv\\Scripts\\activate\n"
        "        python -m pip install -r requirements.txt\n"
        "\n"
        "   2) MCP yapılandırmasında TAM YOL kullanın, düz 'python' değil\n"
        "        which python                   # Windows: where python\n"
        "\n"
        f" Ayrıntı: {exc}\n"
        "=====================================================================\n"
    )
    raise SystemExit(1)

mcp = MCPServer(
    name="kurum-ici",
    version="2.0.0",
    instructions=(
        "Bir sigorta şirketinin mühendislik standartlarını, dahili servis "
        "katalogunu, reasürans limitlerini ve sürüm takvimini açar. "
        "Poliçe sahibi, sigortalı veya hasar dosyası verisi döndürmez."
    ),
)

# ---------------------------------------------------------------------------
# Veri — dosyada sabit, ağ erişimi yok
# ---------------------------------------------------------------------------

STANDARTLAR = {
    "java-servis": {
        "baslik": "Java servis katmanlaması",
        "kurallar": [
            "Controller yalnızca Service çağırır, Repository'ye dokunmaz.",
            "Para ve prim tutarları BigDecimal; asla double.",
            "Dış çağrılarda zaman aşımı ve devre kesici zorunlu.",
            "Poliçe numarası loglanabilir; TCKN ve poliçe sahibi adı loglanamaz.",
        ],
    },
    "veri-erisimi": {
        "baslik": "Veri erişimi ve maskeleme",
        "kurallar": [
            "Kişisel veri yalnızca maskeli taşınır; TCKN son 4 hane.",
            "Sağlık verisi hiçbir koşulda analitik ortama kopyalanmaz.",
            "Hasar dosyası eklerine erişim rol bazlı ve kayıtlıdır.",
        ],
    },
    "yapay-zeka-kullanimi": {
        "baslik": "Yapay zekâ araçlarının kullanımı",
        "kurallar": [
            "Üretici modele poliçe sahibi verisi gönderilmez.",
            "MCP araçları onaylı listeden seçilir; serbest kurulum yoktur.",
            "Agent modunda yazma yetkisi olan araçlar otomatik onaylanmaz.",
        ],
    },
}

SERVISLER = {
    "police-motoru": {
        "ad": "Poliçe motoru",
        "sahip_ekip": "Poliçe Teknolojileri",
        "kisisel_veri_icerir": True,
        "aciklama": "Poliçe üretim ve zeyilname işlemleri.",
    },
    "prim-hesaplama": {
        "ad": "Prim hesaplama",
        "sahip_ekip": "Aktüerya Teknolojileri",
        "kisisel_veri_icerir": False,
        "aciklama": "Tarife ve risk katsayılarıyla prim hesabı.",
    },
    "hasar-dosya": {
        "ad": "Hasar dosya yönetimi",
        "sahip_ekip": "Hasar Teknolojileri",
        "kisisel_veri_icerir": True,
        "aciklama": "Hasar ihbarı, eksper atama, dosya yaşam döngüsü.",
    },
    "reasurans-limit": {
        "ad": "Reasürans limit servisi",
        "sahip_ekip": "Reasürans Teknolojileri",
        "kisisel_veri_icerir": False,
        "aciklama": "Branş bazında trete ve fakültatif limit kontrolü.",
    },
    "tarife-katalog": {
        "ad": "Tarife kataloğu",
        "sahip_ekip": "Aktüerya Teknolojileri",
        "kisisel_veri_icerir": False,
        "aciklama": "Yürürlükteki tarife sürümleri ve geçerlilik tarihleri.",
    },
}

REASURANS_LIMITLERI = {
    "yangin": {"trete_limiti_try": 250_000_000, "fakultatif_esigi_try": 50_000_000},
    "nakliyat": {"trete_limiti_try": 80_000_000, "fakultatif_esigi_try": 20_000_000},
    "muhendislik": {"trete_limiti_try": 400_000_000, "fakultatif_esigi_try": 75_000_000},
    "saglik": {"trete_limiti_try": 120_000_000, "fakultatif_esigi_try": 30_000_000},
}

# Sürüm takviminde kapalı pencereler. Sigortacılıkta bunlar mevzuat ve
# dönem kapanışına bağlı olduğu için tartışmaya kapalıdır.
KAPALI_PENCERELER = [
    (date(2026, 12, 20), date(2027, 1, 5),
     "Yıl sonu teknik karşılık hesaplaması"),
    (date(2026, 11, 27), date(2026, 12, 1),
     "Aylık mutabakat penceresi"),
    (date(2027, 1, 25), date(2027, 2, 2),
     "SEDDK dönemsel raporlama"),
]


# ---------------------------------------------------------------------------
# Araçlar
# ---------------------------------------------------------------------------


@mcp.tool()
def standartlari_listele() -> dict:
    """Yürürlükteki mühendislik standartlarının anahtarlarını ve başlıklarını döndürür.

    Hangi standartların var olduğunu öğrenmek gerektiğinde kullan. Bir
    standardın içeriğini okumak için ardından standart_getir çağır.
    """
    return {
        "standartlar": [
            {"anahtar": k, "baslik": v["baslik"]}
            for k, v in STANDARTLAR.items()
        ]
    }


@mcp.tool()
def standart_getir(anahtar: str) -> dict:
    """Bir mühendislik standardının kurallarını döndürür.

    Kod yazmadan veya incelemeden önce o alanın kuralını teyit etmek
    gerektiğinde kullan.

    Args:
        anahtar: standartlari_listele çıktısındaki anahtar.
    """
    std = STANDARTLAR.get(anahtar)
    if std is None:
        return {
            "hata": f"'{anahtar}' adlı standart yok.",
            "mevcut": sorted(STANDARTLAR),
        }
    return {"anahtar": anahtar, **std}


@mcp.tool()
def servis_ara(anahtar_kelime: str = "", yalnizca_kisisel_veri_yok: bool = False) -> dict:
    """Dahili servis kataloğunda arama yapar.

    Bir işi hangi servisin yaptığını veya bir servisin kişisel veri
    içerip içermediğini öğrenmek gerektiğinde kullan.

    Kişisel veri İÇERDİĞİNİ söyler, verinin kendisini vermez.

    Args:
        anahtar_kelime: serviste veya açıklamasında aranacak metin.
        yalnizca_kisisel_veri_yok: True ise kişisel veri içermeyenleri döndürür.
    """
    ak = anahtar_kelime.strip().lower()
    sonuc = []
    for k, v in SERVISLER.items():
        if yalnizca_kisisel_veri_yok and v["kisisel_veri_icerir"]:
            continue
        if ak and ak not in k and ak not in v["ad"].lower() \
                and ak not in v["aciklama"].lower():
            continue
        sonuc.append({"anahtar": k, **v})
    if not sonuc:
        return {
            "hata": "Eşleşen servis bulunamadı.",
            "mevcut": sorted(SERVISLER),
        }
    return {"servisler": sonuc, "adet": len(sonuc)}


@mcp.tool()
def reasurans_limiti(brans: str) -> dict:
    """Bir branşın reasürans trete limitini ve fakültatif eşiğini döndürür.

    Büyük riskli bir poliçenin trete kapasitesine sığıp sığmadığını veya
    fakültatif anlaşma gerekip gerekmediğini değerlendirmek gerektiğinde
    kullan.

    Args:
        brans: yangin, nakliyat, muhendislik veya saglik.
    """
    b = brans.strip().lower()
    lim = REASURANS_LIMITLERI.get(b)
    if lim is None:
        return {
            "hata": f"'{brans}' branşı tanımlı değil.",
            "mevcut": sorted(REASURANS_LIMITLERI),
        }
    return {"brans": b, **lim, "para_birimi": "TRY"}


@mcp.tool()
def dagitima_uygun_mu(hedef_tarih: str) -> dict:
    """Verilen tarihte üretime çıkılabilir mi, gerekçesiyle döndürür.

    Bir dağıtım tarihi önermeden veya onaylamadan önce kullan.

    Yalnızca evet/hayır değil, GEREKÇE de döndürür — model gerekçeyi
    uyduramaz, alıntılamak zorunda kalır.

    Args:
        hedef_tarih: ISO biçiminde tarih, örnek 2026-12-22.
    """
    try:
        t = date.fromisoformat(hedef_tarih.strip())
    except ValueError:
        return {
            "hata": f"'{hedef_tarih}' geçerli bir tarih değil. "
                    f"Beklenen biçim: YYYY-AA-GG",
        }
    for bas, bit, sebep in KAPALI_PENCERELER:
        if bas <= t <= bit:
            return {
                "dagitilabilir": False,
                "tarih": t.isoformat(),
                "sebep": sebep,
                "pencere": f"{bas.isoformat()} – {bit.isoformat()}",
            }
    if t.weekday() >= 4:  # Cuma, Cumartesi, Pazar
        return {
            "dagitilabilir": False,
            "tarih": t.isoformat(),
            "sebep": "Cuma ve hafta sonu dağıtımı yapılmaz; "
                     "nöbetçi ekip hasar ihbarına ayrılmıştır.",
        }
    return {"dagitilabilir": True, "tarih": t.isoformat(),
            "sebep": "Takvimde kapalı pencere yok."}


@mcp.tool()
def arac_maliyeti() -> dict:
    """Bu sunucunun araç şemalarının yaklaşık token maliyetini döndürür.

    Bağlı bir MCP sunucusunun her isteğe ne eklediğini görmek
    gerektiğinde kullan.

    Şemalar, bu sunucu bağlı olduğu SÜRECE yapılan HER isteğe gidiyor —
    o soruda bu sunucuyu kullanıp kullanmamanız fark etmiyor.
    """
    araclar = [
        "standartlari_listele", "standart_getir", "servis_ara",
        "reasurans_limiti", "dagitima_uygun_mu", "arac_maliyeti",
    ]
    # Kaba tahmin: ad + açıklama + parametre şeması, araç başına ~90 token.
    arac_basina = 90
    return {
        "arac_sayisi": len(araclar),
        "araclar": araclar,
        "tahmini_token_arac_basina": arac_basina,
        "tahmini_toplam_token": len(araclar) * arac_basina,
        "not": (
            "Bu şemalar sunucu bağlı olduğu sürece her isteğe eklenir. "
            "Sekizer araçlı on sunucu, her sorunun başına seksen araç "
            "şeması koyar. Bugün kullanmadığınız sunucuyu kapatın."
        ),
    }


if __name__ == "__main__":
    mcp.run()
