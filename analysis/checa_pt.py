#!/usr/bin/env python3
"""Confere a saida em portugues contra a em ingles do mesmo calculo.

Uso:  python checa_pt.py SAIDA   (SAIDA contem artN/ e artN_pt/, como gerado por rodar.sh)

Para cada artigo: mesmo conjunto de macros e de arquivos; cada valor de macro e cada numero das tabelas igual
depois de normalizar o formato pt (0{,}63 -> 0.63, 12\\,345 -> 12345); \\label{} iguais; nenhum ponto decimal,
travessao ou hifen solto como pontuacao na versao pt; JSON igual fora os tempos de execucao. Sai com codigo 1 se
algo falhar.
"""
import glob
import json
import os
import re
import sys

RX_MACRO = re.compile(r"^\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}$")
RX_NUM = re.compile(r"\d+(?:\.\d+)?")
# macros de texto: o valor muda com o idioma (nomes traduzidos), so os numeros embutidos precisam bater
TEXTO = re.compile(r"(ErroTopo[A-Za-z]+|ErroRank(Um|Dois|Tres)|HTresMelhorNuvem|ParetoLatencia|ParetoEnergia|Faixa[A-Za-z]+Cfg)$")
LITERAIS = {"true", "false", "pendente", "aumento", "reducao", "nulo", "n/d", "positivo", "negativo", "zero", "cpp",
            "ollama", "nenhuma"}


def normaliza_pt(s):
    s = s.replace("{,}", ".")
    return re.sub(r"(?<=\d)\\,(?=\d)", "", s)


def macros(caminho):
    out = {}
    for l in open(caminho, encoding="utf-8"):
        m = RX_MACRO.match(l.rstrip("\n"))
        if m:
            out[m.group(1)] = m.group(2)
    return out


def corpo_tabela(caminho):
    t = open(caminho, encoding="utf-8").read()
    rot = re.findall(r"\\label\{([^}]*)\}", t)
    corpo = t.split("\\midrule", 1)[1].split("\\bottomrule", 1)[0] if "\\midrule" in t else ""
    return rot, corpo


def pontuacao_ruim(s):
    """Travessao, meia-risca ou hifen isolado entre espacos (pontuacao) fora de modo matematico."""
    sem_math = re.sub(r"\$[^$]*\$", "", s)
    return [m.group(0) for m in re.finditer(r"\u2014|\u2013|---?| - ", sem_math)]


def checa_artigo(base, n):
    en, pt = os.path.join(base, "art%d" % n), os.path.join(base, "art%d_pt" % n)
    erros, avisos = [], []
    if not (os.path.isdir(en) and os.path.isdir(pt)):
        return ["pasta ausente: %s ou %s" % (en, pt)], avisos, {}
    fe = {os.path.basename(f) for f in glob.glob(os.path.join(en, "*")) if not f.endswith(".csv")}
    fp = {os.path.basename(f) for f in glob.glob(os.path.join(pt, "*")) if not f.endswith(".csv")}
    if fe != fp:
        erros.append("arquivos diferentes: so en %s, so pt %s" % (sorted(fe - fp), sorted(fp - fe)))
    # macros
    me, mp = macros(os.path.join(en, "resultados_art%d.tex" % n)), macros(os.path.join(pt, "resultados_art%d.tex" % n))
    if list(me) != list(mp):
        erros.append("nomes de macro diferentes: so en %s, so pt %s" % (sorted(set(me) - set(mp)), sorted(set(mp) - set(me))))
    n_num = n_txt = 0
    for k in me:
        if k not in mp:
            continue
        ve, vp = me[k], mp[k]
        if re.search(r"\d\.\d", vp):
            erros.append("%s: ponto decimal na versao pt (%s)" % (k, vp))
        if ve in LITERAIS or vp in LITERAIS:
            if ve != vp:
                erros.append("%s: literal mudou (%s -> %s)" % (k, ve, vp))
            continue
        if TEXTO.search(k):
            n_txt += 1
            if RX_NUM.findall(ve) != RX_NUM.findall(normaliza_pt(vp)):
                erros.append("%s: numeros embutidos diferentes (%s | %s)" % (k, ve, vp))
            for b in pontuacao_ruim(vp):
                erros.append("%s: pontuacao com traco na versao pt (%r em %s)" % (k, b, vp))
            continue
        n_num += 1
        if normaliza_pt(vp) != ve:
            erros.append("%s: valor diferente (en %s | pt %s)" % (k, ve, vp))
    # MACROS_artN.md: mesmas macros
    md = lambda c: re.findall(r"^\| `\\([A-Za-z]+)`", open(c, encoding="utf-8").read(), re.M)  # noqa: E731
    if md(os.path.join(en, "MACROS_art%d.md" % n)) != md(os.path.join(pt, "MACROS_art%d.md" % n)):
        erros.append("MACROS_art%d.md com macros diferentes" % n)
    # tabelas
    n_tab = n_nums = 0
    for f in sorted(fe & fp):
        if not (f.startswith("tab_") and f.endswith(".tex")):
            continue
        n_tab += 1
        (re_, ce), (rp, cp) = corpo_tabela(os.path.join(en, f)), corpo_tabela(os.path.join(pt, f))
        if re_ != rp:
            erros.append("%s: \\label diferente (%s | %s)" % (f, re_, rp))
        ne, np_ = RX_NUM.findall(ce), RX_NUM.findall(normaliza_pt(cp))
        n_nums += len(ne)
        if ne != np_:
            erros.append("%s: numeros da tabela diferentes (en %d, pt %d numeros; primeiro desvio %s)"
                         % (f, len(ne), len(np_), next(((a, b) for a, b in zip(ne, np_) if a != b), "tamanho")))
        if re.search(r"\d\.\d", cp):
            erros.append("%s: ponto decimal no corpo da tabela pt" % f)
        tp = open(os.path.join(pt, f), encoding="utf-8").read()
        for b in pontuacao_ruim(tp.replace("\\midrule", "").replace("\\toprule", "").replace("\\bottomrule", "")):
            erros.append("%s: pontuacao com traco na versao pt (%r)" % (f, b))
    # figuras
    figs = sorted(x for x in fe & fp if x.startswith("fig_"))
    # json: identico fora tempos
    def sem_tempo(o):
        if isinstance(o, dict):
            return {k: sem_tempo(v) for k, v in o.items() if not k.startswith("segundos")}
        if isinstance(o, list):
            return [sem_tempo(v) for v in o]
        return o
    je = json.load(open(os.path.join(en, "resultados_art%d.json" % n), encoding="utf-8"))
    jp = json.load(open(os.path.join(pt, "resultados_art%d.json" % n), encoding="utf-8"))
    if sem_tempo(je) != sem_tempo(jp):
        erros.append("resultados_art%d.json difere entre en e pt (fora os tempos)" % n)
    return erros, avisos, dict(macros=len(me), numericas=n_num, texto=n_txt, tabelas=n_tab, numeros_tabela=n_nums,
                               figuras=len(figs))


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "saida_sintetico"
    falhou = False
    for n in (1, 2, 3):
        erros, avisos, st = checa_artigo(base, n)
        print("artigo %d: %s" % (n, "OK" if not erros else "FALHOU"), st)
        for e in erros[:40]:
            print("   ERRO", e)
        falhou |= bool(erros)
    sys.exit(1 if falhou else 0)


if __name__ == "__main__":
    main()
