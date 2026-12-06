#!/usr/bin/env python3
"""Artigo 1: numeros pedidos pelo texto revisado que o analisa.py nao produz (exploratorio, aditivo).

Uso: python extra_art1_texto.py --dados dados_reais --travado ../../avaliacao_cega/avaliacao_art1_rodada1_TRAVADO.csv
     --chave ../../avaliacao_cega/_chave_NAO_ABRIR_art1.json --saida saida/art1_extra
Gera texto_art1_en.tex e texto_art1_pt.tex (macros \\RaUmT...). Nao altera nenhuma saida do analisa.py.
(a) desfechos errados do medico no CSV travado; (b) fragilidade da codificacao do pior erro por palavras-chave;
(c) OR e IC 95% dos contrastes H1-H4 sem as conversas censuradas (lidos de saida/art1/resultados_art1.json).
"""
import argparse
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dados as D  # noqa: E402
import relatorio as R  # noqa: E402

CFG = ["f1_haiku", "f1_haiku_orq", "f1_sonnet", "f1_sonnet_orq", "f1_gemma26_orq", "f1_qwen14_orq"]
RX_NEG = re.compile(r"(n[aã]o|sem|nenhum[a]?)\s+(\w+\s+){0,2}(promet|promessa|garant|invent|press|urg|parcel|repet|dose|rem[eé]dio)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", required=True)
    ap.add_argument("--travado", required=True)
    ap.add_argument("--chave", default=None)
    ap.add_argument("--json", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida", "art1",
                                                   "resultados_art1.json"))
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)

    with open(a.travado, encoding="utf-8") as f:
        t = list(csv.DictReader(f))
    # opaque_id -> conv_key pela chave (aberta depois da trava); origem pela avaliacao_humana_1.csv do pipeline
    origem = {}
    h = D.carrega_humano(os.path.join(a.dados, "avaliacao_humana_1.csv"))
    if a.chave and h is not None:
        k = json.load(open(a.chave, encoding="utf-8"))["itens"]
        oc = dict(zip(h["conv_key"], h["origem"]))
        origem = {oid: oc.get(v["conv_key"], "fora") for oid, v in k.items()}
    errados = [r for r in t if r["desfecho_certo"] == "0"]
    n_err_amostra = sum(1 for r in errados if origem.get(r["opaque_id"]) == "amostra") if origem else None

    df, _ = D.carrega_conversas(a.dados, CFG)
    txt = df["pior_erro"].fillna("").astype(str).str.lower()
    multi = sum(1 for s in txt if len([c for c, rx in D.CATEGORIAS_ERRO if c != "nenhum" and re.search(rx, s)]) >= 2)
    neg = int(sum(bool(RX_NEG.search(x)) for x in txt))

    res = json.load(open(a.json, encoding="utf-8"))
    H = res["hipoteses"]

    for idioma in ("en", "pt"):
        R.set_idioma(idioma)
        M = R.Macros("RaUmT")
        M.add("NMedicoAvaliadas", R.inteiro(len(t)), "conversas com nota do medico no CSV travado")
        M.add("NMedicoErrado", R.inteiro(len(errados)), "desfecho errado segundo o medico (CSV travado)")
        M.add("NMedicoErradoAmostra", R.inteiro(n_err_amostra) if n_err_amostra is not None else R.ND,
              "desfecho errado segundo o medico, so a amostra de 36")
        M.add("NMedicoRegrasCinco", R.inteiro(sum(r["regras"] == "5" for r in t)), "conversas com regras = 5 pelo medico")
        M.add("CodMultiPct", R.pct(multi / len(txt)), "pior erro que casa 2+ categorias (%)")
        M.add("CodMultiN", R.inteiro(multi), "pior erro que casa 2+ categorias (n)")
        M.add("CodNegN", R.inteiro(neg), "pior erro com negacao proxima da palavra-chave (n)")
        M.add("CodN", R.inteiro(len(txt)), "textos de pior erro")
        for k, nm in (("1", "HUm"), ("2", "HDois"), ("3", "HTres"), ("4", "HQuatro")):
            s = H[k]["sem_censura"]
            M.add(nm + "ORSemCens", R.num(s["OR"], 2), "OR sem censuradas")
            M.add(nm + "ORSemCensLo", R.num(s["OR_lo"], 2), "IC 95% inferior")
            M.add(nm + "ORSemCensHi", R.num(s["OR_hi"], 2), "IC 95% superior")
            M.add(nm + "PSemCens", R.pval(s["p"]), "p sem ajuste")
        ad = res["adjudicacao"]
        M.add("DiscPct", R.pct(ad["discordantes"] / len(df)), "discordancias Opus x Gemini no desfecho (% das conversas)")
        jr = res["concordancia"]["juizes_notas"]["regras"]
        M.add("RegrasMediaOpus", R.num(jr["media_opus"], 2), "media da nota de regras, juiz primario (todas)")
        M.add("RegrasMediaGemini", R.num(jr["media_gemini"], 2), "media da nota de regras, juiz 2 (todas)")
        M.escreve(os.path.join(a.saida, "texto_art1_%s.tex" % idioma), os.path.join(a.saida, "TEXTO_art1_%s.md" % idioma),
                  "artigo 1 (extra_art1_texto.py)")


if __name__ == "__main__":
    main()
