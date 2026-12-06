"""Article 3: post hoc analyses that use only existing data (no model runs).

Usage: python art3_extras.py DADOS SAIDA_EN SAIDA_PT

Writes extras_art3.json and extras_art3.csv (null contrasts) to SAIDA_EN and the noise-floor
figure fig_ruido_art3.pdf/.png in English (SAIDA_EN) and Portuguese (SAIDA_PT).

Contents (all descriptive, none preregistered):
  1. run-to-run noise floor: contrasts between runs of the same or distribution-preserving
     configuration (three re-runs against their quarantined runs; speculative decoding against
     no draft), next to H1, H2 and the two unregistered simple contrasts of the 2x2;
  2. variance decomposition of correct outcome over the four confirmatory cells (linear
     probability ANOVA: persona, cell, persona x cell, repetition residual);
  3. per-conversation agreement within a cell (repetitions) and across cells (same persona and
     repetition, same persona order);
  4. draft acceptance of the MTP cell by output length (server log; output length is a proxy for
     call type: the classification JSON is short, the written message longer);
  5. GPU energy above idle (idle = 5th percentile of the power trace of each cell);
  6. resolution of the stored latency measure.
The a2_gemma26 run of the companion study is NOT used: it ran at another harness tag.
"""
import datetime as dt
import json
import os
import re
import sys

import numpy as np
from scipy import stats

D, OUT, OUT_PT = sys.argv[1], sys.argv[2], sys.argv[3]
SEED, B = 20261206, 10000
CELLS = {
    "q4_cpp": "dif_a3_q4_cpp_r{r}.jsonl", "ud_cpp": "dif_a3_ud_cpp_r{r}.jsonl",
    "q4_oll": "dif_a3_q4_oll_r{r}.jsonl", "ud_oll": "dif_a3_ud_oll_r{r}.jsonl",
    "mtp": "dif_a3_ud_cpp_mtp_r{r}.jsonl",
    "q4_cpp_old": "dif_f1_gemma26_orq_r{r}.jsonl",
    "ud_cpp_old": "a3_quarentena/dif_a3_ud_cpp_r{r}.jsonl",
    "mtp_old": "a3_quarentena/dif_a3_ud_cpp_mtp_r{r}.jsonl",
}


def load(pat):
    rows = []
    for r in (1, 2, 3):
        for line in open(os.path.join(D, pat.format(r=r)), encoding="utf8"):
            d = json.loads(line)
            n = d.get("nota") or {}
            rows.append(dict(id=d["id"], rep=r, y=n.get("desfecho_certo"), seg=d.get("seg_med")))
    return rows


C = {k: load(v) for k, v in CELLS.items()}
ids = sorted({r["id"] for r in C["q4_cpp"]})


def mat(rows, key="y"):
    m = {(r["id"], r["rep"]): r[key] for r in rows}
    return np.array([[float(m[(i, k)]) if m.get((i, k)) is not None else np.nan for k in (1, 2, 3)] for i in ids])


Y = {k: mat(v) for k, v in C.items()}
idx = np.random.default_rng(SEED).integers(0, len(ids), (B, len(ids)))


def contrast(a, b):
    d = np.nanmean(Y[a], 1) - np.nanmean(Y[b], 1)
    bs = d[idx].mean(1) * 100
    lo90, hi90 = np.percentile(bs, [5, 95])
    lo95, hi95 = np.percentile(bs, [2.5, 97.5])
    return dict(dif=d.mean() * 100, lo90=lo90, hi90=hi90, lo95=lo95, hi95=hi95, se=bs.std(),
                equiv10=bool(lo90 > -10 and hi90 < 10))


PAIRS = [
    ("nulo", "q4_cpp", "q4_cpp_old", "Re-run, q4_0/llama.cpp", "Refeita, q4_0/llama.cpp"),
    ("nulo", "ud_cpp", "ud_cpp_old", "Re-run, UD/llama.cpp", "Refeita, UD/llama.cpp"),
    ("nulo", "mtp", "mtp_old", "Re-run, UD/llama.cpp+MTP", "Refeita, UD/llama.cpp+MTP"),
    ("nulo", "mtp", "ud_cpp", "MTP draft vs no draft", "Draft MTP vs. sem draft"),
    ("conf", "ud_cpp", "q4_cpp", "H1 file (UD - q4_0), llama.cpp", "H1 arquivo (UD - q4_0), llama.cpp"),
    ("conf", "q4_oll", "q4_cpp", "H2 runtime (Ollama - llama.cpp), q4_0", "H2 runtime (Ollama - llama.cpp), q4_0"),
    ("expl", "ud_oll", "q4_oll", "File on Ollama (UD - q4_0)", "Arquivo no Ollama (UD - q4_0)"),
    ("expl", "ud_oll", "ud_cpp", "Runtime with UD (Ollama - llama.cpp)", "Runtime com UD (Ollama - llama.cpp)"),
    ("sens", "ud_cpp_old", "q4_cpp_old", "H1 with the earlier runs", "H1 com as rodadas anteriores"),
    ("sens", "q4_oll", "q4_cpp_old", "H2 with the earlier reference run", "H2 com a rodada anterior da referência"),
]
res = {"contrastes": []}
for tipo, a, b, en, pt in PAIRS:
    c = contrast(a, b)
    c.update(tipo=tipo, a=a, b=b, rotulo_en=en, rotulo_pt=pt)
    res["contrastes"].append(c)
nul = [c["dif"] for c in res["contrastes"] if c["tipo"] == "nulo"]
res["rms_nulos"] = float(np.sqrt(np.mean(np.square(nul))))
res["n_nulos_falham_tost"] = int(sum(not c["equiv10"] for c in res["contrastes"] if c["tipo"] == "nulo"))
res["se_bootstrap_faixa"] = [float(min(c["se"] for c in res["contrastes"] if c["tipo"] != "sens")),
                             float(max(c["se"] for c in res["contrastes"] if c["tipo"] != "sens"))]

# variance decomposition, 4 confirmatory cells
C4 = ["q4_cpp", "ud_cpp", "q4_oll", "ud_oll"]
arr = np.stack([Y[k] for k in C4], 1)  # persona x cell x rep
P, K, R = arr.shape
gm = np.nanmean(arr)
tot = np.nansum((arr - gm) ** 2)
pm, cm, pcm = np.nanmean(arr, (1, 2)), np.nanmean(arr, (0, 2)), np.nanmean(arr, 2)
ss = dict(persona=K * R * np.sum((pm - gm) ** 2), celula=P * R * np.sum((cm - gm) ** 2),
          persona_x_celula=R * np.nansum((pcm - pm[:, None] - cm[None, :] + gm) ** 2),
          residuo=np.nansum((arr - pcm[:, :, None]) ** 2))
df_pc, df_e, df_c = (P - 1) * (K - 1), P * K * (R - 1), K - 1
F_pc = (ss["persona_x_celula"] / df_pc) / (ss["residuo"] / df_e)
F_c = (ss["celula"] / df_c) / (ss["residuo"] / df_e)
res["variancia"] = dict(share={k: float(v / tot) for k, v in ss.items()},
                        F_persona_x_celula=float(F_pc), p_persona_x_celula=float(stats.f.sf(F_pc, df_pc, df_e)),
                        F_celula=float(F_c), p_celula=float(stats.f.sf(F_c, df_c, df_e)))

# agreement within and across cells
within = {k: float(np.mean([np.nanmean(Y[k][:, i] == Y[k][:, j]) for i, j in ((0, 1), (0, 2), (1, 2))])) for k in C4}
across = {"%s|%s" % (a, b): float(np.nanmean(Y[a] == Y[b])) for i, a in enumerate(C4) for b in C4[i + 1:]}
res["concordancia_conversa"] = dict(dentro=within, entre=across)

# MTP acceptance by output length
T = {}
for line in open(os.path.join(D, "a3_extra", "srv.log"), encoding="utf8", errors="replace"):
    m = re.search(r"task (\d+) \|\s+eval time =\s+([\d.]+) ms /\s+(\d+) tokens", line)
    if m:
        d = T.setdefault(int(m.group(1)), {}); d["n"] = int(m.group(3)); d["ems"] = float(m.group(2)); continue
    m = re.search(r"task (\d+) \| draft acceptance = ([\d.]+) \(\s*(\d+) accepted /\s*(\d+) generated", line)
    if m:
        d = T.setdefault(int(m.group(1)), {}); d["acc"] = int(m.group(3)); d["gen"] = int(m.group(4))
Rq = [d for d in T.values() if "n" in d]
n = np.array([d["n"] for d in Rq]); a = np.array([d.get("acc", 0) for d in Rq]); g = np.array([d.get("gen", 0) for d in Rq])
tps = np.array([d["n"] / d["ems"] * 1000 for d in Rq])
faixas = []
for lo, hi in [(0, 20), (20, 40), (40, 100), (100, 401)]:
    m = (n >= lo) & (n < hi)
    if m.sum():
        faixas.append(dict(lo=lo, hi=hi, n=int(m.sum()), aceitacao=float(a[m].sum() / max(g[m].sum(), 1)),
                           tok_s_mediana=float(np.median(tps[m]))))
mm = g > 0
rho = stats.spearmanr(n[mm], a[mm] / g[mm])
res["mtp"] = dict(requisicoes=len(Rq), aceitacao_total=float(a.sum() / g.sum()), faixas=faixas,
                  spearman_comprimento_aceitacao=float(rho.statistic))

# energy above idle
NCONV = 210
res["energia"] = {}
for c in ["q4_cpp", "ud_cpp", "q4_oll", "ud_oll", "ud_cpp_mtp"]:
    t, p = [], []
    for line in open(os.path.join(D, "energia_a3_%s.csv" % c)):
        x = [s.strip() for s in line.split(",")]
        t.append(dt.datetime.strptime(x[0], "%Y/%m/%d %H:%M:%S.%f").timestamp()); p.append(float(x[1].split()[0]))
    t, p = np.array(t), np.array(p)
    dtt = np.diff(t); ok = dtt <= 10 * np.median(dtt)
    E = np.sum(((p[1:] + p[:-1]) / 2 * dtt)[ok]) / 3600
    idle = float(np.percentile(p, 5))
    E_idle = idle * np.sum(dtt[ok]) / 3600
    res["energia"][c] = dict(Wh=float(E), idle_W=idle, Wh_ocioso=float(E_idle), fracao_ocioso=float(E_idle / E),
                             Wh_conv=float(E / NCONV), Wh_conv_acima_ocioso=float((E - E_idle) / NCONV))

# latency resolution
res["latencia_resolucao"] = {k: dict(valores_distintos=len({r["seg"] for r in C[k] if r["seg"] is not None}),
                                     uma_casa=all(r["seg"] is None or abs(r["seg"] * 10 - round(r["seg"] * 10)) < 1e-9
                                                  for r in C[k]))
                             for k in C4 + ["mtp"]}

os.makedirs(OUT, exist_ok=True); os.makedirs(OUT_PT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, "extras_art3.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
with open(os.path.join(OUT, "extras_art3.csv"), "w", encoding="utf8") as f:
    f.write("type,contrast,a,b,dif_pp,lo90,hi90,lo95,hi95,se,equiv10\n")
    for c in res["contrastes"]:
        f.write("%s,%s,%s,%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%s\n" % (c["tipo"], c["rotulo_en"], c["a"], c["b"], c["dif"],
                                                               c["lo90"], c["hi90"], c["lo95"], c["hi95"], c["se"], c["equiv10"]))
# per-request draft acceptance of the exploratory cell, parsed from the server log (the log itself is not released)
with open(os.path.join(OUT, "mtp_aceitacao_por_requisicao_art3.csv"), "w", encoding="utf8", newline="\n") as f:
    f.write("task,output_tokens,eval_ms,draft_accepted,draft_generated\n")
    for t in sorted(T):
        if "n" in T[t]:
            f.write("%d,%d,%.2f,%d,%d\n" % (t, T[t]["n"], T[t]["ems"], T[t].get("acc", 0), T[t].get("gen", 0)))

# macros for the manuscript (sensitivity intervals and noise floor), so text and figure share one source
SENS = {("q4_cpp", "q4_cpp_old"): "ReQat", ("ud_cpp", "ud_cpp_old"): "ReUd", ("mtp", "mtp_old"): "ReMtp",
        ("mtp", "ud_cpp"): "MtpVsSem", ("ud_cpp_old", "q4_cpp_old"): "HUmAntiga", ("q4_oll", "q4_cpp_old"): "HDoisAntiga"}


def num(v, lang, sign=False):
    v = round(v, 1) + 0.0
    t = "%.1f" % abs(v)
    if lang == "pt":
        t = t.replace(".", "{,}")
    if v < 0:
        return "$-" + t + "$"
    return ("$+" + t + "$") if sign and v > 0 else t.replace("{,}", ",")


for lang, out in (("en", OUT), ("pt", OUT_PT)):
    lines = ["% Gerado por art3_extras.py"]
    for c in res["contrastes"]:
        nm = SENS.get((c["a"], c["b"]))
        if not nm:
            continue
        for k, key, sg in (("Dif", "dif", True), ("Lo", "lo95", False), ("Hi", "hi95", False),
                           ("LoNoventa", "lo90", False), ("HiNoventa", "hi90", False)):
            lines.append("\\newcommand{\\RaTresSens%s%s}{%s}" % (nm, k, num(c[key], lang, sg)))
        lines.append("\\newcommand{\\RaTresSens%sEP}{%s}" % (nm, num(c["se"], lang)))
    re_q = [c for c in res["contrastes"] if (c["a"], c["b"]) == ("q4_cpp", "q4_cpp_old")][0]
    lines.append("\\newcommand{\\RaTresSensReQatEmEP}{%s}" % num(re_q["dif"] / re_q["se"], lang))
    lines.append("\\newcommand{\\RaTresRmsNulos}{%s}" % num(res["rms_nulos"], lang))
    open(os.path.join(out, "extras_art3.tex"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")

# noise-floor figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42
COR = {"nulo": "#7f7f7f", "conf": "#1f4e79", "expl": "#9e6b00"}
for lang, out in (("en", OUT), ("pt", OUT_PT)):
    cs = [c for c in res["contrastes"] if c["tipo"] != "sens"][::-1]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.axvspan(-10, 10, color="#e8eef5", zorder=0)
    ax.axvline(0, color="#999999", lw=0.8, zorder=1)
    for i, c in enumerate(cs):
        ax.plot([c["lo90"], c["hi90"]], [i, i], color=COR[c["tipo"]], lw=2.2, zorder=2)
        ax.plot(c["dif"], i, "o", color=COR[c["tipo"]], ms=5, zorder=3)
    ax.set_yticks(range(len(cs)))
    ax.set_yticklabels([c["rotulo_" + lang] for c in cs], fontsize=8)
    ax.set_xlim(-14, 14)
    ax.set_xlabel("Difference in correct-outcome rate (percentage points), 90% CI" if lang == "en"
                  else "Diferença na taxa de desfecho correto (pontos percentuais), IC 90%", fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.axhline(3.5, color="#cccccc", lw=0.6)
    ax.axhline(1.5, color="#cccccc", lw=0.6)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, "fig_ruido_art3." + ext), dpi=200, metadata={"CreationDate": None} if ext == "pdf" else None)
    plt.close(fig)

print(json.dumps({k: res[k] for k in ("rms_nulos", "n_nulos_falham_tost", "se_bootstrap_faixa")}, indent=1))
for c in res["contrastes"]:
    print("%-40s %+6.2f 90[%+.1f, %+.1f] 95[%+.1f, %+.1f] equiv10=%s" % (c["rotulo_en"], c["dif"], c["lo90"], c["hi90"],
                                                                      c["lo95"], c["hi95"], c["equiv10"]))
print(json.dumps({k: res[k] for k in ("variancia", "concordancia_conversa", "mtp", "energia", "latencia_resolucao")}, indent=1))
