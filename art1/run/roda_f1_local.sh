#!/bin/bash
# Rodada confirmatoria do artigo 1 (OSF osf.io/3epnj), parte local: Gemma 26B-A4B QAT q4_0 orq (llama.cpp b12977)
# e Qwen3 14B orq (Ollama), 3 repeticoes cada, mesmas personas sorteadas da nuvem (f1/personas_rN.jsonl).
# Espera a nuvem terminar. Bia (llama-gemma.service) fica PARADA durante a rodada (OK Dr. Diego 04/12 "roda tudo").
# Limite 150 W; pausa a 78 C, retoma a 70 C, aborta a 83 C. O trap SEMPRE devolve llama-gemma + gpu-limite (150 W de producao).
cd ~/teste_venda; L=~/teste_venda/local.log; log(){ echo "$(date -u +%T) $*" >> $L; }
set -a; . ~/ingest/.gw_env; set +a; P=~/ingest/.venv/bin/python
if [ "$(git describe --tags --exact-match HEAD 2>/dev/null)" != "artigo1-freeze-v1" ] || [ -n "$(git status --porcelain teste_dificil.py teste_venda.py orq.py personas_todas.jsonl)" ]; then
  log "F1L ABORTADO: harness fora do freeze"; exit 1
fi
until grep -qE "F1 NUVEM FIM|F1 ABORTADO" $L; do sleep 120; done
grep -q "F1 ABORTADO" $L && { log "F1L nao inicia: nuvem abortada"; exit 1; }
H=$(date -u +%H); if [ $H -ge 7 ] && [ $H -lt 23 ]; then log "F1L nao inicia: fora da janela noturna (h=$H UTC)"; exit 1; fi

B=/home/diego/llamacpp_b12977/llama-b12977
SRV=""; WD=""; PIDF=~/teste_venda/.f1l_pids
volta(){ log "F1L RESTAURA"; [ -n "$WD" ] && kill $WD 2>/dev/null
  for p in $(cat $PIDF 2>/dev/null); do kill -CONT $p 2>/dev/null; kill $p 2>/dev/null; done; : > $PIDF
  [ -n "$SRV" ] && kill $SRV 2>/dev/null
  sudo -n systemctl stop ollama; sleep 4
  sudo -n systemctl start llama-gemma; sudo -n systemctl restart gpu-limite
  for i in $(seq 1 90); do sleep 2; curl -sf http://127.0.0.1:8091/health >/dev/null && break; done
  curl -sf http://127.0.0.1:8091/health >/dev/null && rm -f /home/diego/ingest/.pausa_vigias
  log "F1L FIM llama-gemma=$(systemctl is-active llama-gemma) saude=$(curl -s -o /dev/null -w %{http_code} http://127.0.0.1:8091/health) pl=$(nvidia-smi --query-gpu=power.limit --format=csv,noheader)"; }
trap volta EXIT
: > $PIDF; rm -f PARAR_GPU
touch /home/diego/ingest/.pausa_vigias
sudo -n systemctl stop llama-gemma; sleep 4
sudo -n nvidia-smi -pl 150 >/dev/null 2>&1
log "F1L INICIO llama-gemma=$(systemctl is-active llama-gemma) pl=$(nvidia-smi --query-gpu=power.limit --format=csv,noheader) t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader)"
( pausa=0; while sleep 15; do t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader 2>/dev/null)
    if [ -z "$t" ] || [ "$t" -ge 83 ]; then log "ABORTA_F1L t='$t'"; touch PARAR_GPU
      for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; kill -9 $p 2>/dev/null; done; exit; fi
    if [ $pausa = 0 ] && [ "$t" -ge 78 ]; then for p in $(cat $PIDF); do kill -STOP $p 2>/dev/null; done; pausa=1; log "PAUSA t=$t"; fi
    if [ $pausa = 1 ] && [ "$t" -le 70 ]; then for p in $(cat $PIDF); do kill -CONT $p 2>/dev/null; done; pausa=0; log "RETOMA t=$t"; fi
    echo "$(date -u +%T) gpu=$t p=$pausa $(nvidia-smi --query-gpu=power.draw,memory.used --format=csv,noheader)" >> f1/temp_gpu_local.log; done ) & WD=$!

M=gemma-4-26B-A4B-it-qat-q4_0.gguf
{ echo "data_utc=$(date -u +%FT%TZ)"; echo "commit=$(git rev-parse HEAD)"; echo "llama_cpp=b12977"; echo "gguf=$M sha256=$(sha256sum ~/modelos_teste/$M | cut -c1-64)"
  echo "power_limit=$(nvidia-smi --query-gpu=power.limit --format=csv,noheader)"; echo "ollama=$(ollama --version 2>&1 | tail -1)"; } > f1/proveniencia_local.txt
export LD_LIBRARY_PATH=$B:/home/diego/llamacpp_b12977/cudart-llama-b12977-bin-ubuntu-cuda-13.5-x64 CUDA_VISIBLE_DEVICES=0
ok=0
for CFG in "-ngl 99 --n-cpu-moe 4 -np 3 -c 18432" "-ngl 99 --n-cpu-moe 10 -np 3 -c 18432"; do
  $B/llama-server -m ~/modelos_teste/$M $CFG -fa on -ctk q8_0 -ctv q8_0 --jinja --host 127.0.0.1 --port 8092 -t 4 > f1/srv_gemma.log 2>&1 & SRV=$!
  for i in $(seq 1 120); do sleep 2; curl -sf http://127.0.0.1:8092/health >/dev/null && { ok=1; break; }; kill -0 $SRV 2>/dev/null || break; done
  [ $ok = 1 ] && break; log "F1L cfg=[$CFG] falhou"; kill $SRV 2>/dev/null; SRV=""; sleep 3
done
[ $ok = 1 ] || { log "F1L gemma nao subiu"; exit 1; }
echo "gemma_cfg=$CFG vram=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader)" >> f1/proveniencia_local.txt
log "F1L gemma inicio cfg=[$CFG]"
PIDS=""
for r in 1 2 3; do $P teste_dificil.py --backend openai --url http://127.0.0.1:8092 --modelo local --orq --rotulo f1_gemma26_orq_r$r --personas f1/personas_r$r.jsonl >> f1/log_gemma26_orq_r$r.txt 2>&1 & PIDS="$PIDS $!"; echo $! >> $PIDF; done
wait $PIDS; : > $PIDF
kill $SRV 2>/dev/null; wait $SRV 2>/dev/null; SRV=""; sleep 3
log "F1L gemma FIM: $(cat dif_f1_gemma26_orq_r*.jsonl | wc -l)"
[ -f PARAR_GPU ] && exit 1

touch /home/diego/ingest/.pausa_vigias
sudo -n systemctl start ollama; sleep 5
curl -s -m 180 http://127.0.0.1:11434/api/generate -d '{"model":"qwen3:14b","prompt":"oi","stream":false,"think":false,"options":{"num_predict":1}}' >/dev/null
echo "qwen=$(ollama list 2>/dev/null | grep 'qwen3:14b' | awk '{print $1, $2}')" >> f1/proveniencia_local.txt
log "F1L qwen inicio"
PIDS=""
for r in 1 2 3; do $P teste_dificil.py --backend ollama --modelo qwen3:14b --orq --rotulo f1_qwen14_orq_r$r --personas f1/personas_r$r.jsonl >> f1/log_qwen14_orq_r$r.txt 2>&1 & PIDS="$PIDS $!"; echo $! >> $PIDF; done
wait $PIDS; : > $PIDF
log "F1L qwen FIM: $(cat dif_f1_qwen14_orq_r*.jsonl | wc -l)"
log "F1L LOCAL FIM"
