"""Fiyat tablosu ve hesap motoru testleri."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cost.calculator import (
    BUSINESS_CREDITS,
    CREDIT_USD,
    ENTERPRISE_CREDITS,
    RATES,
    AgentRun,
    Interaction,
    TeamProfile,
    chat_equivalent,
    compare,
    estimate_tokens,
)

# ---------------------------------------------------------------------------
# Temel hesap
# ---------------------------------------------------------------------------


def test_bir_kredi_bir_senttir():
    assert CREDIT_USD == 0.01


def test_dahil_kredi_kredi_cinsinden():
    """Kasım 2026: GitHub bunu dolar değil kredi olarak ifade ediyor."""
    assert BUSINESS_CREDITS == 1_900
    assert ENTERPRISE_CREDITS == 3_900
    assert BUSINESS_CREDITS * CREDIT_USD == pytest.approx(19.0)
    assert ENTERPRISE_CREDITS * CREDIT_USD == pytest.approx(39.0)


def test_girdi_ve_cikti_ayri_fiyatlanir():
    """Eşik altında kalan bir istek, tabloda yazan düz fiyatı öder."""
    i = Interaction("claude-sonnet-5.5", input_tokens=1_000_000,
                    output_tokens=1_000_000)
    assert i.cost_usd() == pytest.approx(2.00 + 10.00)


def test_bir_milyon_token_terra_da_uzun_baglama_giriyor():
    """Kolay bir yanılgı: 1M token 272K eşiğini aşar, düz fiyat uygulanmaz.

    Fiyat tablosundan elle hesap yapan herkesin düştüğü tuzak bu.
    """
    i = Interaction("gpt-5.6-terra", input_tokens=1_000_000,
                    output_tokens=1_000_000)
    assert i.is_long_context()
    assert i.cost_usd() == pytest.approx(4.00 + 18.00)


def test_bilinmeyen_model_hata_verir():
    with pytest.raises(ValueError, match="Bilinmeyen model"):
        Interaction("yok-boyle-bir-model", input_tokens=10)


def test_negatif_token_hata_verir():
    with pytest.raises(ValueError):
        Interaction("gpt-6-sol", input_tokens=-1)


def test_kredi_donusumu():
    i = Interaction("gpt-5.6-terra", input_tokens=100_000, output_tokens=3_000)
    assert i.credits() == pytest.approx(i.cost_usd() / 0.01)


# ---------------------------------------------------------------------------
# Üç eşik — Kasım 2026 değerleri
# ---------------------------------------------------------------------------


def _ayni_istek(model: str) -> Interaction:
    return Interaction(model, input_tokens=100_000, output_tokens=3_000)


def test_model_secimi_yuz_kat_fark_yapiyor():
    """Kasım 2026: en hafif ile en güçlü arasındaki fark 100 kat.

    Önceki nesilde 25 katdı. Bu test kursun ana rakamını koruyor —
    fiyat tablosu değişirse burada patlar.
    """
    en_hafif = _ayni_istek("claude-haiku-5.5").cost_usd()
    en_guclu = _ayni_istek("gpt-6-astra").cost_usd()
    assert en_guclu / en_hafif == pytest.approx(100.0, rel=0.02)


def test_onbellek_yirmi_kata_kadar_ucuz():
    """GPT-6.1 Sol ve Sonnet 5.5'te oran 20; eski nesilde 10."""
    for m in ("gpt-6.1-sol", "claude-sonnet-5.5"):
        tam = Interaction(m, input_tokens=100_000)
        onb = Interaction(m, cached_input_tokens=100_000)
        assert tam.cost_usd() / onb.cost_usd() == pytest.approx(20.0)


def test_eski_nesilde_onbellek_hala_on_kat():
    for m in ("gpt-5.6-terra", "gpt-6-sol"):
        tam = Interaction(m, input_tokens=100_000)
        onb = Interaction(m, cached_input_tokens=100_000)
        assert tam.cost_usd() / onb.cost_usd() == pytest.approx(10.0)


def test_uzun_baglam_esigi_modele_gore_degisiyor():
    """Artık tek bir 272K rakamı yok — kursun eski hâli bunu varsayıyordu."""
    assert RATES["claude-haiku-5.5"].long_context_threshold == 100_000
    assert RATES["gpt-5.6-luna"].long_context_threshold == 200_000
    assert RATES["gpt-6-sol"].long_context_threshold == 272_000
    assert RATES["claude-sonnet-5.5"].long_context_threshold is None


def test_haiku_55_uzun_baglam_ucurumu_bes_kat():
    """En ucuz modelin en erken ve en sert uçurumu var — bu bir tuzak."""
    alt = Interaction("claude-haiku-5.5", input_tokens=99_000,
                      output_tokens=3_000)
    ust = Interaction("claude-haiku-5.5", input_tokens=104_000,
                      output_tokens=3_000)
    assert not alt.is_long_context()
    assert ust.is_long_context()
    assert ust.cost_usd() / alt.cost_usd() > 5.0


def test_272k_esikli_modellerde_siçrama_iki_kat():
    alt = Interaction("gpt-5.6-terra", input_tokens=270_000,
                      output_tokens=3_000)
    ust = Interaction("gpt-5.6-terra", input_tokens=280_000,
                      output_tokens=3_000)
    assert ust.cost_usd() / alt.cost_usd() == pytest.approx(2.06, rel=0.05)


def test_onbellekli_token_de_esige_sayiliyor():
    """Eşik toplam girdiye bakar; önbellekli kısım da gönderiliyor."""
    i = Interaction("gpt-6-sol", input_tokens=10_000,
                    cached_input_tokens=270_000)
    assert i.is_long_context()


def test_onbellege_yazmak_duz_girdiden_pahali():
    """Önbellek bedava değil — bir yatırım."""
    r = RATES["claude-sonnet-5.5"]
    assert r.cache_write is not None
    assert r.cache_write > r.input_


# ---------------------------------------------------------------------------
# Ekip ölçeği
# ---------------------------------------------------------------------------


def _ekip(model: str, girdi: int, seats: int = 140) -> TeamProfile:
    return TeamProfile(
        name="deneme",
        seats=seats,
        interactions_per_dev_per_day=[
            Interaction(model, input_tokens=girdi, output_tokens=2_000)
            for _ in range(4)
        ],
    )


def test_havuz_koltuk_sayisiyla_carpiliyor():
    e = _ekip("gpt-6-sol", 50_000, seats=140)
    assert e.monthly_allowance_usd() == pytest.approx(140 * 1_900 * 0.01)


def test_asim_havuz_asilinca_cikiyor():
    agir = _ekip("gpt-6-astra", 120_000)
    assert agir.overage() > 0
    hafif = _ekip("gpt-6-luna", 10_000)
    assert hafif.overage() == 0


def test_karsilastirma_tasarrufu_dogru_hesapliyor():
    o, s = _ekip("gpt-6-astra", 100_000), _ekip("gpt-6-luna", 20_000)
    k = compare(o, s)
    assert k["saving_usd"] > 0
    assert k["annual_saving_usd"] == pytest.approx(k["saving_usd"] * 12)
    assert 0 < k["saving_pct"] < 100


# ---------------------------------------------------------------------------
# Token tahmini
# ---------------------------------------------------------------------------


def test_token_tahmini_uzunlukla_artiyor():
    assert estimate_tokens("a" * 300) > estimate_tokens("a" * 30)


def test_bos_metin_en_az_bir_token():
    assert estimate_tokens("") == 1


# ---------------------------------------------------------------------------
# Agent modu
# ---------------------------------------------------------------------------


def _kosu(**kw) -> AgentRun:
    d = dict(model="claude-sonnet-5.5", base_tokens=20_000, turns=12,
             growth_per_turn=3_000, output_per_turn=700,
             tool_schema_tokens=6_000)
    d.update(kw)
    return AgentRun(**d)


def test_her_tur_ayri_cagri():
    assert len(_kosu(turns=7).interactions()) == 7


def test_girdi_tur_sayisinin_karesiyle_buyuyor():
    r = _kosu(turns=12)
    beklenen = 12 * 20_000 + 3_000 * 12 * 11 // 2
    assert r.total_input_tokens() == beklenen


def test_turu_ikiye_katlamak_maliyeti_fazlasiyla_katliyor():
    alti, oniki = _kosu(turns=6), _kosu(turns=12)
    assert oniki.cost_usd() > 2 * alti.cost_usd()


def test_agent_kosusu_sohbet_turundan_cok_pahali():
    r = _kosu()
    assert r.cost_usd() > 10 * chat_equivalent(r).cost_usd()


def test_onbellek_uzun_kosuda_daha_cok_kazandiriyor():
    def kazanc(tur: int) -> float:
        duz, onb = _kosu(turns=tur), _kosu(turns=tur, cached=True)
        return 1 - onb.cost_usd() / duz.cost_usd()

    assert kazanc(24) > kazanc(4)


def test_compact_gecmisi_sifirliyor():
    """Dördüncü turda /compact varsa o turun geçmişi sıfırdan başlar."""
    r = _kosu(compact_every=4)
    turlar = r.interactions()
    assert turlar[4].total_input == 20_000  # 5. tur, sayaç sıfırlandı
    assert r.total_input_tokens() < _kosu().total_input_tokens()


def test_compact_sik_oldukca_daha_cok_kazandiriyor():
    assert _kosu(compact_every=3).cost_usd() < _kosu(compact_every=6).cost_usd()


def test_sema_vergisi_her_turda_odeniyor():
    assert _kosu(turns=12, tool_schema_tokens=6_000).schema_tax_tokens() == 72_000


def test_arac_budamak_faturayi_dusuruyor():
    sisman = _kosu(base_tokens=20_000, tool_schema_tokens=6_000)
    yalin = _kosu(base_tokens=15_500, tool_schema_tokens=1_500)
    assert yalin.cost_usd() < sisman.cost_usd()


def test_uzun_kosu_uzun_baglama_girebiliyor():
    """Yeterince uzun bir koşu, eşiği turların içinde aşıyor."""
    r = _kosu(model="claude-haiku-5.5", base_tokens=60_000, turns=20,
              growth_per_turn=5_000, tool_schema_tokens=0)
    assert r.long_context_turns() > 0


def test_kosu_en_az_bir_tur():
    with pytest.raises(ValueError):
        _kosu(turns=0)


def test_sema_tabandan_buyuk_olamaz():
    with pytest.raises(ValueError):
        _kosu(base_tokens=1_000, tool_schema_tokens=5_000)


def test_negatif_compact_hata_verir():
    with pytest.raises(ValueError):
        _kosu(compact_every=-1)
