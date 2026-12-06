"""Saidas: macros LaTeX (+ documentacao), tabelas booktabs, figuras, JSON."""
import json
import math
import os
import re

import numpy as np

ND = "n/d"


def _finito(x):
    return x is not None and not (isinstance(x, float) and (math.isnan(x) or math.isinf(x)))


# Idioma de saida. en: ponto decimal, sem separador de milhar. pt: virgula decimal escrita {,} (vale em modo
# texto e matematico do LaTeX, sem o espaco que a virgula ganha no modo matematico) e milhar por espaco fino \,
# so a partir de 5 algarismos (regra do SI adotada pelo Inmetro: 1260, 10\,000).
IDIOMA = "en"


def set_idioma(idioma):
    global IDIOMA
    if idioma not in ("en", "pt"):
        raise ValueError("idioma invalido: " + str(idioma))
    IDIOMA = idioma


def tr(en, pt):
    return pt if IDIOMA == "pt" else en


def _local(s):
    """Converte numero ja formatado com ponto decimal (sem sinal) para o idioma corrente."""
    if IDIOMA != "pt":
        return s
    ip, _, fp = s.partition(".")
    if len(ip) >= 5 and ip.isdigit():
        g = []
        while len(ip) > 3:
            g.insert(0, ip[-3:]); ip = ip[:-3]
        ip = "\\,".join([ip] + g)
    return ip + ("{,}" + fp if fp else "")


def num(x, d=1):
    if not _finito(x):
        return ND
    s = ("%." + str(d) + "f") % x
    if s.startswith("-"):
        if float(s) == 0:
            s = _local(s[1:])
        else:
            s = "\\ensuremath{-}" + _local(s[1:])
    else:
        s = _local(s)
    return s


def pct(x, d=1):
    return num(x * 100 if _finito(x) else x, d)


def pval(p):
    if not _finito(p):
        return ND
    if p < 0.001:
        return "\\ensuremath{<}" + _local("0.001")
    return _local("%.3f" % p)


def inteiro(x):
    if not _finito(x):
        return ND
    v = int(round(x))
    return ("\\ensuremath{-}" if v < 0 else "") + _local("%d" % abs(v)) if IDIOMA == "pt" else "%d" % v


def iv(est, lo, hi):
    """'est [lo, hi]'; em pt o separador do intervalo vira ponto e virgula (a virgula ja e decimal)."""
    return ("%s [%s; %s]" if IDIOMA == "pt" else "%s [%s, %s]") % (est, lo, hi)


class Macros:
    def __init__(self, prefixo):
        self.prefixo = prefixo
        self.itens = {}

    def add(self, nome, valor, desc):
        n = self.prefixo + nome
        if not re.fullmatch(r"[A-Za-z]+", n):
            raise ValueError("nome de macro invalido (so letras): " + n)
        if n in self.itens:
            raise ValueError("macro duplicada: " + n)
        self.itens[n] = (str(valor), desc)

    def escreve(self, caminho_tex, caminho_md, titulo):
        with open(caminho_tex, "w", encoding="utf-8", newline="\n") as f:
            f.write("%% Gerado por analisa.py. Nao editar a mao.\n")
            f.write("%% Veredictos: \\ifthenelse{\\equal{\\<Macro>}{true}}{...}{...} (pacote ifthen)\n")
            for n, (v, _) in self.itens.items():
                f.write("\\newcommand{\\%s}{%s}\n" % (n, v))
        with open(caminho_md, "w", encoding="utf-8", newline="\n") as f:
            if IDIOMA == "pt":
                cab = ("Versao em portugues (--idioma pt): mesmos nomes de macro e mesmos numeros da versao em ingles, "
                       "com virgula decimal escrita {,} e milhar por espaco fino \\, a partir de 5 algarismos. "
                       "Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados "
                       "(\\ensuremath{<}0{,}001 quando menor); \"n/d\" quando nao calculavel. Veredictos valem true ou "
                       "false (literais, para o \\ifthenelse); HDoisResultado vale aumento, reducao ou nulo.")
            else:
                cab = ("Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados "
                       "(\\ensuremath{<}0.001 quando menor); \"n/d\" quando nao calculavel. Veredictos valem true ou false.")
            f.write("# Macros de %s\n\nGerado por analisa.py junto com o .tex. %s\n\n" % (titulo, cab))
            f.write("| Macro | Significado | Valor (nesta rodada) |\n|---|---|---|\n")
            for n, (v, desc) in self.itens.items():
                f.write("| `\\%s` | %s | `%s` |\n" % (n, desc.replace("|", "/"), v.replace("|", "/")))


def tabela(caminho, colunas, linhas, legenda, rotulo, alinh=None, nota=None):
    alinh = alinh or ("l" + "r" * (len(colunas) - 1))
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write("%% Gerado por analisa.py\n\\begin{table}[htbp]\n\\centering\n\\small\n")
        f.write("\\caption{%s}\n\\label{%s}\n" % (legenda, rotulo))
        f.write("\\begin{tabular}{%s}\n\\toprule\n" % alinh)
        f.write(" & ".join(colunas) + " \\\\\n\\midrule\n")
        for l in linhas:
            if l == "---":
                f.write("\\midrule\n")
            else:
                f.write(" & ".join(str(c) for c in l) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
        if nota:
            f.write("\\par\\smallskip\\footnotesize %s\n" % nota)
        f.write("\\end{table}\n")


def tex_esc(s):
    return str(s).replace("_", "\\_").replace("%", "\\%").replace("&", "\\&").replace("#", "\\#")


def salva_json(caminho, obj):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, float):
            return None if not math.isfinite(o) else o
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, np.ndarray):
            return [conv(x) for x in o.tolist()]
        if isinstance(o, dict):
            return {str(k): conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(x) for x in o]
        return o
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        json.dump(conv(obj), f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- figuras
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42, "savefig.dpi": 300})
    return plt


def _salva(fig, base):
    if IDIOMA == "pt":
        from matplotlib.ticker import ScalarFormatter

        class _Virgula(ScalarFormatter):
            def __call__(self, x, pos=None):
                return super().__call__(x, pos).replace(".", ",")
        for ax in fig.axes:
            for eixo in (ax.xaxis, ax.yaxis):
                if type(eixo.get_major_formatter()) is ScalarFormatter:
                    eixo.set_major_formatter(_Virgula())
    fig.savefig(base + ".pdf", bbox_inches="tight")
    fig.savefig(base + ".png", bbox_inches="tight", dpi=200)


def forest(base, itens, xlabel):
    """itens: lista de (rotulo, est, lo, hi, destaque_bool)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(5.2, 0.45 * len(itens) + 0.9))
    for k, (r, e, lo, hi, dest) in enumerate(itens[::-1]):
        cor = "#1f4e79" if (lo > 0 or hi < 0) else "#8a8a8a"  # destaque = IC 95% exclui zero
        ax.plot([lo, hi], [k, k], color=cor, lw=1.6)
        ax.plot([e], [k], "s", color=cor, ms=5)
    ax.axvline(0, color="k", lw=0.7, ls="--")
    ax.set_yticks(range(len(itens)))
    ax.set_yticklabels([i[0] for i in itens[::-1]])
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    _salva(fig, base)
    plt.close(fig)


def pareto_fig(base, pontos, paineis):
    """pontos: nome -> dict(taxa, lo, hi, + chaves x); paineis: lista de (chave_x, rotulo_x)."""
    plt = _plt()
    from estat import pareto
    fig, axs = plt.subplots(1, len(paineis), figsize=(4.0 * len(paineis), 3.4), squeeze=False)
    for ax, (kx, lx) in zip(axs[0], paineis):
        pts = {n: (v.get(kx, np.nan), v["taxa"]) for n, v in pontos.items()}
        fr = set(pareto(pts))
        for n, v in pontos.items():
            x = v.get(kx, np.nan)
            if not np.isfinite(x):
                continue
            cor = "#c0392b" if n in fr else "#1f4e79"
            ax.errorbar([x], [v["taxa"] * 100], yerr=[[100 * (v["taxa"] - v["lo"])], [100 * (v["hi"] - v["taxa"])]],
                        fmt="o", color=cor, ms=5, capsize=2, lw=1)
            ax.annotate(v.get("rotulo", n), (x, v["taxa"] * 100), textcoords="offset points", xytext=v.get("xytext", (4, 4)), ha=v.get("ha", "left"), fontsize=7)
        fx = sorted([(pts[n][0], pts[n][1]) for n in fr])
        if len(fx) > 1:
            ax.step([a for a, _ in fx], [100 * b for _, b in fx], where="post", color="#c0392b", lw=0.8, ls=":")
        ax.set_xlabel(lx)
        ax.set_ylabel(tr("Correct outcome (%)", "Desfecho certo (%)"))
    fig.tight_layout()
    _salva(fig, base)
    plt.close(fig)


def interacao_fig(base, celulas, ylab=None, escala=100):
    """celulas: dict (arquivo, runtime) -> (est, lo, hi). Duas linhas (arquivo), x = runtime."""
    plt = _plt()
    ylab = ylab or tr("Correct outcome (%)", "Desfecho certo (%)")
    fig, ax = plt.subplots(figsize=(3.8, 3.2))
    runtimes = ["llama.cpp", "Ollama"]
    for k, (arq, cor) in enumerate([("QAT q4_0", "#1f4e79"), ("UD-Q4_K_XL", "#c0392b")]):
        xs, ys, lo, hi = [], [], [], []
        for j, rt in enumerate(runtimes):
            v = celulas.get((arq, rt))
            if v is None:
                continue
            xs.append(j + (k - 0.5) * 0.06); ys.append(v[0] * escala); lo.append((v[0] - v[1]) * escala)
            hi.append((v[2] - v[0]) * escala)
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="-o", color=cor, label=arq, capsize=3, ms=5, lw=1.4)
    ax.set_xticks([0, 1]); ax.set_xticklabels(runtimes); ax.set_xlim(-0.4, 1.4)
    ax.set_ylabel(ylab); ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    _salva(fig, base)
    plt.close(fig)
