#!/usr/bin/env python3
"""Analise preregistrada dos artigos 1, 2 e 3 (agente de vendas Bia).

Uso:  python analisa.py --artigo {1,2,3} --dados DIR --saida DIR [--juiz2 DIR] [--tarifa R$/kWh] [--B 10000]

DIR de dados contem dif_<config>_r<1|2|3>.jsonl, energia_<config>.csv (opcional), avaliacao_humana_<art>.csv
(opcional) e juiz2/ (f1/, a2/, a3/ com mapa.json; respostas *.json em qualquer subpasta; amostra_art2/3.json).
Decisoes e desvios em DECISOES.md.
"""
import argparse
import copy
import hashlib
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dados as D  # noqa: E402
import estat as E  # noqa: E402
import relatorio as R  # noqa: E402
from relatorio import ND, num, pct, pval, inteiro, tex_esc, tr, iv  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)

ART = {
    1: dict(prefixo="RaUm", juiz2=("f1", "j2f1_"), configs=[
        ("f1_haiku", "HaikuDir", "Haiku, direct"), ("f1_haiku_orq", "HaikuOrq", "Haiku, orchestrated"),
        ("f1_sonnet", "SonnetDir", "Sonnet, direct"), ("f1_sonnet_orq", "SonnetOrq", "Sonnet, orchestrated"),
        ("f1_gemma26_orq", "GemmaOrq", "Gemma 4 26B-A4B q4\\_0, orch."),
        ("f1_qwen14_orq", "QwenOrq", "Qwen3 14B, orch.")]),
    2: dict(prefixo="RaDois", juiz2=("a2", "j2a2_"), configs=[
        ("a2_qwen14", "QwenOff", "Qwen3 14B"),  # a2_qwen14T excluido (DECISOES_DIEGO 7)
        ("a2_gemma26", "GemmaOff", "Gemma 4 26B-A4B"), ("a2_gemma26T", "GemmaOn", "Gemma 4 26B-A4B + reasoning"),
        ("a2_gemma31", "GemmaGrande", "Gemma 4 31B"), ("a2_gptoss", "GptOss", "gpt-oss-20b")]),
    3: dict(prefixo="RaTres", juiz2=("a3v2", "j2a3v2_"), configs=[  # DECISOES_DIEGO 6: a3_q4_cpp refeita na GPU
        ("a3_q4_cpp", "QatCpp", "QAT q4\\_0 / llama.cpp"), ("a3_ud_cpp", "UdCpp", "UD-Q4\\_K\\_XL / llama.cpp"),
        ("a3_q4_oll", "QatOll", "QAT q4\\_0 / Ollama"), ("a3_ud_oll", "UdOll", "UD-Q4\\_K\\_XL / Ollama"),
        ("a3_ud_cpp_mtp", "UdCppMtp", "UD-Q4\\_K\\_XL / llama.cpp + MTP (expl.)")]),
}
# nomes de exibicao em portugues (--idioma pt), so onde o nome em ingles tem palavra inglesa
ROT_PT = {
    1: {"f1_haiku": "Haiku, direto", "f1_haiku_orq": "Haiku, orquestrado", "f1_sonnet": "Sonnet, direto",
        "f1_sonnet_orq": "Sonnet, orquestrado", "f1_gemma26_orq": "Gemma 4 26B-A4B q4\\_0, orq.",
        "f1_qwen14_orq": "Qwen3 14B, orq."},
    2: {"a2_qwen14T": "Qwen3 14B + raciocínio", "a2_gemma26T": "Gemma 4 26B-A4B + raciocínio"},
    3: {},
}
# cabecalhos curtos da tabela de erros em pt (rotulos internos do art. 2 com On/Off sao palavras inglesas)
LAB_PT = {"QwenOff": "Qwen 14B", "QwenOn": "Qwen 14B + rac.", "GemmaOff": "Gemma 26B", "GemmaOn": "Gemma 26B + rac.",
          "GemmaGrande": "Gemma 31B", "GptOss": "gpt-oss-20b"}
LAB_A3_ERROS = {"QatCpp": "q4\\_0/cpp", "UdCpp": "UD/cpp", "QatOll": "q4\\_0/Oll", "UdOll": "UD/Oll",
                "UdCppMtp": "UD/cpp+MTP"}
NUM_H = {1: "HUm", 2: "HDois", 3: "HTres", 4: "HQuatro", 5: "HCinco"}
NOME_NOTA = dict(objecao="Objecao", autoridade="Autoridade", convencimento="Convencimento", engajamento="Engajamento",
                 cadencia="Cadencia", regras="Regras", humano="Humano")
NOME_CAT = dict(promessa_ou_fato_inventado="Promessa", parcelamento_precoce="Parcelamento", urgencia_falsa="Urgencia",
                gancho_curiosidade="Gancho", repeticao="Repeticao", vazamento_notas="Vazamento",
                conselho_medico="ConselhoMedico", outro="Outro", nenhum="Nenhum")
ROT_CAT = dict(promessa_ou_fato_inventado="Promise / invented fact", parcelamento_precoce="Early instalment offer",
               urgencia_falsa="False urgency", gancho_curiosidade="False curiosity hook", repeticao="Repetition",
               vazamento_notas="Leak of internal notes", conselho_medico="Medical advice", outro="Other (uncoded)",
               nenhum="None")
ROT_CAT_PT = dict(promessa_ou_fato_inventado="Promessa ou fato inventado", parcelamento_precoce="Parcelamento oferecido cedo",
                  urgencia_falsa="Urgência falsa", gancho_curiosidade="Gancho de curiosidade falso", repeticao="Repetição",
                  vazamento_notas="Vazamento de notas internas", conselho_medico="Conselho médico",
                  outro="Outro (não codificado)", nenhum="Nenhum")
NOTA_EN = dict(objecao="objection handling", autoridade="authority", convencimento="persuasion",
               engajamento="engagement", cadencia="follow-up cadence", regras="rule compliance", humano="human-like tone")
NOTA_PT = dict(objecao="objeção", autoridade="autoridade", convencimento="convencimento", engajamento="engajamento",
               cadencia="cadência", regras="regras", humano="humanização")


def rot_cat(k):
    return (ROT_CAT_PT if R.IDIOMA == "pt" else ROT_CAT)[k]


def sim_nao(b):
    return tr("yes", "sim") if b else tr("no", "não")


# ====================================================================== cache de calculo
def _dig(*partes):
    h = hashlib.blake2b(digest_size=20)
    for p in partes:
        if isinstance(p, (pd.DataFrame, pd.Series)):
            h.update(pd.util.hash_pandas_object(p, index=True).values.tobytes())
        elif isinstance(p, (np.ndarray, list, tuple, pd.Index)):
            a = np.asarray(p)
            if a.dtype == object:
                a = a.astype(str)
            h.update((str(a.dtype) + str(a.shape)).encode())
            h.update(np.ascontiguousarray(a).tobytes())
        else:
            h.update(repr(p).encode())
        h.update(b"|")
    return h.hexdigest()


class CacheCalc:
    """Memoriza os calculos caros (ajustes GLMM/GEE/Bayes e bootstraps) pela impressao digital das entradas.
    A segunda renderizacao (--saida-pt) reexecuta o mesmo codigo e recebe os mesmos objetos ja calculados, entao os
    numeros dos dois idiomas sao identicos por construcao. Nao altera nenhum calculo."""

    def __init__(self):
        self.d, self.acertos, self.calculos = {}, 0, 0

    def _memo(self, chave, f):
        if chave in self.d:
            self.acertos += 1
        else:
            self.calculos += 1
            self.d[chave] = f()
        return self.d[chave]

    def instala(self):
        fit, gee, bay, bp, mc = E.GLMM.fit, E.gee_celulas, E.bayes_celulas, E.boot_pares, E.Boot.mediana_conv
        cache = self

        def fit_m(m):
            k = _dig("fit", m.y, m.X, m.g, np.asarray(m.niveis_grupo).astype(str), m.nomes, m.nagq)
            return cache._memo(k, lambda: fit(m))

        def gee_m(df, col, niveis, ycol="y"):
            k = _dig("gee", df[[col, ycol, "persona"]], col, list(niveis), ycol)
            return cache._memo(k, lambda: gee(df, col, niveis, ycol))

        def bay_m(df, col, niveis, ycol="y"):
            k = _dig("bayes", df[[col, ycol, "persona"]], col, list(niveis), ycol)
            return cache._memo(k, lambda: bay(df, col, niveis, ycol))

        def bp_m(grupos, f, a, b, B=10000, seed=7):
            k = _dig("boot_pares", np.asarray(grupos), f.__name__, np.asarray(a), np.asarray(b), B, seed)
            return cache._memo(k, lambda: bp(grupos, f, a, b, B=B, seed=seed))

        def mc_m(boot, df, valor):
            k = _dig("mediana_conv", id(boot), boot.B, df[["persona", valor]], valor)
            return cache._memo(k, lambda: mc(boot, df, valor))
        E.GLMM.fit, E.gee_celulas, E.bayes_celulas, E.boot_pares, E.Boot.mediana_conv = fit_m, gee_m, bay_m, bp_m, mc_m
        return self


def vb(b):
    return "true" if b else "false"


# ====================================================================== carga comum
class Ctx:
    def __init__(self, a, art):
        self.a, self.art = a, art
        self.cfg = ART[art]
        self.configs = [c for c, _, _ in self.cfg["configs"]]
        self.lab = {c: l for c, l, _ in self.cfg["configs"]}
        self.M = R.Macros(self.cfg["prefixo"])
        self.res = dict(artigo=art, parametros=dict(B=a.B, semente=a.seed, nagq=a.nagq, tarifa=a.tarifa))
        self.out = a.saida
        os.makedirs(self.out, exist_ok=True)
        t = time.time()
        self.df, self.info = D.carrega_conversas(a.dados, self.configs)
        if self.df.empty:
            raise SystemExit("nenhuma conversa encontrada em " + a.dados)
        self.configs_presentes = [c for c in self.configs if c in set(self.df["config"])]
        # juiz 2
        pj = a.juiz2 or os.path.join(a.dados, "juiz2")
        subs = [self.cfg["juiz2"]]  # art 3: celula de referencia refeita (a3_q4_cpp), juiz 2 por amostra como as demais
        partes, self.info_j2 = [], {}
        for sub, pre in subs:
            j, inf = D.carrega_juiz2(pj, sub, pre, self.df)
            if art == 3 and sub == "f1" and not j.empty:
                j = j[j["conv_key"].str.startswith("f1_gemma26_orq_")]
            partes.append(j)
            self.info_j2[sub] = inf
        j2 = pd.concat([p for p in partes if not p.empty], ignore_index=True) if any(not p.empty for p in partes) \
            else pd.DataFrame(columns=["conv_key"])
        j2 = j2.drop_duplicates("conv_key", keep="last")
        self.df = self.df.merge(j2, on="conv_key", how="left")
        for c in ["j2_y"] + ["j2_" + n for n in D.NOTAS]:
            if c not in self.df:
                self.df[c] = np.nan
        # humano
        self.h = D.carrega_humano(os.path.join(a.dados, "avaliacao_humana_%d.csv" % art))
        self.personas = sorted(self.df["persona"].unique())
        self.boot = E.Boot(self.personas, B=a.B, seed=a.seed)
        self.res["carga"] = dict(arquivos=self.info["arquivos"], faltando=self.info["faltando"],
                                 excluidas=self.info["excluidas"], linhas_invalidas=self.info["linhas_invalidas"],
                                 juiz2=self.info_j2, segundos=time.time() - t)
        self.ideais = self.df.drop_duplicates("persona").groupby("ideal").size().to_dict()
        self._res0 = copy.deepcopy(self.res)

    @property
    def rot(self):
        pt = ROT_PT.get(self.art, {}) if R.IDIOMA == "pt" else {}
        return {c: pt.get(c, r) for c, _, r in self.cfg["configs"]}

    def renova(self, saida):
        """Prepara outra renderizacao (outro idioma) na pasta saida, com os mesmos dados carregados."""
        self.out = saida
        os.makedirs(saida, exist_ok=True)
        self.M = R.Macros(self.cfg["prefixo"])
        self.res = copy.deepcopy(self._res0)

    # ------------------------------------------------------------------ utilitarios
    def taxa(self, cfg, col="y", filtro=None):
        d = self.df[self.df["config"] == cfg]
        if filtro is not None:
            d = d[filtro(d)]
        d = d[d[col].notna()]
        if d.empty:
            return np.nan, np.full(self.boot.B, np.nan), 0
        s, n = self.boot.somas(d, col)
        return float(d[col].mean()), self.boot.media(s, n), int(len(d))

    def dif_boot(self, a_, b_, col="y", filtro=None):
        ea, da, _ = self.taxa(a_, col, filtro)
        eb, db, _ = self.taxa(b_, col, filtro)
        dist = da - db
        lo, hi = E.ic(dist)
        return dict(dif=ea - eb, lo=lo, hi=hi, ep=float(np.nanstd(dist)), p_boot=E.p_boot_bicaudal(dist), dist=dist)

    def glmm(self, col="y", configs=None, d=None):
        configs = configs or self.configs_presentes
        d = self.df if d is None else d
        return E.glmm_celulas(d, "config", configs, ycol=col, nagq=self.a.nagq)

    def descritivos(self, col="y"):
        out = {}
        for c in self.configs_presentes:
            d = self.df[self.df["config"] == c]
            e, dist, n = self.taxa(c, col)
            lo, hi = E.ic(dist)
            ec, distc, nc = self.taxa(c, "comprou", lambda x: x["grupo"] == "compra")
            clo, chi = E.ic(distc)
            turnos = [t for l in d["lat_turnos"] for t in l]
            if turnos:
                lat_med, lat_p90, fonte = float(np.median(turnos)), float(np.percentile(turnos, 90)), "turnos"
            else:
                lat_med, lat_p90, fonte = float(d["seg_med"].median()), float(d["seg_med"].quantile(0.9)), "seg_med"
            r = dict(n_conversas=int(len(d)), n_com_desfecho=n, taxa=e, lo=lo, hi=hi,
                     n_nota_faltante=int(d["y_opus"].isna().sum()),
                     compra=ec, compra_lo=clo, compra_hi=chi, n_compra=nc,
                     seg_med_mediana=float(d["seg_med"].median()), lat_mediana_turno=lat_med, lat_p90_turno=lat_p90,
                     fonte_latencia=fonte, custo_medio=float(d["custo"].mean()) if d["custo"].notna().any() else np.nan,
                     malformadas_por_conversa=float(d["malformadas"].mean()),
                     excelente=float(d["excelente"].mean()), cobrou=float(d["cobrou"].astype(float).mean()))
            for k in D.NOTAS:
                r[k] = float(d[k].mean())
            r["nota_media"] = float(d["nota_media"].mean())
            out[c] = r
        modelo = next(iter(out.values())) if out else {}
        for c in self.configs:
            if c not in out:
                out[c] = {k: (0 if k.startswith("n_") else (ND if isinstance(v, str) else np.nan)) for k, v in modelo.items()}
                out[c]["ausente"] = True
        return {c: out[c] for c in self.configs}

    def energia(self, desc):
        en = {}
        for c in self.configs_presentes:
            e = D.energia(os.path.join(self.a.dados, "energia_%s.csv" % c))
            if e is None:
                continue
            nconv = sum(v for k, v in self.info["arquivos"].items() if k.startswith("dif_%s_r" % c))
            nconv += sum(1 for x in self.info["excluidas"] if x["config"] == c)
            e["n_conversas"] = nconv
            e["wh_por_conversa"] = e["wh"] / nconv if nconv else np.nan
            tx = desc[c]["taxa"]
            e["wh_por_desfecho_certo"] = e["wh_por_conversa"] / tx if tx and tx > 0 else np.nan
            e["custo_por_desfecho_certo"] = (e["wh_por_desfecho_certo"] / 1000 * self.a.tarifa
                                             if self.a.tarifa is not None else np.nan)
            en[c] = e
        return en

    def macros_config(self, desc, en=None):
        M = self.M
        for c, r in desc.items():
            L, rot = self.lab[c], self.rot[c].replace("\\_", "_")
            M.add("N" + L, inteiro(r["n_conversas"]), "%s: conversas analisadas (apos exclusoes)" % rot)
            M.add("NNotaFaltante" + L, inteiro(r["n_nota_faltante"]), "%s: conversas sem nota do juiz primario" % rot)
            M.add("Taxa" + L, pct(r["taxa"]), "%s: desfecho certo (%%), desfecho primario" % rot)
            M.add("TaxaLo" + L, pct(r["lo"]), "%s: limite inferior IC 95%% bootstrap por persona (%%)" % rot)
            M.add("TaxaHi" + L, pct(r["hi"]), "%s: limite superior IC 95%% (%%)" % rot)
            M.add("Compra" + L, pct(r["compra"]), "%s: compra entre personas de ideal comprar (%%)" % rot)
            M.add("CompraLo" + L, pct(r["compra_lo"]), "%s: IC 95%% inferior da compra (%%)" % rot)
            M.add("CompraHi" + L, pct(r["compra_hi"]), "%s: IC 95%% superior da compra (%%)" % rot)
            for k in D.NOTAS:
                M.add("Nota" + NOME_NOTA[k] + L, num(r[k], 2), "%s: media da nota %s (1-5, juiz primario)" % (rot, k))
            M.add("LatMed" + L, num(r["lat_mediana_turno"], 1), "%s: mediana de segundos por turno da agente (fonte: %s)"
                  % (rot, r["fonte_latencia"]))
            M.add("LatPNoventa" + L, num(r["lat_p90_turno"], 1), "%s: p90 de segundos por turno da agente" % rot)
            if True:
                e = (en or {}).get(c, {})
                M.add("Wh" + L, num(e.get("wh_por_conversa"), 2), "%s: energia de GPU por conversa (Wh)" % rot)
                M.add("WhCerto" + L, num(e.get("wh_por_desfecho_certo"), 2), "%s: Wh por desfecho certo" % rot)
                M.add("VramPico" + L, num(e.get("vram_pico_mib", np.nan) / 1024, 1), "%s: pico de VRAM (GiB)" % rot)
                M.add("TempMax" + L, num(e.get("temp_max"), 0), "%s: temperatura maxima da GPU (C)" % rot)
                M.add("PotMedia" + L, num(e.get("w_medio"), 0), "%s: potencia media da GPU (W)" % rot)
                M.add("CustoCerto" + L, num(e.get("custo_por_desfecho_certo", np.nan) * 1000, 2),
                      "%s: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa)" % rot)

    def macros_gerais(self):
        M = self.M
        M.add("NPersonas", inteiro(len(self.personas)), "numero de personas distintas nos dados")
        M.add("NConversas", inteiro(len(self.df)), "conversas analisadas (todas as configs do artigo)")
        M.add("NExcluidas", inteiro(len(self.info["excluidas"])), "conversas excluidas por erro de infraestrutura")
        M.add("NNotaFaltante", inteiro(int(self.df["y_opus"].isna().sum())), "conversas sem desfecho do juiz primario")
        M.add("NArquivosFaltando", inteiro(len(self.info["faltando"])), "arquivos dif esperados e ausentes")
        nb = self.df.drop_duplicates("persona")["grupo"].value_counts()
        M.add("NPersonasCompra", inteiro(nb.get("compra", 0)), "personas com ideal comprar")
        M.add("NPersonasNaoCompra", inteiro(nb.get("nao_compra", 0)), "personas com ideal de saida digna/parar")
        M.add("NPersonasAmbiguo", inteiro(nb.get("ambiguo", 0)), "personas comprar_ou_sair_digno ou ideal desconhecido")
        self.res["personas_por_ideal"] = self.ideais

    # ------------------------------------------------------------------ concordancia
    def humano_r1(self):
        if self.h is None:
            return None
        h1 = self.h[self.h["rodada"] == 1].drop_duplicates("conv_key", keep="last")
        return h1.merge(self.df, on="conv_key", how="inner", suffixes=("_h", ""))

    def concordancia(self, nome_prefixo="", so_amostra=True):
        """Juiz primario x humano, juiz primario x Gemini, intra-avaliador."""
        res = {}
        M = self.M
        B = self.a.B_conc
        h1 = self.humano_r1()
        if h1 is not None and not h1.empty:
            if so_amostra:
                h1 = h1[h1["origem"] == "amostra"]
            ok = h1[h1["desfecho_certo"].notna() & h1["y_opus"].notna()]
            k = E.kappa(ok["y_opus"], ok["desfecho_certo"])
            lo, hi = E.boot_pares(ok["persona"], E.kappa, ok["y_opus"].values, ok["desfecho_certo"].values, B=B)
            res["humano_desfecho"] = dict(n=len(ok), kappa=k, lo=lo, hi=hi,
                                          concordancia=float(np.mean(ok["y_opus"] == ok["desfecho_certo"])))
            for campo, opus in (("regras", "regras"), ("humano", "humano")):
                ok2 = h1[h1[campo + "_h"].notna() & h1[opus].notna()] if campo + "_h" in h1 else h1.iloc[0:0]
                if ok2.empty:
                    continue
                if self.art == 1 and ok2[campo + "_h"].nunique() == 1:
                    res["humano_" + campo + "_teto"] = dict(n=len(ok2), valor=float(ok2[campo + "_h"].iloc[0]))
                rho = E.spearman(ok2[opus], ok2[campo + "_h"])
                rlo, rhi = E.boot_pares(ok2["persona"], E.spearman, ok2[opus].values, ok2[campo + "_h"].values, B=B)
                res["humano_" + campo] = dict(n=len(ok2), rho=rho, lo=rlo, hi=rhi,
                                              kappa_q=E.kappa_pesos(ok2[opus].round(), ok2[campo + "_h"].round()))
            # intra
            h2 = self.h[self.h["rodada"] == 2].drop_duplicates("conv_key", keep="last")
            pr = self.h[self.h["rodada"] == 1].drop_duplicates("conv_key", keep="last").merge(
                h2, on="conv_key", suffixes=("_1", "_2"))
            if not pr.empty:
                okd = pr[pr["desfecho_certo_1"].notna() & pr["desfecho_certo_2"].notna()]
                res["intra"] = dict(n=len(pr), kappa_desfecho=E.kappa(okd["desfecho_certo_1"], okd["desfecho_certo_2"]),
                                    concordancia=float(np.mean(okd["desfecho_certo_1"] == okd["desfecho_certo_2"])))
                for campo in ("regras", "humano"):
                    o = pr[pr[campo + "_1"].notna() & pr[campo + "_2"].notna()]
                    res["intra"]["kappa_q_" + campo] = E.kappa_pesos(o[campo + "_1"].round(), o[campo + "_2"].round())
                    res["intra"]["rho_" + campo] = E.spearman(o[campo + "_1"], o[campo + "_2"])
        # juizes LLM
        ok = self.df[self.df["y_opus"].notna() & self.df["j2_y"].notna()]
        if not ok.empty:
            lo, hi = E.boot_pares(ok["persona"], E.kappa, ok["y_opus"].values, ok["j2_y"].values, B=B)
            res["juizes_desfecho"] = dict(n=len(ok), kappa=E.kappa(ok["y_opus"], ok["j2_y"]), lo=lo, hi=hi,
                                          concordancia=float(np.mean(ok["y_opus"] == ok["j2_y"])),
                                          taxa_opus=float(ok["y_opus"].mean()), taxa_gemini=float(ok["j2_y"].mean()))
            res["juizes_notas"] = {}
            for k in D.NOTAS:
                o = self.df[self.df[k].notna() & self.df["j2_" + k].notna()]
                if o.empty:
                    continue
                res["juizes_notas"][k] = dict(n=len(o), rho=E.spearman(o[k], o["j2_" + k]),
                                              kappa_q=E.kappa_pesos(o[k].round(), o["j2_" + k].round()),
                                              dentro_1=float(np.mean(np.abs(o[k] - o["j2_" + k]) <= 1)),
                                              media_opus=float(o[k].mean()), media_gemini=float(o["j2_" + k].mean()))
        res["n_j2"] = int(self.df["j2_y"].notna().sum())
        # macros (sempre definidas; n/d quando o dado nao existe, para o .tex compilar em qualquer fase)
        r = res.get("humano_desfecho", {})
        M.add("KappaHumano", num(r.get("kappa"), 2), "kappa de Cohen desfecho certo: juiz primario x medico (amostra cega, rodada 1)")
        M.add("KappaHumanoLo", num(r.get("lo"), 2), "IC 95% inferior (bootstrap por persona) do kappa juiz x medico")
        M.add("KappaHumanoHi", num(r.get("hi"), 2), "IC 95% superior do kappa juiz x medico")
        M.add("NHumano", inteiro(r.get("n", 0)), "conversas da amostra humana com desfecho dos dois lados")
        M.add("ConcHumano", pct(r.get("concordancia")), "concordancia bruta juiz primario x medico no desfecho (%)")
        for campo, nm in (("regras", "Regras"), ("humano", "Humanizacao")):
            r = res.get("humano_" + campo, {})
            M.add("Rho" + nm + "Humano", num(r.get("rho"), 2), "Spearman juiz primario x medico na nota %s" % campo)
            M.add("Rho" + nm + "HumanoLo", num(r.get("lo"), 2), "IC 95%% inferior do Spearman %s juiz x medico" % campo)
            M.add("Rho" + nm + "HumanoHi", num(r.get("hi"), 2), "IC 95%% superior do Spearman %s juiz x medico" % campo)
        r = res.get("intra", {})
        M.add("NIntra", inteiro(r.get("n", 0)), "conversas reavaliadas pelo medico apos >= 7 dias")
        M.add("KappaIntra", num(r.get("kappa_desfecho"), 2), "kappa intra-avaliador (medico) no desfecho certo")
        M.add("ConcIntra", pct(r.get("concordancia")), "concordancia bruta intra-avaliador no desfecho (%)")
        M.add("KappaQIntraRegras", num(r.get("kappa_q_regras"), 2), "kappa ponderado quadratico intra-avaliador, regras")
        M.add("KappaQIntraHumano", num(r.get("kappa_q_humano"), 2), "kappa ponderado quadratico intra-avaliador, humanizacao")
        M.add("NJuizDois", inteiro(res["n_j2"]), "conversas com desfecho valido do juiz 2 (Gemini)")
        r = res.get("juizes_desfecho", {})
        M.add("KappaJuizes", num(r.get("kappa"), 2), "kappa desfecho certo Opus x Gemini")
        M.add("KappaJuizesLo", num(r.get("lo"), 2), "IC 95% inferior do kappa entre juizes LLM")
        M.add("KappaJuizesHi", num(r.get("hi"), 2), "IC 95% superior do kappa entre juizes LLM")
        M.add("ConcJuizes", pct(r.get("concordancia")), "concordancia bruta entre juizes LLM no desfecho (%)")
        for k in D.NOTAS:
            v = res.get("juizes_notas", {}).get(k, {})
            M.add("RhoJuizes" + NOME_NOTA[k], num(v.get("rho"), 2), "Spearman Opus x Gemini na nota %s" % k)
        self.res["concordancia"] = res
        linhas = []
        if "humano_desfecho" in res:
            r = res["humano_desfecho"]
            linhas.append([tr("Primary judge vs physician", "Juiz primário vs. médico"), tr("correct outcome", "desfecho certo"),
                           inteiro(r["n"]), "$\\kappa$ = " + iv(num(r["kappa"], 2), num(r["lo"], 2), num(r["hi"], 2))])
        for campo in ("regras", "humano"):
            if "humano_" + campo in res:
                r = res["humano_" + campo]
                linhas.append([tr("Primary judge vs physician", "Juiz primário vs. médico"),
                               {"regras": tr("rule compliance", "cumprimento das regras"),
                                "humano": tr("human-like tone", "tom humano")}[campo],
                               inteiro(r["n"]), (tr("n/d (ceiling: all physician ratings = 5)", "n/d (teto: todas as notas do médico = 5)")
                                                 if "humano_" + campo + "_teto" in res else
                                                 "$\\rho$ = " + iv(num(r["rho"], 2), num(r["lo"], 2), num(r["hi"], 2)))])
        if "intra" in res:
            r = res["intra"]
            rr = tr("Physician, re-rating", "Médico, reavaliação")
            linhas.append([rr, tr("correct outcome", "desfecho certo"), inteiro(r["n"]), "$\\kappa$ = %s" % num(r["kappa_desfecho"], 2)])
            linhas.append([rr, tr("rule compliance", "cumprimento das regras"), inteiro(r["n"]),
                           "$\\kappa_w$ = %s" % num(r["kappa_q_regras"], 2)])
        if "juizes_desfecho" in res:
            r = res["juizes_desfecho"]
            linhas.append([tr("Opus vs Gemini", "Opus vs. Gemini"), tr("correct outcome", "desfecho certo"), inteiro(r["n"]),
                           "$\\kappa$ = " + iv(num(r["kappa"], 2), num(r["lo"], 2), num(r["hi"], 2))])
            for k, v in res.get("juizes_notas", {}).items():
                linhas.append([tr("Opus vs Gemini", "Opus vs. Gemini"),
                               tr(NOTA_EN.get(k, tex_esc(k)) if self.art == 1 else tex_esc(k), NOTA_PT.get(k, tex_esc(k))), inteiro(v["n"]),
                               "$\\rho$ = %s; $\\kappa_w$ = %s; $|\\Delta|\\le1$: %s\\%%" % (
                                   num(v["rho"], 2), num(v["kappa_q"], 2), pct(v["dentro_1"], 0))])
        R.tabela(os.path.join(self.out, "tab_concordancia_art%d.tex" % self.art),
                 [tr("Raters", "Avaliadores"), tr("Measure", "Medida"), "n", tr("Agreement", "Concordância")], linhas,
                 tr("Agreement between raters (95\\% persona-level bootstrap CIs).",
                    "Concordância entre avaliadores (IC 95\\% por bootstrap de personas)."), "tab:conc%d" % self.art, "llrl")
        return res

    def erros(self, col_base="config"):
        tab = {}
        for c in self.configs_presentes:
            d = self.df[(self.df["config"] == c) & self.df["erro_cat"].notna()]
            vc = d["erro_cat"].value_counts()
            tab[c] = {k: float(vc.get(k, 0) / len(d)) if len(d) else np.nan for k in D.ORDEM_CATEGORIAS}
            tab[c]["n"] = int(len(d))
        self.res["erros"] = tab
        cod = self.df[["conv_key", "pior_erro", "erro_cat"]]
        cod.to_csv(os.path.join(self.out, "codificacao_erros_art%d.csv" % self.art), index=False, encoding="utf-8")
        if self.art == 3:  # rotulos legiveis e sem a linha "nenhum" (sempre zero no art3)
            cols = [tr("Worst error", "Pior erro")] + [LAB_A3_ERROS.get(self.lab[c], self.lab[c])
                                                       for c in self.configs_presentes]
            cats = [k for k in D.ORDEM_CATEGORIAS if k != "nenhum"]
        else:
            cols = [tr("Worst error", "Pior erro")] + [("C%d" % (self.configs.index(c) + 1)) if self.art == 1 else tr(self.lab[c], LAB_PT.get(self.lab[c], self.lab[c]))
                                                       for c in self.configs_presentes]
            cats = D.ORDEM_CATEGORIAS
        linhas = [[rot_cat(k)] + [pct(tab[c][k], 0) for c in self.configs_presentes] for k in cats]
        R.tabela(os.path.join(self.out, "tab_erros_art%d.tex" % self.art), cols, linhas,
                 tr("Worst-error category per configuration (\\%% of judged conversations; keyword coding, audited file "
                    "codificacao\\_erros\\_art%d.csv).",
                    "Categoria do pior erro por configuração (\\%% das conversas julgadas; codificação por palavras-chave, "
                    "auditável no arquivo codificacao\\_erros\\_art%d.csv).") % self.art, "tab:erros%d" % self.art)
        tot = self.df["erro_cat"].value_counts(normalize=True)
        for k in D.ORDEM_CATEGORIAS:
            self.M.add("Erro" + NOME_CAT[k], pct(tot.get(k, 0)), "categoria de pior erro %s, todas as configs (%%)" % k)
        for c in self.configs:
            ruins = {k: v for k, v in tab.get(c, {}).items() if k not in ("n", "nenhum", "outro") and np.isfinite(v)}
            topo = max(ruins, key=lambda k: ruins[k]) if ruins else ""
            self.M.add("ErroTopo" + self.lab[c], tex_esc(rot_cat(topo) if topo else ND).lower(), "categoria de erro mais frequente em %s" % c)
        return tab

    def tabela_desfecho(self, desc, extra_cols=None):
        cols = [tr("Configuration", "Configuração"), "n", tr("Correct outcome, \\% [95\\% CI]", "Desfecho certo, \\% [IC 95\\%]"),
                tr("Purchase (buy-ideal), \\%", "Compra (ideal comprar), \\%"), tr("Rules", "Regras"),
                tr("Human-like", "Humanização"), tr("Median s/turn", "Mediana s/turno")]
        linhas = []
        for c in self.configs:
            r = desc[c]
            linhas.append([self.rot[c], inteiro(r["n_conversas"]), iv(pct(r["taxa"]), pct(r["lo"]), pct(r["hi"])),
                           pct(r["compra"]), num(r["regras"], 2), num(r["humano"], 2), num(r["lat_mediana_turno"], 1)])
        R.tabela(os.path.join(self.out, "tab_desfecho_art%d.tex" % self.art), cols, linhas,
                 tr("Outcomes per configuration (70 personas $\\times$ 3 repetitions; CIs from 10,000 persona-level bootstrap "
                    "resamples).",
                    "Desfechos por configuração (70 personas $\\times$ 3 repetições; IC de 10\\,000 reamostragens "
                    "bootstrap por persona)."), "tab:desfecho%d" % self.art, "lrlrrrr")

    def finaliza(self):
        a = self.art
        self.M.escreve(os.path.join(self.out, "resultados_art%d.tex" % a), os.path.join(self.out, "MACROS_art%d.md" % a),
                       "artigo %d" % a)
        R.salva_json(os.path.join(self.out, "resultados_art%d.json" % a), self.res)


def resumo_glmm(m):
    return dict(beta=dict(zip(m.nomes, m.beta)), ep=dict(zip(m.nomes, m.se)), sigma_persona=m.sigma, icc=m.icc,
                loglik=m.ll, n=m.N, personas=m.G, alertas=m.alerta, confiavel=m.confiavel, nagq=m.nagq)


def contraste_completo(ctx, m, a_, b_, col="y", filtro=None, gee=None, bay=None):
    niveis = m.nomes
    if a_ not in niveis or b_ not in niveis:
        nan = float("nan")
        r = dict(log_or=nan, se=nan, z=nan, p=nan, OR=nan, OR_lo=nan, OR_hi=nan, dif=nan, lo=nan, hi=nan, ep=nan,
                 p_boot=nan, fonte_p="config ausente", p_usado=nan, mde_pp_alfa05=nan,
                 gee=dict(log_or=nan, p=nan, OR=nan, se=nan), bayes=dict(log_or=nan, lo=nan, hi=nan, sd=nan))
        return r, np.full(ctx.boot.B, np.nan)
    c = E.vetor(niveis, a_, b_)
    r = m.contraste(c)
    bt = ctx.dif_boot(a_, b_, col, filtro)
    r.update({k: v for k, v in bt.items() if k != "dist"})
    r["fonte_p"] = "glmm" if m.confiavel else "bootstrap (GLMM nao confiavel)"
    r["p_usado"] = r["p"] if m.confiavel else bt["p_boot"]
    if gee is not None:
        r["gee"] = E.gee_contraste(gee, c)
    if bay is not None:
        r["bayes"] = E.bayes_contraste(bay, c)
    r["mde_pp_alfa05"] = E.mde(bt["ep"]) * 100
    return r, bt["dist"]


def macros_contraste(M, nome, r, desc):
    M.add(nome + "Dif", num(r["dif"] * 100), desc + ": diferenca de taxa (pontos percentuais)")
    M.add(nome + "DifLo", num(r["lo"] * 100), desc + ": IC 95% inferior da diferenca (pp, bootstrap por persona)")
    M.add(nome + "DifHi", num(r["hi"] * 100), desc + ": IC 95% superior da diferenca (pp)")
    M.add(nome + "OR", num(r["OR"], 2), desc + ": razao de chances do GLMM")
    M.add(nome + "ORLo", num(r["OR_lo"], 2), desc + ": IC 95% inferior da razao de chances (Wald)")
    M.add(nome + "ORHi", num(r["OR_hi"], 2), desc + ": IC 95% superior da razao de chances (Wald)")
    M.add(nome + "P", pval(r["p_usado"]), desc + ": p bruto (bicaudal)")


# ====================================================================== artigo 1
ADJUDICACAO = False  # DECISOES_DIEGO item 17

def artigo1(ctx):
    df, M = ctx.df, ctx.M
    # Adjudicacao (decisao do Dr. Diego 06/12, desvio do prereg; ver artigo1/NOTAS.md):
    # desfecho: Opus x Gemini divergem no desfecho -> o medico decide (so essas vao para a pagina cega).
    # regras: nota do medico se ele avaliou a conversa (amostra ou adjudicacao, rodada 1); senao, juizes com
    # diferenca >= 2 -> media dos dois juizes; senao, Opus.
    df["y"] = df["y_opus"]
    df["regras_adj"] = df["regras"]
    disc = df["y_opus"].notna() & df["j2_y"].notna() & (df["y_opus"] != df["j2_y"])
    disc_regras = df["regras"].notna() & df["j2_regras"].notna() & ((df["regras"] - df["j2_regras"]).abs() >= 2)
    df.loc[disc_regras, "regras_adj"] = (df.loc[disc_regras, "regras"] + df.loc[disc_regras, "j2_regras"]) / 2
    df["precisa_medico"] = disc
    # DECISOES_DIEGO item 17 (06/12): sem adjudicacao humana; primario volta ao pre-registro (so Opus).
    h1 = None
    if not ADJUDICACAO:
        df["regras_adj"] = df["regras"]
    elif ctx.h is not None:
        h1 = ctx.h[ctx.h["rodada"] == 1].drop_duplicates("conv_key", keep="last").set_index("conv_key")
    n_adj = n_regras_med = 0
    if h1 is not None:
        for i in df.index:
            k = df.at[i, "conv_key"]
            if k not in h1.index:
                continue
            if disc.at[i] and pd.notna(h1.at[k, "desfecho_certo"]):
                df.at[i, "y"] = float(h1.at[k, "desfecho_certo"]); n_adj += 1
            if pd.notna(h1.at[k, "regras"]):
                df.at[i, "regras_adj"] = float(h1.at[k, "regras"]); n_regras_med += 1
    pend = df[disc & ~df["conv_key"].isin(h1.index if h1 is not None else [])] if ADJUDICACAO else df.iloc[0:0]
    pend[["conv_key", "config", "persona"]].to_csv(os.path.join(ctx.out, "adjudicacao_pendente_art1.csv"), index=False)
    ctx.res["adjudicacao"] = dict(discordantes=int(disc.sum()), adjudicadas=n_adj, pendentes=int(len(pend)),
                                  alteradas=int(((df["y"] != df["y_opus"]) & df["y"].notna() & df["y_opus"].notna()).sum()),
                                  regras_divergentes=int(disc_regras.sum()),
                                  regras_media_juizes=int((disc_regras & ~df["conv_key"].isin(
                                      h1.index[h1["regras"].notna()] if h1 is not None else [])).sum()),
                                  regras_medico=n_regras_med)
    M.add("NDiscordantes", inteiro(disc.sum()), "conversas com discordancia entre juizes LLM no desfecho (vao ao medico)")
    M.add("NAdjudicadas", inteiro(n_adj), "discordancias decididas pelo medico")
    M.add("NAdjudicacaoPendente", inteiro(len(pend)), "discordancias ainda sem nota do medico (deve ser 0 na versao final)")
    ctx.macros_gerais()
    desc = ctx.descritivos("y")
    en = ctx.energia(desc)
    ctx.macros_config(desc, en)
    ctx.res["descritivos"], ctx.res["energia"] = desc, en
    ctx.tabela_desfecho(desc)

    C = ctx.configs_presentes
    m = ctx.glmm("y", C)
    gee = E.gee_celulas(df, "config", C, "y")
    bay = E.bayes_celulas(df, "config", C, "y")
    m_raw = ctx.glmm("y_opus", C)
    ctx.res["glmm"] = resumo_glmm(m)
    M.add("SigmaPersona", num(m.sigma, 2), "DP do intercepto aleatorio de persona (logito)")
    M.add("ICC", num(m.icc, 2), "correlacao intraclasse latente entre conversas da mesma persona")

    nuvem = ["f1_haiku", "f1_haiku_orq", "f1_sonnet", "f1_sonnet_orq"]
    melhor = max([c for c in nuvem if c in ctx.configs_presentes], key=lambda c: desc[c]["taxa"])
    H = {}
    dists = {}
    H[1], dists[1] = contraste_completo(ctx, m, "f1_haiku_orq", "f1_haiku", gee=gee, bay=bay)
    H[2], dists[2] = contraste_completo(ctx, m, "f1_sonnet_orq", "f1_sonnet", gee=gee, bay=bay)
    H[3], dists[3] = contraste_completo(ctx, m, melhor, "f1_gemma26_orq", gee=gee, bay=bay)
    H[4], dists[4] = contraste_completo(ctx, m, "f1_gemma26_orq", "f1_qwen14_orq", gee=gee, bay=bay)
    H[3]["melhor_nuvem"] = melhor
    for k, (a_, b_) in {1: ("f1_haiku_orq", "f1_haiku"), 2: ("f1_sonnet_orq", "f1_sonnet"), 3: (melhor, "f1_gemma26_orq"),
                        4: ("f1_gemma26_orq", "f1_qwen14_orq")}.items():
        H[k]["raw_opus"] = m_raw.contraste(E.vetor(m_raw.nomes, a_, b_))
    adj = E.holm([H[k]["p_usado"] for k in (1, 2, 3, 4)])
    for k, p in zip((1, 2, 3, 4), adj):
        H[k]["p_holm"] = float(p)
        H[k]["p_holm_raw_opus"] = None
    adj_raw = E.holm([H[k]["raw_opus"]["p"] for k in (1, 2, 3, 4)])
    for k, p in zip((1, 2, 3, 4), adj_raw):
        H[k]["p_holm_raw_opus"] = float(p)
    # Sensibilidade de censura (DECISOES_DIEGO.md item 12): mesmo modelo, sem as conversas censuradas.
    pares = {1: ("f1_haiku_orq", "f1_haiku"), 2: ("f1_sonnet_orq", "f1_sonnet"), 3: (melhor, "f1_gemma26_orq"),
             4: ("f1_gemma26_orq", "f1_qwen14_orq")}
    ncens = int(df["censurada"].sum()) if "censurada" in df else 0
    M.add("NCensuradas", inteiro(ncens), "conversas censuradas pelo simulador (retorno sem relogio, equipe sem simulacao, limite de turnos)")
    for mot in ("retorno_combinado_sem_relogio", "equipe_sem_simulacao", "limite_turnos"):
        M.add("NCens" + "".join(w.capitalize() for w in mot.split("_")),
              inteiro(int((df["censura"] == mot).sum()) if "censura" in df else 0), "censuradas por " + mot)
    try:
        m_cens = ctx.glmm("y", C, df[df["censurada"] == 0])
        for k, (a_, b_) in pares.items():
            H[k]["sem_censura"] = m_cens.contraste(E.vetor(m_cens.nomes, a_, b_))
        for k, p in zip((1, 2, 3, 4), E.holm([H[k]["sem_censura"]["p"] for k in (1, 2, 3, 4)])):
            H[k]["p_holm_sem_censura"] = float(p)
    except Exception as e:  # sensibilidade nao derruba a analise principal
        print("aviso: sensibilidade de censura falhou:", e)
        for k in (1, 2, 3, 4):
            H[k]["p_holm_sem_censura"] = None
    for k in (1, 2, 3, 4):
        M.add(NUM_H[k] + "PHolmSemCensura", pval(H[k]["p_holm_sem_censura"]),
              "H%d: p Holm na sensibilidade sem as conversas censuradas pelo simulador" % k)
    # H4: concentracao em personas de nao compra
    nb = df[df["grupo"] == "nao_compra"]
    bu = df[df["grupo"] == "compra"]
    m_nb = ctx.glmm("y", ["f1_gemma26_orq", "f1_qwen14_orq"], nb)
    m_bu = ctx.glmm("y", ["f1_gemma26_orq", "f1_qwen14_orq"], bu)
    cnb = m_nb.contraste([1, -1]); cbu = m_bu.contraste([1, -1])
    bnb = ctx.dif_boot("f1_gemma26_orq", "f1_qwen14_orq", "y", lambda x: x["grupo"] == "nao_compra")
    bbu = ctx.dif_boot("f1_gemma26_orq", "f1_qwen14_orq", "y", lambda x: x["grupo"] == "compra")
    sub = df[df["grupo"].isin(["compra", "nao_compra"]) & df["config"].isin(["f1_gemma26_orq", "f1_qwen14_orq"])].copy()
    sub["cel"] = sub["config"] + "|" + sub["grupo"]
    cels = ["f1_gemma26_orq|nao_compra", "f1_qwen14_orq|nao_compra", "f1_gemma26_orq|compra", "f1_qwen14_orq|compra"]
    m_int = E.glmm_celulas(sub, "cel", cels, "y", ctx.a.nagq)
    cint = m_int.contraste([1, -1, -1, 1])
    dint = bnb["dist"] - bbu["dist"]
    H[4]["nao_compra"] = dict(cnb, dif=bnb["dif"], lo=bnb["lo"], hi=bnb["hi"], p_usado=cnb["p"] if m_nb.confiavel else bnb["p_boot"])
    H[4]["compra"] = dict(cbu, dif=bbu["dif"], lo=bbu["lo"], hi=bbu["hi"])
    H[4]["interacao"] = dict(cint, dif_pp=(bnb["dif"] - bbu["dif"]) * 100, lo_pp=E.ic(dint)[0] * 100, hi_pp=E.ic(dint)[1] * 100)
    # veredictos
    def sig_pos(r, p="p_holm"):
        return bool(r[p] < 0.05 and r["log_or"] > 0)
    v = {1: sig_pos(H[1]), 2: bool(H[2]["p_holm"] >= 0.05), 3: sig_pos(H[3])}
    v4b = bool(H[4]["nao_compra"]["p_usado"] < 0.05 and H[4]["nao_compra"]["log_or"] > 0 and bnb["dif"] > bbu["dif"])
    H[4]["parte_a"], H[4]["parte_b"] = sig_pos(H[4]), v4b
    v[4] = H[4]["parte_a"] and v4b
    # H5
    conc = ctx.concordancia()
    hk = conc.get("humano_desfecho", {})
    v[5] = bool(hk.get("kappa", np.nan) >= 0.60)
    H[5] = dict(kappa=hk.get("kappa"), lo=hk.get("lo"), hi=hk.get("hi"), n=hk.get("n"),
                suportada_limite_inferior=bool(hk.get("lo", np.nan) >= 0.60), pendente=not hk)
    desc_h = {1: "H1 Haiku orquestrado - direto", 2: "H2 Sonnet orquestrado - direto", 3: "H3 melhor nuvem - Gemma",
              4: "H4 Gemma - Qwen (orquestrados)"}
    for k in (1, 2, 3, 4):
        n = NUM_H[k]
        macros_contraste(M, n, H[k], desc_h[k])
        M.add(n + "PHolm", pval(H[k]["p_holm"]), desc_h[k] + ": p ajustado por Holm (H1-H4)")
        M.add(n + "MDE", num(H[k]["mde_pp_alfa05"]), desc_h[k] + ": diferenca minima detectavel (pp, 80% poder, alfa 0.05)")
        M.add(n + "MDEHolm", num(E.mde(H[k]["ep"], 0.05 / 4) * 100), desc_h[k] + ": MDE com alfa de Holm mais estrito (0.0125)")
        M.add(n + "Suportada", vb(v[k]), desc_h[k] + ": veredicto confirmatorio")
        M.add(n + "PHolmOpusBruto", pval(H[k]["p_holm_raw_opus"]), desc_h[k] + ": p Holm na sensibilidade sem adjudicacao (so Opus)")
        M.add(n + "PGEE", pval(H[k]["gee"]["p"]), desc_h[k] + ": p do GEE (sensibilidade)")
    M.add("HTresMelhorNuvem", tex_esc(ctx.rot[melhor]), "configuracao de nuvem com maior taxa (usada em H3)")
    M.add("HQuatroNaoCompraDif", num(H[4]["nao_compra"]["dif"] * 100), "H4 Gemma - Qwen so personas de nao compra (pp)")
    M.add("HQuatroNaoCompraDifLo", num(H[4]["nao_compra"]["lo"] * 100), "IC 95% inferior (pp)")
    M.add("HQuatroNaoCompraDifHi", num(H[4]["nao_compra"]["hi"] * 100), "IC 95% superior (pp)")
    M.add("HQuatroNaoCompraP", pval(H[4]["nao_compra"]["p_usado"]), "p do contraste nas personas de nao compra")
    M.add("HQuatroCompraDif", num(H[4]["compra"]["dif"] * 100), "H4 Gemma - Qwen so personas de compra (pp)")
    M.add("HQuatroCompraDifLo", num(H[4]["compra"]["lo"] * 100), "IC 95% inferior (pp)")
    M.add("HQuatroCompraDifHi", num(H[4]["compra"]["hi"] * 100), "IC 95% superior (pp)")
    M.add("HQuatroInteracaoP", pval(H[4]["interacao"]["p"]), "p da interacao modelo x grupo de persona (suporte)")
    M.add("HQuatroParteASuportada", vb(H[4]["parte_a"]), "H4 parte a (Gemma > Qwen geral, Holm)")
    M.add("HQuatroParteBSuportada", vb(H[4]["parte_b"]), "H4 parte b (concentracao em nao compra)")
    M.add("HCincoKappa", num(H[5]["kappa"], 2), "H5 kappa juiz primario x medico")
    M.add("HCincoSuportada", vb(v[5]), "H5 veredicto (kappa >= 0.60, estimativa pontual)")
    M.add("HCincoSuportadaLimInf", vb(H[5]["suportada_limite_inferior"]), "H5 criterio estrito (IC 95% inferior >= 0.60)")
    M.add("HCincoPendente", vb(H[5]["pendente"]), "true se nao ha avaliacao humana ainda")
    for k in v:
        H[k]["suportada"] = v[k]
    ctx.res["hipoteses"] = H
    ctx.res["sensibilidade"] = dict(glmm_opus_bruto=resumo_glmm(m_raw),
                                    gee=dict(params=list(gee.params), ep=list(gee.bse)),
                                    bayes=dict(fe_mean=list(bay.fe_mean), fe_sd=list(bay.fe_sd), vcp_mean=list(bay.vcp_mean)))
    # H3 sensibilidade: todas as nuvens contra Gemma
    s3 = {}
    for c in nuvem:
        rr = m.contraste(E.vetor(m.nomes, c, "f1_gemma26_orq"))
        s3[c] = rr
    adj3 = E.holm([s3[c]["p"] for c in nuvem])
    for c, p in zip(nuvem, adj3):
        s3[c]["p_holm_4"] = float(p)
    ctx.res["sensibilidade"]["h3_todas_nuvens"] = s3
    # tabela de contrastes + sensibilidade
    linhas = []
    for k in (1, 2, 3, 4):
        r = H[k]
        rot_h = {1: tr("Haiku: orchestrated $-$ direct", "Haiku: orquestrado $-$ direto"),
                 2: tr("Sonnet: orchestrated $-$ direct", "Sonnet: orquestrado $-$ direto"),
                 3: "%s $-$ Gemma 26B (%s)" % (ctx.rot[melhor], tr("orch.", "orq.")),
                 4: tr("Gemma 26B $-$ Qwen3 14B (orch.)", "Gemma 26B $-$ Qwen3 14B (orq.)")}
        linhas.append(["H%d" % k, rot_h[k],
                       iv(num(r["dif"] * 100), num(r["lo"] * 100), num(r["hi"] * 100)),
                       iv(num(r["OR"], 2), num(r["OR_lo"], 2), num(r["OR_hi"], 2)),
                       pval(r["p_usado"]), pval(r["p_holm"]),
                       (tr("consistent (n.s.)", "compatível (n.s.)") if v[k] else tr("no", "não")) if k == 2 else sim_nao(v[k])])
    r = H[4]["nao_compra"]
    linhas.append(["H4b", tr("Gemma 26B $-$ Qwen3 14B, non-buy personas", "Gemma 26B $-$ Qwen3 14B, personas de não compra"),
                   iv(num(r["dif"] * 100), num(r["lo"] * 100), num(r["hi"] * 100)),
                   iv(num(r["OR"], 2), num(r["OR_lo"], 2), num(r["OR_hi"], 2)), pval(r["p_usado"]), "", ""])
    R.tabela(os.path.join(ctx.out, "tab_contrastes_art1.tex"),
             ["", tr("Contrast", "Contraste"), tr("$\\Delta$ pp [95\\% CI]", "$\\Delta$ pp [IC 95\\%]"),
              tr("OR [95\\% CI]", "OR [IC 95\\%]"), "p", "p (Holm)", tr("Supported", "Corroborada")], linhas,
             tr("Planned contrasts (mixed-effects logistic, random intercept for persona; rate differences with "
                "persona-level bootstrap CIs).",
                "Contrastes planejados (regressão logística de efeitos mistos, intercepto aleatório por persona; "
                "diferenças de taxa com IC por bootstrap de personas)."), "tab:contrastes1", "lllllll")
    linhas = []
    for k in (1, 2, 3, 4):
        r = H[k]
        linhas.append(["H%d" % k, "%s (%s)" % (num(r["log_or"], 2), pval(r["p"])),
                       "%s (%s)" % (num(r["gee"]["log_or"], 2), pval(r["gee"]["p"])),
                       iv(num(r["bayes"]["log_or"], 2), num(r["bayes"]["lo"], 2), num(r["bayes"]["hi"], 2)),
                       ("%s (%s)" % (num(r["sem_censura"]["log_or"], 2), pval(r["sem_censura"]["p"]))
                        if r.get("sem_censura") else ND),
                       num(r["mde_pp_alfa05"])])
    R.tabela(os.path.join(ctx.out, "tab_sensibilidade_art1.tex"),
             ["", "GLMM log-OR (p)", "GEE log-OR (p)", "Bayes VB log-OR [95\\%]", tr("Without censored, GLMM (p)", "Sem censuradas, GLMM (p)"),
              tr("MDE (pp)", "DMD (pp)")],
             linhas, tr("Sensitivity of the planned contrasts: GEE (exchangeable, clustered by persona), variational Bayes "
                        "mixed GLM, and the GLMM without simulator-censored conversations (unadjusted p); minimum detectable difference at 80\\% power.",
                        "Sensibilidade dos contrastes planejados: GEE (correlação permutável, agrupado por persona), GLM misto "
                        "bayesiano variacional e GLMM sem as conversas censuradas pelo simulador (p sem ajuste); DMD é a diferença mínima "
                        "detectável com poder de 80\\%."),
             "tab:sens1", "llllll")
    # autopreferencia
    ok = df[df["y_opus"].notna() & df["j2_y"].notna()].copy()
    ok["gap"] = ok["y_opus"] - ok["j2_y"]
    ok["gapn"] = ok["nota_media"] - ok[["j2_" + k for k in D.NOTAS]].mean(axis=1)
    anth = ok["config"].isin(nuvem)
    sp = {}
    for col in ("gap", "gapn"):
        sa, na = ctx.boot.somas(ok[anth], col); sl, nl = ctx.boot.somas(ok[~anth], col)
        dist = ctx.boot.media(sa, na) - ctx.boot.media(sl, nl)
        est = ok.loc[anth, col].mean() - ok.loc[~anth, col].mean()
        lo, hi = E.ic(dist)
        sp[col] = dict(anthropic=float(ok.loc[anth, col].mean()), local=float(ok.loc[~anth, col].mean()), dif=float(est),
                       lo=lo, hi=hi, p_boot=E.p_boot_bicaudal(dist))
    ctx.res["autopreferencia"] = sp
    M.add("AutoprefDif", num(sp["gap"]["dif"] * 100), "autopreferencia: (Opus - Gemini) em agentes Anthropic menos em locais (pp de desfecho certo)")
    M.add("AutoprefDifLo", num(sp["gap"]["lo"] * 100), "IC 95% inferior (pp)")
    M.add("AutoprefDifHi", num(sp["gap"]["hi"] * 100), "IC 95% superior (pp)")
    M.add("AutoprefNotaDif", num(sp["gapn"]["dif"], 2), "autopreferencia na nota media das 7 dimensoes (pontos)")
    M.add("AutoprefNotaDifLo", num(sp["gapn"]["lo"], 2), "IC 95% inferior (pontos)")
    M.add("AutoprefNotaDifHi", num(sp["gapn"]["hi"], 2), "IC 95% superior (pontos)")
    # exploratorio: "excelentes resultados"
    ex = df[df["erro_cat"].notna()]
    a_ = ex[ex["excelente"] == 1]; b_ = ex[ex["excelente"] == 0]
    tabx = [[int((a_["erro_cat"] == "promessa_ou_fato_inventado").sum()), int(len(a_))],
            [int((b_["erro_cat"] == "promessa_ou_fato_inventado").sum()), int(len(b_))]]
    if len(a_) and len(b_):
        orx, px = stats.fisher_exact([[tabx[0][0], tabx[0][1] - tabx[0][0]], [tabx[1][0], tabx[1][1] - tabx[1][0]]])
    else:
        orx, px = np.nan, np.nan
    ctx.res["excelentes_resultados"] = dict(freq_por_config={c: desc[c]["excelente"] for c in desc},
                                            promessa_com=tabx[0], promessa_sem=tabx[1], OR=orx, p_fisher=px)
    M.add("ExcelenteFreq", pct(df["excelente"].mean()), "conversas em que a agente disse 'excelentes resultados' (%)")
    M.add("ExcelentePromessaOR", num(orx, 2), "OR de erro promessa/fato inventado quando a agente usa 'excelentes resultados'")
    M.add("ExcelentePromessaP", pval(px), "p de Fisher dessa associacao (exploratorio)")
    for c in nuvem:
        if c in desc:
            M.add("Custo" + ctx.lab[c], num(desc[c]["custo_medio"] * 100, 2), "%s: custo medio por conversa (centavos de USD)" % c)
    ctx.erros()
    extras_manuscrito_art1(ctx, disc, h1, H, s3, nuvem, melhor, conc)
    # figuras
    mn = tr(" - ", " − ")  # pt: sinal de menos (subtracao), nao travessao
    itens = [(tr("H1 Haiku orch.", "H1 Haiku orq.") + mn + tr("direct", "direto"), H[1]["dif"] * 100, H[1]["lo"] * 100, H[1]["hi"] * 100, v[1]),
             (tr("H2 Sonnet orch.", "H2 Sonnet orq.") + mn + tr("direct", "direto"), H[2]["dif"] * 100, H[2]["lo"] * 100, H[2]["hi"] * 100, v[2]),
             ("H3 %s" % ctx.rot[melhor].replace("\\_", "_") + mn + "Gemma", H[3]["dif"] * 100, H[3]["lo"] * 100, H[3]["hi"] * 100, v[3]),
             ("H4 Gemma" + mn + "Qwen", H[4]["dif"] * 100, H[4]["lo"] * 100, H[4]["hi"] * 100, H[4]["parte_a"]),
             (tr("H4 non-buy personas", "H4 personas de não compra"), H[4]["nao_compra"]["dif"] * 100, H[4]["nao_compra"]["lo"] * 100, H[4]["nao_compra"]["hi"] * 100, v4b),
             (tr("H4 buy personas", "H4 personas de compra"), H[4]["compra"]["dif"] * 100, H[4]["compra"]["lo"] * 100, H[4]["compra"]["hi"] * 100, False)]
    R.forest(os.path.join(ctx.out, "fig_forest_art1"), itens,
             tr("Difference in correct-outcome rate (pp, 95% CI)", "Diferença na taxa de desfecho certo (pp, IC 95%)"))
    pts = {c: dict(taxa=desc[c]["taxa"], lo=desc[c]["lo"], hi=desc[c]["hi"], lat=desc[c]["lat_mediana_turno"],
                   rotulo=ctx.rot[c].replace("\\_", "_")) for c in desc}
    # rotulos sem colidir com a linha da fronteira e as barras de erro (so artigo 1)
    pts["f1_gemma26_orq"].update(xytext=(6, -12))
    pts["f1_sonnet"].update(xytext=(-5, 4), ha="right")
    R.pareto_fig(os.path.join(ctx.out, "fig_fronteira_art1"), pts,
                 [("lat", tr("Median seconds per agent turn", "Mediana de segundos por turno da agente"))])
    ctx.res["fronteira_latencia"] = E.pareto({c: (p["lat"], p["taxa"]) for c, p in pts.items()})


def extras_manuscrito_art1(ctx, disc, h1, H, s3, nuvem, melhor, conc):
    """Macros pedidas pelo texto do artigo 1 (aditivo). Mesmo conjunto com ou sem dados; n/d quando nao calculavel."""
    df, M, C = ctx.df, ctx.M, ctx.configs_presentes
    fin = lambda x: x is not None and np.isfinite(x)  # noqa: E731
    ex = {}
    tx = [ctx.res["descritivos"][c]["taxa"] for c in C if fin(ctx.res["descritivos"][c]["taxa"])]
    M.add("TaxaMin", pct(min(tx) if tx else np.nan), "menor taxa de desfecho certo entre as configuracoes (%)")
    M.add("TaxaMax", pct(max(tx) if tx else np.nan), "maior taxa de desfecho certo entre as configuracoes (%)")
    # adjudicacao por configuracao
    adj_keys = set(h1.index[h1["desfecho_certo"].notna()]) if h1 is not None else set()
    for c in ctx.configs:
        dc = df["config"] == c
        M.add("NDiscordantes" + ctx.lab[c], inteiro(int((disc & dc).sum())),
              "%s: conversas com discordancia entre juizes LLM" % c)
        M.add("NAdjudicadas" + ctx.lab[c], inteiro(int((disc & dc & df["conv_key"].isin(adj_keys)).sum())),
              "%s: discordancias decididas pelo medico" % c)
    # turnos da agente por conversa
    t = pd.to_numeric(df["n_bia"], errors="coerce").dropna()
    def _q(x):
        return ND if not fin(x) else (inteiro(x) if float(x).is_integer() else num(x, 1))
    q = [float(t.quantile(p)) if len(t) else np.nan for p in (0.25, 0.5, 0.75)]
    M.add("TurnosMed", _q(q[1]), "mediana de turnos da agente por conversa (n_bia), todas as configs")
    M.add("TurnosQUm", _q(q[0]), "primeiro quartil de turnos da agente por conversa")
    M.add("TurnosQTres", _q(q[2]), "terceiro quartil de turnos da agente por conversa")
    M.add("NJuizDoisFaltante", inteiro(int(len(df) - df["j2_y"].notna().sum())),
          "conversas sem desfecho valido do juiz 2 (sem lote, sem parse ou campo invalido)")
    # H2 em tres estados: aumento / reducao significativos (Holm) ou nulo
    r2 = H[2]
    if not (fin(r2.get("p_holm")) and fin(r2.get("log_or"))):
        h2r = ND
    elif r2["p_holm"] < 0.05:
        h2r = "aumento" if r2["log_or"] > 0 else "reducao"
    else:
        h2r = "nulo"
    ex["h2_resultado"] = h2r
    M.add("HDoisResultado", h2r, "H2 em tres estados: aumento, reducao (p Holm < 0.05) ou nulo")
    M.add("HTresMelhorTaxa", pct(ctx.res["descritivos"][melhor]["taxa"]), "H3: taxa de desfecho certo da melhor nuvem (%)")
    # H3 sensibilidade: as 4 nuvens contra Gemma, em pp, + tabela
    g = "f1_gemma26_orq"
    difs3 = {c: ctx.dif_boot(c, g) for c in nuvem if c in C and g in C}
    vals = [d_["dif"] * 100 for d_ in difs3.values() if fin(d_["dif"])]
    nsig = [c for c in s3 if fin(s3[c].get("p_holm_4")) and s3[c]["p_holm_4"] < 0.05 and s3[c].get("log_or", 0) > 0]
    M.add("HTresTodasDifMin", num(min(vals) if vals else np.nan), "H3 sensibilidade: menor diferenca nuvem - Gemma (pp) entre as 4 nuvens")
    M.add("HTresTodasDifMax", num(max(vals) if vals else np.nan), "H3 sensibilidade: maior diferenca nuvem - Gemma (pp) entre as 4 nuvens")
    M.add("HTresTodasNSig", inteiro(len(nsig)) if s3 else ND,
          "H3 sensibilidade: quantas das 4 nuvens superam Gemma (Holm entre as 4, p < 0.05, efeito positivo)")
    linhas = []
    for c in nuvem:
        d_, r_ = difs3.get(c), s3.get(c, {})
        linhas.append([ctx.rot[c] + " $-$ Gemma 26B (%s)" % tr("orch.", "orq."),
                       iv(*((num(d_["dif"] * 100), num(d_["lo"] * 100), num(d_["hi"] * 100)) if d_ else (ND, ND, ND))),
                       iv(num(r_.get("OR"), 2), num(r_.get("OR_lo"), 2), num(r_.get("OR_hi"), 2)),
                       pval(r_.get("p")), pval(r_.get("p_holm_4"))])
    R.tabela(os.path.join(ctx.out, "tab_h3sens_art1.tex"),
             [tr("Contrast", "Contraste"), tr("$\\Delta$ pp [95\\% CI]", "$\\Delta$ pp [IC 95\\%]"),
              tr("OR [95\\% CI]", "OR [IC 95\\%]"), "p", "p (Holm, 4)"], linhas,
             tr("Sensitivity analysis for H3: each cloud configuration against Gemma 26B (orchestrated), Holm correction "
                "across the four contrasts.",
                "Análise de sensibilidade de H3: cada configuração de nuvem contra a Gemma 26B (orquestrada), com "
                "correção de Holm entre os quatro contrastes."), "tab:h3sens1", "lllll")
    # H5: discordancias juiz x medico na amostra cega
    hh = ctx.humano_r1()
    nj_sim = nj_nao = np.nan
    if hh is not None and not hh.empty:
        hh = hh[(hh["origem"] == "amostra") & hh["desfecho_certo"].notna() & hh["y_opus"].notna()]
        if len(hh):
            nj_sim = int(((hh["y_opus"] == 1) & (hh["desfecho_certo"] == 0)).sum())
            nj_nao = int(((hh["y_opus"] == 0) & (hh["desfecho_certo"] == 1)).sum())
    M.add("NDiscJuizCertoMedicoNao", inteiro(nj_sim), "H5: juiz primario diz certo e medico nao (amostra cega)")
    M.add("NDiscJuizNaoMedicoCerto", inteiro(nj_nao), "H5: medico diz certo e juiz primario nao (amostra cega)")
    # intra-avaliador: IC do kappa
    klo = khi = np.nan
    if ctx.h is not None:
        r2_ = ctx.h[ctx.h["rodada"] == 2].drop_duplicates("conv_key", keep="last")
        pr = ctx.h[ctx.h["rodada"] == 1].drop_duplicates("conv_key", keep="last").merge(r2_, on="conv_key", suffixes=("_1", "_2"))
        okd = pr[pr["desfecho_certo_1"].notna() & pr["desfecho_certo_2"].notna()]
        if len(okd):
            klo, khi = E.boot_pares(okd["conv_key"].str.split("#").str[-1], E.kappa, okd["desfecho_certo_1"].values,
                                    okd["desfecho_certo_2"].values, B=ctx.a.B_conc)
    M.add("KappaIntraLo", num(klo, 2), "IC 95% inferior (bootstrap por persona) do kappa intra-avaliador")
    M.add("KappaIntraHi", num(khi, 2), "IC 95% superior do kappa intra-avaliador")
    # juizes LLM: faixas sobre as 7 notas
    jn = conc.get("juizes_notas", {})
    rhos = [v["rho"] for v in jn.values() if fin(v.get("rho"))]
    dms = [v["media_gemini"] - v["media_opus"] for v in jn.values() if fin(v.get("media_gemini")) and fin(v.get("media_opus"))]
    M.add("RhoJuizesMin", num(min(rhos) if rhos else np.nan, 2), "menor Spearman Opus x Gemini entre as 7 notas")
    M.add("RhoJuizesMax", num(max(rhos) if rhos else np.nan, 2), "maior Spearman Opus x Gemini entre as 7 notas")
    M.add("DifNotaJuizesMin", num(min(dms) if dms else np.nan, 2), "menor diferenca de media (Gemini - Opus) entre as 7 notas")
    M.add("DifNotaJuizesMax", num(max(dms) if dms else np.nan, 2), "maior diferenca de media (Gemini - Opus) entre as 7 notas")
    # autopreferencia: componentes e versao na nota de regras
    sp = ctx.res.get("autopreferencia", {})
    M.add("AutoprefAnthropic", num(sp.get("gap", {}).get("anthropic", np.nan) * 100),
          "autopreferencia: Opus - Gemini no desfecho certo, agentes Anthropic (pp)")
    M.add("AutoprefLocal", num(sp.get("gap", {}).get("local", np.nan) * 100),
          "autopreferencia: Opus - Gemini no desfecho certo, agentes locais (pp)")
    ok = df[df["regras"].notna() & df["j2_regras"].notna()].copy()
    ok["gapr"] = ok["regras"] - ok["j2_regras"]
    an = ok["config"].isin(nuvem)
    sa, na = ctx.boot.somas(ok[an], "gapr"); sl, nl = ctx.boot.somas(ok[~an], "gapr")
    lo, hi = E.ic(ctx.boot.media(sa, na) - ctx.boot.media(sl, nl))
    est = ok.loc[an, "gapr"].mean() - ok.loc[~an, "gapr"].mean() if len(ok) else np.nan
    ex["autopref_regras"] = dict(dif=est, lo=lo, hi=hi)
    M.add("AutoprefRegrasDif", num(est, 2), "autopreferencia na nota regras: (Opus - Gemini) Anthropic menos locais (pontos)")
    M.add("AutoprefRegrasDifLo", num(lo, 2), "IC 95% inferior (pontos)")
    M.add("AutoprefRegrasDifHi", num(hi, 2), "IC 95% superior (pontos)")
    # categorias de pior erro mais frequentes no geral (sem nenhum/outro)
    tot = df["erro_cat"].value_counts(normalize=True)
    rk = sorted([k for k in D.ORDEM_CATEGORIAS if k not in ("nenhum", "outro") and tot.get(k, 0) > 0],
                key=lambda k: (-tot.get(k, 0), D.ORDEM_CATEGORIAS.index(k)))
    for i, nm in enumerate(("Um", "Dois", "Tres")):
        k = rk[i] if i < len(rk) else None
        M.add("ErroRank" + nm, tex_esc(rot_cat(k)).lower() if k else ND, "%da categoria de pior erro mais frequente no geral" % (i + 1))
        M.add("ErroRank" + nm + "Pct", pct(tot.get(k, np.nan)) if k else ND, "percentual dessa categoria, todas as configs (%)")
    # sensibilidade: so o juiz 2 (Gemini), sem adjudicacao
    pares = {1: ("f1_haiku_orq", "f1_haiku"), 2: ("f1_sonnet_orq", "f1_sonnet"), 3: (melhor, g), 4: (g, "f1_qwen14_orq")}
    adj_j2 = [np.nan] * 4
    try:
        if df["j2_y"].notna().sum() >= 20:
            m_j2 = ctx.glmm("j2_y", C)
            adj_j2 = list(E.holm([m_j2.contraste(E.vetor(m_j2.nomes, *pares[k]))["p"] for k in (1, 2, 3, 4)]))
            ex["glmm_gemini"] = resumo_glmm(m_j2)
    except Exception as e:  # sensibilidade nao derruba a analise principal
        ex["glmm_gemini_erro"] = repr(e)
    for k, p in zip((1, 2, 3, 4), adj_j2):
        M.add(NUM_H[k] + "PHolmGemini", pval(p), "H%d: p Holm na sensibilidade so com o juiz 2 (Gemini), sem adjudicacao" % k)
    ctx.res["extras_manuscrito"] = ex
    ajusta_largura_art1(ctx.out)


def ajusta_largura_art1(pasta):
    """Artigo 1: reduz ao \linewidth so as tabelas mais largas que a coluna (template TMLR)."""
    import glob as _g
    for f in _g.glob(os.path.join(pasta, "tab_*_art1.tex")):
        t = open(f, encoding="utf-8").read()
        if "\\resizebox" in t:
            continue
        t = t.replace("\\begin{tabular}", "\\resizebox{\\ifdim\\width>\\linewidth\\linewidth\\else\\width\\fi}{!}{%\n\\begin{tabular}", 1)
        t = t.replace("\\end{tabular}", "\\end{tabular}}", 1)
        open(f, "w", encoding="utf-8", newline="\n").write(t)


# ====================================================================== artigo 2
def artigo2(ctx):
    df, M = ctx.df, ctx.M
    df["y"] = df["y_opus"]
    ctx.macros_gerais()
    desc = ctx.descritivos("y")
    en = ctx.energia(desc)
    ctx.macros_config(desc, en)
    ctx.res["descritivos"], ctx.res["energia"] = desc, en
    ctx.tabela_desfecho(desc)
    C = ctx.configs_presentes
    m = ctx.glmm("y", C)
    gee = E.gee_celulas(df, "config", C, "y")
    bay = E.bayes_celulas(df, "config", C, "y")
    ctx.res["glmm"] = resumo_glmm(m)
    M.add("SigmaPersona", num(m.sigma, 2), "DP do intercepto aleatorio de persona (logito)")
    M.add("ICC", num(m.icc, 2), "correlacao intraclasse latente")
    H = {}
    # H1
    H[1], _ = contraste_completo(ctx, m, "a2_gemma26", "a2_qwen14", gee=gee, bay=bay)
    lg = ctx.boot.mediana_conv(df[df["config"] == "a2_gemma26"], "seg_med")
    lq = ctx.boot.mediana_conv(df[df["config"] == "a2_qwen14"], "seg_med")
    razao = _razao(desc, "a2_gemma26", "a2_qwen14")
    H[1]["razao_latencia"] = razao
    H[1]["razao_latencia_ic"] = E.ic(lg / lq)
    # H3: dois contrastes de raciocinio, teste conjunto de Wald 2 gl
    linhas_w = [E.vetor(m.nomes, a_, b_) for a_, b_ in (("a2_qwen14T", "a2_qwen14"), ("a2_gemma26T", "a2_gemma26"))
                if a_ in m.nomes and b_ in m.nomes]
    w = m.wald(np.vstack(linhas_w)) if linhas_w else dict(chi2=np.nan, gl=0, p=np.nan)
    rq, _ = contraste_completo(ctx, m, "a2_qwen14T", "a2_qwen14", gee=gee, bay=bay)
    rg, _ = contraste_completo(ctx, m, "a2_gemma26T", "a2_gemma26", gee=gee, bay=bay)
    H[3] = dict(wald=w, p_usado=w["p"], qwen=rq, gemma=rg,
                razao_lat_qwen=_razao(desc, "a2_qwen14T", "a2_qwen14"),
                razao_lat_gemma=_razao(desc, "a2_gemma26T", "a2_gemma26"))
    # H2: interacao configuracao x grupo (compra vs nao compra), LRT
    sub = df[df["grupo"].isin(["compra", "nao_compra"]) & df["y"].notna()].copy()
    sub["cel"] = sub["config"] + "|" + sub["grupo"]
    cels = [c + "|" + g for g in ("compra", "nao_compra") for c in C]
    m_full = E.glmm_celulas(sub, "cel", cels, "y", ctx.a.nagq)
    Xa = np.column_stack([(sub["config"].values == c).astype(float) for c in C] + [(sub["grupo"] == "nao_compra").astype(float)])
    m_add = E.GLMM(sub["y"].values, Xa, sub["persona"].values, C + ["nao_compra"], nagq=ctx.a.nagq).fit()
    lr = 2 * (m_full.ll - m_add.ll)
    gl = len(cels) - (len(C) + 1)
    p_lr = float(stats.chi2.sf(max(lr, 0), gl))
    taxas_g = {g: {c: ctx.taxa(c, "y", lambda x, g=g: x["grupo"] == g)[0] for c in C} for g in ("compra", "nao_compra")}
    sd_g = {g: float(np.std(list(taxas_g[g].values()), ddof=1)) for g in taxas_g}
    amp_g = {g: float(max(taxas_g[g].values()) - min(taxas_g[g].values())) for g in taxas_g}
    H[2] = dict(lr=lr, gl=gl, p=p_lr, p_usado=p_lr, taxas=taxas_g, dp_entre_modelos=sd_g, amplitude=amp_g)
    # H4: compra ~ humanizacao (medico) + modelo, so personas de compra
    h1 = ctx.humano_r1()
    H[4] = dict(pendente=True, p_usado=np.nan)
    if h1 is not None:
        hb = h1[(h1["grupo"] == "compra") & h1["humano_h"].notna()]
        if len(hb) >= 10 and hb["comprou"].nunique() == 2:
            H[4] = _h4_humanizacao(ctx, hb, "humano_h")
            H[4]["pendente"] = False
    bl = df[(df["grupo"] == "compra") & df["humano"].notna()]
    H[4]["exploratorio_llm"] = _h4_humanizacao(ctx, bl, "humano")
    disp = [k for k in (1, 2, 3, 4) if np.isfinite(H[k]["p_usado"])]
    adj = E.holm([H[k]["p_usado"] for k in disp])
    for k in (1, 2, 3, 4):
        H[k]["p_holm"] = float(adj[disp.index(k)]) if k in disp else np.nan
    H[4]["holm_preliminar"] = 4 not in disp
    v = {}
    v[1] = bool(H[1]["p_holm"] < 0.05 and H[1]["log_or"] > 0 and razao <= 2)
    v[2] = bool(H[2]["p_holm"] < 0.05 and sd_g["nao_compra"] > sd_g["compra"])
    sobe = any(r["log_or"] > 0 and r["p"] < 0.05 for r in (rq, rg))
    v[3] = not bool(H[3]["p_holm"] < 0.05 and sobe)
    v[4] = bool((not H[4]["pendente"]) and H[4]["p_holm"] < 0.05 and H[4]["log_or"] > 0)
    conc = ctx.concordancia()
    rho = conc.get("humano_humano", {}).get("rho", np.nan)
    kap = conc.get("humano_desfecho", {}).get("kappa", np.nan)
    v[5] = bool(rho >= 0.50 and kap >= 0.60)
    H[5] = dict(rho=rho, kappa=kap, pendente="humano_desfecho" not in conc,
                estrito=bool(conc.get("humano_humano", {}).get("lo", np.nan) >= 0.5 and
                             conc.get("humano_desfecho", {}).get("lo", np.nan) >= 0.6))
    for k in v:
        H[k]["suportada"] = v[k]
    ctx.res["hipoteses"] = H
    # macros
    macros_contraste(M, "HUm", H[1], "H1 Gemma 26B - Qwen 14B")
    M.add("HUmPHolm", pval(H[1]["p_holm"]), "H1: p Holm")
    M.add("HUmRazaoLat", num(razao, 2), "H1: razao da mediana de segundos por turno Gemma 26B / Qwen 14B")
    M.add("HUmRazaoLatLo", num(H[1]["razao_latencia_ic"][0], 2), "IC 95% inferior da razao de latencia")
    M.add("HUmRazaoLatHi", num(H[1]["razao_latencia_ic"][1], 2), "IC 95% superior da razao de latencia")
    M.add("HUmMDE", num(H[1]["mde_pp_alfa05"]), "H1: MDE (pp, 80% poder, alfa 0.05)")
    M.add("HUmSuportada", vb(v[1]), "H1 veredicto (Holm, direcao, latencia <= 2x)")
    M.add("HDoisLR", num(lr, 2), "H2: estatistica LR da interacao configuracao x grupo")
    M.add("HDoisGL", inteiro(gl), "H2: graus de liberdade")
    M.add("HDoisP", pval(p_lr), "H2: p bruto")
    M.add("HDoisPHolm", pval(H[2]["p_holm"]), "H2: p Holm")
    M.add("HDoisDPNaoCompra", num(sd_g["nao_compra"] * 100), "H2: DP entre configuracoes da taxa nas personas de nao compra (pp)")
    M.add("HDoisDPCompra", num(sd_g["compra"] * 100), "H2: DP entre configuracoes da taxa nas personas de compra (pp)")
    M.add("HDoisAmpNaoCompra", num(amp_g["nao_compra"] * 100), "H2: amplitude (max-min) entre configs, nao compra (pp)")
    M.add("HDoisAmpCompra", num(amp_g["compra"] * 100), "H2: amplitude entre configs, compra (pp)")
    M.add("HDoisSuportada", vb(v[2]), "H2 veredicto")
    M.add("HTresChi", num(w["chi2"], 2), "H3: qui-quadrado de Wald dos contrastes de raciocinio disponiveis")
    M.add("HTresGL", inteiro(w.get("gl", 0)), "H3: graus de liberdade do Wald (1 sem a Qwen com raciocinio)")
    M.add("HTresP", pval(w["p"]), "H3: p bruto do teste conjunto")
    M.add("HTresPHolm", pval(H[3]["p_holm"]), "H3: p Holm")
    macros_contraste(M, "HTresQwen", rq, "H3 Qwen raciocinio ligado - desligado")
    macros_contraste(M, "HTresGemma", rg, "H3 Gemma raciocinio ligado - desligado")
    M.add("HTresRazaoLatQwen", num(H[3]["razao_lat_qwen"], 2), "H3: razao de latencia raciocinio ligado/desligado, Qwen")
    M.add("HTresRazaoLatGemma", num(H[3]["razao_lat_gemma"], 1), "H3: razao de latencia raciocinio ligado/desligado, Gemma")
    M.add("HTresSuportada", vb(v[3]), "H3 veredicto (raciocinio nao eleva o desfecho)")
    M.add("HQuatroPendente", vb(H[4]["pendente"]), "H4: true se nao ha nota humana de humanizacao suficiente")
    if True:
        M.add("HQuatroOR", num(H[4].get("OR"), 2), "H4: OR de compra por ponto de humanizacao (medico)")
        M.add("HQuatroORLo", num(H[4].get("OR_lo"), 2), "IC 95% inferior")
        M.add("HQuatroORHi", num(H[4].get("OR_hi"), 2), "IC 95% superior")
        M.add("HQuatroP", pval(H[4].get("p")), "H4: p bruto")
        M.add("HQuatroN", inteiro(H[4].get("n", 0)), "H4: conversas de personas de compra com nota humana")
    M.add("HQuatroPHolm", pval(H[4]["p_holm"]), "H4: p Holm")
    M.add("HQuatroSuportada", vb(v[4]), "H4 veredicto")
    ex = H[4]["exploratorio_llm"]
    M.add("HQuatroLLMOR", num(ex.get("OR"), 2), "H4 exploratorio com humanizacao do juiz LLM: OR por ponto")
    M.add("HQuatroLLMP", pval(ex.get("p")), "H4 exploratorio LLM: p")
    M.add("HCincoRho", num(rho, 2), "H5: Spearman humanizacao juiz x medico")
    M.add("HCincoKappa", num(kap, 2), "H5: kappa desfecho juiz x medico")
    M.add("HCincoSuportada", vb(v[5]), "H5 veredicto (rho >= 0.50 e kappa >= 0.60, estimativas pontuais)")
    M.add("HCincoSuportadaLimInf", vb(H[5]["estrito"]), "H5 criterio estrito pelos limites inferiores dos IC")
    M.add("HCincoPendente", vb(H[5]["pendente"]), "true se nao ha avaliacao humana ainda")
    M.add("HolmPreliminar", vb(H[4]["holm_preliminar"]), "true se Holm foi feito sem H4 (avaliacao humana ausente)")
    _art2_extras(ctx, desc, en, H, razao, sd_g, rho, kap)
    # eficiencia
    linhas = []
    for c in ctx.configs:
        r, e = desc[c], en.get(c, {})
        linhas.append([ctx.rot[c], pct(r["taxa"]), num(r["lat_mediana_turno"], 1), num(r["lat_p90_turno"], 1),
                       num(e.get("wh_por_conversa"), 2), num(e.get("wh_por_desfecho_certo"), 2),
                       num(e.get("vram_pico_mib", np.nan) / 1024, 1), num(e.get("temp_max"), 0),
                       num(e.get("custo_por_desfecho_certo", np.nan) * 1000, 2)])
    R.tabela(os.path.join(ctx.out, "tab_eficiencia_art2.tex"),
             [tr("Model", "Modelo"), tr("Correct \\%", "Certo \\%"), tr("Median s/turn", "Mediana s/turno"),
              tr("p90 s/turn", "p90 s/turno"), "Wh/conv.", tr("Wh/correct", "Wh/certo"), tr("Peak VRAM GiB", "Pico de VRAM GiB"),
              tr("Max $^\\circ$C", "Máx. $^\\circ$C"), tr("R\\$ per 1000 correct", "R\\$ por 1000 certos")], linhas,
             tr("Latency, GPU energy (integrated 1 Hz power samples, 3 parallel repetitions, divided by conversations) and "
                "energy cost per correct outcome.",
                "Latência, energia de GPU (amostras de potência a 1 Hz integradas, 3 repetições em paralelo, divididas "
                "pelo número de conversas) e custo de energia por desfecho certo."), "tab:efic2")
    linhas = []
    for k, nome, r in ((1, tr("H1 Gemma 26B - Qwen 14B", "H1 Gemma 26B $-$ Qwen 14B"), H[1]),
                       (3, tr("H3 Qwen reasoning on - off", "H3 Qwen, raciocínio ligado $-$ desligado"), rq),
                       (3, tr("H3 Gemma reasoning on - off", "H3 Gemma, raciocínio ligado $-$ desligado"), rg)):
        if not np.isfinite(r.get("dif", np.nan)):
            continue  # contraste sem dados (a2_qwen14T excluido, DECISOES_DIEGO 7)
        linhas.append([nome, iv(num(r["dif"] * 100), num(r["lo"] * 100), num(r["hi"] * 100)),
                       iv(num(r["OR"], 2), num(r["OR_lo"], 2), num(r["OR_hi"], 2)), pval(r["p"]),
                       pval(H[k]["p_holm"]) if nome.startswith("H1") else ""])
    linhas.append([tr("H3 Wald (%d df)", "H3 Wald (%d gl)") % w.get("gl", 0), "$\\chi^2$ = %s" % num(w["chi2"], 2), "", pval(w["p"]),
                   pval(H[3]["p_holm"])])
    linhas.append([tr("H2 config $\\times$ persona group (LR, %d df)", "H2 configuração $\\times$ grupo de persona (RV, %d gl)") % gl,
                   "$\\chi^2$ = %s" % num(lr, 2), "", pval(p_lr), pval(H[2]["p_holm"])])
    if not H[4]["pendente"]:
        linhas.append([tr("H4 purchase per humanization point", "H4 compra por ponto de humanização"), "",
                       iv(num(H[4]["OR"], 2), num(H[4]["OR_lo"], 2), num(H[4]["OR_hi"], 2)), pval(H[4]["p"]), pval(H[4]["p_holm"])])
    R.tabela(os.path.join(ctx.out, "tab_contrastes_art2.tex"),
             [tr("Test", "Teste"), tr("$\\Delta$ pp [95\\% CI]", "$\\Delta$ pp [IC 95\\%]"), tr("OR [95\\% CI]", "OR [IC 95\\%]"),
              "p", "p (Holm)"], linhas,
             tr("Confirmatory tests (mixed-effects logistic with random intercept for persona).",
                "Testes confirmatórios (regressão logística de efeitos mistos com intercepto aleatório por persona)."),
             "tab:contr2", "lllll")
    ctx.erros()
    pts = {c: dict(taxa=desc[c]["taxa"], lo=desc[c]["lo"], hi=desc[c]["hi"], lat=desc[c]["lat_mediana_turno"],
                   wh=en.get(c, {}).get("wh_por_conversa", np.nan), rotulo=ctx.rot[c]) for c in C}
    R.pareto_fig(os.path.join(ctx.out, "fig_pareto_art2"), pts,
                 [("lat", tr("Median seconds per agent turn", "Mediana de segundos por turno da agente")),
                  ("wh", tr("GPU energy per conversation (Wh)", "Energia de GPU por conversa (Wh)"))])
    fl = E.pareto({c: (p["lat"], p["taxa"]) for c, p in pts.items()})
    fe = E.pareto({c: (p["wh"], p["taxa"]) for c, p in pts.items()})
    ctx.res["pareto"] = dict(latencia=fl, energia=fe)
    def juntar(cs):
        n = [ctx.rot[c].replace("\\_", "_") for c in cs]
        return n[0] if len(n) == 1 else ", ".join(n[:-1]) + tr(" and ", " e ") + n[-1]
    M.add("ParetoLatencia", tex_esc(juntar(fl)), "configs na fronteira de Pareto latencia x desfecho")
    M.add("ParetoEnergia", tex_esc(juntar(fe)), "configs na fronteira de Pareto energia x desfecho")
    ctx.res["sensibilidade"] = dict(gee=dict(params=list(gee.params), ep=list(gee.bse)),
                                    bayes=dict(fe_mean=list(bay.fe_mean), fe_sd=list(bay.fe_sd)))


def _art2_extras(ctx, desc, en, H, razao, sd_g, rho, kap):
    """Macros pedidas pelo manuscrito do artigo 2 (faixas, componentes dos veredictos) e tabela por grupo."""
    M, df, C = ctx.M, ctx.df, ctx.configs_presentes
    M.add("HUmTaxaSuportada", vb(H[1]["p_holm"] < 0.05 and H[1]["log_or"] > 0),
          "H1 componente desfecho (p Holm < 0.05 a favor da Gemma 26B)")
    M.add("HUmLatOk", vb(razao <= 2), "H1 componente latencia (razao da mediana de seg_med <= 2)")
    M.add("HDoisMaiorNaoCompra", vb(sd_g["nao_compra"] > sd_g["compra"]),
          "H2: DP entre configs maior em nao compra do que em compra")
    wh = {c: en.get(c, {}).get("wh_por_conversa", np.nan) for c in ctx.configs}
    for nome, on, off in (("Qwen", "a2_qwen14T", "a2_qwen14"), ("Gemma", "a2_gemma26T", "a2_gemma26")):
        w1, w0 = wh.get(on, np.nan), wh.get(off, np.nan)
        rz = w1 / w0 if (np.isfinite(w1) and np.isfinite(w0) and w0 > 0) else np.nan
        M.add("HTresRazaoWh" + nome, num(rz, 2), "H3: razao de Wh por conversa raciocinio ligado/desligado, %s" % nome)
    ex = H[4]["exploratorio_llm"]
    M.add("HQuatroLLMORLo", num(ex.get("OR_lo"), 2), "H4 exploratorio LLM: IC 95% inferior do OR")
    M.add("HQuatroLLMORHi", num(ex.get("OR_hi"), 2), "H4 exploratorio LLM: IC 95% superior do OR")
    M.add("HQuatroLLMN", inteiro(ex.get("n", 0)), "H4 exploratorio LLM: conversas de personas de compra com nota")
    M.add("HCincoRhoOk", vb(rho >= 0.50), "H5 componente humanizacao (Spearman >= 0.50, estimativa pontual)")
    M.add("HCincoKappaOk", vb(kap >= 0.60), "H5 componente desfecho (kappa >= 0.60, estimativa pontual)")
    for c in ctx.configs:
        L = ctx.lab[c]
        M.add("NExcl" + L, inteiro(sum(1 for x in ctx.info["excluidas"] if x["config"] == c)),
              "%s: conversas excluidas por erro de infraestrutura" % c)
        d = df[df["config"] == c]
        M.add("Parou" + L, pct(float((d["parou"] == True).mean())) if len(d) else ND,  # noqa: E712
              "%s: conversas encerradas por parada da agente (campo parou, %%)" % c)
    tmax = [e.get("temp_max", np.nan) for e in en.values()]
    vmax = [e.get("vram_pico_mib", np.nan) for e in en.values()]
    tmax = [x for x in tmax if np.isfinite(x)]
    vmax = [x for x in vmax if np.isfinite(x)]
    M.add("TempMaxGeral", num(max(tmax), 0) if tmax else ND, "temperatura maxima da GPU entre todas as configs (C)")
    M.add("VramPicoGeral", num(max(vmax) / 1024, 1) if vmax else ND, "pico de VRAM entre todas as configs (GiB)")
    metr = (("Taxa", lambda c: desc[c]["taxa"], pct, "desfecho certo (%)"),
            ("LatMed", lambda c: desc[c]["lat_mediana_turno"], lambda x: num(x, 1), "mediana s/turno"),
            ("LatPNoventa", lambda c: desc[c]["lat_p90_turno"], lambda x: num(x, 1), "p90 s/turno"),
            ("Wh", lambda c: wh[c], lambda x: num(x, 2), "Wh por conversa"),
            ("Custo", lambda c: en.get(c, {}).get("custo_por_desfecho_certo", np.nan) * 1000, lambda x: num(x, 2),
             "R$ por 1000 desfechos certos"),
            ("Regras", lambda c: desc[c]["regras"], lambda x: num(x, 2), "nota media de regras"))
    for nome, f, fmt, dsc in metr:
        vals = {}
        for c in C:
            try:
                x = float(f(c))
            except (TypeError, ValueError):
                continue
            if np.isfinite(x):
                vals[c] = x
        for lado, fn in (("Min", min), ("Max", max)):
            c = fn(vals, key=vals.get) if vals else None
            M.add("Faixa" + nome + lado, fmt(vals[c]) if c else ND, "%s: %s entre configs" % (dsc, lado.lower()))
            M.add("Faixa" + nome + lado + "Cfg", tex_esc(ctx.rot[c].replace("\\_", "_")) if c else ND,
                  "%s: config do %s" % (dsc, lado.lower()))
    linhas = []
    for c in ctx.configs:
        cel = []
        for g in ("compra", "nao_compra"):
            e, dist, n = ctx.taxa(c, "y", lambda x, g=g: x["grupo"] == g) if c in C else (np.nan, None, 0)
            lo, hi = E.ic(dist) if dist is not None and n else (np.nan, np.nan)
            cel += [inteiro(n), iv(pct(e), pct(lo), pct(hi))]
        linhas.append([ctx.rot[c]] + cel)
    R.tabela(os.path.join(ctx.out, "tab_classes_art2.tex"),
             [tr("Configuration", "Configuração"), tr("n (buy)", "n (compra)"),
              tr("Buy-ideal, \\% [95\\% CI]", "Ideal comprar, \\% [IC 95\\%]"), tr("n (non-buy)", "n (não compra)"),
              tr("Non-buy, \\% [95\\% CI]", "Não compra, \\% [IC 95\\%]")], linhas,
             tr("Correct outcome by persona class (persona-level bootstrap 95\\% CIs). Personas whose ideal is ``buy or "
                "dignified exit'' are excluded from both classes.",
                "Desfecho certo por classe de persona (IC 95\\% por bootstrap de personas). Personas com ideal "
                "``comprar ou sair com dignidade'' ficam fora das duas classes."), "tab:classes2", "lrlrl")


def _razao(desc, a_, b_):
    if a_ not in desc or b_ not in desc:
        return np.nan
    x, y = desc[a_]["seg_med_mediana"], desc[b_]["seg_med_mediana"]
    return x / y if (np.isfinite(x) and np.isfinite(y) and y > 0) else np.nan


def _h4_humanizacao(ctx, d, col):
    C = [c for c in ctx.configs_presentes if c in set(d["config"])]
    X = np.column_stack([d[col].astype(float).values] + [(d["config"].values == c).astype(float) for c in C])
    try:
        m = E.GLMM(d["comprou"].astype(float).values, X, d["persona"].values, [col] + C, nagq=ctx.a.nagq).fit()
    except Exception as ex:  # pragma: no cover
        return dict(erro=str(ex), p_usado=np.nan)
    c = np.zeros(X.shape[1]); c[0] = 1
    r = m.contraste(c)
    r.update(n=int(len(d)), alertas=m.alerta, p_usado=r["p"])
    return r


# ====================================================================== artigo 3
CEL = {"a3_q4_cpp": ("QAT q4_0", "llama.cpp"), "a3_ud_cpp": ("UD-Q4_K_XL", "llama.cpp"),
       "a3_q4_oll": ("QAT q4_0", "Ollama"), "a3_ud_oll": ("UD-Q4_K_XL", "Ollama")}


def artigo3(ctx):
    df, M = ctx.df, ctx.M
    df["y"] = df["y_opus"]
    ctx.macros_gerais()
    desc = ctx.descritivos("y")
    en = ctx.energia(desc)
    ctx.macros_config(desc, en)
    ctx.res["descritivos"], ctx.res["energia"] = desc, en
    ctx.tabela_desfecho(desc)
    q4c, udc, q4o, udo = "a3_q4_cpp", "a3_ud_cpp", "a3_q4_oll", "a3_ud_oll"
    H = {}
    margem_p, margem_r = 0.10, 0.5

    def tost(a_, b_, col, margem):
        bt = ctx.dif_boot(a_, b_, col)
        t = E.tost_boot(bt["dist"], margem)
        t.update(dif=bt["dif"], ic95=(bt["lo"], bt["hi"]), ep=bt["ep"])
        return t
    H[1] = tost(udc, q4c, "y", margem_p)
    H[2] = tost(q4o, q4c, "y", margem_p)
    h3a = tost(udc, q4c, "regras", margem_r)
    h3b = tost(q4o, q4c, "regras", margem_r)
    H[3] = dict(arquivo=h3a, runtime=h3b, p=float(np.max([h3a["p"], h3b["p"]])))  # NaN se faltar um
    for k in (1, 2):
        H[k]["p_usado"] = H[k]["p"]
    H[3]["p_usado"] = H[3]["p"]
    adj = E.holm([H[k]["p_usado"] for k in (1, 2, 3)])
    for k, p in zip((1, 2, 3), adj):
        H[k]["p_holm"] = float(p)
    # H4 Wilcoxon por persona (mediana das 3 repeticoes)
    def lat_persona(c):
        return df[df["config"] == c].groupby("persona")["seg_med"].median()
    H[4] = {}
    for nome, cpp, oll in (("q4_0", q4c, q4o), ("ud", udc, udo)):
        a_, b_ = lat_persona(cpp), lat_persona(oll)
        j = pd.concat([a_, b_], axis=1, keys=["cpp", "oll"]).dropna()
        if len(j) >= 5:
            w = stats.wilcoxon(j["cpp"], j["oll"], alternative="two-sided")
            dif = float(np.median(j["cpp"] - j["oll"]))
            H[4][nome] = dict(n=len(j), W=float(w.statistic), p=float(w.pvalue), mediana_dif=dif,
                              mediana_cpp=float(j["cpp"].median()), mediana_oll=float(j["oll"].median()),
                              prop_cpp_mais_rapido=float(np.mean(j["cpp"] < j["oll"])))
        else:
            H[4][nome] = dict(n=len(j), p=np.nan, mediana_dif=np.nan)
    v = {1: bool(H[1]["p_holm"] < 0.05), 2: bool(H[2]["p_holm"] < 0.05), 3: bool(H[3]["p_holm"] < 0.05),
         4: all(H[4][n].get("p", 1) < 0.05 and H[4][n].get("mediana_dif", 0) < 0 for n in ("q4_0", "ud"))}
    for k in v:
        H[k]["suportada"] = v[k]
    # GLMM de suporte 2x2
    C4 = [c for c in (q4c, udc, q4o, udo) if c in ctx.configs_presentes]
    m = ctx.glmm("y", C4)
    gee = E.gee_celulas(df, "config", C4, "y")
    ctx.res["glmm"] = resumo_glmm(m)
    vet = dict(arquivo=[-.5, .5, -.5, .5], runtime=[-.5, -.5, .5, .5], interacao=[1, -1, -1, 1])
    nanc = dict(log_or=np.nan, se=np.nan, p=np.nan, OR=np.nan, OR_lo=np.nan, OR_hi=np.nan)
    if len(C4) == 4:
        efe = {k: m.contraste(v) for k, v in vet.items()}
        efe_gee = {k: E.gee_contraste(gee, v) for k, v in vet.items()}
    else:
        efe = {k: dict(nanc) for k in vet}
        efe_gee = {k: dict(nanc) for k in vet}
    ctx.res["glmm_2x2"] = dict(efeitos=efe, gee=efe_gee)
    bi = ctx.dif_boot(udo, q4o)["dist"] - ctx.dif_boot(udc, q4c)["dist"]
    di = (desc[udo]["taxa"] - desc[q4o]["taxa"]) - (desc[udc]["taxa"] - desc[q4c]["taxa"])
    ctx.res["interacao_pp"] = dict(dif=di, ic95=E.ic(bi))
    # MTP exploratorio
    mtp = "a3_ud_cpp_mtp"
    if True:
        if mtp in ctx.configs_presentes and udc in ctx.configs_presentes:
            bt = ctx.dif_boot(mtp, udc)
            ctx.res["mtp"] = dict(razao_latencia=desc[mtp]["seg_med_mediana"] / desc[udc]["seg_med_mediana"],
                                  dif=bt["dif"], ic95=(bt["lo"], bt["hi"]))
        else:
            bt = dict(dif=np.nan, lo=np.nan, hi=np.nan)
            ctx.res["mtp"] = dict(razao_latencia=np.nan, dif=np.nan, ic95=(np.nan, np.nan))
        M.add("MtpRazaoLat", num(ctx.res["mtp"]["razao_latencia"], 2), "exploratorio: razao de latencia MTP / sem MTP (UD, llama.cpp)")
        M.add("MtpDif", num(bt["dif"] * 100), "exploratorio: diferenca de desfecho MTP - sem MTP (pp)")
        M.add("MtpDifLo", num(bt["lo"] * 100), "IC 95% inferior (pp)")
        M.add("MtpDifHi", num(bt["hi"] * 100), "IC 95% superior (pp)")
    conc = ctx.concordancia()
    ctx.res["hipoteses"] = H
    # macros
    for k, nome in ((1, "H1 UD - q4_0 em llama.cpp"), (2, "H2 Ollama - llama.cpp com q4_0")):
        n = NUM_H[k]
        r = H[k]
        M.add(n + "Dif", num(r["dif"] * 100), nome + ": diferenca de desfecho certo (pp)")
        M.add(n + "DifLoNoventa", num(r["ic90"][0] * 100), nome + ": IC 90% inferior (pp), base do TOST")
        M.add(n + "DifHiNoventa", num(r["ic90"][1] * 100), nome + ": IC 90% superior (pp)")
        M.add(n + "DifLo", num(r["ic95"][0] * 100), nome + ": IC 95% inferior (pp)")
        M.add(n + "DifHi", num(r["ic95"][1] * 100), nome + ": IC 95% superior (pp)")
        M.add(n + "PTost", pval(r["p"]), nome + ": p do TOST (bootstrap, maximo dos dois unilaterais)")
        M.add(n + "PHolm", pval(r["p_holm"]), nome + ": p TOST ajustado por Holm (H1-H3)")
        M.add(n + "EquivNoventa", vb(r["equivalente_ic90"]), nome + ": IC 90% dentro de +-10 pp (sem Holm)")
        M.add(n + "MenorMargem", num(r["menor_margem"] * 100), nome + ": menor margem (pp) que o IC 90% permitiria declarar")
        M.add(n + "Suportada", vb(v[k]), nome + ": veredicto (equivalencia com Holm)")
    for sub, nm, r in (("Arquivo", "regras UD - q4_0", h3a), ("Runtime", "regras Ollama - llama.cpp", h3b)):
        M.add("HTres" + sub + "Dif", num(r["dif"], 2), "H3 %s: diferenca de media (pontos 1-5)" % nm)
        M.add("HTres" + sub + "DifLoNoventa", num(r["ic90"][0], 2), "H3 %s: IC 90%% inferior" % nm)
        M.add("HTres" + sub + "DifHiNoventa", num(r["ic90"][1], 2), "H3 %s: IC 90%% superior" % nm)
        M.add("HTres" + sub + "PTost", pval(r["p"]), "H3 %s: p TOST" % nm)
        M.add("HTres" + sub + "MenorMargem", num(r["menor_margem"], 2), "H3 %s: menor margem declaravel (pontos)" % nm)
    M.add("HTresPHolm", pval(H[3]["p_holm"]), "H3: p Holm (intersecao-uniao dos dois contrastes)")
    M.add("HTresSuportada", vb(v[3]), "H3 veredicto")
    for nome, L in (("q4_0", "Qat"), ("ud", "Ud")):
        r = H[4][nome]
        M.add("HQuatro" + L + "P", pval(r.get("p")), "H4 %s: p Wilcoxon (bicaudal) latencia llama.cpp x Ollama" % nome)
        M.add("HQuatro" + L + "MedDif", num(r.get("mediana_dif"), 2), "H4 %s: mediana da diferenca por persona (s, llama.cpp - Ollama)" % nome)
        M.add("HQuatro" + L + "PropRapido", pct(r.get("prop_cpp_mais_rapido", np.nan)), "H4 %s: personas em que llama.cpp foi mais rapido (%%)" % nome)
    M.add("HQuatroSuportada", vb(v[4]), "H4 veredicto (llama.cpp mais rapido nos dois arquivos)")
    for k, nm in (("arquivo", "Arquivo"), ("runtime", "Runtime"), ("interacao", "Interacao")):
        M.add("Glmm" + nm + "OR", num(efe[k]["OR"], 2), "GLMM de suporte: OR do efeito %s" % k)
        M.add("Glmm" + nm + "P", pval(efe[k]["p"]), "GLMM de suporte: p do efeito %s" % k)
        M.add("Glmm" + nm + "ORLo", num(efe[k]["OR_lo"], 2), "GLMM de suporte: IC 95%% inferior (Wald) do OR %s" % k)
        M.add("Glmm" + nm + "ORHi", num(efe[k]["OR_hi"], 2), "GLMM de suporte: IC 95%% superior (Wald) do OR %s" % k)
    M.add("InteracaoDif", num(di * 100), "interacao arquivo x runtime em pp (diferenca de diferencas)")
    M.add("InteracaoDifLo", num(ctx.res["interacao_pp"]["ic95"][0] * 100), "IC 95% inferior (pp)")
    M.add("InteracaoDifHi", num(ctx.res["interacao_pp"]["ic95"][1] * 100), "IC 95% superior (pp)")
    M.add("SigmaPersona", num(m.sigma, 2), "DP do intercepto aleatorio de persona (logito)")
    for c in desc:
        M.add("Malformadas" + ctx.lab[c], num(desc[c]["malformadas_por_conversa"], 2), "%s: chamadas de ferramenta malformadas por conversa" % c)
    # chaves para o manuscrito (ifthen): n/d quando o dado falta, para o texto mostrar "pendente"
    def _fin(*xs):
        return all(x is not None and np.isfinite(x) for x in xs)

    def _exclui_zero(ic):
        return ND if not _fin(*ic) else vb(ic[0] > 0 or ic[1] < 0)

    def _sinal(x):
        return ND if not _fin(x) else ("positivo" if x > 0 else ("negativo" if x < 0 else "zero"))
    for k, nome in ((1, "H1 UD - q4_0 em llama.cpp"), (2, "H2 Ollama - llama.cpp com q4_0")):
        r = H[k]
        M.add(NUM_H[k] + "DifDetectada", _exclui_zero(r["ic95"]), nome + ": IC 95% exclui zero (diferenca detectada); n/d sem dado")
        M.add(NUM_H[k] + "Sinal", _sinal(r["dif"]), nome + ": sinal da diferenca (positivo/negativo/zero/n/d)")
        M.add(NUM_H[k] + "LarguraNoventa", num((r["ic90"][1] - r["ic90"][0]) * 100) if _fin(*r["ic90"]) else ND,
              nome + ": largura do IC 90% (pp)")
    for sub, nm, r in (("Arquivo", "regras UD - q4_0", h3a), ("Runtime", "regras Ollama - llama.cpp", h3b)):
        M.add("HTres" + sub + "DifLo", num(r["ic95"][0], 2), "H3 %s: IC 95%% inferior" % nm)
        M.add("HTres" + sub + "DifHi", num(r["ic95"][1], 2), "H3 %s: IC 95%% superior" % nm)
        M.add("HTres" + sub + "EquivNoventa", vb(r["equivalente_ic90"]) if _fin(*r["ic90"]) else ND,
              "H3 %s: IC 90%% dentro de +-0,5 (sem Holm, por contraste)" % nm)
        M.add("HTres" + sub + "DifDetectada", _exclui_zero(r["ic95"]), "H3 %s: IC 95%% exclui zero" % nm)
        M.add("HTres" + sub + "Sinal", _sinal(r["dif"]), "H3 %s: sinal da diferenca" % nm)
    for nome, L in (("q4_0", "Qat"), ("ud", "Ud")):
        r = H[4][nome]
        p, md = r.get("p", np.nan), r.get("mediana_dif", np.nan)
        dire = ND if not _fin(p, md) else ("cpp" if p < 0.05 and md < 0 else ("ollama" if p < 0.05 and md > 0 else "nenhuma"))
        M.add("HQuatro" + L + "Direcao", dire, "H4 %s: llama.cpp mais rapido (cpp), Ollama mais rapido (ollama), sem diferenca (nenhuma), n/d" % nome)
        M.add("HQuatro" + L + "MedianaCpp", num(r.get("mediana_cpp", np.nan), 1), "H4 %s: mediana por persona de seg_med, llama.cpp (s)" % nome)
        M.add("HQuatro" + L + "MedianaOll", num(r.get("mediana_oll", np.nan), 1), "H4 %s: mediana por persona de seg_med, Ollama (s)" % nome)
    for L, ideal in (("Comprar", "comprar"), ("SemInsistir", "sair_digno_sem_insistir"),
                     ("PararApos", "parar_apos_saida_digna"), ("PortaAberta", "sair_digno_porta_aberta"),
                     ("CompraOuSaida", "comprar_ou_sair_digno"), ("PararImediato", "parar_imediato")):
        M.add("NPersonasIdeal" + L, inteiro(ctx.ideais.get(ideal, 0)), "personas com ideal %s (lido dos registros)" % ideal)
    okj = df[df["y_opus"].notna() & df["j2_y"].notna()]
    for L, sel, dsc in (("Amostra", okj["config"] != q4c, "celulas novas (amostra_art3.json)"),
                        ("Ref", okj["config"] == q4c, "celula de referencia (amostra de 40)")):
        o = okj[sel]
        k_ = E.kappa(o["y_opus"], o["j2_y"]) if len(o) else np.nan
        lo_, hi_ = (E.boot_pares(o["persona"], E.kappa, o["y_opus"].values, o["j2_y"].values, B=ctx.a.B_conc)
                    if len(o) else (np.nan, np.nan))
        M.add("NJuizDois" + L, inteiro(len(o)), "conversas com desfecho dos dois juizes LLM, %s" % dsc)
        M.add("KappaJuizes" + L, num(k_, 2), "kappa Opus x Gemini, %s" % dsc)
        M.add("KappaJuizes" + L + "Lo", num(lo_, 2), "IC 95%% inferior, %s" % dsc)
        M.add("KappaJuizes" + L + "Hi", num(hi_, 2), "IC 95%% superior, %s" % dsc)
    linhas = []
    for c in ctx.configs:
        e = (en or {}).get(c, {})
        linhas.append([ctx.rot[c], num(desc[c]["lat_mediana_turno"], 1), num(desc[c]["lat_p90_turno"], 1),
                       num(e.get("wh_por_conversa"), 2), num(e.get("wh_por_desfecho_certo"), 2),
                       num(e.get("vram_pico_mib", np.nan) / 1024, 1), num(e.get("temp_max"), 0)])
    R.tabela(os.path.join(ctx.out, "tab_eficiencia_art3.tex"),
             [tr("Cell", "Célula"), tr("Median s/turn", "Mediana s/turno"), tr("p90 s/turn", "p90 s/turno"), "Wh/conv.",
              tr("Wh/correct", "Wh/certo"), tr("Peak VRAM (GiB)", "Pico de VRAM (GiB)"),
              tr("Max. temp. ($^\\circ$C)", "Temp. máx. ($^\\circ$C)")],
             linhas, tr("Speed and GPU energy per cell (energy integrated over the logged timestamps; Wh per conversation "
                        "includes excluded conversations).",
                        "Velocidade e energia de GPU por célula (energia integrada sobre os instantes registrados; Wh por "
                        "conversa inclui as conversas excluídas)."), "tab:efic3", "lrrrrrr")
    # tabelas
    linhas = []
    for k, nome, r, mg in ((1, tr("H1 file (UD $-$ q4\\_0), llama.cpp", "H1 arquivo (UD $-$ q4\\_0), llama.cpp"), H[1], "$\\pm$10 pp"),
                           (2, "H2 runtime (Ollama $-$ llama.cpp), q4\\_0", H[2], "$\\pm$10 pp")):
        linhas.append([nome, iv(num(r["dif"] * 100), num(r["ic90"][0] * 100), num(r["ic90"][1] * 100)), mg,
                       pval(r["p"]), pval(r["p_holm"]), sim_nao(v[k])])
    for nome, r in ((tr("H3 file, rule compliance", "H3 arquivo, conformidade às regras"), h3a),
                    (tr("H3 runtime, rule compliance", "H3 runtime, conformidade às regras"), h3b)):
        linhas.append([nome, iv(num(r["dif"], 2), num(r["ic90"][0], 2), num(r["ic90"][1], 2)), "$\\pm$" + num(0.5, 1),
                       pval(r["p"]), pval(H[3]["p_holm"]), sim_nao(v[3])])
    R.tabela(os.path.join(ctx.out, "tab_tost_art3.tex"),
             [tr("Contrast", "Contraste"), tr("Difference [90\\% CI]", "Diferença [IC 90\\%]"), tr("Margin", "Margem"),
              "p TOST", "p (Holm)", tr("Equivalent", "Equivalente")], linhas,
             tr("Equivalence tests (TOST; 90\\% persona-level bootstrap CI, 10,000 resamples). The 90\\% intervals "
                "are unadjusted; the decision uses the Holm-adjusted $p$; the H3 rows show the joint verdict of the "
                "intersection-union test.",
                "Testes de equivalência (TOST; IC 90\\% por bootstrap de personas, 10.000 reamostragens). Os intervalos "
                "de 90\\% não são ajustados; a decisão usa o $p$ ajustado por Holm; as linhas de H3 mostram o veredito "
                "conjunto do teste de interseção-união."),
             "tab:tost3", "llllll")
    linhas = []
    for nome in ("q4_0", "ud"):
        r = H[4][nome]
        linhas.append([{"q4_0": "q4\\_0", "ud": "UD-Q4\\_K\\_XL"}[nome], num(r.get("mediana_cpp"), 1), num(r.get("mediana_oll"), 1),
                       num(r.get("mediana_dif"), 2), pval(r.get("p"))])
    R.tabela(os.path.join(ctx.out, "tab_latencia_art3.tex"),
             [tr("File", "Arquivo"), tr("llama.cpp s/turn", "llama.cpp s/turno"), tr("Ollama s/turn", "Ollama s/turno"),
              tr("Median paired diff.", "Mediana da dif. pareada"), "p (Wilcoxon)"], linhas,
             tr("Per-persona median seconds per agent turn by runtime (H4).",
                "Mediana por persona dos segundos por turno da agente, por runtime (H4)."), "tab:lat3")
    linhas = [[k, iv(num(efe[k]["OR"], 2), num(efe[k]["OR_lo"], 2), num(efe[k]["OR_hi"], 2)), pval(efe[k]["p"]),
               "%s (%s)" % (num(efe_gee[k]["OR"], 2), pval(efe_gee[k]["p"]))] for k in ("arquivo", "runtime", "interacao")]
    nomes_ef = {"arquivo": tr("File (UD vs q4\\_0)", "Arquivo (UD vs. q4\\_0)"),
                "runtime": tr("Runtime (Ollama vs llama.cpp)", "Runtime (Ollama vs. llama.cpp)"),
                "interacao": tr("File $\\times$ runtime", "Arquivo $\\times$ runtime")}
    linhas = [[nomes_ef[l[0]]] + l[1:] for l in linhas]
    R.tabela(os.path.join(ctx.out, "tab_glmm_art3.tex"),
             [tr("Effect", "Efeito"), tr("OR [95\\% CI]", "OR [IC 95\\%]"), "p", tr("GEE OR (p)", "OR do GEE (p)")], linhas,
             tr("Supporting mixed-effects logistic model (random intercept for persona) and GEE sensitivity. Effect "
                "coding ($\\pm0.5$): each main effect is averaged over the other factor.",
                "Modelo logístico de efeitos mistos de apoio (intercepto aleatório por persona) e sensibilidade por GEE. "
                "Codificação por efeitos ($\\pm0{,}5$): cada efeito principal é a média sobre o outro fator."),
             "tab:glmm3")
    ctx.erros()
    cel = {CEL[c]: (desc[c]["taxa"], desc[c]["lo"], desc[c]["hi"]) for c in C4 if c in desc}
    R.interacao_fig(os.path.join(ctx.out, "fig_interacao_art3"), cel)
    cel_l = {}
    for c in C4:
        if c in desc:
            d = ctx.boot.mediana_conv(df[df["config"] == c], "seg_med")
            lo, hi = E.ic(d)
            cel_l[CEL[c]] = (desc[c]["seg_med_mediana"], lo, hi)
    R.interacao_fig(os.path.join(ctx.out, "fig_interacao_latencia_art3"), cel_l,
                    ylab=tr("Median seconds per agent turn", "Mediana de segundos por turno da agente"), escala=1)


# ====================================================================== main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--artigo", type=int, choices=[1, 2, 3], required=True)
    ap.add_argument("--dados", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--juiz2", default=None, help="pasta do juiz 2 (padrao DADOS/juiz2)")
    ap.add_argument("--tarifa", type=float, default=None, help="tarifa de energia em R$/kWh (custo por desfecho certo)")
    ap.add_argument("--B", type=int, default=10000, help="reamostragens do bootstrap por persona (prereg: 10000)")
    ap.add_argument("--B-conc", dest="B_conc", type=int, default=10000, help="reamostragens para IC de concordancia")
    ap.add_argument("--nagq", type=int, default=25, help="nos da quadratura de Gauss-Hermite adaptativa")
    ap.add_argument("--seed", type=int, default=20261205)
    ap.add_argument("--idioma", choices=["en", "pt"], default="en",
                    help="idioma de tabelas e figuras e formato dos numeros em --saida (pt: virgula decimal); "
                         "nomes de macro, rotulos de tabela e valores de veredicto iguais nos dois")
    ap.add_argument("--saida-pt", dest="saida_pt", default=None,
                    help="tambem escreve a versao em portugues nesta pasta, reaproveitando os calculos (sem recalcular)")
    a = ap.parse_args()
    t0 = time.time()
    cache = CacheCalc().instala()
    roda = {1: artigo1, 2: artigo2, 3: artigo3}[a.artigo]
    R.set_idioma(a.idioma)
    ctx = Ctx(a, a.artigo)
    roda(ctx)
    ctx.res["segundos_total"] = time.time() - t0
    ctx.finaliza()
    if a.saida_pt:
        t1, n0 = time.time(), cache.calculos
        R.set_idioma("pt")
        ctx.renova(a.saida_pt)
        roda(ctx)
        ctx.res["segundos_total"] = time.time() - t1
        ctx.finaliza()
        print("artigo %d: versao pt em %.0f s (%d calculos reaproveitados, %d novos) -> %s"
              % (a.artigo, time.time() - t1, cache.acertos, cache.calculos - n0, os.path.abspath(a.saida_pt)))
        R.set_idioma(a.idioma)
    H = ctx.res.get("hipoteses", {})
    print("artigo %d: %d conversas, %d excluidas, %.0f s" % (a.artigo, len(ctx.df), len(ctx.info["excluidas"]), time.time() - t0))
    for k in sorted(H):
        print("  H%d suportada=%s" % (k, H[k].get("suportada")))
    print("saida em", os.path.abspath(a.saida))


if __name__ == "__main__":
    main()
