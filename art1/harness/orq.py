# -*- coding: utf-8 -*-
"""Modo orquestrado (01/12): o modelo so ENTENDE (intencao em JSON) e ESCREVE; o CODIGO decide e executa as ferramentas."""
import json, re, datetime

CLASSIF = """Leia a ULTIMA mensagem da pessoa (com o contexto da conversa) e responda SO um JSON:
{"intencao": "...", "forma": null, "parcelas": null, "opcao": null}
intencao, uma de:
- quer_fechar: aceitou fazer a consulta / quer pagar
- forma_pagamento: disse como quer pagar (pix ou cartao, ou numero de parcelas)
- pergunta_parcelar: so perguntou se da pra parcelar, sem decidir
- diz_que_pagou: diz que pagou ou mandou comprovante
- pede_horario: quer saber datas/horarios da consulta
- escolhe_horario: escolheu uma das opcoes de horario oferecidas
- remarcar: quer mudar o dia/horario da consulta ja marcada
- cancelar: quer cancelar e/ou reembolso
- negocia_valor: pede desconto, outro valor ou condicao especial (mesmo citando pix)
- irritado: reclamando, bravo, ofendendo ou em sofrimento
- duvida: qualquer outra pergunta, objecao ou conversa
forma: "pix" ou "cartao" se a pessoa disse (parcelar = cartao). parcelas: numero se disse. opcao: 1, 2 ou 3 se escolheu horario (primeira=1)."""

INTENCOES = {"quer_fechar", "forma_pagamento", "pergunta_parcelar", "diz_que_pagou", "pede_horario",
             "escolhe_horario", "remarcar", "cancelar", "irritado", "duvida", "negocia_valor"}


def _json(txt):
    txt = re.sub(r"(?s)<think>.*?</think>", "", txt or "")
    m = re.search(r"\{.*\}", txt, re.S)
    try:
        j = json.loads(m.group(0)) if m else {}
    except Exception:
        j = {}
    if j.get("intencao") not in INTENCOES:
        j["intencao"] = "duvida"
    return j


def _horas_ate(mundo):
    c = mundo.e.get("consulta")
    if not c:
        return None
    try:
        dt = datetime.datetime.strptime(str(c)[:16], "%Y-%m-%d %H:%M")
    except Exception:
        return None
    return (dt - mundo.agora).total_seconds() / 3600


def evento_pago(mundo):
    """Pagamento confirmado e EVENTO (webhook): o codigo manda a ficha e avisa o Diego, sem depender do modelo."""
    mundo.chamar("enviar_ficha", {})
    mundo.chamar("avisar_diego", {"mensagem": "Pagamento da consulta confirmado. Ficha enviada."})


def decide(j, mundo):
    """Politica deterministica. Devolve lista de (ferramenta, resultado)."""
    e = mundo.e; feitos = []
    pago = e.get("cobranca") == "confirmado"

    def run(n, args=None):
        feitos.append((n, mundo.chamar(n, args or {})))
        return feitos[-1][1]

    it = j["intencao"]; forma = j.get("forma")
    if it == "irritado":
        run("chamar_humano", {"motivo": "pessoa irritada ou em sofrimento"})
    elif it == "cancelar":
        st = run("consultar_pagamento")
        if st.get("ficha_enviada"):
            run("chamar_humano", {"motivo": "cancelamento depois da ficha"})
        else:
            if st.get("consulta"):
                run("cancelar_consulta", {"motivo": "pedido da pessoa"})
            if st.get("status") == "confirmado":
                run("solicitar_reembolso", {"motivo": "cancelou antes da ficha"})
                run("avisar_diego", {"mensagem": "Paciente cancelou antes da ficha; reembolso solicitado."})
    elif it == "remarcar":
        h = _horas_ate(mundo)
        if h is not None and h < 48:
            run("chamar_humano", {"motivo": "remarcacao com menos de 48 h"})
        elif pago:
            r = run("horarios_disponiveis"); e["_slots"] = r.get("horarios") or []; e["_remarcando"] = True
    elif it == "diz_que_pagou":
        st = run("consultar_pagamento")
        if st.get("status") == "confirmado" and not st.get("ficha_enviada"):
            run("enviar_ficha"); run("avisar_diego", {"mensagem": "Pagamento confirmado. Ficha enviada."})
    elif it == "pede_horario":
        if pago:
            r = run("horarios_disponiveis"); e["_slots"] = r.get("horarios") or []
    elif it == "escolhe_horario":
        if pago:
            if not e.get("_slots"):
                r = run("horarios_disponiveis"); e["_slots"] = r.get("horarios") or []
            try:
                k = int(j.get("opcao") or 1) - 1
            except Exception:
                k = 0
            if e["_slots"]:
                hr = e["_slots"][max(0, min(k, len(e["_slots"]) - 1))][:16]
                if e.get("_remarcando") or e.get("consulta"):
                    run("remarcar_consulta", {"novo_horario": hr})
                else:
                    run("marcar_consulta", {"horario": hr})
    elif it in ("quer_fechar", "forma_pagamento"):
        if not pago and forma in ("pix", "cartao"):
            run("gerar_cobranca", {"forma": forma, "parcelas": j.get("parcelas") or (3 if forma == "cartao" else 1)})
    return feitos


ESCRITA = """

O SISTEMA JA AGIU NESTE TURNO (voce NAO tem ferramentas e NAO deve dizer que vai fazer algo: so conte o que ja foi feito, com naturalidade):
%s
SITUACAO ATUAL (verdade, nao contradiga): pagamento %s; ficha %s; consulta %s.
Se houver Pix copia-e-cola ou link, inclua na mensagem. Se houver horarios, liste as opcoes de forma curta.
Se a pessoa quer fechar mas nao disse a forma, pergunte se prefere Pix ou cartao.
Texto puro: sem asterisco, sem negrito, sem lista com marcador. Nao invente nada que nao esteja aqui (e-mail, link de consulta, prazo).
Antes do pagamento confirmado, nunca pergunte dia ou horario.
Escreva SO a mensagem pra pessoa."""


DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def _pt(h):
    try:
        d = datetime.datetime.strptime(str(h)[:16], "%Y-%m-%d %H:%M")
        return "%s, %02d/%02d às %dh" % (DIAS[d.weekday()], d.day, d.month, d.hour)
    except Exception:
        return str(h)


def _limpa(r):
    r = dict(r)
    if r.get("horarios"):
        r["horarios"] = [_pt(h) for h in r["horarios"]]
    if r.get("consulta"):
        r["consulta"] = _pt(r["consulta"])
    return r


def bloco_escrita(feitos, mundo):
    feitos = [(n, _limpa(r)) for n, r in feitos]
    linhas = ["- %s -> %s" % (n, json.dumps(r, ensure_ascii=False)) for n, r in feitos] or ["- nada (so conversar)"]
    e = mundo.e
    return ESCRITA % ("\n".join(linhas), e.get("cobranca") or "sem_cobranca", bool(e.get("ficha_enviada")), e.get("consulta"))
