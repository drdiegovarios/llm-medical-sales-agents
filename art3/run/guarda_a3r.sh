#!/bin/bash
# Harness do artigo 1/3 nao detecta limite de uso do Claude CLI: sonda a cada 5 min; se limitado, para o runner (trap devolve a Bia).
L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
PF=~/teste_venda/.a3r_runner_pid
while sleep 300; do
  grep -q "A3R TUDO FEITO" $L && { log "GUARDA_A3R fim"; exit 0; }
  p=$(cat $PF 2>/dev/null); [ -n "$p" ] && kill -0 $p 2>/dev/null || { log "GUARDA_A3R runner ausente, sai"; exit 0; }
  out=$(cd /tmp && HOME=/home/diego timeout 120 /home/diego/.local/bin/claude -p ok --model claude-sonnet-5-5 --tools "" --output-format json --no-session-persistence 2>&1)
  if echo "$out" | grep -qiE '"is_error": *true|usage limit|limit reached|rate limit'; then
    kill $p; log "GUARDA_A3R LIMITE_CLI parou runner pid=$p; conversas apos $(date -u -d '-5 min' +%T) suspeitas"; exit 0; fi
done
