"""Cost scenarios for article 2 (energy + GPU amortization per 1,000 correct outcomes).

Reads saida/art2/resultados_art2.json (written by analisa.py --artigo 2) and writes
tab_cenarios_art2.tex (EN) / tab_cenarios_art2_pt.tex plus cenarios_art2.json.
Prices and tariffs were collected on 2026-12-06; sources are cited in the manuscript.
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "saida", "art2", "resultados_art2.json")
out_en = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "saida", "art2")
out_pt = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE, "saida", "art2_pt")

# residential tariffs with taxes, per kWh
TARIFAS = [
    ("teresina", "Teresina (PI)", "Teresina (PI)", "R$", 1.5521),
    ("saopaulo", "S\\~ao Paulo (SP)", "S\\~ao Paulo (SP)", "R$", 1.0238),
    ("texas", "Texas", "Texas", "US$", 0.1591),
    ("california", "California", "Calif\\'ornia", "US$", 0.3086),
]
GPU = {"R$": 5899.99, "US$": 429.00}  # RTX 5060 Ti 16 GB: KaBuM Pix 2026-12-06; NVIDIA US MSRP
HORAS = 3 * 365 * 24  # 3 years of continuous use

NOMES = {
    "a2_qwen14": ("Qwen3 14B", "Qwen3 14B"),
    "a2_gemma26": ("Gemma 4 26B-A4B", "Gemma 4 26B-A4B"),
    "a2_gemma26T": ("Gemma 4 26B-A4B + reasoning", "Gemma 4 26B-A4B + racioc\\'inio"),
    "a2_gemma31": ("Gemma 4 31B", "Gemma 4 31B"),
    "a2_gptoss": ("gpt-oss-20b", "gpt-oss-20b"),
}

d = json.load(open(src, encoding="utf-8"))
res = {}
for c, (en, pt) in NOMES.items():
    ds, en_ = d["descritivos"][c], d["energia"][c]
    conv_h = en_["n_conversas"] / en_["duracao_h"]
    certos_h = conv_h * ds["taxa"]
    kwh_mil = en_["wh_por_desfecho_certo"]  # Wh per correct == kWh per 1,000 correct
    r = {"conv_h": conv_h, "certos_h": certos_h, "kwh_por_mil": kwh_mil}
    for k, _, _, moeda, t in TARIFAS:
        r["energia_" + k] = kwh_mil * t
        r["placa_" + k] = GPU[moeda] / (certos_h * HORAS) * 1000
        r["total_" + k] = r["energia_" + k] + r["placa_" + k]
    res[c] = r


def fmt(x, pt):
    s = "%.2f" % x
    return s.replace(".", "{,}") if pt else s


def tabela(pt):
    L = []
    cap = ("Custo por 1.000 desfechos certos em quatro cen\\'arios de tarifa residencial (com impostos). "
           "Energia = Wh medidos na GPU por desfecho certo $\\times$ tarifa. Placa = RTX 5060 Ti 16 GB (R\\$\\,5.899,99 no varejo brasileiro; US\\$\\,429, pre\\c{c}o de lan\\c{c}amento nos EUA) "
           "amortizado em 3 anos de uso cont\\'inuo \\`a vaz\\~ao medida (cen\\'ario ideal, sem ociosidade). "
           "N\\~ao inclui CPU, mem\\'oria, fonte, rede nem m\\~ao de obra. Colunas de cidade: s\\'o energia; "
           "total = energia + placa (R\\$ ou US\\$ da mesma linha)." if pt else
           "Cost per 1,000 correct outcomes under four residential tariff scenarios (taxes included). "
           "Energy = measured GPU Wh per correct outcome $\\times$ tariff. Card = RTX 5060 Ti 16 GB (R\\$\\,5,899.99 Brazilian retail; US\\$\\,429 US launch price) "
           "amortized over 3 years of continuous use at the measured throughput (ideal case, no idle time). "
           "Excludes CPU, memory, power supply, network and labor. City columns: energy only; "
           "total = energy + card (R\\$ or US\\$ of the same row).")
    L += ["%% Gerado por cenarios_art2.py", "\\begin{table}[htbp]", "\\centering", "\\footnotesize",
          "\\setlength{\\tabcolsep}{4pt}",
          "\\caption{%s}" % cap, "\\label{tab:cenarios2}", "\\begin{tabular}{lrrrrrrr}", "\\toprule"]
    if pt:
        L.append("Modelo & Certos/h & kWh/1.000 & \\multicolumn{2}{c}{R\\$ por 1.000} & \\multicolumn{2}{c}{US\\$ por 1.000} & Placa \\\\")
        L.append(" & & & Teresina & S\\~ao Paulo & Texas & Calif\\'ornia & R\\$ / US\\$ \\\\")
    else:
        L.append("Model & Correct/h & kWh/1,000 & \\multicolumn{2}{c}{R\\$ per 1,000} & \\multicolumn{2}{c}{US\\$ per 1,000} & Card \\\\")
        L.append(" & & & Teresina & S\\~ao Paulo & Texas & California & R\\$ / US\\$ \\\\")
    L.append("\\midrule")
    for c, (en, ptn) in NOMES.items():
        r = res[c]
        L.append("%s & %.0f & %s & %s & %s & %s & %s & %s / %s \\\\" % (
            ptn if pt else en, r["certos_h"], fmt(r["kwh_por_mil"], pt),
            fmt(r["energia_teresina"], pt), fmt(r["energia_saopaulo"], pt),
            fmt(r["energia_texas"], pt), fmt(r["energia_california"], pt),
            fmt(r["placa_teresina"], pt), fmt(r["placa_texas"], pt)))
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


os.makedirs(out_en, exist_ok=True)
os.makedirs(out_pt, exist_ok=True)
open(os.path.join(out_en, "tab_cenarios_art2.tex"), "w", encoding="utf-8", newline="\n").write(tabela(False))
open(os.path.join(out_pt, "tab_cenarios_art2.tex"), "w", encoding="utf-8", newline="\n").write(tabela(True))
json.dump(res, open(os.path.join(out_en, "cenarios_art2.json"), "w", encoding="utf-8"), indent=1)

# macros (same names in both languages; decimal separator differs)
for pasta, pt in ((out_en, False), (out_pt, True)):
    M = ["%% Gerado por cenarios_art2.py"]
    g, t = res["a2_gemma26"], res["a2_gemma26T"]
    for nome, c in (("Qwen", "a2_qwen14"), ("GemmaOff", "a2_gemma26"), ("GemmaOn", "a2_gemma26T"),
                    ("GemmaGrande", "a2_gemma31"), ("Gpt", "a2_gptoss")):
        r = res[c]
        M.append("\\newcommand{\\CenCertosH%s}{%.0f}" % (nome, r["certos_h"]))
        M.append("\\newcommand{\\CenTotalTe%s}{%s}" % (nome, fmt(r["total_teresina"], pt)))
        M.append("\\newcommand{\\CenTotalTx%s}{%s}" % (nome, fmt(r["total_texas"], pt)))
        M.append("\\newcommand{\\CenPlacaTe%s}{%s}" % (nome, fmt(r["placa_teresina"], pt)))
        M.append("\\newcommand{\\CenEnergiaCa%s}{%s}" % (nome, fmt(r["energia_california"], pt)))
    # H2 extras: standard deviations to 2 decimals and an exploratory sensitivity without G26-R
    h2 = d["hipoteses"]["2"]["taxas"]
    import numpy as np
    def dp(cl, sem=()):
        return 100 * float(np.std([v for k, v in h2[cl].items() if k not in sem], ddof=1))
    M.append("\\newcommand{\\ExtDPCompra}{%s}" % fmt(dp("compra"), pt))
    M.append("\\newcommand{\\ExtDPNaoCompra}{%s}" % fmt(dp("nao_compra"), pt))
    M.append("\\newcommand{\\ExtDPCompraSemR}{%s}" % fmt(dp("compra", ("a2_gemma26T",)), pt))
    M.append("\\newcommand{\\ExtDPNaoCompraSemR}{%s}" % fmt(dp("nao_compra", ("a2_gemma26T",)), pt))
    M.append("\\newcommand{\\ExtOutroGemmaOn}{%s}" % ("%.1f" % (100 * d["erros"]["a2_gemma26T"]["outro"])).replace(".", "{,}" if pt else "."))
    open(os.path.join(pasta, "cenarios_art2.tex"), "w", encoding="utf-8", newline="\n").write("\n".join(M) + "\n")

# ---------- local versus cloud (agent cost only) ----------
PTAX, IOF = 5.6934, 0.035  # BCB PTAX sell 2026-12-04; IOF on international card purchases
nuv_path = os.path.join(out_en, "nuvem_art2.json")
art1_path = os.path.join(BASE, "saida", "art1", "resultados_art1.json")
if os.path.exists(nuv_path) and os.path.exists(art1_path):
    nuv = json.load(open(nuv_path, encoding="utf-8"))
    a1 = json.load(open(art1_path, encoding="utf-8"))["descritivos"]
    NUV = {"f1_haiku": ("Claude Haiku 5.5, direct", "Claude Haiku 5.5, direto"),
           "f1_haiku_orq": ("Claude Haiku 5.5, orchestrated", "Claude Haiku 5.5, orquestrado"),
           "f1_sonnet": ("Claude Sonnet 5.5, direct", "Claude Sonnet 5.5, direto"),
           "f1_sonnet_orq": ("Claude Sonnet 5.5, orchestrated", "Claude Sonnet 5.5, orquestrado")}
    linhas = []  # (key, en, pt, rate, {scenario: cost per conversation})
    for c, (en, ptn) in NOMES.items():
        ds, e = d["descritivos"][c], d["energia"][c]
        conv_h = e["n_conversas"] / e["duracao_h"]
        cc = {}
        for k, _, _, moeda, t in TARIFAS:
            cc[k] = e["wh_por_conversa"] / 1000 * t + GPU[moeda] / (conv_h * HORAS)
        linhas.append((c, en + " (local)", ptn + " (local)", ds["taxa"], cc))
    for c, (en, ptn) in NUV.items():
        usd = nuv[c]["usd_conv"]
        cc = {k: (usd * PTAX * (1 + IOF) if moeda == "R$" else usd) for k, _, _, moeda, t in TARIFAS}
        linhas.append((c, en + " (cloud)", ptn + " (nuvem)", a1[c]["taxa"], cc))
    out_nuv = {c: {"taxa": tx, "por_conversa": cc, "por_mil_certos": {k: v / tx * 1000 for k, v in cc.items()}}
               for c, _, _, tx, cc in linhas}
    json.dump(out_nuv, open(os.path.join(out_en, "local_nuvem_art2.json"), "w", encoding="utf-8"), indent=1)

    def tab_nuvem(pt):
        cap = ("Custo do agente por 1.000 conversas e por 1.000 desfechos certos, local contra nuvem, nos quatro cen\\'arios. "
               "Local: energia de GPU medida $\\times$ tarifa com impostos + placa amortizada em 3 anos de uso cont\\'inuo "
               "(R\\$\\,5.899,99 no Brasil; US\\$\\,429, pre\\c{c}o de lan\\c{c}amento, nos EUA). Nuvem: tokens estimados "
               "pelo tamanho do texto das conversas do Artigo~1 $\\times$ pre\\c{c}o de tabela da API, sem cache; no Brasil "
               "convertido pela PTAX de 4/12/2026 (R\\$\\,5,6934) com IOF de 3,5\\%. Taxas de desfecho certo: este estudo (local) "
               "e Artigo~1 (nuvem). S\\'o o agente: simulador e juiz n\\~ao entram." if pt else
               "Agent cost per 1,000 conversations and per 1,000 correct outcomes, local versus cloud, in the four scenarios. "
               "Local: measured GPU energy $\\times$ tariff with taxes + card amortized over 3 years of continuous use "
               "(R\\$\\,5,899.99 in Brazil; US\\$\\,429 launch price in the US). Cloud: tokens estimated from the text length of "
               "the Article~1 conversations $\\times$ API list price, no caching; in Brazil converted at the PTAX rate of "
               "4 Dec 2026 (R\\$\\,5.6934) plus 3.5\\% IOF. Correct-outcome rates: this study (local) and Article~1 (cloud). "
               "Agent only: simulator and judge excluded.")
        cab1 = ("Configura\\c{c}\\~ao & Certo \\% & \\multicolumn{2}{c}{Teresina (R\\$)} & \\multicolumn{2}{c}{S\\~ao Paulo (R\\$)} & "
                "\\multicolumn{2}{c}{Texas (US\\$)} & \\multicolumn{2}{c}{Calif\\'ornia (US\\$)} \\\\" if pt else
                "Configuration & Correct \\% & \\multicolumn{2}{c}{Teresina (R\\$)} & \\multicolumn{2}{c}{S\\~ao Paulo (R\\$)} & "
                "\\multicolumn{2}{c}{Texas (US\\$)} & \\multicolumn{2}{c}{California (US\\$)} \\\\")
        sub = " & & " + " & ".join(["conv.", "certos"] * 4 if pt else ["conv.", "correct"] * 4) + " \\\\"
        L = ["%% Gerado por cenarios_art2.py", "\\begin{table}[htbp]", "\\centering", "\\footnotesize",
             "\\setlength{\\tabcolsep}{4pt}", "\\caption{%s}" % cap, "\\label{tab:nuvem2}",
             "\\begin{tabular}{lrrrrrrrrr}", "\\toprule", cab1, sub, "\\midrule"]
        for i, (c, en, ptn, tx, cc) in enumerate(linhas):
            if c.startswith("f1_") and not linhas[i - 1][0].startswith("f1_"):
                L.append("\\midrule")
            cel = []
            for k, *_ in TARIFAS:
                cel += [fmt(cc[k] * 1000, pt), fmt(cc[k] / tx * 1000, pt)]
            L.append("%s & %s & %s \\\\" % (ptn if pt else en, ("%.1f" % (100 * tx)).replace(".", "{,}" if pt else "."), " & ".join(cel)))
        L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
        return "\n".join(L)

    open(os.path.join(out_en, "tab_nuvem_art2.tex"), "w", encoding="utf-8", newline="\n").write(tab_nuvem(False))
    open(os.path.join(out_pt, "tab_nuvem_art2.tex"), "w", encoding="utf-8", newline="\n").write(tab_nuvem(True))
    for pasta, pt in ((out_en, False), (out_pt, True)):
        M = []
        for c, nome in (("f1_haiku_orq", "HaikuOrq"), ("f1_sonnet_orq", "SonnetOrq"), ("f1_haiku", "HaikuDir"), ("f1_sonnet", "SonnetDir"),
                        ("a2_gemma26", "GemmaOff"), ("a2_gemma31", "GemmaGrande")):
            o = out_nuv[c]["por_mil_certos"]
            M.append("\\newcommand{\\NuvTe%s}{%s}" % (nome, fmt(o["teresina"], pt)))
            M.append("\\newcommand{\\NuvTx%s}{%s}" % (nome, fmt(o["texas"], pt)))
        M.append("\\newcommand{\\NuvTokHaikuOrq}{%s}" % ("{:,.0f}".format(nuv["f1_haiku_orq"]["tok_in"]).replace(",", "." if pt else "{,}")))
        open(os.path.join(pasta, "cenarios_art2.tex"), "a", encoding="utf-8", newline="\n").write("\n".join(M) + "\n")

# Article-2 tables from analisa.py can be wider than the text block; scale down only when needed
# (done here so the shared table writer used by articles 1 and 3 stays unchanged).
import glob
for pasta in (out_en, out_pt):
    for f in glob.glob(os.path.join(pasta, "tab_*_art2.tex")):
        t = open(f, encoding="utf-8").read()
        # readable configuration IDs instead of internal labels (tab_erros_art2, EN)
        for a, b in (("QwenOff", "Q14"), ("GemmaOff", "G26"), ("GemmaOn", "G26-R"), ("GemmaGrande", "G31"), ("GptOss", "GPT20")):
            t = t.replace(" " + a + " ", " " + b + " ")
        # the second-judge table stays visible with pending cells until analisa.py --juiz2 fills it
        if os.path.basename(f) == "tab_concordancia_art2.tex" and "\\midrule\n\\bottomrule" in t:
            pt_ = pasta == out_pt
            pend = "pendente" if pt_ else "pending"
            jj = "Juiz principal x Gemini" if pt_ else "Primary judge vs Gemini"
            med = (("$\\kappa$, desfecho certo", "$\\rho$, regras", "$\\rho$, humaniza\\c{c}\\~ao") if pt_ else
                   ("$\\kappa$, correct outcome", "$\\rho$, compliance", "$\\rho$, humanization"))
            corpo = "\n".join("%s & %s & %s & %s \\\\" % (jj, m, pend, pend) for m in med)
            t = t.replace("\\midrule\n\\bottomrule", "\\midrule\n" + corpo + "\n\\bottomrule")
        open(f, "w", encoding="utf-8", newline="\n").write(t)
        if "\\resizebox" in t or "\\begin{tabular}" not in t:
            continue
        t = t.replace("\\begin{tabular}", "\\resizebox{\\ifdim\\width>\\linewidth\\linewidth\\else\\width\\fi}{!}{\\begin{tabular}", 1)
        t = t.replace("\\end{tabular}", "\\end{tabular}}", 1)
        open(f, "w", encoding="utf-8", newline="\n").write(t)

for c, r in res.items():
    print(c, {k: round(v, 3) for k, v in r.items()})
