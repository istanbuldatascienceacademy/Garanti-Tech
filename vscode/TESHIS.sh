#!/usr/bin/env bash
# Copilot Atölyesi · sigortacılık sürümü · teşhis aracı
#
# Bir şey çalışmıyorsa bunu repo kökünde çalıştırın:
#     bash TESHIS.sh
#
# IDE'nin sizden sakladığı asıl hatayı gösterir ve VS Code ayarlarına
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
echo "=== 8. MCP yapilandirma dosyalari ==="
echo "VS Code Kasim 2026'da Copilot harness'a gecti. Iki bicim var:"
echo "  .mcp.json         Copilot harness (yeni)  anahtar: mcpServers"
echo "  .vscode/mcp.json  Local harness (eski)    anahtar: servers"
echo "Local harness Subat 2027'de kalkiyor."
echo "Bu dosyalar PROJENIN ICINDE olmali (IntelliJ'den farki budur)."
echo

KOK="$(pwd)"
BULUNAN=0

for CIFT in ".mcp.json|mcpServers" ".vscode/mcp.json|servers"; do
  YOL="${CIFT%%|*}"
  ANAHTAR="${CIFT##*|}"
  echo "--- $YOL  (anahtar: $ANAHTAR) ---"
  if [ ! -f "$KOK/$YOL" ]; then
    echo "  DOSYA YOK"
    continue
  fi
  BULUNAN=1
  YOL="$KOK/$YOL" ANAHTAR="$ANAHTAR" "$PY" - <<'PY'
import json, os
yol = os.environ["YOL"]; anahtar = os.environ["ANAHTAR"]
try:
    veri = json.load(open(yol))
except Exception as e:
    print(f"  BOZUK JSON: {e}")
    print("  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)

yanlis = "mcpServers" if anahtar == "servers" else "servers"
if anahtar not in veri and yanlis in veri:
    print(f"  YANLIS ANAHTAR: '{yanlis}' var, '{anahtar}' yok.")
    print("  Bu dosyada hicbir sunucu GORUNMEZ.")
    print("  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)

sunucular = veri.get(anahtar) or {}
if not isinstance(sunucular, dict) or not sunucular:
    print(f"  '{anahtar}' bos.  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)

print(f"  Tanimli sunucular: {', '.join(sorted(sunucular))}")
k = sunucular.get("kurum-ici")
if not k:
    print("  'kurum-ici' YOK.  SONUC: 'bash kurulum.sh' calistirin.")
    raise SystemExit(0)

cmd = k.get("command", "")
print(f"  kurum-ici command: {cmd}")
metin = json.dumps(k)
if "${workspaceFolder}" in metin:
    print("  ${workspaceFolder} KULLANILMIS.")
    print("  Tasinabilir dosyalar bunu desteklemiyor; tam yol gerekir.")
    print("  SONUC: 'bash kurulum.sh' calistirin.")
elif "${input:" in metin or "${command:" in metin:
    print("  ${input:} / ${command:} KULLANILMIS — Copilot harness bunlari reddediyor.")
elif cmd in ("python", "python3") or "/" not in cmd:
    print("  DUZ 'python' YAZILMIS -> surec sessizce olur. kurulum.sh calistirin.")
elif ".venv" not in cmd:
    print("  UYARI: yolda .venv yok; yanlis yorumlayici olabilir.")
elif not os.path.exists(cmd):
    print("  UYARI: bu yorumlayici diskte YOK (klasor tasinmis olabilir).")
else:
    print("  Yorumlayici yolu dogru ve diskte var.")
PY
  echo
done

if [ "$BULUNAN" -eq 0 ]; then
  echo "HICBIR YAPILANDIRMA DOSYASI YOK  ->  'bash kurulum.sh' calistirin."
else
  echo "SONUC: yapilandirma dosyalari yukarida denetlendi."
  echo
  echo "Hala sunucu gorunmuyorsa SIRASIYLA:"
  echo "  1. Komut paleti -> MCP: List Servers -> kurum-ici -> Show Output"
  echo "     (IntelliJ'de bu yok; burada sunucunun NEDEN olmedigini okuyabilirsiniz)"
  echo "  2. Ayni menuden Restart"
  echo "  3. Pencereyi yeniden yukleyin: Developer: Reload Window"
  echo "  4. Hangi harness'tasiniz: Chat: Open Customizations -> Migrations"
fi
echo
echo "Elle tanimlamak icin:"
echo "  Copilot harness -> .mcp.json        ust duzey anahtar: mcpServers"
echo "  Local harness   -> .vscode/mcp.json ust duzey anahtar: servers"
echo "Tasinabilir dosyalarda \${workspaceFolder} YOK; tam yol sart."
