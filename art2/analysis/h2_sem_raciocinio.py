"""Exploratory, post hoc H2 robustness check for article 2: configuration x persona-class interaction
restricted to the four reasoning-off configurations (G26-R excluded). Same estimator as analisa.py
(mixed logistic regression, cell model against additive model, likelihood ratio).
Reads dados_reais/dif_a2_*; writes saida/art2/h2_sem_raciocinio.json and h2_sem_raciocinio.tex (EN and PT).
"""
import glob
import json
import os
import sys

import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import estat as E  # noqa: E402
from dados import grupo_ideal  # noqa: E402

DADOS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "dados_reais")
SAIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "saida")
C = ["a2_qwen14", "a2_gemma26", "a2_gemma31", "a2_gptoss"]

y, cfg, grp, pers = [], [], [], []
for c in C:
    for f in sorted(glob.glob(os.path.join(DADOS, "dif_%s_r*.jsonl" % c))):
        for l in open(f, encoding="utf-8"):
            if not l.strip():
                continue
            r = json.loads(l)
            g = grupo_ideal(r.get("ideal"))
            dc = (r.get("nota") or {}).get("desfecho_certo")
            if g not in ("compra", "nao_compra") or dc is None:
                continue
            y.append(float(bool(dc))); cfg.append(c); grp.append(g); pers.append(r["id"])
y, cfg, grp, pers = map(np.array, (y, cfg, grp, pers))
cels = [c + "|" + g for g in ("compra", "nao_compra") for c in C]
cel = np.array([a + "|" + b for a, b in zip(cfg, grp)])
Xf = np.column_stack([(cel == k).astype(float) for k in cels])
Xa = np.column_stack([(cfg == c).astype(float) for c in C] + [(grp == "nao_compra").astype(float)])
m_full = E.GLMM(y, Xf, pers, cels, nagq=25).fit()
m_add = E.GLMM(y, Xa, pers, C + ["nao_compra"], nagq=25).fit()
lr = 2 * (m_full.ll - m_add.ll)
gl = len(cels) - (len(C) + 1)
p = float(stats.chi2.sf(max(lr, 0), gl))
res = {"n": int(len(y)), "lr": lr, "gl": gl, "p": p}
json.dump(res, open(os.path.join(SAIDA, "art2", "h2_sem_raciocinio.json"), "w", encoding="utf-8"), indent=1)


def pfmt(x, pt):
    s = "\\ensuremath{<}0.001" if x < 0.001 else "%.3f" % x
    return s.replace(".", "{,}") if pt else s


for pasta, pt in (("art2", False), ("art2_pt", True)):
    lrs = ("%.2f" % lr).replace(".", "{,}") if pt else "%.2f" % lr
    open(os.path.join(SAIDA, pasta, "h2_sem_raciocinio.tex"), "w", encoding="utf-8", newline="\n").write(
        "%% Gerado por h2_sem_raciocinio.py\n\\newcommand{\\HDoisSemRLR}{%s}\n\\newcommand{\\HDoisSemRGL}{%d}\n\\newcommand{\\HDoisSemRP}{%s}\n"
        % (lrs, gl, pfmt(p, pt)))
print(res)
