#!/bin/bash
# Fila dos artigos 3 (2x2 Gemma: arquivo x servidor) e 2 (modelos para placa de 16 GB). OK Dr. Diego 04/12 "rodar sem parar".
# Cada artigo so comeca depois do registro no OSF: flag ~/teste_venda/REG_ART3 e REG_ART2 (criadas apos o clique do Dr. Diego).
# Enquanto espera registro, a Bia fica no ar. Rodando, a Bia (llama-gemma) fica PARADA e os vigias pausados (.pausa_vigias).
# Watchdog de temperatura: pausa a 78 C, retoma a 70 C, aborta a 83 C. Trap SEMPRE devolve llama-gemma + gpu-limite.
L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
set -a; . ~/ingest/.gw_env; set +a; P=~/ingest/.venv/bin/python
B=/home/diego/llamacpp_b12977/llama-b12977; MT=/home/diego/modelos_teste
export LD_LIBRARY_PATH=$B:/home/diego/llamacpp_b12977/cudart-llama-b12977-bin-ubuntu-cuda-13.5-x64 CUDA_VISIBLE_DEVICES=0
PAUSA=/home/diego/ingest/.pausa_vigias; PIDF=~/teste_venda/.a3r_pids; SRV=""; RF=""; WD=""; EN=""; FORA=0
bia_fora(){ [ $FORA = 1 ] && return; touch $PAUSA; ( while sleep 1200; do touch $PAUSA; done ) & RF=$!
  sudo -n systemctl stop llama-gemma; sleep 4; FORA=1; log "A3R bia fora"; }
bia_volta(){ [ -n "$SRV" ] && { kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; }
  sudo -n systemctl stop ollama; [ -n "$RF" ] && kill $RF 2>/dev/null; RF=""
  [ $FORA = 0 ] && systemctl is-active -q llama-gemma && return
  sudo -n systemctl start llama-gemma; sudo -n systemctl restart gpu-limite
  for i in $(seq 1 90); do sleep 2; curl -sf http://127.0.0.1:8091/health >/dev/null && break; done
  curl -sf http://127.0.0.1:8091/health >/dev/null && rm -f $PAUSA; FORA=0
  log "A3R bia volta llama-gemma=$(systemctl is-active llama-gemma) saude=$(curl -s -o /dev/null -w %{http_code} http://127.0.0.1:8091/health)"; }
fim(){ [ -n "$WD" ] && kill $WD 2>/dev/null; [ -n "$EN" ] && kill $EN 2>/dev/null
  for p in $(cat $PIDF 2>/dev/null); do kill -CONT $p 2>/dev/null; kill $p 2>/dev/null; done; : > $PIDF; bia_volta; log "A3R FIM_FILA"; }
trap fim EXIT
: > $PIDF; rm -f ~/teste_venda/PARAR_GPU

sobe_cpp(){ D=$1; M=$2; CFGS="$3"; ok=0; IFS="|" read -ra LST <<< "$CFGS"
  for CFG in "${LST[@]}"; do
    $B/llama-server -m $M $CFG -fa on -ctk q8_0 -ctv q8_0 --jinja --host 127.0.0.1 --port 8092 -t 4 > $D/srv.log 2>&1 & SRV=$!
    for i in $(seq 1 180); do sleep 2; curl -sf http://127.0.0.1:8092/health >/dev/null && { ok=1; break; }; kill -0 $SRV 2>/dev/null || break; done
    if [ $ok = 1 ]; then log "A3R servidor ok $(basename $M) cfg=[$CFG] vram=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
      echo "$(basename $M) cfg=[$CFG] $(grep -m3 -iE 'offloaded|CUDA0 model buffer|CPU_Mapped model buffer' $D/srv.log | tr '\n' ' ')" >> $D/proveniencia.txt; return 0; fi
    log "A3R cfg=[$CFG] falhou: $(tail -n 2 $D/srv.log | tr '\n' ' ')"; kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; sleep 3
  done; return 1; }
desce_cpp(){ kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; sleep 3; }
roda3(){ D=$1; ROT=$2; shift 2   # 3 repeticoes em paralelo, mesmas ordens de personas do artigo 1; energia a 1 Hz
  [ -f ~/teste_venda/PARAR_GPU ] && exit 1
  nvidia-smi --query-gpu=timestamp,power.draw,memory.used,temperature.gpu --format=csv,noheader -lms 1000 > $D/energia_$ROT.csv 2>/dev/null & EN=$!
  log "A3R $ROT inicio"; : > $PIDF; PIDS=""
  for r in 1 2 3; do $P teste_dificil.py "$@" --orq --rotulo ${ROT}_r$r --personas f1/personas_r$r.jsonl >> $D/log_${ROT}_r$r.txt 2>&1 & PIDS="$PIDS $!"; echo $! >> $PIDF; done; [ -n "$SRV" ] && echo $SRV >> $PIDF
  wait $PIDS; : > $PIDF; kill $EN 2>/dev/null; EN=""
  log "A3R $ROT FIM: $(cat ~/teste_venda/dif_${ROT}_r*.jsonl 2>/dev/null | wc -l) conversas"; }
congelado(){ [ "$(git describe --tags --exact-match HEAD 2>/dev/null)" = "$1" ] && [ -z "$(git status --porcelain teste_dificil.py teste_venda.py orq.py personas_todas.jsonl)" ]; }

# v2 05/12: corrige erro de configuracao. No caminho orquestrado o raciocinio so liga com TV_THINK=1 (--pensar nao chega la).
# qwen14T e gemma26T rodaram com raciocinio DESLIGADO -> quarentena; refaz com TV_THINK=1. TV_MAXTOK_EXTRA=2100 (teto 900+2100=3000,
# igual ao caminho nao orquestrado com --pensar) para raciocinio e para gpt-oss, cujo raciocinio conta no max_tokens.
cd ~/teste_venda; congelado artigo1-freeze-v1 || { log "A3R ABORTADO: harness fora do freeze"; exit 1; }
Q3=~/teste_venda/quarentena_a3_offload_0612; mkdir -p $Q3
for r in ud_cpp ud_cpp_mtp; do mv ~/teste_venda/dif_a3_${r}_r?.jsonl $Q3/ 2>/dev/null; done
( pausa=0; while sleep 5; do t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader 2>/dev/null)
    if [ -z "$t" ] || [ "$t" -ge 86 ]; then log "ABORTA_A3R t='$t'"; touch ~/teste_venda/PARAR_GPU
      for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; kill -9 $p 2>/dev/null; done; exit; fi
    if [ $pausa = 0 ] && [ "$t" -ge 80 ]; then for p in $(cat $PIDF); do kill -STOP $p 2>/dev/null; done; pausa=1; log "PAUSA t=$t"; fi
    if [ $pausa = 1 ] && [ "$t" -le 72 ]; then for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; done; pausa=0; log "RETOMA t=$t"; fi
  done ) & WD=$!
D=~/teste_venda/a3; echo "v2 $(date -u +%FT%TZ) commit=$(git rev-parse HEAD): celulas llama.cpp refeitas 100% na GPU (antes --n-cpu-moe 4/6 sem necessidade; Ollama carregou 100% na GPU, entao H4 ficava confundida). Decisao Dr. Diego 06/12. Nova celula a3_q4_cpp substitui o reuso de f1_gemma26_orq. Rodadas antigas em $Q3 (sensibilidade). Vigia 5 s, pausa 80, retoma 72, aborta 86 (curva de ventoinha agressiva; Dr. Diego 06/12); pausa congela tambem o llama-server. Guarda de limite do CLI por sonda (harness do artigo 1 nao detecta limite)." >> $D/proveniencia.txt
bia_fora; G="--backend openai --url http://127.0.0.1:8092 --modelo local"
UD=$MT/gemma-4-26B-A4B-it-qat-UD-Q4_K_XL.gguf; Q4=$MT/gemma-4-26B-A4B-it-qat-q4_0.gguf
MTP="--spec-type draft-mtp -md $MT/mtp-gemma-4-26B-A4B-it.gguf --spec-draft-n-max 4"
sobe_cpp $D $Q4 "-ngl 99 -np 3 -c 18432|-ngl 99 --n-cpu-moe 1 -np 3 -c 18432" && roda3 $D a3_q4_cpp $G; desce_cpp
sobe_cpp $D $UD "-ngl 99 -np 3 -c 18432|-ngl 99 --n-cpu-moe 1 -np 3 -c 18432" && roda3 $D a3_ud_cpp $G; desce_cpp
sobe_cpp $D $UD "-ngl 99 -np 3 -c 18432 $MTP|-ngl 99 --n-cpu-moe 2 -np 3 -c 18432 $MTP|-ngl 99 --n-cpu-moe 6 -np 3 -c 18432 $MTP" && roda3 $D a3_ud_cpp_mtp $G; desce_cpp
log "A3R TUDO FEITO"
