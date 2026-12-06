#!/usr/bin/env bash
# Teste ponta a ponta so com dados sinteticos (nunca toca dado real).
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/Scripts/python.exe; [ -x "$PY" ] || PY=.venv/bin/python
"$PY" gerar_sintetico.py --saida sintetico
./rodar.sh sintetico saida_sintetico 0.85
"$PY" checa_pt.py saida_sintetico
