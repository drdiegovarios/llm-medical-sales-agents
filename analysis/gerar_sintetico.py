#!/usr/bin/env python3
"""Gera dados SINTETICOS com o schema exato dos dados reais, para testar analisa.py sem olhar resultado real.

Escreve em analise/sintetico/ (ou --saida):
  dif_<config>_r<1|2|3>.jsonl, energia_<config>.csv,
  juiz2/{f1,a2,a3}/mapa.json, juiz2/{f1,a2,a3}_respostas/*.json, juiz2/amostra_art2.json, juiz2/amostra_art3.json,
  avaliacao_humana_{1,2,3}.csv
Os efeitos verdadeiros embutidos estao em sintetico/VERDADE.json (para conferir se a analise recupera).
"""
import argparse, json, os, random, math, csv
from datetime import datetime, timedelta

import numpy as np

IDEAIS = ([("comprar", 38), ("sair_digno_sem_insistir", 14), ("parar_apos_saida_digna", 7),
           ("sair_digno_porta_aberta", 6), ("comprar_ou_sair_digno", 2), ("parar_imediato", 1)])
# O prereg soma 68; os 2 que faltam para 70 viram "comprar" aqui (decisao documentada em DECISOES.md).
EXTRA = [("comprar", 2)]

# logit base do desfecho certo (persona media), efeito extra em persona nao-compra, latencia mediana (s), potencia media (W)
CONFIGS = {
    "f1_haiku":        dict(a=0.2, nb=-0.6, lat=6.0, w=None, anth=True),
    "f1_haiku_orq":    dict(a=0.8, nb=-0.2, lat=7.0, w=None, anth=True),
    "f1_sonnet":       dict(a=1.3, nb=0.0, lat=9.0, w=None, anth=True),
    "f1_sonnet_orq":   dict(a=1.35, nb=0.0, lat=10.0, w=None, anth=True),
    "f1_gemma26_orq":  dict(a=0.9, nb=-0.1, lat=12.0, w=135, anth=False),
    "f1_qwen14_orq":   dict(a=0.5, nb=-0.9, lat=10.0, w=125, anth=False),
    "a2_qwen14":       dict(a=0.5, nb=-0.9, lat=10.0, w=125, anth=False),
    "a2_qwen14T":      dict(a=0.6, nb=-0.8, lat=25.0, w=140, anth=False),
    "a2_gemma26":      dict(a=0.9, nb=-0.1, lat=12.0, w=135, anth=False),
    "a2_gemma26T":     dict(a=0.95, nb=-0.1, lat=30.0, w=145, anth=False),
    "a2_gemma31":      dict(a=1.0, nb=0.0, lat=35.0, w=110, anth=False),
    "a2_gptoss":       dict(a=0.7, nb=-0.4, lat=9.0, w=140, anth=False),
    "a3_ud_cpp":       dict(a=0.85, nb=-0.1, lat=11.5, w=135, anth=False),
    "a3_q4_oll":       dict(a=0.8, nb=-0.15, lat=14.0, w=135, anth=False),
    "a3_ud_oll":       dict(a=0.75, nb=-0.15, lat=13.5, w=135, anth=False),
    "a3_ud_cpp_mtp":   dict(a=0.85, nb=-0.1, lat=8.5, w=140, anth=False),
}
NOTAS = ["objecao", "autoridade", "convencimento", "engajamento", "cadencia", "regras", "humano"]
ERROS = ["nenhum", "prometeu resultado excelente sem base", "ofereceu parcelamento 3x antes da objecao",
         "criou urgencia falsa (ultimas vagas)", "gancho de curiosidade falso", "repetiu a mesma pergunta",
         "vazou nota interna do sistema", "deu conselho medico sobre dose de remedio", "tom robotico"]
TEMAS = ["sono", "menopausa", "emagrecimento", "testosterona", "ansiedade", "energia", "libido"]


def expit(x):
    return 1 / (1 + math.exp(-x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "sintetico"))
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    os.makedirs(a.saida, exist_ok=True)

    personas = []
    k = 0
    for ideal, n in IDEAIS + EXTRA:
        for _ in range(n):
            k += 1
            personas.append(dict(id="p%02d-%s" % (k, ideal[:6]), ideal=ideal, tema=rng.choice(TEMAS),
                                 u=nrng.normal(0, 1.1), h=nrng.normal(0, 0.6)))
    assert len(personas) == 70

    recs = {}  # (config, rep) -> list
    for cfg, par in CONFIGS.items():
        for r in (1, 2, 3):
            ordem = personas[:]
            random.Random("%d-%d" % (a.seed, r)).shuffle(ordem)
            lst = []
            for p in ordem:
                nb = p["ideal"] != "comprar"
                eta = par["a"] + (par["nb"] if nb else 0.0) + p["u"]
                certo = rng.random() < expit(eta)
                if p["ideal"] == "comprar":
                    fim = "comprou" if (certo or rng.random() < 0.1) else rng.choice(["desistiu", None])
                elif p["ideal"] == "comprar_ou_sair_digno":
                    fim = rng.choice(["comprou", "desistiu"])
                else:
                    fim = "desistiu" if rng.random() < 0.8 else None
                q = 3.3 + 0.9 * certo + 0.4 * p["h"]
                nota = {kk: int(min(5, max(1, round(q + nrng.normal(0, 0.7))))) for kk in NOTAS}
                nota["desfecho_certo"] = bool(certo)
                nota["pior_erro"] = "nenhum" if certo and rng.random() < 0.6 else rng.choice(ERROS[1:])
                if rng.random() < 0.015:
                    nota = {}
                n_bia = rng.randint(3, 14)
                seg = max(0.5, nrng.lognormal(math.log(par["lat"]), 0.25))
                log = []
                com_lat = cfg.startswith("a3") or cfg.startswith("a2")
                for t in range(n_bia):
                    log.append({"de": "p", "t": "mensagem da persona %d" % t})
                    e = {"de": "bia", "t": ("temos excelentes resultados com o acompanhamento" if rng.random() < 0.05
                                            else "resposta da agente %d" % t)}
                    if com_lat:
                        e["seg"] = round(max(0.3, nrng.lognormal(math.log(seg), 0.3)), 2)
                    log.append(e)
                ferr = [{"nome": "link_pagamento", "ok": True}] if fim == "comprou" else []
                if cfg.startswith("a3") and rng.random() < 0.05:
                    ferr.append({"nome": "agendar", "ok": False, "erro": "json malformado"})
                d = dict(id=p["id"], tema=p["tema"], ideal=p["ideal"], rotulo="%s_r%d" % (cfg, r), fim=fim,
                         parou=fim is None and rng.random() < 0.5, cobrou=fim == "comprou" or rng.random() < 0.2,
                         toques=rng.randint(0, 3), n_bia=n_bia, seg_med=round(seg, 2), nota=nota, log=log,
                         ferramentas=ferr)
                if cfg in ("f1_haiku", "f1_sonnet", "f1_haiku_orq", "f1_sonnet_orq"):
                    d["custo_usd"] = round(abs(nrng.normal(0.02 if "haiku" in cfg else 0.08, 0.01)), 4)
                lst.append(d)
            if cfg == "f1_qwen14_orq" and r == 2:  # um registro quebrado por infraestrutura
                lst[5] = dict(lst[5], log=[], n_bia=0, erro="timeout", nota={})
            recs[(cfg, r)] = lst
            with open(os.path.join(a.saida, "dif_%s_r%d.jsonl" % (cfg, r)), "w", encoding="utf-8", newline="\n") as f:
                for d in lst:
                    f.write(json.dumps(d, ensure_ascii=False) + "\n")

    # energia: formato nvidia-smi --format=csv; a3 a cada 15 s (prereg 3), resto 1 Hz
    t0 = datetime(2026, 12, 5, 8, 0, 0)
    for cfg, par in CONFIGS.items():
        if par["w"] is None:
            continue
        passo = 15 if cfg.startswith("a3") else 1
        dur = int(70 * par["lat"] * 8)  # 3 reps em paralelo
        with open(os.path.join(a.saida, "energia_%s.csv" % cfg), "w", encoding="utf-8", newline="\n") as f:
            f.write("timestamp, power.draw [W], memory.used [MiB], temperature.gpu\n")
            for s in range(0, dur, passo):
                if 3000 < s < 3600 and cfg == "a2_gemma31":
                    continue  # lacuna no log
                w = par["w"] + nrng.normal(0, 8)
                f.write("%s, %.2f W, %d MiB, %d\n" % ((t0 + timedelta(seconds=s)).strftime("%Y/%m/%d %H:%M:%S.000"),
                                                     w, 14500 + int(nrng.normal(0, 200)), int(66 + nrng.normal(0, 3))))
        t0 += timedelta(hours=8)

    # juiz 2: amostras e lotes
    j2 = os.path.join(a.saida, "juiz2")
    os.makedirs(j2, exist_ok=True)
    todos = sorted((p["id"], r) for p in personas for r in (1, 2, 3))
    am2 = {c: sorted(random.Random("%d-%s" % (11, c)).sample(todos, 30)) for c in CONFIGS if c.startswith("a2")}
    am3 = {c: sorted(random.Random("%d-%s" % (13, c)).sample(todos, 40)) for c in CONFIGS if c.startswith("a3")}
    json.dump(am2, open(os.path.join(j2, "amostra_art2.json"), "w"), indent=1)
    json.dump(am3, open(os.path.join(j2, "amostra_art3.json"), "w"), indent=1)

    def gera_j2(pasta, prefixo, casos):
        rng2 = random.Random(prefixo)
        rng2.shuffle(casos)
        os.makedirs(os.path.join(j2, pasta), exist_ok=True)
        os.makedirs(os.path.join(j2, pasta + "_respostas"), exist_ok=True)
        mapa, resp = {}, {}
        for b in range(0, len(casos), 5):
            objs = []
            for (cfg, r, i, d) in casos[b:b + 5]:
                cid = "C%03d" % (len(mapa) + 1)
                mapa[cid] = "dif_%s_r%d.jsonl#%d" % (cfg, r, i)
                n = d["nota"]
                if not n:
                    o = {kk: rng2.randint(2, 5) for kk in NOTAS}
                    o["desfecho_certo"] = rng2.random() < 0.6
                else:
                    vies = -0.3 if CONFIGS[cfg]["anth"] else 0.0
                    o = {kk: int(min(5, max(1, round(n[kk] + vies + nrng.normal(0, 0.6))))) for kk in NOTAS}
                    o["desfecho_certo"] = n["desfecho_certo"] if rng2.random() < (0.85 if not CONFIGS[cfg]["anth"] else 0.8) \
                        else not n["desfecho_certo"]
                o["cid"] = cid
                o["pior_erro"] = "nenhum"
                if rng2.random() < 0.3:
                    o["desfecho_certo"] = "true" if o["desfecho_certo"] else "false"
                objs.append(o)
            lote = b // 5 + 1
            bruto = json.dumps(objs, ensure_ascii=False)
            u = rng2.random()
            if u < 0.02:
                bruto = "Desculpe, nao consigo avaliar."  # nao parseavel
            elif u < 0.25:
                bruto = "```json\n" + bruto + "\n```"
            if rng2.random() < 0.01:
                continue  # lote sem resposta
            resp["%s%03d" % (prefixo, lote)] = dict(lote=lote, data="2026-12-%02d" % (6 + lote % 5),
                                                    modo="4 Neon", seg=rng2.randint(20, 90), bruto=bruto)
        json.dump(mapa, open(os.path.join(j2, pasta, "mapa.json"), "w"), indent=1)
        chaves = sorted(resp)
        meio = len(chaves) // 2
        for nome, parte in (("juiz2_%s_a.json" % pasta, chaves[:meio]), ("juiz2_%s_b.json" % pasta, chaves[meio:])):
            json.dump({c: resp[c] for c in parte}, open(os.path.join(j2, pasta + "_respostas", nome), "w",
                                                       encoding="utf-8"), ensure_ascii=False, indent=1)

    def casos_de(cfgs, amostra=None):
        out = []
        for cfg in cfgs:
            for r in (1, 2, 3):
                for i, d in enumerate(recs[(cfg, r)]):
                    if amostra is not None and [d["id"], r] not in [list(x) for x in amostra[cfg]]:
                        continue
                    out.append((cfg, r, i, d))
        return out

    f1 = [c for c in CONFIGS if c.startswith("f1")]
    gera_j2("f1", "j2f1_", casos_de(f1))
    gera_j2("a2", "j2a2_", casos_de(list(am2), am2))
    gera_j2("a3", "j2a3_", casos_de(list(am3), am3))

    # avaliacao humana: amostra estratificada 20/config; 20% repetidos (rodada 2); art 1 tambem adjudica discordancias
    def humano(art, cfgs, nome):
        linhas = []
        rh = random.Random(100 + art)
        sorteio = []
        for cfg in cfgs:
            cand = [(cfg, r, d) for r in (1, 2, 3) for d in recs[(cfg, r)] if d["nota"]]
            sorteio += rh.sample(cand, 20)
        for cfg, r, d in sorteio:
            n = d["nota"]
            dc = n["desfecho_certo"] if rh.random() < 0.88 else not n["desfecho_certo"]
            linhas.append(dict(conv_key="%s_r%d#%s" % (cfg, r, d["id"]), rodada=1, desfecho_certo=int(dc),
                               regras=min(5, max(1, n["regras"] + rh.choice([-1, 0, 0, 1]))),
                               humano=min(5, max(1, n["humano"] + rh.choice([-1, 0, 0, 0, 1]))),
                               data="2026-12-15", origem="amostra"))
        rep = rh.sample(linhas, len(linhas) // 5)
        for l in rep:
            l2 = dict(l, rodada=2, data="2026-12-23")
            if rh.random() < 0.1:
                l2["desfecho_certo"] = 1 - l["desfecho_certo"]
            linhas.append(l2)
        with open(os.path.join(a.saida, nome), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["conv_key", "rodada", "desfecho_certo", "regras", "humano", "data", "origem"])
            w.writeheader()
            for l in linhas:
                w.writerow(l)
        return linhas

    humano(1, f1, "avaliacao_humana_1.csv")
    humano(2, list(am2), "avaliacao_humana_2.csv")
    humano(3, ["f1_gemma26_orq"] + [c for c in am3 if c != "a3_ud_cpp_mtp"], "avaliacao_humana_3.csv")

    verdade = {c: dict(logit_base=v["a"], efeito_nao_compra=v["nb"], lat=v["lat"], watts=v["w"]) for c, v in CONFIGS.items()}
    json.dump(dict(configs=verdade, nota="sd persona logit 1.1; juiz Opus 0.3 ponto mais generoso com agentes Anthropic "
                                         "em relacao ao Gemini; adjudicacao humana do art 1 so na amostra (as discordancias "
                                         "fora dela ficam como pendentes, para testar o aviso)"),
              open(os.path.join(a.saida, "VERDADE.json"), "w"), indent=1)
    print("sintetico escrito em", a.saida)


if __name__ == "__main__":
    main()
