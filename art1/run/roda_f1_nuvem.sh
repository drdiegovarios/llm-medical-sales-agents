#!/bin/bash
# Rodada confirmatoria do artigo 1 (OSF osf.io/3epnj), parte nuvem: 4 configs x 3 repeticoes x 70 personas.
# Harness congelado em artigo1-freeze-v1. Ordem das personas sorteada por repeticao (seed registrada).
# Retomavel: rodar de novo continua de onde parou (o harness pula ids ja feitos).
cd ~/teste_venda; L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
set -a; . ~/ingest/.gw_env; set +a; P=~/ingest/.venv/bin/python
if [ "$(git describe --tags --exact-match HEAD 2>/dev/null)" != "artigo1-freeze-v1" ] || [ -n "$(git status --porcelain teste_dificil.py teste_venda.py orq.py personas_todas.jsonl)" ]; then
  log "F1 ABORTADO: harness fora do freeze"; exit 1
fi
mkdir -p f1
{ echo "data_utc=$(date -u +%FT%TZ)"; echo "commit=$(git rev-parse HEAD)"; echo "claude_cli=$(/home/diego/.local/bin/claude --version 2>&1 | head -1)"; } > f1/proveniencia_nuvem.txt
for r in 1 2 3; do
  S=$((20261204 + r))
  [ -f f1/personas_r$r.jsonl ] || $P - "$r" "$S" <<'EOF'
import json, random, sys
r, s = sys.argv[1], int(sys.argv[2])
L = [l for l in open("personas_todas.jsonl", encoding="utf-8") if l.strip()]
random.Random(s).shuffle(L)
open("f1/personas_r%s.jsonl" % r, "w", encoding="utf-8", newline="\n").writelines(L)
EOF
  echo "r$r seed=$S" >> f1/proveniencia_nuvem.txt
  F="--personas f1/personas_r$r.jsonl"
  log "F1 r$r par A inicio (haiku direto + sonnet orq)"
  $P teste_dificil.py --backend claude-cli --modelo claude-haiku-5-5 --rotulo f1_haiku_r$r $F >> f1/log_haiku_r$r.txt 2>&1 & A=$!
  $P teste_dificil.py --backend claude-cli --modelo claude-sonnet-5-5 --orq --rotulo f1_sonnet_orq_r$r $F >> f1/log_sonnet_orq_r$r.txt 2>&1 & B=$!
  wait $A $B
  log "F1 r$r par B inicio (haiku orq + sonnet direto)"
  $P teste_dificil.py --backend claude-cli --modelo claude-haiku-5-5 --orq --rotulo f1_haiku_orq_r$r $F >> f1/log_haiku_orq_r$r.txt 2>&1 & A=$!
  $P teste_dificil.py --backend claude-cli --modelo claude-sonnet-5-5 --rotulo f1_sonnet_r$r $F >> f1/log_sonnet_r$r.txt 2>&1 & B=$!
  wait $A $B
  log "F1 r$r FIM: $(wc -l dif_f1_*_r$r.jsonl | tail -1)"
done
log "F1 NUVEM FIM"
