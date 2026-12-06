"""Estimated API cost per conversation of the cloud agents of article 1 (agent calls only).

The article-1 runs used the Claude command-line client under a subscription and did not record
token usage. Tokens are estimated from text length, rebuilding each agent call from the transcript:
  direct mode:   per agent turn, one call with system prompt (rules + JSON action protocol) + history;
                 each tool action adds one more call with the same context (upper bound);
                 output = message text + 40 characters of JSON wrapper; 80 characters per tool round.
  orchestrated:  per agent turn, a classification call (classification prompt + history, output 150 characters)
                 and a writing call (rules + writing block of about 900 characters + history, output = message).
Characters are converted to tokens at 4 characters per token times 1.3 (the provider states that its current
tokenizer yields about 30% more tokens than earlier ones). No prompt caching is assumed (list input price).
Writes saida/art2/nuvem_art2.json.
"""
import glob
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DADOS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "dados_reais")
HARNESS = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/projetos/llm-medical-sales-agents/art1/harness")
sys.path.insert(0, HARNESS)
import teste_venda as T  # noqa: E402
import orq  # noqa: E402

CH_TOK = 4 / 1.3
SYS_DIR = len(T.REGRAS) + len(T.PROTO_CLI)
SYS_CLASS = len(orq.CLASSIF)
SYS_ESCR = len(T.REGRAS) + 900
PRECO = {"haiku": (0.10, 0.50), "sonnet": (2.00, 10.00)}  # US$ per MTok input, output (provider list, 2026-12-06)


def linha(x):
    quem = {"p": "PESSOA", "bia": "BIA", "s": "SISTEMA"}.get(x["de"], x["de"])
    return len(quem) + 2 + len(x.get("t") or "") + 1


def conversa(rec, orquestrado):
    tin = tout = 0
    hist = 0
    nfer = len(rec.get("ferramentas") or [])
    for x in rec["log"]:
        if x["de"] == "bia":
            txt = x.get("t") or ""
            if orquestrado:
                tin += SYS_CLASS + hist + 10
                tout += 150
                tin += SYS_ESCR + hist
                tout += len(txt)
            else:
                tin += SYS_DIR + hist + 40
                tout += len(txt) + 40
        hist += linha(x)
    if not orquestrado:
        tin += nfer * (SYS_DIR + hist + 250)
        tout += nfer * 80
    return tin / CH_TOK, tout / CH_TOK


res = {}
for cfg in ("f1_haiku", "f1_haiku_orq", "f1_sonnet", "f1_sonnet_orq"):
    fam = "sonnet" if "sonnet" in cfg else "haiku"
    pin, pout = PRECO[fam]
    tins, touts = [], []
    for f in sorted(glob.glob(os.path.join(DADOS, "dif_%s_r*.jsonl" % cfg))):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                a, b = conversa(json.loads(l), cfg.endswith("_orq"))
                tins.append(a); touts.append(b)
    n = len(tins)
    ti, to = sum(tins) / n, sum(touts) / n
    res[cfg] = {"n": n, "tok_in": ti, "tok_out": to, "usd_conv": (ti * pin + to * pout) / 1e6}
    print(cfg, n, round(ti), round(to), "US$/conv %.5f" % res[cfg]["usd_conv"])
json.dump(res, open(os.path.join(BASE, "saida", "art2", "nuvem_art2.json"), "w", encoding="utf-8"), indent=1)
