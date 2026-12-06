#!/bin/bash
# Guarda do re-run do artigo 2 (pedido da sessao do servidor 05/12):
# 1) limite de uso do Claude CLI (login compartilhado com o revisor de prod) => para o runner; trap devolve a Bia.
# 2) pausa no pico removida 05/12 a pedido do Dr. Diego ("temos 24h para gastar o limite todo").
L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
R=~/teste_venda/roda_a2_refaz.sh
PF=~/teste_venda/.a2r_runner_pid
rpid(){ p=$(cat $PF 2>/dev/null); [ -n "$p" ] && kill -0 $p 2>/dev/null && echo $p; }
para(){ p=$(rpid); [ -n "$p" ] && { kill $p; log "GUARDA_A2R parou runner pid=$p motivo=$1"; }
  for i in $(seq 1 60); do sleep 5; [ -z "$(rpid)" ] && break; done; }
while sleep 60; do
  grep -q "A2R TUDO FEITO" $L && { log "GUARDA_A2R fim (A2R TUDO FEITO)"; exit 0; }
  if grep -qh "LIMITE_CLI " ~/tv_art2/a2/log_a2_*.txt 2>/dev/null; then para limite_cli; log "GUARDA_A2R parada por limite do CLI; nao relanca"; exit 0; fi
done
