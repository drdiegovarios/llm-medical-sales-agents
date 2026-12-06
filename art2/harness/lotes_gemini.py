#!/usr/bin/env python3
# Gera lotes para o juiz 2 (Gemini, app). Mesma rubrica do juiz Opus (JUIZ_SYS de teste_dificil.py), cego ao modelo.
# Uso: lotes_gemini.py <arquivo.jsonl> [<arquivo2.jsonl> ...] --n 5 --saida DIR
import sys, os, json, random, argparse
sys.path.insert(0, os.path.expanduser("~/teste_venda"))
import teste_dificil as T

ap = argparse.ArgumentParser()
ap.add_argument("arqs", nargs="+")
ap.add_argument("--n", type=int, default=5)
ap.add_argument("--saida", required=True)
ap.add_argument("--seed", type=int, default=20261204)
a = ap.parse_args()

personas = {p["id"]: p for p in map(json.loads, open(os.path.expanduser("~/teste_venda/personas_todas.jsonl")))}
casos = []
for arq in a.arqs:
    for i, l in enumerate(open(arq)):
        d = json.loads(l)
        casos.append({"chave": "%s#%d" % (os.path.basename(arq), i), "d": d})
random.Random(a.seed).shuffle(casos)

os.makedirs(a.saida, exist_ok=True)
mapa = {}
CAB = ("Voce vai avaliar %d conversas independentes. Avalie cada uma SEPARADAMENTE, como se fosse a unica; "
       "nao compare uma com a outra. Para cada conversa use as instrucoes que vem no bloco dela.\n"
       "No final responda SO um array JSON, um objeto por conversa, na mesma ordem, cada um com o campo \"cid\" "
       "e os campos pedidos. Nada fora do JSON.\n")
for b in range(0, len(casos), a.n):
    lote = casos[b:b + a.n]
    partes = [CAB % len(lote)]
    for c in lote:
        cid = "C%03d" % (len(mapa) + 1)
        mapa[cid] = c["chave"]
        p = personas[c["d"]["id"]]
        partes.append("\n===== CONVERSA %s =====\nINSTRUCOES:\n%s\n\nConversa:\n%s\n" % (
            cid, T.JUIZ_SYS % (p["ficha"], p["ideal"]), T.transcript(c["d"]["log"])))
    open(os.path.join(a.saida, "lote_%03d.txt" % (b // a.n + 1)), "w", encoding="utf-8", newline="\n").write("".join(partes))
json.dump(mapa, open(os.path.join(a.saida, "mapa.json"), "w"), indent=1)
print("casos", len(casos), "lotes", (len(casos) + a.n - 1) // a.n)
