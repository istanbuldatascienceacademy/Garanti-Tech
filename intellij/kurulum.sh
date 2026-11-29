#!/usr/bin/env bash
# Copilot Atölyesi · sigortacılık sürümü · tek komutluk kurulum
#
#   bash kurulum.sh
#
# Sanal ortamı kurar, paketleri yükler, testleri çalıştırır, MCP sunucusunu
# dener ve IntelliJ ayarlarına yazmanız gereken iki tam yolu basar.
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

# ------------------------------------------------------------ 7. Sonraki adım
baslik "7 · Sırada ne var"

if [ "$HATA_VAR" -ne 0 ]; then
  echo "  Yukarıdaki hataları çözmeden devam etmeyin."
  echo "  Takılırsanız bu çıktının tamamını eğitmene gönderin."
  exit 1
fi

# ---- MCP yapılandırmasını doğru yere yaz --------------------------------
# JetBrains eklentisi mcp.json'ı PROJEDE DEĞİL, tek bir global yerde okur.
# Proje içindeki mcp.json hiç okunmuyor (VS Code'dan farkı budur).
if [ -n "${LOCALAPPDATA:-}" ]; then
  MCP_DIZIN="$LOCALAPPDATA/github-copilot/intellij"
else
  MCP_DIZIN="$HOME/.config/github-copilot/intellij"
fi
MCP_JSON="$MCP_DIZIN/mcp.json"

mkdir -p "$MCP_DIZIN"

if [ -f "$MCP_JSON" ]; then
  YEDEK="$MCP_JSON.yedek-$(date +%Y%m%d-%H%M%S)"
  cp "$MCP_JSON" "$YEDEK"
else
  YEDEK=""
fi

# Var olan sunucuları KORUYARAK kurum-ici'yi ekle
if VPY="$VPY" KOK="$KOK" MCP_JSON="$MCP_JSON" "$VPY" - <<'PY'
import json, os, sys
yol = os.environ["MCP_JSON"]
try:
    with open(yol) as f:
        veri = json.load(f)
    if not isinstance(veri, dict):
        veri = {}
except Exception:
    veri = {}
veri.setdefault("servers", {})
if not isinstance(veri["servers"], dict):
    veri["servers"] = {}
veri["servers"]["kurum-ici"] = {
    "type": "stdio",
    "command": os.environ["VPY"],
    "args": [os.path.join(os.environ["KOK"], "mcp_server", "corp_server.py")],
}
with open(yol, "w") as f:
    json.dump(veri, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(len(veri["servers"]))
PY
then
  MCP_YAZILDI=1
else
  MCP_YAZILDI=0
fi

if [ "$MCP_YAZILDI" -eq 1 ]; then
  ok "MCP yapılandırması yazıldı: $MCP_JSON"
  [ -n "$YEDEK" ] && echo "     önceki dosya yedeklendi: $(basename "$YEDEK")"
else
  hata "MCP yapılandırması yazılamadı. Aşağıdaki bloğu elle yapıştırın."
fi

cat <<TXT
  INTELLIJ · MCP SUNUCUSUNU BAĞLAMA

  Yapılandırma dosyası SİZİN İÇİN YAZILDI:

    $MCP_JSON

  Bu dosya projenin içinde DEĞİL — JetBrains eklentisi tek bir global
  dosya okuyor ve proje içindeki mcp.json'ı hiç okumuyor.

  ŞİMDİ YAPMANIZ GEREKEN TEK ŞEY

    IntelliJ'i TAMAMEN kapatıp yeniden açın.

  Dosyayı kaydetmek yetmiyor; eklenti mcp.json'ı yalnızca açılışta
  okuyor. "No MCP server configured" yazısının en sık sebebi budur.

  SONRA

    1. Sohbet panelini açın, Agent kipinde olduğunuzu doğrulayın
    2. Sohbete: standartlari_listele aracını çalıştır
    3. İzin istemi gelirse her şey çalışıyor

  DOSYA YAZILAMADIYSA — elle yapıştırmak için içerik:

  {
    "servers": {
      "kurum-ici": {
        "type": "stdio",
        "command": "$VPY",
        "args": ["$KOK/mcp_server/corp_server.py"]
      }
    }
  }

  JetBrains \${workspaceFolder} gibi değişken desteklemiyor; tam yol şart.
  Düz "python" YAZMAYIN — PATH'teki ilk yorumlayıcıya gider ve sessizce ölür.

  CANLI TÜKETİM İZLEME

    "$VPY" cost/canli_izleme.py

  TERMİNALİ HAZIRLAMA — her yeni Terminal sekmesinde bir kez

    cd "$KOK"
    source .venv/bin/activate
    python -c "import sys, mcp; print(sys.executable)"

  Son komut .venv içindeki yolu basmalı. Satır başında (.venv) görünmesi
  GEREKMİYOR — IntelliJ çoğu zaman göstermiyor. Tek kanıt basılan yoldur.

  Ortam hazır.
TXT
