#!/usr/bin/env bash
# Copilot Atölyesi · sigortacılık · VS CODE sürümü · tek komutluk kurulum
#
#   bash kurulum.sh
#
# Sanal ortamı kurar, paketleri yükler, testleri çalıştırır, MCP sunucusunu
# dener ve VS Code'un MCP yapılandırmasını doğru yere yazar.
# Birden fazla kez çalıştırmak zararsızdır.
#
# Windows'ta: Git Bash veya WSL.

set -u

KOK="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$KOK" || exit 1

ok()     { printf "  \033[32m✓\033[0m %s\n" "$1"; }
hata()   { printf "  \033[31m✗\033[0m %s\n" "$1"; }
baslik() { printf "\n\033[1m%s\033[0m\n" "$1"; }

HATA_VAR=0

# --------------------------------------------------------------- 1. Python
baslik "1 · Python"

PY3="$(command -v python3 || true)"
if [ -z "$PY3" ]; then
  hata "python3 bulunamadı. Python 3.10+ kurun: python.org/downloads"
  exit 1
fi

SURUM="$("$PY3" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
MAJOR="${SURUM%%.*}"; MINOR="${SURUM##*.}"
if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]; }; then
  hata "Python $SURUM çok eski — 3.10 veya üstü gerekiyor."
  echo "     Bulunan: $PY3"
  echo "     Anaconda kullanıyorsanız sistem Python'ına geçin veya"
  echo "     conda ortamınızı 3.10+ yapın."
  exit 1
fi
ok "Python $SURUM  ($PY3)"

# ------------------------------------------------------------ 2. Sanal ortam
baslik "2 · Sanal ortam"

if [ -d ".venv" ]; then
  ok ".venv zaten var"
else
  if "$PY3" -m venv .venv 2>/dev/null; then
    ok ".venv oluşturuldu"
  else
    hata ".venv oluşturulamadı."
    echo "     Debian/Ubuntu'da: sudo apt install python3-venv"
    exit 1
  fi
fi

if [ -x ".venv/bin/python" ]; then
  VPY="$KOK/.venv/bin/python"
elif [ -x ".venv/Scripts/python.exe" ]; then
  VPY="$KOK/.venv/Scripts/python.exe"
else
  hata ".venv içinde python bulunamadı. .venv klasörünü silip tekrar deneyin."
  exit 1
fi

# -------------------------------------------------------------- 3. Paketler
baslik "3 · Paketler"

"$VPY" -m pip install -q --upgrade pip >/dev/null 2>&1 || true
if "$VPY" -m pip install -q -r requirements.txt; then
  MCPV="$("$VPY" -c "import importlib.metadata as m; print(m.version('mcp'))" 2>/dev/null || echo "?")"
  ok "mcp $MCPV ve pytest kuruldu"
else
  hata "Paketler kurulamadı. İnternet bağlantınızı kontrol edin."
  exit 1
fi

if "$VPY" -c "from mcp.server import MCPServer" 2>/dev/null; then
  ok "MCPServer içe aktarılıyor"
else
  hata "mcp sürümü uyumsuz (2.0+ gerekiyor). .venv silip tekrar deneyin."
  HATA_VAR=1
fi

# --------------------------------------------------------------- 4. Testler
baslik "4 · Testler"

CIKTI="$("$VPY" -m pytest tests -q 2>&1 | tail -1)"
case "$CIKTI" in
  *failed*|*error*|*ERROR*) hata "$CIKTI"; HATA_VAR=1 ;;
  *passed*)                 ok "$CIKTI" ;;
  *)                        hata "testler çalıştırılamadı: $CIKTI"; HATA_VAR=1 ;;
esac

# ---------------------------------------------------------------- 5. Sunucu
baslik "5 · MCP sunucusu"

SRV="$("$VPY" mcp_server/corp_server.py < /dev/null 2>&1 | head -5)"
if [ -z "$SRV" ]; then
  ok "sunucu sorunsuz başlıyor"
else
  hata "sunucu hata verdi:"
  printf "%s\n" "$SRV" | sed 's/^/     /'
  HATA_VAR=1
fi

# ------------------------------------------------------- 6. Maliyet araçları
baslik "6 · Maliyet araçları"

for betik in cost/scenarios.py cost/agent_mode.py; do
  if "$VPY" "$betik" >/dev/null 2>&1; then
    ok "$betik çalışıyor"
  else
    hata "$betik hata verdi"; HATA_VAR=1
  fi
done

if "$VPY" cost/canli_izleme.py --hiz 0 --sessiz >/dev/null 2>&1; then
  ok "cost/canli_izleme.py çalışıyor"
else
  hata "cost/canli_izleme.py hata verdi"; HATA_VAR=1
fi


# ------------------------------------------------------- 7. MCP yapılandırma
baslik "7 · VS Code MCP yapılandırması"

# VS Code Kasım 2026'da "Copilot harness"a geçti. İki biçim var ve geçiş
# dönemi Şubat 2027'ye kadar sürüyor; ikisini de yazıyoruz ki hangi
# harness'ta olursanız olun atölye çalışsın.
#
#   Copilot harness (yeni) : .mcp.json          · anahtar "mcpServers"
#   Local harness (eski)   : .vscode/mcp.json   · anahtar "servers"
#
# Not: taşınabilir dosyalar ${workspaceFolder} DESTEKLEMİYOR, o yüzden
# her iki dosyaya da tam yol yazıyoruz.

mkdir -p "$KOK/.vscode"

if VPY="$VPY" KOK="$KOK" "$VPY" - <<'PY'
import json, os

vpy = os.environ["VPY"]
sunucu_yolu = os.path.join(os.environ["KOK"], "mcp_server", "corp_server.py")
kok = os.environ["KOK"]


def birlestir(yol, anahtar):
    """Var olan sunucuları koruyarak kurum-ici'yi ekler."""
    try:
        with open(yol) as f:
            veri = json.load(f)
        if not isinstance(veri, dict):
            veri = {}
    except Exception:
        veri = {}
    veri.setdefault(anahtar, {})
    if not isinstance(veri[anahtar], dict):
        veri[anahtar] = {}
    veri[anahtar]["kurum-ici"] = {
        "type": "stdio",
        "command": vpy,
        "args": [sunucu_yolu],
    }
    with open(yol, "w") as f:
        json.dump(veri, f, indent=2, ensure_ascii=False)
        f.write("\n")


birlestir(os.path.join(kok, ".mcp.json"), "mcpServers")
birlestir(os.path.join(kok, ".vscode", "mcp.json"), "servers")
PY
then
  ok "yazıldı: .mcp.json            (Copilot harness · mcpServers)"
  ok "yazıldı: .vscode/mcp.json     (Local harness · servers)"
else
  hata "MCP yapılandırması yazılamadı. Aşağıdaki bloğu elle yapıştırın."
  HATA_VAR=1
fi

# ------------------------------------------------------------ 8. Sonraki adım
baslik "8 · Sırada ne var"

if [ "$HATA_VAR" -ne 0 ]; then
  echo "  Yukarıdaki hataları çözmeden devam etmeyin."
  echo "  Teşhis için: bash TESHIS.sh"
  echo
fi

cat <<TXT
  VS CODE · MCP SUNUCUSUNU BAĞLAMA

  Yapılandırma SİZİN İÇİN YAZILDI — iki dosyaya birden:

    .mcp.json          Copilot harness (yeni varsayılan)
    .vscode/mcp.json   Local harness (eski, Şubat 2027'de kalkıyor)

  Bu dosyalar PROJENİN İÇİNDE. IntelliJ'den farkı budur: yapılandırma
  repoda durur, PR'da incelenebilir, git geçmişi vardır.

  ŞİMDİ YAPMANIZ GEREKEN

    1. VS Code'da bu klasörü açın (zaten açıksa pencereyi yeniden yükleyin)
    2. Komut paletinden: MCP: List Servers
    3. kurum-ici sunucusunu seçin → Start (ya da Restart)

  Sunucuyu yeniden başlatmak için IDE'yi kapatmanız GEREKMİYOR —
  IntelliJ'de gerekiyordu, burada gerekmiyor.

  SONRA

    1. Sohbet panelini açın, Agent kipinde olduğunuzu doğrulayın
    2. Sohbete: standartlari_listele aracını çalıştır
    3. İzin istemi gelirse her şey çalışıyor

  SUNUCU GÖRÜNMÜYORSA — sebebi görmenin yolu var:

    MCP: List Servers → kurum-ici → Show Output

  IntelliJ'de bu yok; orada sunucu sessizce ölüyordu. Burada çıktıyı
  okuyabilirsiniz. Önce oraya bakın, sonra bash TESHIS.sh çalıştırın.

  TERMİNALİ HAZIRLAMA — her yeni terminal sekmesinde bir kez

    cd "$KOK"
    source .venv/bin/activate
    python -c "import sys, mcp; print(sys.executable)"

  Son komut .venv içindeki yolu basmalı. Satır başında (.venv) görünmesi
  GEREKMİYOR. Tek kanıt basılan yoldur.

  DOSYA YAZILAMADIYSA — elle yapıştırmak için .mcp.json içeriği:

  {
    "mcpServers": {
      "kurum-ici": {
        "type": "stdio",
        "command": "$VPY",
        "args": ["$KOK/mcp_server/corp_server.py"]
      }
    }
  }

  Taşınabilir dosyalar \${workspaceFolder} DESTEKLEMİYOR; tam yol şart.
  Düz "python" YAZMAYIN — PATH'teki ilk yorumlayıcıya gider ve ölür.

TXT

exit "$HATA_VAR"
