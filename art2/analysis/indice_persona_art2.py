"""Registered index of article 2: per persona, proportion of correct outcomes across the 3 repetitions.

Reads dados_reais/dif_a2_*; writes saida/art2/indice_persona_art2.json, indice_persona_art2.csv and
tab_indice_persona_art2.tex (EN in saida/art2, PT in saida/art2_pt). Does not touch other outputs.
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
DADOS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "dados_reais")
SAIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "saida")
C = [("a2_qwen14", "Q14"), ("a2_gemma26", "G26"), ("a2_gemma26T", "G26-R"), ("a2_gemma31", "G31"), ("a2_gptoss", "GPT20")]

idx = {}
linhas = []
for c, rot in C:
    acc = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(DADOS, "dif_%s_r*.jsonl" % c))):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                dc = (r.get("nota") or {}).get("desfecho_certo")
                if dc is not None:
                    acc[r["id"]].append(bool(dc))
    dist = {k: 0 for k in range(4)}
    for p, v in acc.items():
        k = sum(v)
        dist[k] += 1
        linhas.append({"config": rot, "persona": p, "certos": k, "n": len(v), "proporcao": k / len(v)})
    idx[rot] = {"personas": len(acc), "dist_certos_de_3": dist,
                "media_indice": sum(sum(v) / len(v) for v in acc.values()) / len(acc)}

os.makedirs(os.path.join(SAIDA, "art2"), exist_ok=True)
json.dump(idx, open(os.path.join(SAIDA, "art2", "indice_persona_art2.json"), "w", encoding="utf-8"), indent=1)
with open(os.path.join(SAIDA, "art2", "indice_persona_art2.csv"), "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["config", "persona", "certos", "n", "proporcao"])
    w.writeheader()
    w.writerows(linhas)


def tabela(pt):
    cap = ("\\'Indice registrado por persona: n\\'umero de personas por quantidade de desfechos certos nas 3 repeti\\c{c}\\~oes "
           "(0 de 3 a 3 de 3) e m\\'edia do \\'indice (propor\\c{c}\\~ao de desfechos certos por persona)." if pt else
           "Registered per-persona index: number of personas by count of correct outcomes across the 3 repetitions "
           "(0 of 3 to 3 of 3) and mean index (per-persona proportion of correct outcomes).")
    cab = ("Configura\\c{c}\\~ao & 0/3 & 1/3 & 2/3 & 3/3 & M\\'edia \\\\" if pt else
           "Configuration & 0/3 & 1/3 & 2/3 & 3/3 & Mean \\\\")
    L = ["%% Gerado por indice_persona_art2.py", "\\begin{table}[htbp]", "\\centering", "\\small",
         "\\caption{%s}" % cap, "\\label{tab:indice2}", "\\begin{tabular}{lrrrrr}", "\\toprule", cab, "\\midrule"]
    for _, rot in C:
        d = idx[rot]
        m = ("%.2f" % d["media_indice"])
        if pt:
            m = m.replace(".", "{,}")
        L.append("%s & %s & %s \\\\" % (rot, " & ".join(str(d["dist_certos_de_3"][k]) for k in range(4)), m))
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


for pasta, pt in (("art2", False), ("art2_pt", True)):
    os.makedirs(os.path.join(SAIDA, pasta), exist_ok=True)
    open(os.path.join(SAIDA, pasta, "tab_indice_persona_art2.tex"), "w", encoding="utf-8", newline="\n").write(tabela(pt))
for rot, d in idx.items():
    print(rot, d)
