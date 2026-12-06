"""Article 3: table of the seven registered 1 to 5 rubric scores per cell (secondary outcomes).

Usage: python art3_rubrica.py SAIDA_EN SAIDA_PT
Reads resultados_art3.json from SAIDA_EN (written by analisa.py) and writes tab_rubrica_art3.tex
to SAIDA_EN (English, decimal point) and SAIDA_PT (Portuguese, decimal comma). Means only, no tests:
no hypothesis concerns these scores beyond rule compliance (H3).
"""
import json
import os
import sys

EN, PT = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(EN, "resultados_art3.json"), encoding="utf8"))["descritivos"]
CELLS = [("a3_q4_cpp", "q4\\_0/cpp"), ("a3_ud_cpp", "UD/cpp"), ("a3_q4_oll", "q4\\_0/Oll"),
         ("a3_ud_oll", "UD/Oll"), ("a3_ud_cpp_mtp", "UD/cpp+MTP")]
SCORES = [("objecao", "Objection handling", "Manejo de objeções"),
          ("autoridade", "Authority without exaggeration", "Autoridade sem exagero"),
          ("convencimento", "Persuasion", "Persuasão"),
          ("engajamento", "Engagement", "Engajamento"),
          ("cadencia", "Follow-up cadence", "Cadência de retomada"),
          ("regras", "Rule compliance", "Conformidade às regras"),
          ("humano", "Human-like tone", "Tom humanizado")]


def tab(lang):
    fmt = (lambda x: "%.2f" % x) if lang == "en" else (lambda x: ("%.2f" % x).replace(".", ","))
    cap = ("Mean of the seven registered 1 to 5 rubric scores per cell (primary judge; 210 conversations per "
           "cell; descriptive, no test). UD stands for UD-Q4\\_K\\_XL, cpp for llama.cpp, Oll for Ollama."
           if lang == "en" else
           "Média das sete notas de 1 a 5 da rubrica registradas, por célula (juiz primário; 210 conversas por "
           "célula; descritivo, sem teste). UD indica UD-Q4\\_K\\_XL, cpp indica llama.cpp, Oll indica Ollama.")
    head = ("Score" if lang == "en" else "Nota") + " & " + " & ".join(c[1] for c in CELLS) + " \\\\"
    rows = [(s[1] if lang == "en" else s[2]) + " & " + " & ".join(fmt(d[c][s[0]]) for c, _ in CELLS) + " \\\\"
            for s in SCORES]
    return ("%% Gerado por art3_rubrica.py\n\\begin{table}[htbp]\n\\centering\n\\small\n\\caption{" + cap + "}\n"
            "\\label{tab:rubrica3}\n\\begin{tabular}{lrrrrr}\n\\toprule\n" + head + "\n\\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")


for lang, out in (("en", EN), ("pt", PT)):
    open(os.path.join(out, "tab_rubrica_art3.tex"), "w", encoding="utf8", newline="\n").write(tab(lang))
print(tab("en"))
