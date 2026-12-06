"""Utilization sensitivity of the local-versus-cloud cost for article 2 (post hoc).

The main cost tables (cenarios_art2.py) amortize the card over 3 years of continuous use at the
throughput measured in the run (about 4,270 conversations per day for Gemma 4 26B-A4B). This script
recomputes the cost per 1,000 correct outcomes at fixed daily volumes and finds the break-even volume
against the orchestrated cloud agents of article 1, with and without prompt caching.

Inputs (same as cenarios_art2.py): saida/art2/resultados_art2.json, saida/art2/nuvem_art2.json,
saida/art1/resultados_art1.json, dados_reais/energia_a2_gemma26.csv (idle floor only).
Outputs: tab_sensibilidade_art2.tex in saida/art2 and saida/art2_pt, sensibilidade_art2.tex (macros)
and sensibilidade_art2.json in saida/art2. No other output is touched.

Local cost per conversation at V conversations/day = measured GPU Wh per conversation x tariff
  + card price / (3 years x 365 days x V). "Continuous" uses V = measured conversations/hour x 24.
Idle variant: the card stays powered 24 h a day; the hours not spent on conversations draw the
5th percentile of the measured power trace of the run (idle floor).
Cloud with prompt caching: a fraction H of input tokens is read from cache at the cache-read price,
the rest is written to cache at the 5-minute cache-write price (provider list, 2026-12-06).
"""
import csv
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "saida")
DADOS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "dados_reais")
out_en, out_pt = os.path.join(SAIDA, "art2"), os.path.join(SAIDA, "art2_pt")

TARIFAS = [  # same values as cenarios_art2.py
    ("teresina", "Teresina", "Teresina", "R$", 1.5521),
    ("saopaulo", "S\\~ao Paulo", "S\\~ao Paulo", "R$", 1.0238),
    ("texas", "Texas", "Texas", "US$", 0.1591),
    ("california", "California", "Calif\\'ornia", "US$", 0.3086),
]
GPU = {"R$": 5899.99, "US$": 429.00}
ANOS = 3
PTAX, IOF = 5.6934, 0.035
# US$ per MTok: input, output, cache write 5 min, cache read (provider list, 2026-12-06)
PRECO = {"haiku": (0.10, 0.50, 0.125, 0.01), "sonnet": (2.00, 10.00, 2.50, 0.10)}
HIT = 0.80  # assumed share of input tokens served from cache
VOLUMES = [50, 200, 1000]
LOCAL = "a2_gemma26"
NUVEM = [("f1_haiku_orq", "haiku", "Haiku", "Claude Haiku 5.5, orch."),
         ("f1_sonnet_orq", "sonnet", "Sonnet", "Claude Sonnet 5.5, orch.")]

d = json.load(open(os.path.join(out_en, "resultados_art2.json"), encoding="utf-8"))
nuv = json.load(open(os.path.join(out_en, "nuvem_art2.json"), encoding="utf-8"))
a1 = json.load(open(os.path.join(SAIDA, "art1", "resultados_art1.json"), encoding="utf-8"))["descritivos"]

e = d["energia"][LOCAL]
taxa = d["descritivos"][LOCAL]["taxa"]
conv_h = e["n_conversas"] / e["duracao_h"]
cont = conv_h * 24
wh_conv = e["wh_por_conversa"]
dur_conv_h = e["duracao_h"] / e["n_conversas"]  # card-hours per conversation in the run

pot = []
for row in csv.reader(open(os.path.join(DADOS, "energia_%s.csv" % LOCAL.replace("a2_", "a2_")), encoding="utf-8")):
    try:
        pot.append(float(row[1].strip().split()[0]))
    except (ValueError, IndexError):
        pass
pot.sort()
idle_w = pot[int(0.05 * len(pot))]


def local_conv(v, k, moeda, t, ocioso=False):
    c = wh_conv / 1000 * t + GPU[moeda] / (ANOS * 365 * v)
    if ocioso:
        horas_livres = max(0.0, 24 - v * dur_conv_h)
        c += idle_w * horas_livres / 1000 * t / v
    return c


def nuvem_usd(cfg, fam, cache):
    pin, pout, pw, pr = PRECO[fam]
    ti, to = nuv[cfg]["tok_in"], nuv[cfg]["tok_out"]
    ent = ti * (HIT * pr + (1 - HIT) * pw) if cache else ti * pin
    return (ent + to * pout) / 1e6


def conv_moeda(usd, moeda):
    return usd * PTAX * (1 + IOF) if moeda == "R$" else usd


res = {"local": LOCAL, "taxa_local": taxa, "conv_dia_continuo": cont, "idle_w": idle_w, "hit": HIT,
       "local_por_mil": {}, "local_ocioso_por_mil": {}, "nuvem_por_mil": {}, "equilibrio": {}, "equilibrio_ocioso": {}}
vols = VOLUMES + [cont]
for k, _, _, moeda, t in TARIFAS:
    res["local_por_mil"][k] = {str(round(v)): local_conv(v, k, moeda, t) / taxa * 1000 for v in vols}
    res["local_ocioso_por_mil"][k] = {str(round(v)): local_conv(v, k, moeda, t, True) / taxa * 1000 for v in vols}
    for cfg, fam, curto, _ in NUVEM:
        tx = a1[cfg]["taxa"]
        for cache in (False, True):
            chave = "%s_%s" % (curto, "cache" if cache else "lista")
            custo = conv_moeda(nuvem_usd(cfg, fam, cache), moeda) / tx * 1000
            res["nuvem_por_mil"].setdefault(k, {})[chave] = custo
            # break-even: card/(3*365*V) = taxa*custo/1000 - energy per conversation
            folga = taxa * custo / 1000 - wh_conv / 1000 * t
            v_eq = GPU[moeda] / (ANOS * 365 * folga) if folga > 0 else float("inf")
            res["equilibrio"].setdefault(k, {})[chave] = v_eq
            # with idle power: solve numerically
            lo, hi = 1.0, 1e6
            if local_conv(hi, k, moeda, t, True) / taxa * 1000 > custo:
                v2 = float("inf")
            else:
                for _ in range(200):
                    mid = (lo * hi) ** 0.5
                    if local_conv(mid, k, moeda, t, True) / taxa * 1000 > custo:
                        lo = mid
                    else:
                        hi = mid
                v2 = hi
            res["equilibrio_ocioso"].setdefault(k, {})[chave] = v2

json.dump(res, open(os.path.join(out_en, "sensibilidade_art2.json"), "w", encoding="utf-8"), indent=1)


def fmt(x, pt, nd=2):
    if x == float("inf"):
        return "never" if not pt else "nunca"
    s = "{:,.{n}f}".format(x, n=nd)
    if pt:
        s = s.replace(",", "X").replace(".", "{,}").replace("X", ".")
    else:
        s = s.replace(",", "{,}")
    return s


def fmt_eq(x, pt):
    return fmt(x, pt, 0) if x != float("inf") else ("nunca" if pt else "never")


def tabela(pt):
    if pt:
        cap = ("An\\'alise de sensibilidade \\emph{post hoc}: custo do agente por 1.000 desfechos certos conforme o volume di\\'ario, "
               "Gemma 4 26B-A4B local (energia de GPU medida + placa amortizada em 3 anos, sem consumo ocioso) contra os agentes "
               "orquestrados na nuvem do Artigo~1, sem cache de prompt (pre\\c{c}o de tabela) e com cache (%d\\%% dos tokens de entrada "
               "lidos do cache a US\\$\\,0,01 (Haiku) ou US\\$\\,0,10 (Sonnet) por milh\\~ao, o resto gravado a US\\$\\,0,125 ou US\\$\\,2,50). "
               "``Cont\\'inuo'' \\'e o volume medido na rodada (%s conversas/dia). Ponto de equil\\'ibrio: volume di\\'ario acima do qual "
               "o local fica mais barato; entre par\\^enteses, com a placa ligada 24 h e %.0f\\,W ociosos fora das conversas. "
               "R\\$ no Brasil, US\\$ nos EUA." % (round(100 * HIT), fmt(cont, True, 0), idle_w))
        cab = "& Teresina (R\\$) & S\\~ao Paulo (R\\$) & Texas (US\\$) & Calif\\'ornia (US\\$) \\\\"
        sec1, sec2, sec3 = "Local, conversas/dia", "Nuvem", "Equil\\'ibrio (conversas/dia)"
        cont_l = "cont\\'inuo (%s)" % fmt(cont, True, 0)
    else:
        cap = ("\\emph{Post hoc} sensitivity analysis: agent cost per 1,000 correct outcomes by daily volume, local "
               "Gemma 4 26B-A4B (measured GPU energy + card amortized over 3 years, no idle draw) against the orchestrated cloud "
               "agents of Article~1, without prompt caching (list price) and with caching (%d\\%% of input tokens read from cache at "
               "US\\$\\,0.01 (Haiku) or US\\$\\,0.10 (Sonnet) per million, the rest written at US\\$\\,0.125 or US\\$\\,2.50). "
               "``Continuous'' is the volume measured in the run (%s conversations/day). Break-even: daily volume above which "
               "local is cheaper; in parentheses, with the card powered 24 h and drawing %.0f\\,W when not in a conversation. "
               "R\\$ in Brazil, US\\$ in the US." % (round(100 * HIT), fmt(cont, False, 0), idle_w))
        cab = "& Teresina (R\\$) & S\\~ao Paulo (R\\$) & Texas (US\\$) & California (US\\$) \\\\"
        sec1, sec2, sec3 = "Local, conversations/day", "Cloud", "Break-even (conversations/day)"
        cont_l = "continuous (%s)" % fmt(cont, False, 0)
    ks = [k for k, *_ in TARIFAS]
    L = ["%% Gerado por custo_sensibilidade.py", "\\begin{table}[htbp]", "\\centering", "\\footnotesize",
         "\\setlength{\\tabcolsep}{4pt}", "\\caption{%s}" % cap, "\\label{tab:sens2}",
         "\\begin{tabular}{lrrrr}", "\\toprule", cab, "\\midrule",
         "\\multicolumn{5}{@{}l}{\\emph{%s}} \\\\" % sec1]
    for v in vols:
        rot = cont_l if v == cont else fmt(v, pt, 0)
        L.append("\\quad %s & %s \\\\" % (rot, " & ".join(fmt(res["local_por_mil"][k][str(round(v))], pt) for k in ks)))
    L.append("\\multicolumn{5}{@{}l}{\\emph{%s}} \\\\" % sec2)
    for cfg, fam, curto, nome in NUVEM:
        for cache in (False, True):
            chave = "%s_%s" % (curto, "cache" if cache else "lista")
            rot = nome.replace("orch.", "orq.") if pt else nome
            rot += (", com cache" if pt else ", cached") if cache else (", sem cache" if pt else ", no cache")
            L.append("\\quad %s & %s \\\\" % (rot, " & ".join(fmt(res["nuvem_por_mil"][k][chave], pt) for k in ks)))
    L.append("\\multicolumn{5}{@{}l}{\\emph{%s}} \\\\" % sec3)
    for cfg, fam, curto, nome in NUVEM:
        for cache in (False, True):
            chave = "%s_%s" % (curto, "cache" if cache else "lista")
            rot = ("vs " + curto) + ((", com cache" if pt else ", cached") if cache else (", sem cache" if pt else ", no cache"))
            cel = ["%s (%s)" % (fmt_eq(res["equilibrio"][k][chave], pt), fmt_eq(res["equilibrio_ocioso"][k][chave], pt)) for k in ks]
            L.append("\\quad %s & %s \\\\" % (rot, " & ".join(cel)))
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


open(os.path.join(out_en, "tab_sensibilidade_art2.tex"), "w", encoding="utf-8", newline="\n").write(tabela(False))
open(os.path.join(out_pt, "tab_sensibilidade_art2.tex"), "w", encoding="utf-8", newline="\n").write(tabela(True))

for pasta, pt in ((out_en, False), (out_pt, True)):
    M = ["%% Gerado por custo_sensibilidade.py"]
    M.append("\\newcommand{\\SensContinuo}{%s}" % fmt(cont, pt, 0))
    M.append("\\newcommand{\\SensHit}{%d}" % round(100 * HIT))
    M.append("\\newcommand{\\SensIdleW}{%.0f}" % idle_w)
    for k, curto in (("teresina", "Te"), ("saopaulo", "Sp"), ("texas", "Tx")):
        M.append("\\newcommand{\\SensLocal%sContinuo}{%s}" % (curto, fmt(res["local_por_mil"][k][str(round(cont))], pt)))
        for v in VOLUMES:
            M.append("\\newcommand{\\SensLocal%s%s}{%s}" % (curto, {50: "Cinquenta", 200: "Duzentos", 1000: "Mil"}[v],
                                                        fmt(res["local_por_mil"][k][str(v)], pt)))
        for chave, nome in (("Haiku_lista", "Haiku"), ("Haiku_cache", "HaikuCache"),
                            ("Sonnet_lista", "Sonnet"), ("Sonnet_cache", "SonnetCache")):
            M.append("\\newcommand{\\SensNuv%s%s}{%s}" % (curto, nome, fmt(res["nuvem_por_mil"][k][chave], pt)))
            M.append("\\newcommand{\\SensEq%s%s}{%s}" % (curto, nome, fmt_eq(res["equilibrio"][k][chave], pt)))
            M.append("\\newcommand{\\SensEqOc%s%s}{%s}" % (curto, nome, fmt_eq(res["equilibrio_ocioso"][k][chave], pt)))
    open(os.path.join(pasta, "sensibilidade_art2.tex"), "w", encoding="utf-8", newline="\n").write("\n".join(M) + "\n")

print("continuous conv/day %.0f, idle %.1f W" % (cont, idle_w))
for k in res["equilibrio"]:
    print(k, {c: round(v) if v != float("inf") else "inf" for c, v in res["equilibrio"][k].items()},
          {c: round(v) if v != float("inf") else "inf" for c, v in res["equilibrio_ocioso"][k].items()})
    print("  local", {v: round(x, 2) for v, x in res["local_por_mil"][k].items()},
          "cloud", {c: round(x, 2) for c, x in res["nuvem_por_mil"][k].items()})
