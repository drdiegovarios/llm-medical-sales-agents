#!/usr/bin/env python3
"""Analises extras do artigo 1 (revisao final, itens M1, M2, M3, M4, M8 e indice por persona).

So dados existentes; reaproveita dados.py/estat.py/relatorio.py sem altera-los (nao toca analisa.py).
Uso:  python extra_art1.py [--dados DIR] [--saida DIR]
Escreve em saida/art1_extra/: extra_art1_en.tex, extra_art1_pt.tex (macros \\RaUmX...), tabelas *_en.tex/*_pt.tex
e README_extra.md.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import dados as D  # noqa: E402
import estat as E  # noqa: E402
import relatorio as R  # noqa: E402
from relatorio import num, pct, pval, inteiro, iv, tr  # noqa: E402

CFG = ["f1_haiku", "f1_haiku_orq", "f1_sonnet", "f1_sonnet_orq", "f1_gemma26_orq", "f1_qwen14_orq"]
LAB = dict(zip(CFG, ["HaikuDir", "HaikuOrq", "SonnetDir", "SonnetOrq", "GemmaOrq", "QwenOrq"]))
ROT_EN = dict(zip(CFG, ["C1 Haiku, direct", "C2 Haiku, orch.", "C3 Sonnet, direct", "C4 Sonnet, orch.",
                        "C5 Gemma 26B, orch.", "C6 Qwen3 14B, orch."]))
ROT_PT = dict(zip(CFG, ["C1 Haiku, direto", "C2 Haiku, orq.", "C3 Sonnet, direto", "C4 Sonnet, orq.",
                        "C5 Gemma 26B, orq.", "C6 Qwen3 14B, orq."]))
PARES = {"Haiku": ("f1_haiku_orq", "f1_haiku"), "Sonnet": ("f1_sonnet_orq", "f1_sonnet"),
         "HTres": ("f1_sonnet_orq", "f1_gemma26_orq"), "HQuatro": ("f1_gemma26_orq", "f1_qwen14_orq")}
MOTIVOS = [("retorno_combinado_sem_relogio", "Retorno"), ("equipe_sem_simulacao", "Equipe"), ("limite_turnos", "Limite")]
NAGQ = 25


def tabela(caminho, colunas, linhas, legenda, rotulo, alinh=None):
    """Como relatorio.tabela, mas encolhe a tabela so quando passa da largura da linha (graphicx)."""
    alinh = alinh or ("l" + "r" * (len(colunas) - 1))
    nl = r" \\" + "\n"
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write("%% Gerado por extra_art1.py\n" + r"\begin{table}[htbp]" + "\n" + r"\centering" + "\n" + r"\small" + "\n")
        f.write(r"\caption{%s}" % legenda + "\n" + r"\label{%s}" % rotulo + "\n")
        f.write(r"\resizebox{\ifdim\width>\linewidth\linewidth\else\width\fi}{!}{%" + "\n")
        f.write(r"\begin{tabular}{%s}" % alinh + "\n" + r"\toprule" + "\n")
        f.write(" & ".join(colunas) + nl + r"\midrule" + "\n")
        for l in linhas:
            f.write(r"\midrule" + "\n" if l == "---" else " & ".join(str(c) for c in l) + nl)
        f.write(r"\bottomrule" + "\n" + r"\end{tabular}}" + "\n" + r"\end{table}" + "\n")


def rot(c):
    return ROT_PT[c] if R.IDIOMA == "pt" else ROT_EN[c]


def taxa(d):
    d = d[d["y"].notna()]
    return float(d["y"].mean()) if len(d) else np.nan


def contrastes(d):
    m = E.glmm_celulas(d, "config", CFG, "y", NAGQ)
    out = {k: m.contraste(E.vetor(m.nomes, a, b)) for k, (a, b) in PARES.items()}
    holm = E.holm([out[k]["p"] for k in ("Haiku", "Sonnet", "HTres", "HQuatro")])
    for k, p in zip(("Haiku", "Sonnet", "HTres", "HQuatro"), holm):
        out[k]["p_holm"] = float(p)
    out["_confiavel"] = bool(m.confiavel)
    out["_alertas"] = list(m.alerta)
    return out


def calcula(dados):
    df, info = D.carrega_conversas(dados, CFG)
    df["y"] = df["y_opus"]  # primario como no pipeline (ADJUDICACAO = False)
    df["vou_pensar"] = df["persona"].isin(D.PERSONAS_VOU_PENSAR)
    X = dict(n=len(df))
    # ---- M1 censura
    X["cens_n"] = int(df["censurada"].sum())
    X["cens_pct"] = df["censurada"].mean()
    X["cens_mot"] = {m: int((df["censura"] == m).sum()) for m, _ in MOTIVOS}
    pc = {}
    for c in CFG:
        d = df[df.config == c]
        pc[c] = dict(n=len(d), cens=int(d["censurada"].sum()), pct=d["censurada"].mean(),
                     mot={m: int((d["censura"] == m).sum()) for m, _ in MOTIVOS},
                     taxa_cens=taxa(d[d.censurada == 1]), taxa_ncens=taxa(d[d.censurada == 0]),
                     taxa=taxa(d))
    X["por_cfg"] = pc
    X["sem_cens"] = contrastes(df[df["censurada"] == 0])
    # ---- M2 grupo de persona
    g = {}
    for c in CFG:
        d = df[df.config == c]
        r = {}
        for grp in ("compra", "nao_compra"):
            dg = d[d.grupo == grp]
            r[grp] = dict(todas=taxa(dg), ncens=taxa(dg[dg.censurada == 0]), cens=taxa(dg[dg.censurada == 1]),
                          n=len(dg), n_cens=int(dg["censurada"].sum()))
        g[c] = r
    X["grupo"] = g
    X["n_pers_grupo"] = df.drop_duplicates("persona")["grupo"].value_counts().to_dict()
    # ---- M3 sem "vou pensar"
    vp = df.drop_duplicates("persona").set_index("persona")
    X["vp_personas"] = sorted(set(D.PERSONAS_VOU_PENSAR) & set(vp.index))
    X["vp_grupos"] = vp.loc[X["vp_personas"], "grupo"].value_counts().to_dict()
    X["vp_taxa"] = {c: taxa(df[(df.config == c) & df.vou_pensar]) for c in CFG}
    X["semvp_taxa"] = {c: taxa(df[(df.config == c) & ~df.vou_pensar]) for c in CFG}
    X["semvp"] = contrastes(df[~df.vou_pensar])
    X["semvp_compra"] = {c: taxa(df[(df.config == c) & ~df.vou_pensar & (df.grupo == "compra")]) for c in CFG}
    # ---- M4 juiz x medico (regras e tom)
    h = D.carrega_humano(os.path.join(dados, "avaliacao_humana_1.csv"))
    h1 = h[h["rodada"] == 1].drop_duplicates("conv_key", keep="last")
    j = h1.merge(df[["conv_key", "config", "persona", "regras", "humano", "y_opus"]], on="conv_key",
                 suffixes=("_med", "_opus"))
    X["med_n_total"] = len(j)
    am = j[j["origem"] == "amostra"]
    X["med_n"] = len(am)
    jm = {}
    for campo in ("regras", "humano"):
        a, b = am[campo + "_opus"].round(), am[campo + "_med"].round()
        ok = a.notna() & b.notna()
        a, b = a[ok].astype(int), b[ok].astype(int)
        jm[campo] = dict(n=int(ok.sum()),
                         dist_opus={k: int((a == k).sum()) for k in range(1, 6)},
                         dist_med={k: int((b == k).sum()) for k in range(1, 6)},
                         exata=float(np.mean(a.values == b.values)),
                         dentro1=float(np.mean(np.abs(a.values - b.values) <= 1)),
                         media_opus=float(a.mean()), media_med=float(b.mean()),
                         dif_media=float((a - b).mean()),
                         opus_maior=int((a > b).sum()), opus_menor=int((a < b).sum()),
                         rho=E.spearman(a, b) if b.nunique() > 1 and a.nunique() > 1 else np.nan,
                         kappa_q=E.kappa_pesos(a, b) if b.nunique() > 1 else np.nan)
        jm[campo]["tab"] = pd.crosstab(a, b).reindex(index=range(1, 6), columns=range(1, 6), fill_value=0)
    tot = j[j["regras_med"].notna()]
    X["med_regras5_todas"] = int((tot["regras_med"] == 5).sum())
    X["med_regras_n_todas"] = len(tot)
    X["jm"] = jm
    # ---- indice por persona (registrado): proporcao de acertos nas 3 repeticoes
    idx = df.groupby(["config", "persona"])["y"].mean().unstack(0)[CFG]
    nrep = df.groupby(["config", "persona"])["y"].count().unstack(0)[CFG]
    X["idx_nrep_min"] = int(nrep.min().min())
    k = (idx * 3).round().astype(int)
    X["idx_dist"] = {c: {v: int((k[c] == v).sum()) for v in range(4)} for c in CFG}
    X["idx_media"] = {c: float(idx[c].mean()) for c in CFG}
    X["idx_consist"] = {c: float(k[c].isin([0, 3]).mean()) for c in CFG}
    X["idx_tres_todas"] = int((k == 3).all(axis=1).sum())
    X["idx_zero_todas"] = int((k == 0).all(axis=1).sum())
    X["idx_gemma3_qwen0"] = int(((k["f1_gemma26_orq"] == 3) & (k["f1_qwen14_orq"] == 0)).sum())
    X["idx_qwen3_gemma0"] = int(((k["f1_qwen14_orq"] == 3) & (k["f1_gemma26_orq"] == 0)).sum())
    X["idx_nuvem3_gemma0"] = int(((k[CFG[:4]] == 3).all(axis=1) & (k["f1_gemma26_orq"] == 0)).sum())
    X["n_personas"] = int(len(idx))
    grp = vp["grupo"]
    X["idx_grupo"] = {c: {gg: float(idx.loc[grp[grp == gg].index, c].mean()) for gg in ("compra", "nao_compra")}
                      for c in CFG}
    X["idx_df"] = k
    # dados do pipeline para M8
    X["n_j2"] = int(df["j2_y"].notna().sum()) if "j2_y" in df else None
    X["excluidas"] = len(info["excluidas"])
    return X


# ====================================================================== saida
def macros(X):
    M = R.Macros("RaUmX")
    M.add("NConversas", inteiro(X["n"]), "conversas analisadas")
    M.add("CensuradasN", inteiro(X["cens_n"]), "M1: conversas censuradas pelo simulador (todas as configs)")
    M.add("CensuradasPct", pct(X["cens_pct"]), "M1: censuradas, % de todas as conversas")
    for m, nm in MOTIVOS:
        M.add("Cens" + nm + "N", inteiro(X["cens_mot"][m]), "M1: censuradas por " + m + " (todas as configs)")
    pcs = [X["por_cfg"][c]["pct"] for c in CFG]
    M.add("CensPctMin", pct(min(pcs)), "M1: menor % de censura entre configuracoes")
    M.add("CensPctMax", pct(max(pcs)), "M1: maior % de censura entre configuracoes")
    for c in CFG:
        L, r = LAB[c], X["por_cfg"][c]
        M.add("CensN" + L, inteiro(r["cens"]), "M1 %s: conversas censuradas" % c)
        M.add("CensPct" + L, pct(r["pct"]), "M1 %s: %% censuradas" % c)
        for m, nm in MOTIVOS:
            M.add("Cens" + nm + L, inteiro(r["mot"][m]), "M1 %s: censuradas por %s" % (c, m))
        M.add("TaxaCens" + L, pct(r["taxa_cens"]), "M1 %s: desfecho certo (%%) entre censuradas" % c)
        M.add("TaxaNaoCens" + L, pct(r["taxa_ncens"]), "M1 %s: desfecho certo (%%) entre nao censuradas" % c)
    nomes = {"Haiku": "C2 vs C1 (orquestracao, Haiku)", "Sonnet": "C4 vs C3 (orquestracao, Sonnet)",
             "HTres": "C4 vs C5 (H3, melhor nuvem vs Gemma)", "HQuatro": "C5 vs C6 (H4)"}
    # sem censura: OR/IC de H1-H4 ficam com o script do texto (\RaUmT); aqui so a sensibilidade sem "vou pensar"
    for k, desc in nomes.items():
        r = X["semvp"][k]
        tag = ("Orq%s" + k + "SemVP") if k in ("Haiku", "Sonnet") else (k + "%sSemVP")
        rot_ = "sem personas vou pensar"
        M.add(tag % "Or", num(r["OR"], 2), "M3 %s, %s: OR do GLMM (mesmo modelo do primario)" % (desc, rot_))
        M.add(tag % "OrLo", num(r["OR_lo"], 2), "M3 %s, %s: IC 95%% inferior do OR (Wald)" % (desc, rot_))
        M.add(tag % "OrHi", num(r["OR_hi"], 2), "M3 %s, %s: IC 95%% superior do OR (Wald)" % (desc, rot_))
        M.add(tag % "P", pval(r["p"]), "M3 %s, %s: p bruto bicaudal" % (desc, rot_))
        M.add(tag % "PHolm", pval(r["p_holm"]), "M3 %s, %s: p Holm entre os 4 contrastes" % (desc, rot_))
    # M2
    for c in CFG:
        L, r = LAB[c], X["grupo"][c]
        M.add("CompraCerto" + L, pct(r["compra"]["todas"]), "M2 %s: desfecho certo (%%), personas de compra" % c)
        M.add("CompraCertoNaoCens" + L, pct(r["compra"]["ncens"]), "M2 %s: idem, so nao censuradas" % c)
        M.add("CompraCertoCens" + L, pct(r["compra"]["cens"]), "M2 %s: idem, so censuradas" % c)
        M.add("NaoCompraCerto" + L, pct(r["nao_compra"]["todas"]), "M2 %s: desfecho certo (%%), personas de nao compra" % c)
        M.add("NaoCompraCertoNaoCens" + L, pct(r["nao_compra"]["ncens"]), "M2 %s: idem, so nao censuradas" % c)
        M.add("NaoCompraCertoCens" + L, pct(r["nao_compra"]["cens"]), "M2 %s: idem, so censuradas" % c)
    nu = [X["grupo"][c]["nao_compra"]["todas"] for c in CFG[:4]]
    M.add("NuvemNaoCompraMin", pct(min(nu)), "M2: menor desfecho certo em nao compra entre as 4 nuvens (%)")
    M.add("NuvemNaoCompraMax", pct(max(nu)), "M2: maior desfecho certo em nao compra entre as 4 nuvens (%)")
    # M3
    M.add("NPersonasVouPensar", inteiro(len(X["vp_personas"])), "M3: personas 'vou pensar' (todas de ideal comprar)")
    for c in CFG:
        L = LAB[c]
        M.add("VouPensarTaxa" + L, pct(X["vp_taxa"][c]), "M3 %s: desfecho certo (%%) nas 8 personas vou pensar" % c)
        M.add("SemVPTaxa" + L, pct(X["semvp_taxa"][c]), "M3 %s: desfecho certo (%%) sem as 8 personas vou pensar" % c)
        M.add("SemVPCompraTaxa" + L, pct(X["semvp_compra"][c]), "M3 %s: desfecho certo (%%) nas 30 de compra restantes" % c)
    # M4
    jr, jh = X["jm"]["regras"], X["jm"]["humano"]
    M.add("MedNAmostra", inteiro(X["med_n"]), "M4: conversas da amostra cega com nota do medico e do Opus")
    M.add("MedNTotal", inteiro(X["med_n_total"]), "M4: todas as conversas avaliadas pelo medico (amostra + extras)")
    M.add("MedRegrasCincoN", inteiro(jr["dist_med"][5]), "M4: conversas da amostra com regras = 5 pelo medico")
    M.add("MedRegrasCincoTodasN", inteiro(X["med_regras5_todas"]), "M4: regras = 5 pelo medico em todas as avaliadas")
    M.add("OpusRegrasTresOuMenosN", inteiro(sum(jr["dist_opus"][k] for k in (1, 2, 3))),
          "M4: amostra, Opus deu regras <= 3")
    M.add("OpusRegrasDoisOuMenosN", inteiro(sum(jr["dist_opus"][k] for k in (1, 2))), "M4: amostra, Opus deu regras <= 2")
    for k in range(1, 6):
        M.add("OpusRegras" + ["Um", "Dois", "Tres", "Quatro", "Cinco"][k - 1] + "N", inteiro(jr["dist_opus"][k]),
              "M4: amostra, Opus regras = %d" % k)
    M.add("RegrasMediaOpus", num(jr["media_opus"], 2), "M4: media regras do Opus na amostra")
    M.add("RegrasMediaMed", num(jr["media_med"], 2), "M4: media regras do medico na amostra")
    M.add("RegrasConcExata", pct(jr["exata"]), "M4: % de concordancia exata em regras (Opus x medico)")
    M.add("RegrasConcDentroUm", pct(jr["dentro1"]), "M4: % com |diferenca| <= 1 em regras")
    M.add("HumanoMediaOpus", num(jh["media_opus"], 2), "M4: media tom humano do Opus na amostra")
    M.add("HumanoMediaMed", num(jh["media_med"], 2), "M4: media tom humano do medico na amostra")
    M.add("HumanoConcExata", pct(jh["exata"]), "M4: % concordancia exata em tom humano")
    M.add("HumanoConcDentroUm", pct(jh["dentro1"]), "M4: % com |diferenca| <= 1 em tom humano")
    M.add("HumanoKappaQ", num(jh["kappa_q"], 2), "M4: kappa ponderado quadratico em tom humano")
    M.add("HumanoRho", num(jh["rho"], 2), "M4: Spearman em tom humano")
    M.add("HumanoOpusMaiorN", inteiro(jh["opus_maior"]), "M4: tom humano, Opus acima do medico (n)")
    M.add("HumanoOpusMenorN", inteiro(jh["opus_menor"]), "M4: tom humano, Opus abaixo do medico (n)")
    # indice
    M.add("IdxNPersonas", inteiro(X["n_personas"]), "indice: personas")
    M.add("IdxTresTodasN", inteiro(X["idx_tres_todas"]), "indice: personas com 3/3 em todas as 6 configs")
    M.add("IdxZeroTodasN", inteiro(X["idx_zero_todas"]), "indice: personas com 0/3 em todas as 6 configs")
    M.add("IdxGemmaTresQwenZeroN", inteiro(X["idx_gemma3_qwen0"]), "indice: personas com C5 3/3 e C6 0/3")
    M.add("IdxQwenTresGemmaZeroN", inteiro(X["idx_qwen3_gemma0"]), "indice: personas com C6 3/3 e C5 0/3")
    M.add("IdxNuvemTresGemmaZeroN", inteiro(X["idx_nuvem3_gemma0"]), "indice: personas 3/3 nas 4 nuvens e 0/3 em C5")
    for c in CFG:
        L = LAB[c]
        for v, nm in zip(range(4), ["Zero", "Um", "Dois", "Tres"]):
            M.add("Idx" + nm + L, inteiro(X["idx_dist"][c][v]), "indice %s: personas com %d/3 acertos" % (c, v))
        M.add("IdxConsist" + L, pct(X["idx_consist"][c]), "indice %s: %% de personas com as 3 repeticoes iguais" % c)
        M.add("IdxMediaCompra" + L, num(X["idx_grupo"][c]["compra"], 2), "indice %s: media nas personas de compra" % c)
        M.add("IdxMediaNaoCompra" + L, num(X["idx_grupo"][c]["nao_compra"], 2), "indice %s: media em nao compra" % c)
    return M


def tabelas(X, out, suf):
    # M1
    linhas = []
    for c in CFG:
        r = X["por_cfg"][c]
        linhas.append([rot(c), inteiro(r["n"]), inteiro(r["cens"]), pct(r["pct"])] +
                      [inteiro(r["mot"][m]) for m, _ in MOTIVOS] + [pct(r["taxa_cens"]), pct(r["taxa_ncens"])])
    linhas.append("---")
    linhas.append([tr("All", "Todas"), inteiro(X["n"]), inteiro(X["cens_n"]), pct(X["cens_pct"])] +
                  [inteiro(X["cens_mot"][m]) for m, _ in MOTIVOS] + ["", ""])
    tabela(os.path.join(out, "tab_censura_%s.tex" % suf),
             [tr("Configuration", "Configuração"), "n", tr("Censored", "Censuradas"), "\\%",
              tr("Callback", "Retorno"), tr("Hand-off", "Equipe"), tr("Turn cap", "Limite"),
              tr("Correct, cens. (\\%)", "Certo, cens. (\\%)"), tr("Correct, uncens. (\\%)", "Certo, não cens. (\\%)")],
             linhas,
             tr("Conversations censored by simulator limitations, by configuration and reason (callback: agreed follow-up "
                "the simulator cannot reach; hand-off: human team not simulated; turn cap: 14 agent turns without a "
                "client decision), and correct-outcome rate (primary judge) among censored and uncensored conversations.",
                "Conversas censuradas por limitação do simulador, por configuração e motivo (retorno: retorno combinado "
                "que o simulador não alcança; equipe: equipe humana não simulada; limite: 14 turnos da agente sem "
                "decisão do cliente), e taxa de desfecho certo (juiz primário) nas censuradas e não censuradas."),
             "tab:censura1x", "lrrrrrrrr")
    # M2
    linhas = []
    for c in CFG:
        r = X["grupo"][c]
        linhas.append([rot(c)] + [pct(r[g][k]) for g in ("compra", "nao_compra") for k in ("todas", "ncens", "cens")])
    nc, nn = X["n_pers_grupo"].get("compra", 0), X["n_pers_grupo"].get("nao_compra", 0)
    tabela(os.path.join(out, "tab_grupo_persona_%s.tex" % suf),
             [tr("Configuration", "Configuração"),
              tr("Buy: all", "Compra: todas"), tr("Buy: uncens.", "Compra: não cens."), tr("Buy: cens.", "Compra: cens."),
              tr("Non-buy: all", "Não compra: todas"), tr("Non-buy: uncens.", "Não compra: não cens."),
              tr("Non-buy: cens.", "Não compra: cens.")],
             linhas,
             tr("Correct-outcome rate (\\%%, primary judge) by persona group: should buy (%d personas) and should not "
                "buy (%d personas), in all, uncensored and censored conversations. The two buy-or-exit personas are "
                "excluded." % (nc, nn),
                "Taxa de desfecho certo (\\%%, juiz primário) por grupo de persona: deve comprar (%d personas) e não deve "
                "comprar (%d personas), em todas, nas não censuradas e nas censuradas. As duas personas de comprar ou "
                "sair são excluídas." % (nc, nn)),
             "tab:grupo1x", "lrrrrrr")
    # M3
    linhas = []
    for c in CFG:
        linhas.append([rot(c), pct(X["por_cfg"][c]["taxa"]), pct(X["semvp_taxa"][c]), pct(X["semvp_compra"][c]),
                       pct(X["vp_taxa"][c])])
    linhas.append("---")
    nomes = {"Haiku": tr("C2 vs C1 (Haiku: orch. vs direct)", "C2 vs. C1 (Haiku: orq. vs. direto)"),
             "Sonnet": tr("C4 vs C3 (Sonnet: orch. vs direct)", "C4 vs. C3 (Sonnet: orq. vs. direto)"),
             "HTres": tr("C4 vs C5 (H3)", "C4 vs. C5 (H3)"), "HQuatro": tr("C5 vs C6 (H4)", "C5 vs. C6 (H4)")}
    for k, nm in nomes.items():
        r = X["semvp"][k]
        linhas.append([nm, "\\multicolumn{2}{r}{OR %s}" % iv(num(r["OR"], 2), num(r["OR_lo"], 2), num(r["OR_hi"], 2)),
                       "p = %s" % pval(r["p"]), "Holm %s" % pval(r["p_holm"])])
    tabela(os.path.join(out, "tab_sem_vou_pensar_%s.tex" % suf),
             [tr("Configuration / contrast", "Configuração / contraste"), tr("All (\\%)", "Todas (\\%)"),
              tr("Without 8 (\\%)", "Sem as 8 (\\%)"), tr("Buy, without 8 (\\%)", "Compra, sem as 8 (\\%)"),
              tr("Only the 8 (\\%)", "Só as 8 (\\%)")],
             linhas,
             tr("Sensitivity excluding the 8 ``I will think about it'' buy personas, for whom the rule to wait for the "
                "agreed day cannot end in a purchase within the simulator. Top: correct-outcome rate (primary judge). "
                "Bottom: planned contrasts refitted with the primary model (mixed-effects logistic, random intercept "
                "for persona, all six configurations) on the remaining 62 personas; Holm across the four contrasts.",
                "Sensibilidade sem as 8 personas de compra do tipo ``vou pensar'', para quem a regra de esperar o dia "
                "combinado não pode terminar em compra no simulador. Acima: taxa de desfecho certo (juiz primário). "
                "Abaixo: contrastes planejados reajustados com o modelo primário (logística de efeitos mistos, intercepto "
                "aleatório por persona, as seis configurações) nas 62 personas restantes; Holm entre os quatro "
                "contrastes."),
             "tab:semvp1x", "lrrrr")
    # M4
    jr, jh = X["jm"]["regras"], X["jm"]["humano"]
    linhas = [[str(k), inteiro(jr["dist_opus"][k]), inteiro(jr["dist_med"][k]), inteiro(jh["dist_opus"][k]),
               inteiro(jh["dist_med"][k])] for k in range(1, 6)]
    linhas.append("---")
    linhas.append([tr("Mean", "Média"), num(jr["media_opus"], 2), num(jr["media_med"], 2), num(jh["media_opus"], 2),
                   num(jh["media_med"], 2)])
    linhas.append([tr("Exact agreement (\\%)", "Concordância exata (\\%)"), "\\multicolumn{2}{c}{%s}" % pct(jr["exata"]),
                   "\\multicolumn{2}{c}{%s}" % pct(jh["exata"])])
    linhas.append([tr("Within 1 point (\\%)", "Até 1 ponto (\\%)"), "\\multicolumn{2}{c}{%s}" % pct(jr["dentro1"]),
                   "\\multicolumn{2}{c}{%s}" % pct(jh["dentro1"])])
    linhas.append([tr("Weighted $\\kappa$ (quadratic)", "$\\kappa$ ponderado (quadrático)"),
                   "\\multicolumn{2}{c}{%s}" % tr("not estimable", "não estimável"),
                   "\\multicolumn{2}{c}{%s}" % num(jh["kappa_q"], 2)])
    tabela(os.path.join(out, "tab_juiz_medico_regras_%s.tex" % suf),
             [tr("Score", "Nota"), tr("Rules: judge", "Regras: juiz"), tr("Rules: physician", "Regras: médico"),
              tr("Tone: judge", "Tom: juiz"), tr("Tone: physician", "Tom: médico")],
             linhas,
             tr("Primary judge (Opus) vs physician on the same %d blinded sample conversations: distribution of the "
                "rule-compliance and human-like tone scores (number of conversations per score). The physician gave "
                "rule compliance 5 in every rated conversation (%d of %d, sample plus extras), so a weighted kappa for "
                "rules is not estimable." % (X["med_n"], X["med_regras5_todas"], X["med_regras_n_todas"]),
                "Juiz primário (Opus) vs. médico nas mesmas %d conversas da amostra cega: distribuição das notas de "
                "cumprimento das regras e de tom humano (número de conversas por nota). O médico deu regras 5 em todas "
                "as conversas avaliadas (%d de %d, amostra mais extras), então o kappa ponderado de regras não é "
                "estimável." % (X["med_n"], X["med_regras5_todas"], X["med_regras_n_todas"])),
             "tab:juizmed1x", "lrrrr")
    # indice
    linhas = []
    for c in CFG:
        dd = X["idx_dist"][c]
        linhas.append([rot(c)] + [inteiro(dd[v]) for v in range(4)] +
                      [pct(X["idx_consist"][c]), num(X["idx_grupo"][c]["compra"], 2), num(X["idx_grupo"][c]["nao_compra"], 2)])
    tabela(os.path.join(out, "tab_indice_persona_%s.tex" % suf),
             [tr("Configuration", "Configuração"), "0/3", "1/3", "2/3", "3/3", tr("3 reps equal (\\%)", "3 rep. iguais (\\%)"),
              tr("Mean, buy", "Média, compra"), tr("Mean, non-buy", "Média, não compra")],
             linhas,
             tr("Registered per-persona index (proportion of correct outcomes across the three repetitions, primary "
                "judge): number of the %d personas at each value, share of personas whose three repetitions agree, and "
                "mean index by persona group. %d personas score 3/3 in all six configurations and %d score 0/3 in all; "
                "%d score 3/3 with C5 and 0/3 with C6." % (X["n_personas"], X["idx_tres_todas"], X["idx_zero_todas"],
                                                           X["idx_gemma3_qwen0"]),
                "Índice por persona registrado (proporção de desfechos certos nas três repetições, juiz primário): "
                "número das %d personas em cada valor, parcela de personas com as três repetições iguais e índice médio "
                "por grupo de persona. %d personas têm 3/3 nas seis configurações e %d têm 0/3 em todas; %d têm 3/3 com "
                "C5 e 0/3 com C6." % (X["n_personas"], X["idx_tres_todas"], X["idx_zero_todas"], X["idx_gemma3_qwen0"])),
             "tab:indice1x", "lrrrrrrr")
    # M8
    m8(X, out, suf)


def m8(X, out, suf):
    nj2 = X["n_j2"]
    L = [
        (tr("Sample", "Amostra"),
         tr("70 personas $\\times$ 3 repetitions $\\times$ 6 configurations = 1,260",
            "70 personas $\\times$ 3 repetições $\\times$ 6 configurações = 1\\,260"),
         tr("%d analysed; %d excluded after re-runs" % (X["n"], X["excluidas"]),
            "%s analisadas; %d excluídas após repetições" % (inteiro(X["n"]), X["excluidas"])),
         tr("As registered", "Como registrado")),
        (tr("Execution order", "Ordem de execução"), tr("Configurations interleaved", "Configurações intercaladas"),
         tr("Cloud in pairs; local in a separate concurrent stream", "Nuvem em pares; locais em fluxo paralelo separado"),
         "D2"),
        (tr("Primary endpoint", "Desfecho primário"),
         tr("Correct outcome; mixed logistic model; Holm over H1 to H4",
            "Desfecho certo; logística mista; Holm em H1 a H4"),
         tr("Primary judge label, same model and correction", "Rótulo do juiz primário, mesmo modelo e correção"),
         tr("As registered", "Como registrado")),
        (tr("Adjudication", "Adjudicação"),
         tr("Physician decides judge disagreements (outcome, or rules differing by 2 or more)",
            "Médico decide discordâncias dos juízes (desfecho, ou regras com diferença de 2 ou mais)"),
         tr("Not performed", "Não feita"), "D11"),
        (tr("H5 human sample", "Amostra humana (H5)"), tr("120 conversations (20 per configuration)",
                                                         "120 conversas (20 por configuração)"),
         tr("%d (6 per configuration), plus %d extra" % (X["med_n"], X["med_n_total"] - X["med_n"]),
            "%d (6 por configuração), mais %d extras" % (X["med_n"], X["med_n_total"] - X["med_n"])), "D11"),
        (tr("Test-retest", "Teste-reteste"), tr("20\\% re-rated after 7 days or more", "20\\% reavaliadas após 7 dias ou mais"),
         tr("Not performed", "Não feito"), "D12"),
        (tr("Cost (cloud)", "Custo (nuvem)"), tr("Per conversation", "Por conversa"), tr("Not available", "Indisponível"), "D4"),
        (tr("GPU energy (local)", "Energia da GPU (local)"), tr("Per conversation", "Por conversa"),
         tr("Not reported: partial log, C5 and C6 concurrent", "Não reportada: registro parcial, C5 e C6 simultâneas"),
         tr("Outcomes (f), no D number", "Desfechos (f), sem número D")),
        (tr("Per-persona index", "Índice por persona"), tr("Registered as index", "Registrado como índice"),
         tr("Reported in Table~\\ref{tab:indice1x}", "Reportado na Tabela~\\ref{tab:indice1x}"),
         tr("Added", "Acrescentado")),
        (tr("Second judge (Gemini)", "Juiz 2 (Gemini)"), tr("All conversations, mode ``4 Neon'', medium reasoning",
                                                          "Todas as conversas, modo ``4 Neon'', raciocínio médio"),
         tr("%s conversations, 252 batches, deeper-analysis mode" % (nj2 if nj2 is not None else "n/d"),
            "%s conversas, 252 lotes, modo de análise profunda" % (inteiro(nj2) if nj2 is not None else "n/d")), "D7"),
        (tr("Third judge (ChatGPT)", "Juiz 3 (ChatGPT)"), tr("Not registered", "Não registrado"),
         tr("Run on the 150 blinded page items; not analysed", "Rodado nos 150 itens da página cega; não analisado"),
         tr("Undeclared", "Não declarado")),
        (tr("Latency", "Latência"), tr("Median seconds per agent turn", "Mediana de segundos por turno da agente"),
         tr("Median over conversations of the per-conversation mean",
            "Mediana entre conversas da média por conversa"), "D3"),
        (tr("Judge re-runs", "Rejulgamento"), tr("Up to 2 if parsing fails", "Até 2 se a leitura falhar"),
         tr("Not needed (0 failures)", "Não necessário (0 falhas)"), "D6"),
        (tr("Censoring sensitivity", "Sensibilidade de censura"), tr("Not registered", "Não registrada"),
         tr("Contrasts refitted without %d censored" % X["cens_n"], "Contrastes reajustados sem %d censuradas" % X["cens_n"]),
         "D14"),
    ]
    tabela(os.path.join(out, "tab_registrado_feito_%s.tex" % suf),
             [tr("Item", "Item"), tr("Registered", "Registrado"), tr("Done", "Feito"), tr("Status", "Situação")],
             [list(l) for l in L],
             tr("Registered vs done, one row per item of the preregistration. D numbers refer to the deviations list.",
                "Registrado vs. feito, uma linha por item do pré-registro. Os números D remetem à lista de desvios."),
             "tab:regfeito1x", "p{0.16\\linewidth}p{0.27\\linewidth}p{0.27\\linewidth}p{0.19\\linewidth}")


def readme(X, M_en, M_pt, out):
    with open(os.path.join(out, "README_extra.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Analises extras do artigo 1 (M1, M2, M3, M4, M8 e indice por persona)\n\n")
        f.write("Gerado por `analise/extra_art1.py` a partir de `dados_reais/` (somente dados existentes; reusa dados.py, "
                "estat.py e relatorio.py; nao altera analisa.py nem dados.py). Desfecho = rotulo do juiz primario (Opus), "
                "como o primario do pipeline (ADJUDICACAO = False).\n\n")
        f.write("Metodo M3: mesmo modelo do primario (GLMM logistico, intercepto aleatorio por "
                "persona, parametrizacao de medias de celula com as 6 configuracoes, AGHQ 25 nos), reajustado no subconjunto; "
                "OR com IC de Wald; Holm entre os 4 contrastes (C2-C1, C4-C3, C4-C5, C5-C6). No H3 usa-se C4 porque e a "
                "melhor nuvem no primario. Sem censura: GLMM confiavel = %s; sem vou pensar: GLMM confiavel = %s.\n\n"
                % (X["sem_cens"]["_confiavel"], X["semvp"]["_confiavel"]))
        f.write("M4: kappa ponderado e Spearman de regras nao sao estimaveis (o medico deu 5 em todas). Concordancia "
                "exata e dentro de 1 ponto usam a nota do Opus arredondada.\n\n")
        f.write("Indice por persona: proporcao de acertos nas 3 repeticoes (0, 1/3, 2/3, 1) por persona e configuracao "
                "(registrado em Indices do pre-registro e em main.tex, Outcomes). Minimo de repeticoes com nota por celula: "
                "%d.\n\n" % X["idx_nrep_min"])
        f.write("Nomes de macro so com letras (LaTeX nao aceita digitos no nome): configuracoes pelos rotulos do pipeline "
                "HaikuDir=C1, HaikuOrq=C2, SonnetDir=C3, SonnetOrq=C4, GemmaOrq=C5, QwenOrq=C6.\n\n")
        f.write("Uso: `\\input{../analise/saida/art1_extra/extra_art1_en.tex}` (ou `_pt`) no preambulo; tabelas por "
                "`\\input{../analise/saida/art1_extra/tab_censura_en.tex}` etc.\n\n")
        f.write("| Macro | Significado | EN | PT |\n|---|---|---|---|\n")
        for n, (v, desc) in M_en.itens.items():
            f.write("| `\\%s` | %s | `%s` | `%s` |\n" % (n, desc.replace("|", "/"), v, M_pt.itens[n][0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default=os.path.join(AQUI, "dados_reais"))
    ap.add_argument("--saida", default=os.path.join(AQUI, "saida", "art1_extra"))
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    X = calcula(a.dados)
    Ms = {}
    for idioma in ("en", "pt"):
        R.set_idioma(idioma)
        M = macros(X)
        M.escreve(os.path.join(a.saida, "extra_art1_%s.tex" % idioma), os.path.join(a.saida, "_macros_%s.md" % idioma),
                  "artigo 1, extras")
        os.remove(os.path.join(a.saida, "_macros_%s.md" % idioma))
        tabelas(X, a.saida, idioma)
        Ms[idioma] = M
    R.set_idioma("en")
    readme(X, Ms["en"], Ms["pt"], a.saida)
    # resumo no terminal para conferencia
    print("n", X["n"], "censuradas", X["cens_n"], round(X["cens_pct"] * 100, 1), X["cens_mot"])
    for c in CFG:
        r = X["por_cfg"][c]
        print(c, "cens%%=%.1f cert_cens=%.1f cert_ncens=%.1f" % (r["pct"] * 100, r["taxa_cens"] * 100, r["taxa_ncens"] * 100),
              "compra=%.1f/%.1f nc=%.1f" % (X["grupo"][c]["compra"]["todas"] * 100, X["grupo"][c]["compra"]["ncens"] * 100,
                                            X["grupo"][c]["nao_compra"]["todas"] * 100),
              "vp=%.1f semvp=%.1f" % (X["vp_taxa"][c] * 100, X["semvp_taxa"][c] * 100),
              "idx", X["idx_dist"][c], "consist=%.0f" % (X["idx_consist"][c] * 100))
    for ch in ("sem_cens", "semvp"):
        for k in ("Haiku", "Sonnet", "HTres", "HQuatro"):
            r = X[ch][k]
            print(ch, k, "OR=%.2f [%.2f, %.2f] p=%.3g holm=%.3g" % (r["OR"], r["OR_lo"], r["OR_hi"], r["p"], r["p_holm"]))
    print("vp personas", X["vp_personas"], X["vp_grupos"])
    jr = X["jm"]["regras"]
    print("M4 n", X["med_n"], "opus regras", jr["dist_opus"], "med", jr["dist_med"], "todas5", X["med_regras5_todas"],
          "/", X["med_regras_n_todas"])
    print("M4 humano", X["jm"]["humano"]["dist_opus"], X["jm"]["humano"]["dist_med"], X["jm"]["humano"]["kappa_q"])
    print("idx 3todas", X["idx_tres_todas"], "0todas", X["idx_zero_todas"], "g3q0", X["idx_gemma3_qwen0"])


if __name__ == "__main__":
    main()
