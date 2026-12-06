#!/usr/bin/env bash
# Roda os 3 artigos. Uso: ./rodar.sh DIR_DADOS DIR_SAIDA [TARIFA_R$_POR_KWH]
# Cria a venv na primeira vez. Escreve SAIDA/artN (ingles) e SAIDA/artN_pt (portugues, mesmos calculos
# reaproveitados em memoria: a versao pt custa ~1 s por artigo). Tempo tipico: ~1 min no total no sintetico.
set -euo pipefail
cd "$(dirname "$0")"
DADOS="${1:?informe a pasta de dados}"; SAIDA="${2:?informe a pasta de saida}"; TARIFA="${3:-}"
if [ ! -x .venv/Scripts/python.exe ] && [ ! -x .venv/bin/python ]; then
  python -m venv .venv
  (.venv/Scripts/python.exe -m pip install -q -r requirements.txt 2>/dev/null || .venv/bin/python -m pip install -q -r requirements.txt)
fi
PY=.venv/Scripts/python.exe; [ -x "$PY" ] || PY=.venv/bin/python
EXTRA=(); [ -n "$TARIFA" ] && EXTRA=(--tarifa "$TARIFA")
for a in 1 2 3; do
  "$PY" analisa.py --artigo "$a" --dados "$DADOS" --saida "$SAIDA/art$a" --saida-pt "$SAIDA/art${a}_pt" "${EXTRA[@]}"
done
