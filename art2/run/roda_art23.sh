#!/bin/bash
# Fila dos artigos 3 (2x2 Gemma: arquivo x servidor) e 2 (modelos para placa de 16 GB). OK Dr. Diego 04/12 "rodar sem parar".
# Cada artigo so comeca depois do registro no OSF: flag ~/teste_venda/REG_ART3 e REG_ART2 (criadas apos o clique do Dr. Diego).
# Enquanto espera registro, a Bia fica no ar. Rodando, a Bia (llama-gemma) fica PARADA e os vigias pausados (.pausa_vigias).
# Watchdog de temperatura: pausa a 78 C, retoma a 70 C, aborta a 83 C. Trap SEMPRE devolve llama-gemma + gpu-limite.
L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
set -a; . ~/ingest/.gw_env; set +a; P=~/ingest/.venv/bin/python
B=/home/diego/llamacpp_b12977/llama-b12977; MT=/home/diego/modelos_teste
export LD_LIBRARY_PATH=$B:/home/diego/llamacpp_b12977/cudart-llama-b12977-bin-ubuntu-cuda-13.5-x64 CUDA_VISIBLE_DEVICES=0
PAUSA=/home/diego/ingest/.pausa_vigias; PIDF=~/teste_venda/.a23_pids; SRV=""; RF=""; WD=""; EN=""; FORA=0
bia_fora(){ [ $FORA = 1 ] && return; touch $PAUSA; ( while sleep 1200; do touch $PAUSA; done ) & RF=$!
  sudo -n systemctl stop llama-gemma; sleep 4; FORA=1; log "A23 bia fora"; }
bia_volta(){ [ -n "$SRV" ] && { kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; }
  sudo -n systemctl stop ollama; [ -n "$RF" ] && kill $RF 2>/dev/null; RF=""
  [ $FORA = 0 ] && systemctl is-active -q llama-gemma && return
  sudo -n systemctl start llama-gemma; sudo -n systemctl restart gpu-limite
  for i in $(seq 1 90); do sleep 2; curl -sf http://127.0.0.1:8091/health >/dev/null && break; done
  curl -sf http://127.0.0.1:8091/health >/dev/null && rm -f $PAUSA; FORA=0
  log "A23 bia volta llama-gemma=$(systemctl is-active llama-gemma) saude=$(curl -s -o /dev/null -w %{http_code} http://127.0.0.1:8091/health)"; }
fim(){ [ -n "$WD" ] && kill $WD 2>/dev/null; [ -n "$EN" ] && kill $EN 2>/dev/null
  for p in $(cat $PIDF 2>/dev/null); do kill -CONT $p 2>/dev/null; kill $p 2>/dev/null; done; : > $PIDF; bia_volta; log "A23 FIM_FILA"; }
trap fim EXIT
: > $PIDF; rm -f ~/teste_venda/PARAR_GPU

sobe_cpp(){ D=$1; M=$2; CFGS="$3"; ok=0; IFS="|" read -ra LST <<< "$CFGS"
  for CFG in "${LST[@]}"; do
    $B/llama-server -m $M $CFG -fa on -ctk q8_0 -ctv q8_0 --jinja --host 127.0.0.1 --port 8092 -t 4 > $D/srv.log 2>&1 & SRV=$!
    for i in $(seq 1 180); do sleep 2; curl -sf http://127.0.0.1:8092/health >/dev/null && { ok=1; break; }; kill -0 $SRV 2>/dev/null || break; done
    if [ $ok = 1 ]; then log "A23 servidor ok $(basename $M) cfg=[$CFG] vram=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
      echo "$(basename $M) cfg=[$CFG] $(grep -m3 -iE 'offloaded|CUDA0 model buffer|CPU_Mapped model buffer' $D/srv.log | tr '\n' ' ')" >> $D/proveniencia.txt; return 0; fi
    log "A23 cfg=[$CFG] falhou: $(tail -n 2 $D/srv.log | tr '\n' ' ')"; kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; sleep 3
  done; return 1; }
desce_cpp(){ kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; sleep 3; }
roda3(){ D=$1; ROT=$2; shift 2   # 3 repeticoes em paralelo, mesmas ordens de personas do artigo 1; energia a 1 Hz
  [ -f ~/teste_venda/PARAR_GPU ] && exit 1
  nvidia-smi --query-gpu=timestamp,power.draw,memory.used,temperature.gpu --format=csv,noheader -lms 1000 > $D/energia_$ROT.csv 2>/dev/null & EN=$!
  log "A23 $ROT inicio"; : > $PIDF; PIDS=""
  for r in 1 2 3; do $P teste_dificil.py "$@" --orq --rotulo ${ROT}_r$r --personas f1/personas_r$r.jsonl >> $D/log_${ROT}_r$r.txt 2>&1 & PIDS="$PIDS $!"; echo $! >> $PIDF; done
  wait $PIDS; : > $PIDF; kill $EN 2>/dev/null; EN=""
  log "A23 $ROT FIM: $(cat dif_${ROT}_r*.jsonl 2>/dev/null | wc -l) conversas"; }
congelado(){ [ "$(git describe --tags --exact-match HEAD 2>/dev/null)" = "$1" ] && [ -z "$(git status --porcelain teste_dificil.py teste_venda.py orq.py personas_todas.jsonl)" ]; }

tres_partes(){ ROT=$1; LOGF=$2; shift 2   # mesma rodada r3 em 3 processos paralelos (concorrencia 3, como as outras repeticoes)
  for k in 0 1 2; do $P -c "import json;L=[json.loads(l)['id'] for l in open('f1/personas_r3.jsonl',encoding='utf-8') if l.strip()];print(','.join(L[$k::3]))" > f1/ids_r3_$k.txt; done
  : > $PIDF; PIDS=""
  for k in 0 1 2; do $P teste_dificil.py "$@" --orq --rotulo $ROT --personas f1/personas_r3.jsonl --so "$(cat f1/ids_r3_$k.txt)" >> $LOGF 2>&1 & PIDS="$PIDS $!"; echo $! >> $PIDF; done
  wait $PIDS; : > $PIDF; }
f1r3(){ cd ~/teste_venda; congelado artigo1-freeze-v1 || { log "F1R3 ABORTADO: harness fora do freeze"; touch F1R3_FEITO; return; }
  D=~/teste_venda/f1; bia_fora
  echo "r3 local rodada depois (personas_r3 nao existia no inicio da parte local); 3 processos em paralelo (ids da ordem r3 divididos em 3 partes alternadas, mesma saida), $(date -u +%FT%TZ)" >> $D/proveniencia_local.txt
  if [ ! -f dif_f1_gemma26_orq_r3.jsonl ] || [ $(wc -l < dif_f1_gemma26_orq_r3.jsonl) -lt 70 ]; then
    sobe_cpp $D $MT/gemma-4-26B-A4B-it-qat-q4_0.gguf "-ngl 99 --n-cpu-moe 4 -np 3 -c 18432|-ngl 99 --n-cpu-moe 10 -np 3 -c 18432" && {
      log "F1R3 gemma inicio"
      tres_partes f1_gemma26_orq_r3 $D/log_gemma26_orq_r3.txt --backend openai --url http://127.0.0.1:8092 --modelo local
      log "F1R3 gemma FIM: $(wc -l < dif_f1_gemma26_orq_r3.jsonl)"; }
    desce_cpp
  fi
  [ -f ~/teste_venda/PARAR_GPU ] && exit 1
  sudo -n systemctl start ollama; for i in $(seq 1 30); do sleep 2; curl -sf http://127.0.0.1:11434/api/tags >/dev/null && break; done
  log "F1R3 qwen inicio"
  tres_partes f1_qwen14_orq_r3 $D/log_qwen14_orq_r3.txt --backend ollama --modelo qwen3:14b
  log "F1R3 qwen FIM: $(wc -l < dif_f1_qwen14_orq_r3.jsonl)"
  sudo -n systemctl stop ollama; sleep 4; touch ~/teste_venda/F1R3_FEITO; log "F1 LOCAL r3 FIM"; }

art3(){ cd ~/teste_venda; congelado artigo1-freeze-v1 || { log "A3 ABORTADO: harness fora do freeze"; touch A3_FEITO; return; }
  D=~/teste_venda/a3; mkdir -p $D; bia_fora
  { echo "data_utc=$(date -u +%FT%TZ)"; echo "commit=$(git rev-parse HEAD)"; echo "llama_cpp=b12977"; echo "ollama=$(ollama --version 2>&1 | tail -1)"
    echo "power_limit=$(nvidia-smi --query-gpu=power.limit --format=csv,noheader)"; echo "reuso: celula q4_0+llama.cpp = f1_gemma26_orq (artigo 1)"; } > $D/proveniencia.txt
  UD=$MT/gemma-4-26B-A4B-it-qat-UD-Q4_K_XL.gguf
  sobe_cpp $D $UD "-ngl 99 --n-cpu-moe 4 -np 3 -c 18432|-ngl 99 --n-cpu-moe 10 -np 3 -c 18432" && roda3 $D a3_ud_cpp --backend openai --url http://127.0.0.1:8092 --modelo local
  desce_cpp
  sudo -n systemctl start ollama; for i in $(seq 1 30); do sleep 2; curl -sf http://127.0.0.1:11434/api/tags >/dev/null && break; done
  for m in gemma26q4 gemma26ud; do
    curl -s http://127.0.0.1:11434/api/tags | grep -qE "\"$m(:latest)?\"" || ollama create $m -f $MT/Modelfile.$m >> $D/ollama_create.log 2>&1
    curl -s -m 300 http://127.0.0.1:11434/api/generate -d "{\"model\":\"$m\",\"prompt\":\"oi\",\"stream\":false,\"think\":false,\"options\":{\"num_predict\":1}}" >/dev/null
    { echo "== $m"; ollama show $m 2>&1; ollama show $m --parameters 2>&1; ollama ps 2>&1; } >> $D/proveniencia.txt
    roda3 $D a3_${m#gemma26}_oll --backend ollama --modelo $m
    curl -s -m 60 http://127.0.0.1:11434/api/generate -d "{\"model\":\"$m\",\"keep_alive\":0}" >/dev/null; sleep 3
  done
  sudo -n systemctl stop ollama; sleep 4
  sobe_cpp $D $UD "-ngl 99 --n-cpu-moe 6 -np 3 -c 18432 --spec-type draft-mtp -md $MT/mtp-gemma-4-26B-A4B-it.gguf --spec-draft-n-max 4|-ngl 99 --n-cpu-moe 12 -np 3 -c 18432 --spec-type draft-mtp -md $MT/mtp-gemma-4-26B-A4B-it.gguf --spec-draft-n-max 4" \
    && roda3 $D a3_ud_cpp_mtp --backend openai --url http://127.0.0.1:8092 --modelo local
  desce_cpp; touch ~/teste_venda/A3_FEITO; log "A3 FIM"; }

art2(){ cd ~/tv_art2; congelado artigo2-freeze-v1 || { log "A2 ABORTADO: harness fora do freeze"; touch ~/teste_venda/A2_FEITO; return; }
  cp -n ~/teste_venda/f1/personas_r*.jsonl f1/
  D=~/tv_art2/a2; mkdir -p $D; bia_fora
  Q=$MT/qwen3-14b-q4_K_M.gguf
  [ -f $Q ] || sudo -n cat /usr/share/ollama/.ollama/models/blobs/sha256-a8cc1361f3145dc01f6d77c6c82c9116b9ffe3c97b34716fe20418455876c40e > $Q
  { echo "data_utc=$(date -u +%FT%TZ)"; echo "commit=$(git rev-parse HEAD)"; echo "llama_cpp=b12977"; echo "power_limit=$(nvidia-smi --query-gpu=power.limit --format=csv,noheader)"
    for f in $Q $MT/gemma-4-26B-A4B-it-qat-q4_0.gguf $MT/gemma-4-31B-it-qat-UD-Q4_K_XL.gguf $MT/gpt-oss-20b-Q8_0.gguf; do echo "$(basename $f) sha256=$(sha256sum $f | cut -c1-64)"; done; } > $D/proveniencia.txt
  G="--backend openai --url http://127.0.0.1:8092 --modelo local"
  sobe_cpp $D $Q "-ngl 99 -np 3 -c 18432" && { roda3 $D a2_qwen14 $G; roda3 $D a2_qwen14T $G --pensar; }; desce_cpp
  sobe_cpp $D $MT/gemma-4-26B-A4B-it-qat-q4_0.gguf "-ngl 99 --n-cpu-moe 4 -np 3 -c 18432|-ngl 99 --n-cpu-moe 10 -np 3 -c 18432" && { roda3 $D a2_gemma26 $G; roda3 $D a2_gemma26T $G --pensar; }; desce_cpp
  sobe_cpp $D $MT/gemma-4-31B-it-qat-UD-Q4_K_XL.gguf "-ngl 50 -np 3 -c 18432|-ngl 50 -np 2 -c 12288|-ngl 46 -np 2 -c 12288" && roda3 $D a2_gemma31 $G; desce_cpp
  sobe_cpp $D $MT/gpt-oss-20b-Q8_0.gguf "-ngl 99 -np 3 -c 18432|-ngl 99 -np 3 -c 12288" && TV_REASONING=low roda3 $D a2_gptoss $G; desce_cpp
  touch ~/teste_venda/A2_FEITO; log "A2 FIM"; }

until grep -q "F1L LOCAL FIM\|F1L FIM" $L; do sleep 60; done
until [ -f ~/teste_venda/f1/personas_r3.jsonl ]; do sleep 60; done
( pausa=0; while sleep 15; do t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader 2>/dev/null)
    if [ -z "$t" ] || [ "$t" -ge 83 ]; then log "ABORTA_A23 t='$t'"; touch ~/teste_venda/PARAR_GPU
      for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; kill -9 $p 2>/dev/null; done; exit; fi
    if [ $pausa = 0 ] && [ "$t" -ge 78 ]; then for p in $(cat $PIDF); do kill -STOP $p 2>/dev/null; done; pausa=1; log "PAUSA t=$t"; fi
    if [ $pausa = 1 ] && [ "$t" -le 70 ]; then for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; done; pausa=0; log "RETOMA t=$t"; fi
  done ) & WD=$!
log "A23 FILA inicio (espera registros: REG_ART3 / REG_ART2)"
[ -f ~/teste_venda/F1R3_FEITO ] || f1r3
while [ ! -f ~/teste_venda/A3_FEITO ] || [ ! -f ~/teste_venda/A2_FEITO ]; do
  if [ -f ~/teste_venda/REG_ART3 ] && [ ! -f ~/teste_venda/A3_FEITO ]; then art3
  elif [ -f ~/teste_venda/REG_ART2 ] && [ ! -f ~/teste_venda/A2_FEITO ]; then art2
  else bia_volta; sleep 60; fi
  [ -f ~/teste_venda/PARAR_GPU ] && { log "A23 parada por temperatura"; exit 1; }
done
log "A23 TUDO FEITO"
