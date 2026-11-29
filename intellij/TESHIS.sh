#!/usr/bin/env bash
# Copilot Atölyesi · sigortacılık sürümü · teşhis aracı
#
# Bir şey çalışmıyorsa bunu repo kökünde çalıştırın:
#     bash TESHIS.sh
#
# IDE'nin sizden sakladığı asıl hatayı gösterir ve IntelliJ ayarlarına
# yazmanız gereken iki tam yolu basar.

echo "=== 1. Neredeyim ==="
pwd
ls -d mcp_server cost tests .venv 2>&1

echo
echo "=== 2. Hangi yorumlayici ==="
if [ -x ".venv/bin/python" ]; then PY="$(pwd)/.venv/bin/python"
elif [ -x ".venv/Scripts/python.exe" ]; then PY="$(pwd)/.venv/Scripts/python.exe"
else PY="$(command -v python3 || command -v python)"; echo "UYARI: .venv bulunamadi"; fi
echo "$PY"
"$PY" --version

echo
echo "=== 3. mcp paketi ==="
"$PY" -c "import importlib.metadata as m; print('surum:', m.version('mcp'))" 2>&1
"$PY" -c "from mcp.server import MCPServer; print('MCPServer importu: OK')" 2>&1

echo
echo "=== 4. Sunucu elle calisiyor mu (3 sn) ==="
"$PY" mcp_server/corp_server.py < /dev/null 2>&1 | head -20 &
sleep 3; kill %1 2>/dev/null
echo "(cikti yoksa sunucu saglikli)"

echo
echo "=== 5. Maliyet araclari ==="
for b in cost/scenarios.py cost/agent_mode.py; do
  if "$PY" "$b" >/dev/null 2>&1; then echo "OK    $b"
  else echo "HATA  $b"; "$PY" "$b" 2>&1 | tail -3 | sed 's/^/        /'; fi
done
if "$PY" cost/canli_izleme.py --hiz 0 --sessiz >/dev/null 2>&1; then
  echo "OK    cost/canli_izleme.py"
else
  echo "HATA  cost/canli_izleme.py"
  "$PY" cost/canli_izleme.py --hiz 0 --sessiz 2>&1 | tail -3 | sed 's/^/        /'
fi

echo
echo "=== 6. Testler ==="
"$PY" -m pytest tests -q 2>&1 | tail -3

echo
echo "=== 7. Fiyat tablosu tarihi ==="
"$PY" -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import RATE_SOURCE, RATES
print(RATE_SOURCE)
print(f'{len(RATES)} model tanimli')
" 2>&1

echo
echo "=== 8. MCP yapilandirma dosyasi ==="
if [ -n "${LOCALAPPDATA:-}" ]; then
  MCP_JSON="$LOCALAPPDATA/github-copilot/intellij/mcp.json"
else
  MCP_JSON="$HOME/.config/github-copilot/intellij/mcp.json"
fi
echo "Beklenen yer : $MCP_JSON"
echo "(Bu dosya PROJEDE DEGIL. Proje icindeki mcp.json hic okunmuyor.)"
echo

if [ ! -f "$MCP_JSON" ]; then
  echo "SONUC: DOSYA YOK  ->  'bash kurulum.sh' calistirin."
else
  echo "Dosya var. Icerik denetimi:"
  MCP_JSON="$MCP_JSON" "$PY" - <<'PY'
import json, os
yol = os.environ["MCP_JSON"]
try:
    veri = json.load(open(yol))
except Exception as e:
    print(f"  BOZUK JSON: {e}")
    print("  SONUC: 'bash kurulum.sh' calistirin; dosya yedeklenip duzeltilir.")
    raise SystemExit(0)
if "mcpServers" in veri and "servers" not in veri:
    print("  YANLIS ANAHTAR: 'mcpServers' var, 'servers' yok.")
    print("  Eklenti bu dosyada hicbir sunucu GORMEZ.")
    print("  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)
sunucular = veri.get("servers", {})
if not isinstance(sunucular, dict) or not sunucular:
    print("  'servers' bos.  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)
print(f"  Tanimli sunucular: {', '.join(sorted(sunucular))}")
k = sunucular.get("kurum-ici")
if not k:
    print("  'kurum-ici' YOK.  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)
cmd = k.get("command", "")
print(f"  kurum-ici command: {cmd}")
if cmd in ("python", "python3") or "/" not in cmd:
    print("  DUZ 'python' YAZILMIS -> surec sessizce olur. kurulum.sh calistirin.")
elif ".venv" not in cmd:
    print("  UYARI: yolda .venv yok; yanlis yorumlayici olabilir.")
elif not os.path.exists(cmd):
    print("  UYARI: bu yorumlayici diskte YOK (klasor tasinmis olabilir).")
else:
    print("  Yorumlayici yolu dogru ve diskte var.")
    print()
    print("  SONUC: yapilandirma dogru gorunuyor.")
    print("  Hala 'No MCP server configured' goruyorsaniz sebep sudur:")
    print("  IntelliJ'i TAMAMEN kapatip acmadiniz. Eklenti bu dosyayi")
    print("  yalnizca acilista okuyor; kaydetmek veya sunucuyu yeniden")
    print("  baslatmak yapilandirmayi tazelemiyor.")
PY
fi
echo
echo "Elle tanimlamak icin iki rota (surume gore biri bulunur):"
echo "  Copilot ikonu -> Edit Settings -> Model Context Protocol -> Configure"
echo "  Agent kipi -> Tools ikonu -> Add More Tools..."
echo "Ust duzey anahtar 'servers' olmali ('mcpServers' DEGIL)."
echo "JetBrains degisken desteklemiyor; tam yol sart."
