"""Agent modu: çok turlu bir koşu gerçekte neye mal oluyor.

    python cost/agent_mode.py

Agent modu tek bir istek değil, bir döngü. Her geçiş ayrı bir API çağrısı
ve her biri ayrı ölçülüyor. API'nin hafızası olmadığı için her geçiş
bağlamın tamamını yeniden gönderiyor — girdi tur sayısıyla doğrusal değil,
KARESEL büyüyor.

Koşuyu CANLI izlemek için:  python cost/canli_izleme.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cost.calculator import (  # noqa: E402
    CREDIT_USD,
    RATE_SOURCE,
    AgentRun,
    chat_equivalent,
)

# --- Gerçek bir koşunuza göre değiştirin ----------------------------------
MODEL = "claude-sonnet-5.5"
TABAN = 20_000          # her turda yeniden giden: talimatlar + dosyalar + şema
ARAC_SEMASI = 6_000     # bunun şema olan kısmı (3 MCP sunucusu)
TUR = 12                # koşunun kaç tur sürdüğü
ARTIS = 3_000           # her turun eklediği: araç çağrısı + sonucu
CIKTI = 700             # modelin her turda yazdığı

# Ekip ölçeği
KOLTUK = 140
GUNLUK_KOSU = 2
IS_GUNU = 21
# --------------------------------------------------------------------------

CIZGI = "=" * 76


def baslik(s: str) -> None:
    print(f"\n{CIZGI}\n{s}\n{CIZGI}")


def para(x: float) -> str:
    return f"${x:,.4f}" if x < 100 else f"${x:,.2f}"


def kosu(**degisiklik) -> AgentRun:
    d = dict(model=MODEL, base_tokens=TABAN, tool_schema_tokens=ARAC_SEMASI,
             turns=TUR, growth_per_turn=ARTIS, output_per_turn=CIKTI)
    d.update(degisiklik)
    return AgentRun(**d)


# ===========================================================================
baslik("0. MEKANİZMA — 12. tur neden 1. turdan pahalı")
# ===========================================================================
taban = kosu()
print(f"  Model: {taban.summary()['model']}   Kaynak: {RATE_SOURCE}")
print(f"  Her turda yeniden giden taban : {TABAN:,} token")
print(f"  Her turun geçmişe eklediği    : {ARTIS:,} token\n")
print(f"  {'Tur':>4}  {'Gönderilen girdi':>18}  {'Maliyet':>12}  {'Koşan toplam':>14}")
print("  " + "-" * 54)
toplam = 0.0
for n, t in enumerate(taban.interactions(), start=1):
    toplam += t.cost_usd()
    if n in (1, 2, 3, TUR // 2, TUR - 1, TUR):
        print(f"  {n:>4}  {t.total_input:>18,}  {para(t.cost_usd()):>12}"
              f"  {para(toplam):>14}")
print("\n  Son tur, ilk on birin ürettiği her şeyi yeniden gönderiyor.")
print("  O bağlamı kimse yazmadı — döngü üretti ve her geçişte ödediniz.")

# ===========================================================================
baslik("1. AGENT KOŞUSU vs TEK SOHBET TURU")
# ===========================================================================
sohbet = chat_equivalent(taban)
o = taban.summary()
print(f"  Tek sohbet turu    : {para(sohbet.cost_usd()):>12}"
      f"  {sohbet.credits():>7.1f} kredi  {sohbet.total_input:>9,} girdi")
print(f"  {TUR} turluk agent koşusu: {para(taban.cost_usd()):>12}"
      f"  {taban.credits():>7.1f} kredi  {o['input_tokens']:>9,} girdi")
print(f"\n  → yerine geçtiği sohbet turunun "
      f"{taban.cost_usd() / sohbet.cost_usd():.1f} katı")
print(f"  → {TABAN:,} tabandan "
      f"{o['input_tokens'] / TABAN:.1f} katı bağlam")
print("\n  Bu, agent moduna karşı bir argüman değil. Hangi işin onu hak")
print("  ettiğini bilmeye yönelik bir argüman.")

# ===========================================================================
baslik("2. KALDIRAÇ — tur sayısı")
# ===========================================================================
print("  En güçlü kaldıraç ve hiçbir politikanın zorlayamadığı kaldıraç.")
print("  12 geçiş süren belirsiz bir istem, 6 geçiş süren net bir istemden")
print("  çok daha pahalı — ve sık sık daha kötü cevap veriyor.\n")
print(f"  {'Tur':>5}  {'Girdi token':>14}  {'Maliyet':>12}  {'Tabana göre':>13}")
print("  " + "-" * 50)
for t in (3, 6, 12, 24):
    r = kosu(turns=t)
    print(f"  {t:>5}  {r.total_input_tokens():>14,}  {para(r.cost_usd()):>12}"
          f"  {r.cost_usd() / taban.cost_usd():>12.2f}x")
print("\n  Turu iki katına çıkarmak maliyeti iki katından FAZLA artırıyor.")
print("  Faturada karesel terimi gördüğünüz yer burası.")

# ===========================================================================
baslik("3. KALDIRAÇ — /compact (Kasım 2026)")
# ===========================================================================
print("  JetBrains'teki Copilot CLI oturumlarında /compact komutu oturum")
print("  bağlamını sıkıştırıyor. Karesel terimi yok etmiyor, sayacı geri")
print("  alıyor — ve uzun koşularda farkı büyük.\n")
print(f"  {'/compact sıklığı':>18}  {'Girdi token':>14}  {'Maliyet':>12}  {'Kazanç':>9}")
print("  " + "-" * 60)
print(f"  {'hiç':>18}  {taban.total_input_tokens():>14,}"
      f"  {para(taban.cost_usd()):>12}  {'—':>9}")
for n in (6, 4, 3):
    r = kosu(compact_every=n)
    print(f"  {f'{n} turda bir':>18}  {r.total_input_tokens():>14,}"
          f"  {para(r.cost_usd()):>12}"
          f"  %{(1 - r.cost_usd() / taban.cost_usd()) * 100:>7.0f}")
print("\n  Bedava değil: sıkıştırma bağlamı kaybeder, model bir şeyi")
print("  yeniden sorabilir. Çok sık sıkıştırırsanız tur sayısı artar.")

# ===========================================================================
baslik("4. KALDIRAÇ — araç bütçesi (şema vergisi)")
# ===========================================================================
print("  Bağlı her sunucunun şemaları HER turda yeniden gidiyor — o koşu")
print("  o sunucuyu kullanmasa bile.\n")
budanmis = kosu(base_tokens=TABAN - 4_500, tool_schema_tokens=1_500)
print(f"  Bağlamdaki şema        : {ARAC_SEMASI:,} token/tur")
print(f"  Koşu boyunca ödenen    : {taban.schema_tax_tokens():,} token")
print(f"  Tüm girdinin payı      : "
      f"%{taban.schema_tax_tokens() / taban.total_input_tokens() * 100:.1f}")
print(f"\n  Tek sunucuya budanınca (1.500 token/tur):")
print(f"    {para(taban.cost_usd())} → {para(budanmis.cost_usd())}"
      f"   %{(1 - budanmis.cost_usd() / taban.cost_usd()) * 100:.1f} tasarruf")
print("\n  Bugün kullanmadığınız sunucuyu kapatmak bedava, geri alınabilir")
print("  ve on saniye sürüyor. Bu dosyadaki en ucuz kaldıraç.")

# ===========================================================================
baslik("5. KALDIRAÇ — önbellek")
# ===========================================================================
onbellekli = kosu(cached=True)
print("  Taban bağlam her turda aynı, dolayısıyla önbellekten okunabilir.")
print("  Tek turlu sohbette önbellek kendini zor amorti ediyor.")
print("  Döngüde belirleyici.\n")
print(f"  Önbellek yok  : {para(taban.cost_usd())}")
print(f"  Önbellekli    : {para(onbellekli.cost_usd())}"
      f"   %{(1 - onbellekli.cost_usd() / taban.cost_usd()) * 100:.1f} tasarruf")
print("\n  Kasım 2026 notu: önbellek oranı modele göre 10 ila 20 kat.")
print("  GPT-6.1 Sol ve Claude Sonnet 5.5'te 20 kat — önceki nesilde 10'du.")

# ===========================================================================
baslik("6. HEPSİ BİRDEN")
# ===========================================================================
en_iyi = kosu(model="gpt-6-luna", turns=6, compact_every=3,
              base_tokens=TABAN - 4_500, tool_schema_tokens=1_500, cached=True)
print(f"  Taban      : {para(taban.cost_usd()):>12}"
      f"  {taban.credits():>7.1f} kredi"
      f"  ({TUR} tur, {ARAC_SEMASI:,} şema, önbellek yok)")
print(f"  Optimize   : {para(en_iyi.cost_usd()):>12}"
      f"  {en_iyi.credits():>7.1f} kredi"
      f"  (6 tur, 1.500 şema, /compact 3, önbellekli, hafif model)")
print(f"\n  → {taban.cost_usd() / en_iyi.cost_usd():.0f} kat ucuz.")
print("     Kaldıraçlar burada da çarpılıyor — ve tur sayısı onlarla")
print("     birlikte çarpıldığı için agent modu optimizasyonu sohbetten")
print("     daha çok ödüllendiriyor.")

# ===========================================================================
baslik("7. EKİP ÖLÇEĞİ")
# ===========================================================================
kosu_sayisi = KOLTUK * GUNLUK_KOSU * IS_GUNU
a_taban = taban.cost_usd() * kosu_sayisi
a_iyi = en_iyi.cost_usd() * kosu_sayisi
print(f"  {KOLTUK} kişi × günde {GUNLUK_KOSU} agent koşusu × {IS_GUNU} gün"
      f" = {kosu_sayisi:,} koşu/ay\n")
print(f"  Taban      : {para(a_taban):>12} /ay   {para(a_taban * 12):>13} /yıl")
print(f"  Optimize   : {para(a_iyi):>12} /ay   {para(a_iyi * 12):>13} /yıl")
print(f"\n  → {para(a_taban - a_iyi)}/ay, "
      f"{para((a_taban - a_iyi) * 12)}/yıl yalnızca agent koşularından.")
print(f"\n  Bu rakamı dikkatli okuyun. Kişi başına günde {GUNLUK_KOSU} koşu ve")
print(f"  koşu başına {TUR} tur varsayıyor. İkisini de kendi ekibinizin")
print("  gerçeğine çekmeden kimseye söylemeyin.")
print("\n  scenarios.py toplamıyla da TOPLAMAYIN: o scriptin günlük")
print("  etkileşim sayısı aynı işin bir kısmını zaten kapsıyor. Bunlar")
print("  tek faturanın iki görünümü, iki fatura değil.")

# ===========================================================================
baslik("8. DÜRÜST KISIM")
# ===========================================================================
print("  Toplamı değil, koşu başına turu ve çağrı başına token'ı izleyin.")
print("  Düşen bir toplam daha iyi verimlilik demek olabilir — ya da")
print("  agent'ın daha az iş yaptığı anlamına gelir.\n")
print("  Bunu canlı görmek için:")
print("      python cost/canli_izleme.py")
print("\n  Gerçek koşunuzu izlemek için SDK olaylarını aynı araca verin:")
print("      <sdk-olay-akışı> | python cost/canli_izleme.py --kaynak stdin")

print(f"\n{CIZGI}")
print("  Modellenmiş varsayım, ölçüm değil. Gerçek rakam AI usage")
print("  raporunda: Billing & Licensing → AI usage → Get usage report.")
print("  O CSV'de username, model, input, output, cache_read ve")
print("  cache_write sütunları var — çağrı başına bir satır.")
print(CIZGI)
