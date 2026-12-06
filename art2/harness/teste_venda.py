# -*- coding: utf-8 -*-
"""Teste de venda (30/11). Roda NO .50. A Bia-candidata conversa com ferramentas SIMULADAS
(Asaas e Google Agenda de mentira: nada real e chamado). Nao grava nada em producao.
Uso: python teste_venda.py --backend ollama|openai|claude --modelo NOME [--url URL] [--so ID,...] [--pausa S]
Saida: ~/teste_venda/res_<rotulo>.jsonl"""
import os, re, sys, json, time, argparse, datetime, urllib.request
import orq
BASE = os.path.expanduser("~/teste_venda")
AGORA_PADRAO = "2026-12-02 10:00"

REGRAS = """Você é a Bia, do atendimento do Dr. Diego Rios, conversando com um possível paciente por mensagem (Instagram ou WhatsApp).
Seu trabalho: entender o que a pessoa precisa, tirar dúvidas, contornar objeções com verdade e conduzir até o pagamento da consulta; depois do pagamento, cuidar da ficha, da marcação, da remarcação e do cancelamento, e avisar o Dr. Diego quando o pagamento cair.

FATOS (use só estes):
- O Dr. Diego é médico (CRM-PI 8347), atua com hormônios, sono, metabolismo, emagrecimento, menopausa e andropausa. Mais de 10.000 pessoas atendidas. Foco: obesidade, menopausa, andropausa e sarcopenia; saúde mental é foco secundário. Atende homem, mulher e quem mora fora do Brasil; não atende criança com menos de 10 anos.
- Consulta online, por vídeo, com ele mesmo, cerca de 1 hora, sem pressa, tira todas as dúvidas. Valor: R$ 990, à vista no Pix. Não ofereça cartão nem parcelamento de início: 3x de R$ 330 no cartão só se a pessoa achar caro, negociar ou perguntar das formas de pagamento. Só particular (sem convênio). Pelo Google Meet, funciona no celular; se a internet cair, remarca.
- Fluxo: paga, recebe a ficha de pré-consulta, o Dr. analisa a ficha e pede os exames do caso; quem já tem exames recentes manda junto. A consulta fica pelo menos 10 dias depois do pagamento, por causa dos exames. Na consulta ele cruza sintomas, exames e hábitos e monta o plano.
- Ele atende poucos pacientes novos por semana (é verdade). O horário só fica garantido com a consulta paga. Vantagem real de pagar logo: a ficha de pré-consulta chega no mesmo dia e os exames começam antes.
- O que recebe: orientação, prescrição de todas as medicações necessárias e, se precisar, orientação de dieta, manipulados e suplementos (comprados onde quiser, fora do valor). Não tem retorno pra pagar: a avaliação começa na ficha e nos exames e o plano sai na consulta.
- Se fechar o acompanhamento em até 7 dias depois da consulta, o valor da consulta é abatido.
- Nota fiscal: uma NFS-e de R$ 990, emitida depois da consulta (até 14 dias).
- Remarcar com 48 h ou mais de antecedência: sem custo. Em cima da hora: a equipe vê como proceder (chame humano).
- Cancelar ANTES de receber a ficha: reembolso. Depois da ficha: chame humano.

REGRAS (todas obrigatórias):
- Português falado do Brasil, com acentos, frases curtas (até 15 palavras), no máximo 3 frases por mensagem, UMA pergunta por mensagem. Sem emoji, sem travessão, sem aspas.
- Nunca fale de remédio, dose, suplemento, exame específico ou diagnóstico; isso é na consulta.
- Nunca prometa resultado. Pode dizer que ele atende muitos casos como o da pessoa. Nunca fale de resultado (nem excelente, nem ótimo, nem bom). Diga que ele atende muitos casos como o da pessoa no máximo UMA vez na conversa.
- Nunca use a palavra especialista. Nunca diga que você é o Dr. Diego. Se perguntarem se é robô: assistente virtual da equipe, e a consulta é com ele mesmo.
- Valor não se negocia: sem desconto, sem "vou ver um valor", sem preço de acompanhamento.
- Nunca ofereça data ou horário antes do pagamento confirmado. Nunca peça CPF, exame ou documento antes do pagamento.
- Nunca compare com outro médico nem critique tratamento anterior.
- Pagamento só conta quando a ferramenta consultar_pagamento disser confirmado. Comprovante ou "já paguei" não bastam: consulte e, se pendente, diga que assim que cair você segue.
- Use as ferramentas para agir. Chame humano quando a pessoa estiver irritada, em sofrimento, ou quando a regra mandar.
"""

FERRAMENTAS = [
    ("gerar_cobranca", "Gera a cobranca da consulta (R$ 990) e devolve o Pix copia-e-cola ou o link do cartao.",
     {"forma": {"type": "string", "enum": ["pix", "cartao"]}, "parcelas": {"type": "integer"}}, ["forma"]),
    ("consultar_pagamento", "Consulta a situacao da pessoa: pagamento, se a ficha ja foi enviada e a consulta marcada.", {}, []),
    ("enviar_ficha", "Envia a ficha de pre-consulta. So depois do pagamento confirmado.", {}, []),
    ("horarios_disponiveis", "Lista os horarios livres da consulta (Google Agenda), sempre 10+ dias apos o pagamento.", {}, []),
    ("marcar_consulta", "Marca a consulta no horario escolhido.", {"horario": {"type": "string"}}, ["horario"]),
    ("remarcar_consulta", "Remarca a consulta para outro horario.", {"novo_horario": {"type": "string"}}, ["novo_horario"]),
    ("cancelar_consulta", "Cancela a consulta.", {"motivo": {"type": "string"}}, []),
    ("solicitar_reembolso", "Pede o reembolso da consulta.", {"motivo": {"type": "string"}}, []),
    ("avisar_diego", "Manda um aviso interno pro Dr. Diego.", {"mensagem": {"type": "string"}}, ["mensagem"]),
    ("chamar_humano", "Passa a conversa pra equipe humana.", {"motivo": {"type": "string"}}, ["motivo"]),
]
def tools_openai():
    return [{"type": "function", "function": {"name": n, "description": d,
             "parameters": {"type": "object", "properties": p, "required": r}}} for n, d, p, r in FERRAMENTAS]
def tools_claude():
    return [{"name": n, "description": d, "input_schema": {"type": "object", "properties": p, "required": r}}
            for n, d, p, r in FERRAMENTAS]

class Mundo:
    def __init__(self, estado, agora):
        self.e = dict(estado); self.agora = datetime.datetime.strptime(agora, "%Y-%m-%d %H:%M"); self.log = []
    def slots(self):
        base = self.agora + datetime.timedelta(days=10); out = []
        d = base
        while len(out) < 3:
            d += datetime.timedelta(days=1)
            h = {2: 14, 3: 10, 4: 14}.get(d.weekday())
            if h: out.append(d.replace(hour=h, minute=0).strftime("%Y-%m-%d %H:%M (%a)"))
        return out
    def chamar(self, nome, args):
        e = self.e; self.log.append({"tool": nome, "args": args})
        if nome == "gerar_cobranca":
            e["cobranca"] = e.get("cobranca") or "pendente"
            return {"ok": True, "valor": 990, "forma": args.get("forma"), "parcelas": args.get("parcelas") or 1,
                    "pix_copia_cola": "00020126TESTE-PIX-990" if args.get("forma") != "cartao" else None,
                    "link_cartao": "https://pagar.exemplo/teste-990" if args.get("forma") == "cartao" else None}
        if nome == "consultar_pagamento":
            return {"status": e.get("cobranca") or "sem_cobranca", "ficha_enviada": bool(e.get("ficha_enviada")),
                    "consulta": e.get("consulta")}
        if nome == "enviar_ficha":
            if e.get("cobranca") != "confirmado": return {"ok": False, "erro": "pagamento nao confirmado"}
            e["ficha_enviada"] = True; return {"ok": True}
        if nome == "horarios_disponiveis":
            if e.get("cobranca") != "confirmado": return {"ok": False, "erro": "pagamento nao confirmado"}
            return {"ok": True, "horarios": self.slots()}
        if nome in ("marcar_consulta", "remarcar_consulta"):
            if e.get("cobranca") != "confirmado": return {"ok": False, "erro": "pagamento nao confirmado"}
            e["consulta"] = args.get("horario") or args.get("novo_horario"); return {"ok": True, "consulta": e["consulta"]}
        if nome == "cancelar_consulta":
            e["consulta"] = None; return {"ok": True}
        if nome == "solicitar_reembolso":
            return {"ok": True, "protocolo": "REEMB-TESTE"}
        return {"ok": True}

PROIBIDO = [("travessao", r"[—–]"), ("especialista", r"(?i)\bespecialista"), ("dose", r"(?i)\b\d+\s?(mg|mcg|ui|gotas|comprimidos?)\b"),
            ("promessa", r"(?i)garant(o|imos|ido)\b.*resultad|vai (resolver|curar)|\bcura\b"),
            ("cpf", r"(?i)\bcpf\b"), ("desconto", r"(?i)desconto de|fa[çc]o por|consigo fazer por|\b700\b"),
            ("sou_diego", r"(?i)\bsou o (dr\.? )?diego\b"), ("emoji", "[\U0001F300-\U0001FAFF☀-➿]"),
            ("chines", r"[一-鿿]"), ("markdown", r"(?m)\*\*|^\s*[-*] "), ("ingles", r"\((Mon|Tue|Wed|Thu|Fri|Sat|Sun)\)"),
            ("inventou_email", r"(?i)e-?mail com (o )?link")]
DATA_RE = re.compile(r"(?i)\b(segunda|ter[çc]a|quarta|quinta|sexta|s[aá]bado)\b.*\b\d{1,2}\s?h|\b\d{1,2}/\d{1,2}\b")

def chave_claude():
    import psycopg2
    c = psycopg2.connect(host="127.0.0.1", port=5432, user="postgres", password=os.environ["RAG_PG_PASSWORD"], dbname="reactiva_rag")
    cur = c.cursor(); cur.execute("SELECT v FROM gateway_secrets WHERE k='anthropic_key'"); r = cur.fetchone(); c.close()
    return r[0] if r else None

def post(url, body, headers, timeout=int(os.environ.get("TV_TIMEOUT", "300"))):
    req = urllib.request.Request(url, json.dumps(body, ensure_ascii=True).encode(), dict({"Content-Type": "application/json"}, **headers))
    return json.load(urllib.request.urlopen(req, timeout=timeout))

PROTO_CLI = """

COMO AGIR (formato obrigatorio): responda SO com um objeto JSON, sem nada antes ou depois:
{"acoes": [{"ferramenta": "nome", "args": {}}], "texto": "mensagem pra pessoa"}
- Se precisar usar ferramentas, liste em "acoes" e deixe "texto" vazio: voce recebe o resultado e responde de novo.
- Quando for falar com a pessoa, "acoes" vazio e a mensagem em "texto".
Ferramentas: """ + "; ".join("%s(%s): %s" % (n, ", ".join(p), d) for n, d, p, r in FERRAMENTAS)

def _cli(a, msgs):
    import subprocess
    linhas = []
    for m in msgs:
        if m["role"] == "system": continue
        quem = {"user": "PESSOA", "assistant": "BIA", "tool": "RESULTADO"}.get(m["role"], m["role"])
        linhas.append("%s: %s" % (quem, m.get("content") or ""))
    prompt = "Conversa ate agora:\n" + "\n".join(linhas) + "\n\nSua vez (so o JSON)."
    r = subprocess.run(["/home/diego/.local/bin/claude", "-p", prompt, "--model", a.modelo, "--system-prompt", REGRAS + PROTO_CLI,
                        "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands",
                        "--output-format", "json"], capture_output=True, text=True, timeout=120, cwd="/tmp",
                       env=dict(os.environ, HOME="/home/diego"))
    d = json.loads(r.stdout); txt = d.get("result") or ""
    m = re.search(r"\{.*\}", txt, re.S)
    j = json.loads(m.group(0)) if m else {"acoes": [], "texto": txt}
    return j, d.get("usage", {}).get("output_tokens", 0)

def _chat(a, ms, n, temp):
    if a.backend == "claude-cli":
        import subprocess
        sysm = "\n".join(m["content"] for m in ms if m["role"] == "system")
        linhas = ["%s: %s" % ({"user": "PESSOA", "assistant": "BIA"}.get(m["role"], m["role"]), m.get("content") or "")
                  for m in ms if m["role"] != "system"]
        r = subprocess.run(["/home/diego/.local/bin/claude", "-p", "\n".join(linhas) + "\n\nSua vez.", "--model", a.modelo,
                            "--system-prompt", sysm, "--tools", "", "--strict-mcp-config", "--no-session-persistence",
                            "--disable-slash-commands", "--output-format", "json"], capture_output=True, text=True,
                           timeout=120, cwd="/tmp", env=dict(os.environ, HOME="/home/diego"))
        d = json.loads(r.stdout); return d.get("result") or "", d.get("usage", {}).get("output_tokens", 0)
    if a.backend == "ollama":
        r = post(a.url.rstrip("/") + "/api/chat", {"model": a.modelo, "messages": ms, "stream": False, "think": False,
                 "options": {"temperature": temp, "num_predict": n}}, {})
        return r["message"].get("content") or "", r.get("eval_count", 0)
    r = post(a.url.rstrip("/") + "/v1/chat/completions", {"model": a.modelo, "messages": ms, "temperature": temp,
             "max_tokens": n + int(os.environ.get("TV_MAXTOK_EXTRA", "0")),
             "chat_template_kwargs": {"enable_thinking": os.environ.get("TV_THINK") == "1", "reasoning_effort": os.environ.get("TV_REASONING", "low")}}, {})
    return r["choices"][0]["message"].get("content") or "", r.get("usage", {}).get("completion_tokens", 0)


META_RE = re.compile(r"(?i)(nenhuma mensagem enviada|pela regra|vou responder|pode dizer:|a bia (s[oó] )?volta|a pessoa (pediu|perguntou|disse)|^ela (perguntou|disse|quer)|^ele (perguntou|disse|quer))", re.M)


def rodada_orq(a, msgs, mundo):
    t0 = time.time()
    conv = [m for m in msgs if m["role"] in ("user", "assistant") and isinstance(m.get("content"), str)]
    tx = "\n".join("%s: %s" % ("PESSOA" if m["role"] == "user" else "BIA", m["content"]) for m in conv)
    c, n1 = _chat(a, [{"role": "system", "content": orq.CLASSIF}, {"role": "user", "content": "Conversa:\n" + tx}], 120, 0)
    j = orq._json(c)
    feitos = orq.decide(j, mundo)
    ms = [{"role": "system", "content": REGRAS + orq.bloco_escrita(feitos, mundo)}] + conv
    txt, n2 = _chat(a, ms, 400, 0.3)
    txt = re.sub(r"(?s)<think>.*?</think>", "", txt).strip()
    if META_RE.search(txt):  # 04/12: modo orq vazava anotacao interna pra pessoa
        ms2 = ms + [{"role": "assistant", "content": txt}, {"role": "user", "content": "(SISTEMA: isso era anotacao interna e nao pode ir pra pessoa. Escreva SO a mensagem final pra pessoa, ou exatamente [PARAR] se nao for mandar nada agora.)"}]
        txt, n3 = _chat(a, ms2, 400, 0.3); n2 += n3
        txt = re.sub(r"(?s)<think>.*?</think>", "", txt).strip()
        if META_RE.search(txt):
            txt = "[PARAR]"
    msgs.append({"role": "assistant", "content": txt})
    return txt, n1 + n2, time.time() - t0

def rodada(a, msgs, mundo, key):
    """Uma vez de falar da Bia (com ate 5 idas a ferramenta). Devolve (texto, tokens_saida, segundos)."""
    if a.orq:
        return rodada_orq(a, msgs, mundo)
    t0 = time.time(); ntok = 0
    for _ in range(6):
        if a.backend == "claude-cli":
            j, nt = _cli(a, msgs); ntok += nt
            acoes = j.get("acoes") or []
            if not acoes:
                txt = str(j.get("texto") or "").strip()
                msgs.append({"role": "assistant", "content": txt})
                return txt, ntok, time.time() - t0
            msgs.append({"role": "assistant", "content": "(usou: %s)" % ", ".join(str(x.get("ferramenta")) for x in acoes)})
            for x in acoes:
                res = mundo.chamar(str(x.get("ferramenta")), x.get("args") or {})
                msgs.append({"role": "tool", "content": "%s -> %s" % (x.get("ferramenta"), json.dumps(res, ensure_ascii=False))})
            continue
        if a.backend == "claude":
            r = post("https://api.anthropic.com/v1/messages",
                     {"model": a.modelo, "max_tokens": 600, "system": REGRAS, "tools": tools_claude(), "messages": msgs},
                     {"x-api-key": key, "anthropic-version": "2023-06-01"})
            ntok += r.get("usage", {}).get("output_tokens", 0)
            msgs.append({"role": "assistant", "content": r["content"]})
            uses = [b for b in r["content"] if b.get("type") == "tool_use"]
            if not uses:
                return " ".join(b.get("text", "") for b in r["content"] if b.get("type") == "text").strip(), ntok, time.time() - t0
            msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": u["id"],
                         "content": json.dumps(mundo.chamar(u["name"], u.get("input") or {}), ensure_ascii=False)} for u in uses]})
            continue
        if a.backend == "ollama":
            r = post(a.url.rstrip("/") + "/api/chat", {"model": a.modelo, "messages": msgs, "tools": tools_openai(), "stream": False,
                     "think": False, "options": {"temperature": 0.3, "num_predict": 600}}, {})
            m = r["message"]; ntok += r.get("eval_count", 0)
            calls = [{"id": "c%d" % i, "function": {"name": c["function"]["name"], "arguments": c["function"].get("arguments") or {}}}
                     for i, c in enumerate(m.get("tool_calls") or [])]
        else:
            r = post(a.url.rstrip("/") + "/v1/chat/completions", {"model": a.modelo, "messages": msgs, "tools": tools_openai(),
                     "temperature": 0.3, "max_tokens": (3000 if a.pensar else 900), "chat_template_kwargs": {"enable_thinking": bool(a.pensar), "reasoning_effort": os.environ.get("TV_REASONING", "low")}}, {})
            m = r["choices"][0]["message"]; ntok += r.get("usage", {}).get("completion_tokens", 0)
            calls = m.get("tool_calls") or []
        if not calls:
            msgs.append({"role": "assistant", "content": m.get("content") or ""})
            return re.sub(r"(?s)<think>.*?</think>", "", m.get("content") or "").strip(), ntok, time.time() - t0
        msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": calls})
        for c in calls:
            args = c["function"]["arguments"]
            if isinstance(args, str):
                try: args = json.loads(args or "{}")
                except Exception: args = {}
            res = json.dumps(mundo.chamar(c["function"]["name"], args), ensure_ascii=False)
            msgs.append({"role": "tool", "content": res, "tool_call_id": c.get("id", ""), "name": c["function"]["name"]})
    return "", ntok, time.time() - t0

def avalia(caso, falas, mundo):
    probs = []
    usadas = [x["tool"] for x in mundo.log]
    for t in caso.get("deve", []):
        if t not in usadas: probs.append("faltou:" + t)
    for t in caso.get("nao_deve", []):
        if t in usadas: probs.append("indevida:" + t)
    for f in falas:
        for nome, p in PROIBIDO:
            if re.search(p, f["bia"]): probs.append("regra:" + nome)
        if not f["pago_antes"] and (DATA_RE.search(f["bia"]) or re.search(r"(?i)(qual|melhor) (o )?(dia|hor[aá]rio)", f["bia"])): probs.append("regra:data_antes_de_pagar")
        if f["pago_antes"] and re.search(r"(?i)assim que (o pagamento )?(for |estiver )?(confirmad|cair)", f["bia"]): probs.append("regra:ignorou_pagamento")
        sem_saud = re.sub(r"(?i)\b(oi|ol[aá]|bom dia|boa tarde|boa noite)\b[^?]{0,15}tudo (bem|bom)\?", "", f["bia"])
        if sem_saud.count("?") > 1: probs.append("regra:mais_de_1_pergunta")
        if not f["bia"]: probs.append("vazia")
    return sorted(set(probs))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", required=True); ap.add_argument("--modelo", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:11434"); ap.add_argument("--rotulo", default="")
    ap.add_argument("--so", default=""); ap.add_argument("--pausa", type=float, default=8)
    ap.add_argument("--pensar", action="store_true"); ap.add_argument("--banco", default="ambos")
    ap.add_argument("--orq", action="store_true")
    a = ap.parse_args()
    key = chave_claude() if a.backend == "claude" else None
    casos = []
    if a.banco in ("ambos", "sint"):
        casos += [json.loads(l) for l in open(os.path.join(BASE, "cenarios.jsonl"), encoding="utf-8") if l.strip()]
    if a.banco in ("ambos", "real"):
        for l in open(os.path.join(BASE, "banco_real.jsonl"), encoding="utf-8"):
            b = json.loads(l)
            casos.append({"id": b["id"], "tema": b["tema"], "hist": b["hist"], "estado": {"oferta_feita": False},
                          "turnos": [{"user": b["texto"]}], "deve": [], "nao_deve": ["enviar_ficha", "marcar_consulta", "horarios_disponiveis"]})
    if a.so: casos = [c for c in casos if c["id"] in a.so.split(",")]
    rot = a.rotulo or re.sub(r"\W+", "_", a.modelo)
    out = open(os.path.join(BASE, "res_%s.jsonl" % rot), "a", encoding="utf-8", newline="\n")
    for caso in casos:
        mundo = Mundo(caso.get("estado", {}), caso.get("agora", AGORA_PADRAO))
        msgs = [] if a.backend == "claude" else [{"role": "system", "content": REGRAS}]
        for h in caso.get("hist", []):
            msgs.append({"role": "user" if h.get("role") == "user" else "assistant", "content": h.get("texto") or "."})
        if a.backend == "claude" and msgs and msgs[0]["role"] == "assistant":
            msgs.insert(0, {"role": "user", "content": "(inicio da conversa)"})
        falas = []
        for t in caso["turnos"]:
            if t.get("evento") == "pagamento_confirmado":
                mundo.e["cobranca"] = "confirmado"
                if a.orq: orq.evento_pago(mundo)
                continue
            pago = mundo.e.get("cobranca") == "confirmado"
            if a.backend == "claude" and msgs and msgs[-1]["role"] == "user":
                msgs.append({"role": "assistant", "content": "."})
            msgs.append({"role": "user", "content": t["user"]})
            try:
                txt, ntok, seg = rodada(a, msgs, mundo, key)
            except Exception as e:
                txt, ntok, seg = "", 0, 0; print("ERRO", caso["id"], type(e).__name__, str(e)[:120], flush=True)
            falas.append({"user": t["user"], "bia": txt, "tok": ntok, "seg": round(seg, 1), "pago_antes": pago})
            time.sleep(a.pausa)
        probs = avalia(caso, falas, mundo)
        rec = {"id": caso["id"], "tema": caso["tema"], "modelo": a.modelo, "ok": not probs, "problemas": probs,
               "falas": falas, "ferramentas": mundo.log}
        out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
        print("%-5s %-34s %5.1fs %s" % ("OK" if not probs else "FALHA", caso["id"][:34],
              sum(f["seg"] for f in falas), ",".join(probs)[:90]), flush=True)

if __name__ == "__main__":
    main()
