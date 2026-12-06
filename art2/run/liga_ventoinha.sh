#!/bin/bash
L=~/teste_venda/local.log
until grep -q "A2R a2_gemma26T FIM" $L; do sleep 5; done
sudo -n systemctl enable --now gpu-ventoinha
sleep 6
echo "$(date -u +%T) VENTOINHA curva agressiva ligada ($(systemctl is-active gpu-ventoinha), fan=$(nvidia-smi --query-gpu=fan.speed,temperature.gpu --format=csv,noheader))" >> $L
echo "ventoinha $(date -u +%FT%TZ): curva agressiva (gpu-ventoinha.service) ligada entre a2_gemma26T e a2_gemma26; vale para a2_gemma26 e todo o artigo 3 (refeito). Pedido Dr. Diego 06/12." >> ~/tv_art2/a2/proveniencia.txt
echo "ventoinha $(date -u +%FT%TZ): curva agressiva ligada antes do artigo 3 v2 (todas as celulas llama.cpp refeitas com ela)." >> ~/teste_venda/a3/proveniencia.txt
