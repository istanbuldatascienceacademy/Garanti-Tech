"""Önce/sonra maliyet senaryosu — sigorta BT ekibi.

    python cost/scenarios.py

Aşağıdaki üç sabiti kendi ekibinize göre değiştirip tekrar çalıştırın.
Rakamlar modellenmiş varsayıma dayanıyor; gerçek rakamınız
GitHub → Settings → Billing → Usage ekranında.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cost.calculator import (  # noqa: E402
    BUSINESS_CREDITS,
    CREDIT_USD,
    RATE_SOURCE,
    Interaction,
    TeamProfile,
    compare,
)

# --- Kendi ekibinize göre değiştirin ---------------------------------------
KOLTUK = 140          # sigorta BT ekibi büyüklüğü
IS_GUNU = 21
KOLTUK_KREDI = BUSINESS_CREDITS   # Business 1.900 · Enterprise 3.900
# --------------------------------------------------------------------------

CIZGI = "=" * 76


def baslik(s: str) -> None:
    print(f"\n{CIZGI}\n{s}\n{CIZGI}")


def para(x: float) -> str:
    return f"${x:,.2f}" if x >= 100 else f"${x:,.4f}"


def yaz(p: TeamProfile) -> None:
    o = p.summary()
    print(f"  {o['name']}")
    print(f"    Geliştirici başına günlük : {para(o['daily_per_dev_usd'])}")
    print(f"    Aylık toplam             : {para(o['monthly_usd']):>12}"
          f"   ({o['monthly_credits']:,} kredi)")
    print(f"    Havuz                    : {para(o['allowance_usd']):>12}"
          f"   ({o['allowance_credits']:,} kredi)")
    print(f"    Havuzun kullanılan oranı : %{o['allowance_used_pct']:.0f}")
    if o["overage_usd"]:
        print(f"    AŞIM                     : {para(o['overage_usd'])}")
    else:
        print("    Aşım                     : yok")


# ===========================================================================
baslik("0. VARSAYIMLAR")
# ===========================================================================
print(f"  Fiyat tablosu : {RATE_SOURCE}")
print(f"  Ekip          : {KOLTUK} koltuk × {IS_GUNU} iş günü")
print(f"  Plan          : koltuk başına {KOLTUK_KREDI:,} kredi "
      f"({para(KOLTUK_KREDI * CREDIT_USD)}) · havuzlanır")
print()
print("  Havuz koltuk başına değil, FATURA VARLIĞI düzeyinde toplanıyor.")
print("  Pratikte: bir ağır kullanan ekip, birkaç hafif ekibin başlığını")
print("  tüketebilir — ve araçlarda hiçbir şey bunu göstermez, fatura")
print("  gelene kadar.")

# ===========================================================================
baslik("1. ÖNCE — kimse düşünmeden kullanıyor")
# ===========================================================================
# Güçlü model, tüm repo bağlamda, uzun sohbetler.
once = TeamProfile(
    name="Optimizasyon yok",
    seats=KOLTUK,
    workdays_per_month=IS_GUNU,
    plan_credits_per_seat=KOLTUK_KREDI,
    interactions_per_dev_per_day=[
        Interaction("gpt-6-astra", input_tokens=60_000, output_tokens=1_500,
                    label="sabah: mimari sorusu"),
        Interaction("gpt-6-astra", input_tokens=90_000, output_tokens=2_000,
                    label="hata ayıklama, sohbet uzadı"),
        Interaction("claude-opus-5.5", input_tokens=120_000, output_tokens=2_500,
                    label="prim motoru refactor"),
        Interaction("claude-opus-5.5", input_tokens=40_000, output_tokens=800,
                    label="basit soru, güçlü modelle"),
    ],
)
yaz(once)

# ===========================================================================
baslik("2. SONRA (1) — yalnızca model yönlendirme")
# ===========================================================================
# Bağlam aynı. Tek değişiklik: iş türüne uygun model.
model_sonra = TeamProfile(
    name="Model yönlendirme eklendi",
    seats=KOLTUK,
    workdays_per_month=IS_GUNU,
    plan_credits_per_seat=KOLTUK_KREDI,
    interactions_per_dev_per_day=[
        Interaction("gpt-6-sol", input_tokens=60_000, output_tokens=1_500,
                    label="sabah: mimari sorusu → dengeli"),
        Interaction("claude-sonnet-5.5", input_tokens=90_000, output_tokens=2_000,
                    label="hata ayıklama → dengeli"),
        Interaction("claude-opus-5.5", input_tokens=120_000, output_tokens=2_500,
                    label="refactor → güçlü kalıyor, hak ediyor"),
        Interaction("gpt-6-luna", input_tokens=40_000, output_tokens=800,
                    label="basit soru → hafif"),
    ],
)
yaz(model_sonra)
k = compare(once, model_sonra)
print(f"\n  → {para(k['saving_usd'])}/ay tasarruf  (%{k['saving_pct']})")

# ===========================================================================
baslik("3. SONRA (2) — bağlam disiplini de eklendi")
# ===========================================================================
# Sorunun ihtiyacı kadar dosya. Aynı modeller.
sonra = TeamProfile(
    name="Model yönlendirme + bağlam disiplini",
    seats=KOLTUK,
    workdays_per_month=IS_GUNU,
    plan_credits_per_seat=KOLTUK_KREDI,
    interactions_per_dev_per_day=[
        Interaction("gpt-6-sol", input_tokens=18_000, output_tokens=1_500,
                    label="mimari sorusu, gerekli dosyalar"),
        Interaction("claude-sonnet-5.5", input_tokens=25_000, output_tokens=2_000,
                    label="hata ayıklama, yeni sohbet"),
        Interaction("claude-opus-5.5", input_tokens=35_000, output_tokens=2_500,
                    label="refactor, hedefli bağlam"),
        Interaction("gpt-6-luna", input_tokens=6_000, output_tokens=800,
                    label="basit soru, tek dosya"),
    ],
)
yaz(sonra)
k2 = compare(once, sonra)
print(f"\n  → {para(k2['saving_usd'])}/ay tasarruf  (%{k2['saving_pct']})")

# ===========================================================================
baslik("4. SONUÇ")
# ===========================================================================
print(f"  Önce              : {para(once.monthly_cost()):>12} /ay"
      f"   → havuzun %{once.allowance_used_pct():.0f} kadarı")
print(f"  Model yönlendirme : {para(model_sonra.monthly_cost()):>12} /ay"
      f"   → havuzun %{model_sonra.allowance_used_pct():.0f} kadarı")
print(f"  + bağlam disiplini: {para(sonra.monthly_cost()):>12} /ay"
      f"   → havuzun %{sonra.allowance_used_pct():.0f} kadarı")
print()
print(f"  Aylık tasarruf    : {para(k2['saving_usd'])}")
print(f"  Yıllık tasarruf   : {para(k2['annual_saving_usd'])}   (%{k2['saving_pct']})")
print()
print("  İki kaldıraç, hiçbir özellik kaybı yok, hiçbir yasak yok.")
print("  Kimse Copilot'u daha az kullanmadı — daha yerinde kullandı.")

print(f"\n{CIZGI}")
print("  Bu rakamlar MODELLENMİŞ varsayıma dayanıyor; kanıt değil,")
print("  büyüklük mertebesi göstergesi. Kendi gerçek rakamınız her zaman")
print("  GitHub → Settings → Billing → Usage ekranındadır.")
print(CIZGI)
