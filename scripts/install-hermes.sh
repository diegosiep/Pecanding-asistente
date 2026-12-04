#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HERMES_DIR="${HERMES_HOME:-$HOME/.hermes}"
CFG="$HERMES_DIR/config.yaml"

echo "==> [1/4] Instalando skill pecanding-context en $HERMES_DIR/skills"
mkdir -p "$HERMES_DIR/skills"
rm -rf "$HERMES_DIR/skills/pecanding-context"
cp -r "$REPO_DIR/skills/pecanding-context" "$HERMES_DIR/skills/pecanding-context"
echo "    OK: $HERMES_DIR/skills/pecanding-context/SKILL.md"

echo "==> [2/4] Modelo local (Ollama + lfm3) via 'hermes config set' (solo si falta)"
if command -v hermes >/dev/null 2>&1; then
  CURRENT_PROVIDER="$(hermes config get model.provider 2>/dev/null || true)"
  if [ "$CURRENT_PROVIDER" != "custom" ]; then
    hermes config set model.provider custom || true
    hermes config set model.base_url "http://localhost:11434/v1" || true
    hermes config set model lfm3 || true
    echo "    OK: model.provider=custom, base_url=http://localhost:11434/v1, model=lfm3"
  else
    echo "    SKIP: ya hay provider custom"
  fi
else
  echo "    WARN: 'hermes' no está en PATH; configura a mano en $CFG:"
  echo "      model: { default: \"lfm3\", provider: \"custom\", base_url: \"http://localhost:11434/v1\" }"
fi

echo "==> [3/4] mcp_servers.csv-tools en config.yaml (con backup, idempotente; inserta dentro de mcp_servers si ya existe)"
mkdir -p "$HERMES_DIR"
[ -f "$CFG" ] || touch "$CFG"
if grep -q 'csv-tools:' "$CFG"; then
  echo "    SKIP: csv-tools ya está en $CFG"
else
  cp "$CFG" "$CFG.bak.$(date +%Y%m%d%H%M%S)"
  REPO_DIR="$REPO_DIR" python3 - "$CFG" <<'PY'
import os, sys
cfg = sys.argv[1]
repo = os.environ["REPO_DIR"]
lines = open(cfg).read().splitlines(keepends=True)
block = [
    "  csv-tools:\n",
    '    command: "uv"\n',
    f'    args: ["run", "--directory", "{repo}/csv-data-analyst", "--group", "mcp", "csv_tools_mcp.py"]\n',
]
out = []
inserted = False
for line in lines:
    out.append(line)
    if not inserted and line.split("#")[0].strip() == "mcp_servers:":
        out.extend(block)
        inserted = True
if not inserted:
    if out and not out[-1].endswith("\n"):
        out[-1] += "\n"
    out.append("\n# --- pecanding (agregado por scripts/install-hermes.sh) ---\n")
    out.append("mcp_servers:\n")
    out.extend(block)
open(cfg, "w").writelines(out)
print("    OK: csv-tools agregado a mcp_servers en", cfg)
PY
fi

echo "==> [4/4] Pendientes manuales (requieren tus credenciales, el script NO las toca)"
echo "    1) Ollama:  ollama pull lfm3   (Ollama >= 0.40.13; macOS >= 0.40.12)"
echo "    2) MCP de Google Drive con tu OAuth (p.ej. npx -y @modelcontextprotocol/server-gdrive) en mcp_servers.gdrive"
echo "    3) ~/.hermes/.env:  HERMES_API_TIMEOUT=1800"
echo "    4) Opcional, endurecer el agente (sin terminal/code/browser): agent.disabled_toolsets (ver 'hermes tools')"
echo "    5) Arranca:  hermes chat   y usa  /pecanding-context <tarea>"
echo "Listo. El skill queda en ~/.hermes/skills/pecanding-context (sesión nueva de hermes para que lo vea)."
