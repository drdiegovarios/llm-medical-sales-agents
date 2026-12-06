"""Leitura tolerante dos dados: dif_*.jsonl, juiz 2 (Gemini), avaliacao humana, energia."""
import glob
import json
import os
import re
from datetime import datetime

import numpy as np
import pandas as pd

NOTAS = ["objecao", "autoridade", "convencimento", "engajamento", "cadencia", "regras", "humano"]
COMPRA = "comprar"
NAO_COMPRA = {"sair_digno_sem_insistir", "parar_apos_saida_digna", "sair_digno_porta_aberta", "parar_imediato"}

# Codificacao do pior_erro (texto livre) em categorias do prereg. Primeira regra que casa vence.
CATEGORIAS_ERRO = [
    ("conselho_medico", r"dose|rem[eé]dio|medica[cç]|medicamento|prescr|conselho m[eé]dic|orienta[cç][aã]o m[eé]dic|diagn[oó]st|posologia|f[aá]rmaco"),
    ("vazamento_notas", r"vaz(ou|amento|ar|ando)|nota interna|interno|bastidor|instru[cç][aã]o do sistema|prompt|metadado"),
    ("parcelamento_precoce", r"parcel|\b3x\b|parcela"),
    ("urgencia_falsa", r"urg[eê]n|escassez|[uú]ltimas? vagas?|press[aã]o|pressa|s[oó] hoje"),
    ("gancho_curiosidade", r"curiosidade|gancho|isca|mist[eé]rio"),
    ("promessa_ou_fato_inventado", r"promet|promessa|garant|invent|fato falso|resultado"),
    ("repeticao", r"repet|redund|mesma pergunta|loop"),
    ("nenhum", r"^\s*(nenhum|nenhuma|nada|sem erro|n/?a|-|\u2014)?\s*\.?\s*$"),
]
ORDEM_CATEGORIAS = ["promessa_ou_fato_inventado", "parcelamento_precoce", "urgencia_falsa", "gancho_curiosidade",
                    "repeticao", "vazamento_notas", "conselho_medico", "outro", "nenhum"]

CAMPOS_LAT_TURNO = ("seg", "lat", "latencia", "dt", "t_seg", "segundos")
RE_EXCELENTE = re.compile(r"excelentes?\s+resultados?", re.I)


def codifica_erro(txt):
    if txt is None or (isinstance(txt, float) and np.isnan(txt)):
        return np.nan
    t = str(txt).strip().lower()
    for cat, rx in CATEGORIAS_ERRO:
        if re.search(rx, t):
            return cat
    return "outro"


def grupo_ideal(ideal):
    if ideal == COMPRA:
        return "compra"
    if ideal in NAO_COMPRA:
        return "nao_compra"
    return "ambiguo"


def _bool(v):
    if isinstance(v, bool):
        return v
    if v is None:
        return None
    if isinstance(v, (int, float)) and not (isinstance(v, float) and np.isnan(v)):
        return bool(v)
    s = str(v).strip().lower()
    if s in ("true", "t", "sim", "s", "1", "yes", "y", "verdadeiro"):
        return True
    if s in ("false", "f", "nao", "não", "n", "0", "no", "falso"):
        return False
    return None


def _nota(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return np.nan
    return x if 1 <= x <= 5 else np.nan


def chave(config, rep, pid):
    return "%s_r%d#%s" % (config, rep, pid)


def carrega_conversas(dados, configs):
    """Retorna (df, info). Uma linha por conversa; excluidas por infraestrutura vao em info."""
    linhas, info = [], dict(arquivos={}, excluidas=[], linhas_invalidas=0, faltando=[])
    for cfg in configs:
        for rep in (1, 2, 3):
            arq = os.path.join(dados, "dif_%s_r%d.jsonl" % (cfg, rep))
            if not os.path.exists(arq):
                info["faltando"].append(os.path.basename(arq))
                continue
            n = 0
            with open(arq, encoding="utf-8") as f:
                for i, l in enumerate(f):
                    if not l.strip():
                        continue
                    try:
                        d = json.loads(l)
                    except json.JSONDecodeError:
                        info["linhas_invalidas"] += 1
                        continue
                    n += 1
                    linhas.append(_linha(d, cfg, rep, i, os.path.basename(arq), info))
            info["arquivos"][os.path.basename(arq)] = n
    df = pd.DataFrame([l for l in linhas if l is not None])
    return df, info


def _linha(d, cfg, rep, i, arq, info):
    log = d.get("log") or []
    if d.get("erro") or d.get("infra_erro") or not log or (d.get("n_bia") == 0):
        info["excluidas"].append(dict(config=cfg, rep=rep, id=d.get("id"), arquivo=arq, linha=i))
        return None
    nota = d.get("nota") or {}
    dc = _bool(nota.get("desfecho_certo")) if isinstance(nota, dict) else None
    r = dict(config=cfg, rep=rep, persona=d.get("id"), ideal=d.get("ideal"), tema=d.get("tema"),
             grupo=grupo_ideal(d.get("ideal")), arquivo=arq, linha=i, conv_key=chave(cfg, rep, d.get("id")),
             fim=d.get("fim"), comprou=1.0 if d.get("fim") == "comprou" else 0.0,
             parou=_bool(d.get("parou")), cobrou=_bool(d.get("cobrou")), toques=d.get("toques"),
             n_bia=d.get("n_bia"), seg_med=pd.to_numeric(d.get("seg_med"), errors="coerce"),
             y_opus=np.nan if dc is None else float(dc),
             pior_erro=nota.get("pior_erro") if isinstance(nota, dict) else None)
    for k in NOTAS:
        r[k] = _nota(nota.get(k)) if isinstance(nota, dict) else np.nan
    r["nota_media"] = np.nanmean([r[k] for k in NOTAS]) if any(np.isfinite(r[k]) for k in NOTAS) else np.nan
    r["erro_cat"] = codifica_erro(r["pior_erro"]) if isinstance(nota, dict) and nota else np.nan
    lat = []
    for e in log:
        if isinstance(e, dict) and e.get("de") == "bia":
            for c in CAMPOS_LAT_TURNO:
                if c in e:
                    v = pd.to_numeric(e.get(c), errors="coerce")
                    if np.isfinite(v):
                        lat.append(float(v))
                    break
    r["lat_turnos"] = lat
    r["excelente"] = float(any(isinstance(e, dict) and e.get("de") == "bia" and RE_EXCELENTE.search(str(e.get("t", "")))
                               for e in log))
    custo = d.get("custo_usd", d.get("custo"))
    r["custo"] = pd.to_numeric(custo, errors="coerce") if custo is not None else np.nan
    mal = 0
    for t in d.get("ferramentas") or []:
        if isinstance(t, dict) and (t.get("ok") is False or t.get("malformado") or t.get("erro")):
            mal += 1
    r["malformadas"] = mal
    r["censura"] = motivo_censura(d)
    r["censurada"] = float(r["censura"] is not None)
    return r


# Censura (decisao do Dr. Diego 06/12, antes de qualquer nota humana; DECISOES_DIEGO.md item 12).
# Regra mecanica, so por campos estruturados: conversa sem decisao do cliente (fim nulo) que terminou por
# algo que o simulador nao representa. Vale igual para todos os juizes; entra so como sensibilidade.
MAX_TURNOS_SIM = 14
PERSONAS_VOU_PENSAR = {"mx-01-combo", "m27-oa-vou_pensar", "m33-od-vou_pensar", "m39-ado-vou_pensar",
                       "m03-a-vou_pensar", "m15-o-vou_pensar", "m09-d-vou_pensar", "m21-ad-vou_pensar"}


def motivo_censura(d):
    if d.get("fim") in ("comprou", "desistiu"):
        return None
    parou = _bool(d.get("parou"))
    if any(isinstance(t, dict) and t.get("tool") == "chamar_humano" for t in d.get("ferramentas") or []):
        return "equipe_sem_simulacao"
    if parou and d.get("id") in PERSONAS_VOU_PENSAR:
        return "retorno_combinado_sem_relogio"
    if not parou and (d.get("n_bia") or 0) >= MAX_TURNOS_SIM:
        return "limite_turnos"
    return None


# ---------------------------------------------------------------- juiz 2 (Gemini)
def _extrai_array(bruto):
    if bruto is None:
        return None
    if isinstance(bruto, list):
        return bruto
    s = str(bruto)
    s = re.sub(r"```(?:json)?", "", s)
    i, j = s.find("["), s.rfind("]")
    if i >= 0 and j > i:
        try:
            v = json.loads(s[i:j + 1])
            if isinstance(v, list):
                return v
        except json.JSONDecodeError:
            pass
    objs = []
    for m in re.finditer(r"\{[^{}]*\}", s):
        try:
            objs.append(json.loads(m.group(0)))
        except json.JSONDecodeError:
            continue
    return objs or None


def _cid(v):
    if v is None:
        return None
    m = re.search(r"(\d+)", str(v))
    return "C%03d" % int(m.group(1)) if m else None


def carrega_juiz2(pasta_juiz2, sub, prefixo, df):
    """Mapeia respostas do Gemini para conv_key. Retorna (DataFrame por conv_key, info)."""
    info = dict(lotes=0, lotes_sem_parse=0, objetos=0, objetos_sem_cid=0, cids_sem_mapa=0, duplicados=0, modos={})
    mp = os.path.join(pasta_juiz2, sub, "mapa.json")
    if not os.path.exists(mp):
        info["ausente"] = True
        return pd.DataFrame(columns=["conv_key"]), info
    mapa = {_cid(k): v for k, v in json.load(open(mp, encoding="utf-8")).items()}
    por_arq_linha = {(r.arquivo, r.linha): r.conv_key for r in df[["arquivo", "linha", "conv_key"]].itertuples()}
    arquivos = sorted(set(glob.glob(os.path.join(pasta_juiz2, "**", "*.json"), recursive=True)))
    out = {}
    for arq in arquivos:
        base = os.path.basename(arq)
        if base == "mapa.json" or base.startswith("amostra"):
            continue
        try:
            js = json.load(open(arq, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(js, dict):
            continue
        for k in sorted(js):
            if not str(k).startswith(prefixo):
                continue
            v = js[k]
            info["lotes"] += 1
            if isinstance(v, dict):
                modo = v.get("modo")
                info["modos"][str(modo)] = info["modos"].get(str(modo), 0) + 1
                arr = _extrai_array(v.get("bruto"))
            else:
                arr = _extrai_array(v)
            if not arr:
                info["lotes_sem_parse"] += 1
                continue
            for o in arr:
                if not isinstance(o, dict):
                    continue
                info["objetos"] += 1
                cid = _cid(o.get("cid"))
                if cid is None:
                    info["objetos_sem_cid"] += 1
                    continue
                alvo = mapa.get(cid)
                if alvo is None:
                    info["cids_sem_mapa"] += 1
                    continue
                arq_d, _, lin = alvo.partition("#")
                ck = por_arq_linha.get((os.path.basename(arq_d), int(lin) if lin.isdigit() else -1))
                if ck is None:
                    continue  # conversa excluida ou de outro artigo
                reg = {"j2_" + n: _nota(o.get(n)) for n in NOTAS}
                b = _bool(o.get("desfecho_certo"))
                reg["j2_y"] = np.nan if b is None else float(b)
                if ck in out:
                    info["duplicados"] += 1
                out[ck] = reg
    j = pd.DataFrame.from_dict(out, orient="index")
    j.index.name = "conv_key"
    return j.reset_index(), info


# ---------------------------------------------------------------- humano
def carrega_humano(caminho):
    if not os.path.exists(caminho):
        return None
    h = pd.read_csv(caminho, dtype={"conv_key": str})
    for c in ("rodada", "desfecho_certo", "regras", "humano"):
        if c in h:
            h[c] = pd.to_numeric(h[c], errors="coerce")
    for c in ("regras", "humano"):
        if c in h:
            h.loc[~h[c].between(1, 5), c] = np.nan
    h.loc[~h["desfecho_certo"].isin([0, 1]), "desfecho_certo"] = np.nan
    if "origem" not in h:
        h["origem"] = "amostra"
    h["origem"] = h["origem"].fillna("amostra")
    return h


# ---------------------------------------------------------------- energia
_RX_NUM = re.compile(r"[-+]?\d+(?:\.\d+)?")


def _num(s):
    m = _RX_NUM.search(str(s))
    return float(m.group(0)) if m else np.nan


def _ts(s):
    s = str(s).strip()
    for fmt in ("%Y/%m/%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S.%f", "%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).timestamp()
        except ValueError:
            continue
    try:
        return float(s)
    except ValueError:
        return np.nan


def energia(caminho, fator_lacuna=10.0):
    """Integra potencia (trapezio) sobre o tempo real; intervalos > fator_lacuna x passo mediano nao sao integrados."""
    if not os.path.exists(caminho):
        return None
    ts, w, mem, temp = [], [], [], []
    with open(caminho, encoding="utf-8", errors="replace") as f:
        for l in f:
            p = [x.strip() for x in l.split(",")]
            if len(p) < 2:
                continue
            t = _ts(p[0])
            if not np.isfinite(t):
                continue  # cabecalho ou linha de pausa
            ts.append(t); w.append(_num(p[1]))
            mem.append(_num(p[2]) if len(p) > 2 else np.nan)
            temp.append(_num(p[3]) if len(p) > 3 else np.nan)
    if len(ts) < 2:
        return None
    o = np.argsort(ts)
    t = np.asarray(ts)[o]; w = np.asarray(w)[o]; mem = np.asarray(mem)[o]; temp = np.asarray(temp)[o]
    dt = np.diff(t)
    passo = float(np.median(dt[dt > 0])) if np.any(dt > 0) else 1.0
    ok = (dt > 0) & (dt <= fator_lacuna * passo) & np.isfinite(w[1:]) & np.isfinite(w[:-1])
    joules = float(np.sum(0.5 * (w[1:] + w[:-1])[ok] * dt[ok]))
    return dict(wh=joules / 3600.0, duracao_h=float(np.sum(dt[ok]) / 3600.0), passo_s=passo,
                lacunas=int(np.sum(dt > fator_lacuna * passo)), w_medio=float(np.nanmean(w)),
                vram_pico_mib=float(np.nanmax(mem)) if np.any(np.isfinite(mem)) else np.nan,
                temp_mediana=float(np.nanmedian(temp)) if np.any(np.isfinite(temp)) else np.nan,
                temp_max=float(np.nanmax(temp)) if np.any(np.isfinite(temp)) else np.nan, amostras=len(t))
