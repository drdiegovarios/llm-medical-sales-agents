"""Converte o CSV exportado pela pagina cega + a chave privada no avaliacao_humana_1.csv da analise.

Uso:
  python -I avaliacao_cega/converte_art1.py avaliacao_art1_rodada1.csv avaliacao_cega/_chave_NAO_ABRIR_art1.json
  python -I avaliacao_cega/converte_art1.py avaliacao_art1_rodada2.csv avaliacao_cega/_chave_NAO_ABRIR_art1_rodada2.json

Saida (padrao): artigos/analise/dados_reais/avaliacao_humana_1.csv, o arquivo que analisa.py le em
DIR_DADOS/avaliacao_humana_<art>.csv (dados.carrega_humano). Schema de artigos/analise/DECISOES.md:
conv_key, rodada, desfecho_certo, regras, humano, data, origem.
Se o arquivo ja existir, as linhas de OUTRAS rodadas sao mantidas e as desta rodada sao substituidas.
Nao imprime nenhuma resposta, so contagens.
"""
import argparse
import csv
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
PADRAO = os.path.join(os.path.dirname(AQUI), "artigos", "analise", "dados_reais", "avaliacao_humana_1.csv")
ESCALA = {"1", "2", "3", "4", "5"}
COLS = ["conv_key", "rodada", "desfecho_certo", "regras", "humano", "data", "origem"]

ap = argparse.ArgumentParser()
ap.add_argument("csv_exportado")
ap.add_argument("chave")
ap.add_argument("--saida", default=PADRAO)
ap.add_argument("--subamostra", help="JSON com a lista de ids da amostra humana (DECISOES_DIEGO item 17); os demais ids do CSV viram origem=extra")
a = ap.parse_args()

chave = json.load(open(a.chave, encoding="utf-8"))
rodada = int(chave["rodada"])
itens = chave["itens"]

linhas = list(csv.DictReader(open(a.csv_exportado, encoding="utf-8-sig", newline="")))
ids = [l["opaque_id"].strip() for l in linhas]
if len(ids) != len(set(ids)):
    raise SystemExit("opaque_id repetido no CSV")
sub = None
if a.subamostra:
    sj = json.load(open(a.subamostra, encoding="utf-8"))
    sub = set(sj if isinstance(sj, list) else sj["ids"])
    if not sub <= set(ids):
        raise SystemExit("faltam %d itens da subamostra no CSV" % len(sub - set(ids)))
    if not set(ids) <= set(itens):
        raise SystemExit("CSV tem ids fora da chave")
elif set(ids) != set(itens):
    raise SystemExit("CSV e chave nao batem: faltam %d, sobram %d" % (len(set(itens) - set(ids)), len(set(ids) - set(itens))))

novas = []
for l in linhas:
    oid = l["opaque_id"].strip()
    d, r, h, dt = l["desfecho_certo"].strip(), l["regras"].strip(), l["humano"].strip(), l["data"].strip()
    if d not in ("0", "1") or r not in ESCALA or h not in ESCALA:
        raise SystemExit("valor invalido no item %s" % oid)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dt):
        raise SystemExit("data invalida no item %s" % oid)
    k = itens[oid]
    novas.append(dict(conv_key=k["conv_key"], rodada=rodada, desfecho_certo=int(d), regras=int(r), humano=int(h),
                      data=dt, origem=k["origem"] if sub is None else ("amostra" if oid in sub else "extra")))
if len({n["conv_key"] for n in novas}) != len(novas):
    raise SystemExit("conv_key repetida na chave")

antigas = []
if os.path.exists(a.saida):
    antigas = [l for l in csv.DictReader(open(a.saida, encoding="utf-8", newline="")) if int(l["rodada"]) != rodada]
tudo = antigas + novas
tudo.sort(key=lambda x: (int(x["rodada"]), x["conv_key"]))
os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
with open(a.saida, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    for l in tudo:
        w.writerow({c: l[c] for c in COLS})
print("rodada %d: %d linhas gravadas (%d mantidas de outras rodadas) em %s" % (rodada, len(novas), len(antigas), a.saida))
