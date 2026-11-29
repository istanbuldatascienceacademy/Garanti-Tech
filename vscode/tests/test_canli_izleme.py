"""Canlı izleme aracı testleri."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from cost.canli_izleme import Izleyici, kayit_uret  # noqa: E402


def _kullanim(**kw) -> dict:
    d = {"model": "claude-sonnet-5.5", "inputTokens": 10_000,
         "outputTokens": 500}
    d.update(kw)
    return {"type": "assistant.usage", "data": d}


# ---------------------------------------------------------------------------
# Olay işleme
# ---------------------------------------------------------------------------


def test_turlari_sayiyor():
    iz = Izleyici()
    for _ in range(3):
        iz.olay({"type": "assistant.turn_start", "data": {}})
    assert iz.turlar == 3


def test_arac_cagrilarini_sayiyor():
    iz = Izleyici()
    iz.olay({"type": "tool.execution_start", "data": {"name": "police_ara"}})
    iz.olay({"type": "tool.execution_start", "data": {"name": "hasar_gecmisi"}})
    assert iz.arac_cagrilari == 2
    assert iz.arac_basarisiz == 0


def test_basarisiz_arac_cagrisini_ayirt_ediyor():
    iz = Izleyici()
    iz.olay({"type": "tool.execution_start", "data": {"name": "x"}})
    iz.olay({"type": "tool.execution_complete", "data": {"success": False}})
    assert iz.arac_basarisiz == 1


def test_token_turlerini_ayri_topluyor():
    iz = Izleyici()
    iz.olay(_kullanim(inputTokens=1_000, outputTokens=200,
                      reasoningTokens=50, cacheReadTokens=9_000,
                      cacheWriteTokens=500))
    assert iz.girdi == 1_000
    assert iz.cikti == 200
    assert iz.muhakeme == 50
    assert iz.onbellek_okuma == 9_000
    assert iz.onbellek_yazma == 500


def test_snake_case_alan_adlarini_da_okuyor():
    """Bazı istemciler camelCase yerine snake_case yazıyor."""
    iz = Izleyici()
    iz.olay({"type": "assistant.usage", "data": {
        "model": "claude-sonnet-5.5",
        "input_tokens": 2_000, "output_tokens": 100,
        "cache_read_tokens": 3_000,
    }})
    assert iz.girdi == 2_000
    assert iz.onbellek_okuma == 3_000


def test_baglam_penceresini_okuyor():
    iz = Izleyici()
    iz.olay({"type": "session.usage_info",
             "data": {"currentTokens": 50_000, "tokenLimit": 272_000}})
    assert iz.baglam_simdi == 50_000
    assert iz.baglam_limit == 272_000
    assert "bağlam" in iz.satir()


# ---------------------------------------------------------------------------
# Maliyet
# ---------------------------------------------------------------------------


def test_krediyi_fiyat_tablosundan_hesapliyor():
    iz = Izleyici()
    iz.olay(_kullanim(inputTokens=1_000_000, outputTokens=0))
    # Sonnet 5.5 girdi 2.00 USD/1M -> 200 kredi
    assert iz.kredi() == pytest.approx(200.0)


def test_onbellekli_token_daha_ucuz_sayiliyor():
    duz, onb = Izleyici(), Izleyici()
    duz.olay(_kullanim(inputTokens=100_000, outputTokens=0))
    onb.olay(_kullanim(inputTokens=0, cacheReadTokens=100_000,
                       outputTokens=0))
    assert onb.kredi() < duz.kredi()
    assert duz.kredi() / onb.kredi() == pytest.approx(20.0)


def test_bilinmeyen_model_sessizce_sifir_sayilmaz():
    """Fiyatı bilinmeyen çağrı rapora uyarı olarak çıkar."""
    iz = Izleyici()
    iz.olay(_kullanim(model="gpt-7-henuz-yok", inputTokens=50_000))
    assert "gpt-7-henuz-yok" in iz.bilinmeyen_model
    assert "EKLENMEDİ" in iz.ozet()


def test_sdk_kendi_rakamini_da_gosteriyor():
    iz = Izleyici()
    iz.olay({"type": "session.usage_metrics",
             "data": {"totalNanoAiu": 5_000_000_000}})
    assert iz.sdk_nano_aiu == 5_000_000_000
    assert "5.00 kredi" in iz.ozet()


def test_uzun_baglam_cagrisi_isaretleniyor():
    iz = Izleyici()
    satir = iz.olay(_kullanim(model="claude-haiku-5.5",
                              inputTokens=150_000, outputTokens=100))
    assert "UZUN BAĞLAM" in satir


# ---------------------------------------------------------------------------
# Bütçe
# ---------------------------------------------------------------------------


def test_butce_yoksa_durum_bildirilmez():
    assert Izleyici().butce_durumu() is None


def test_butce_asiminda_uyariyor():
    iz = Izleyici(butce_kredi=10)
    iz.olay(_kullanim(inputTokens=1_000_000, outputTokens=0))  # 200 kredi
    assert "AŞILDI" in iz.butce_durumu()


def test_butce_altinda_oran_veriyor():
    iz = Izleyici(butce_kredi=1_000)
    iz.olay(_kullanim(inputTokens=1_000_000, outputTokens=0))  # 200 kredi
    assert "%20" in iz.butce_durumu()


# ---------------------------------------------------------------------------
# Dayanıklılık
# ---------------------------------------------------------------------------


def test_bilinmeyen_olay_turu_atlanir():
    assert Izleyici().olay({"type": "bilinmeyen.olay", "data": {}}) is None


def test_data_zarfi_olmadan_da_calisiyor():
    """Bazı akışlarda alanlar doğrudan kökte geliyor."""
    iz = Izleyici()
    iz.olay({"type": "assistant.usage", "model": "claude-sonnet-5.5",
             "inputTokens": 1_000})
    assert iz.girdi == 1_000


def test_eksik_alanlar_sifir_sayilir():
    iz = Izleyici()
    iz.olay({"type": "assistant.usage", "data": {"model": "claude-sonnet-5.5"}})
    assert iz.cagrilar == 1
    assert iz.girdi == 0


# ---------------------------------------------------------------------------
# Uçtan uca
# ---------------------------------------------------------------------------


def test_ornek_kayit_uretilebiliyor(tmp_path):
    yol = tmp_path / "kosu.jsonl"
    n = kayit_uret(yol)
    satirlar = yol.read_text(encoding="utf-8").strip().splitlines()
    assert n == len(satirlar)
    for s in satirlar:
        json.loads(s)  # her satır geçerli JSON


def test_komut_satiri_ornek_kaydi_oynatiyor():
    r = subprocess.run(
        [sys.executable, "cost/canli_izleme.py", "--hiz", "0"],
        cwd=KOK, capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 0, r.stderr
    assert "KOŞU ÖZETİ" in r.stdout
    assert "Tur sayısı            : 12" in r.stdout


def test_butce_asiminda_cikis_kodu_bir():
    """CI'da kullanılabilsin diye aşım hata koduyla bitiyor."""
    r = subprocess.run(
        [sys.executable, "cost/canli_izleme.py", "--hiz", "0",
         "--butce", "5", "--sessiz"],
        cwd=KOK, capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 1
    assert "AŞILDI" in r.stdout


def test_stdin_yolu_calisiyor():
    akis = "\n".join([
        json.dumps({"type": "assistant.turn_start", "data": {}}),
        json.dumps(_kullanim(inputTokens=5_000, outputTokens=300)),
        "bu satir JSON degil, atlanmali",
        json.dumps({"type": "assistant.turn_end", "data": {}}),
    ])
    r = subprocess.run(
        [sys.executable, "cost/canli_izleme.py", "--kaynak", "stdin"],
        cwd=KOK, input=akis, capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 0, r.stderr
    assert "Tur sayısı            : 1" in r.stdout
