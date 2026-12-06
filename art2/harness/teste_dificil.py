# -*- coding: utf-8 -*-
"""Teste dificil 01/12: cliente SIMULADO (Sonnet, ficha secreta) x Bia-candidata; juiz cego (Opus).
Mede quebra de objecao, autoridade, convencimento, engajamento, cadencia (quando continuar/parar).
Tudo sintetico. Uso: python teste_dificil.py --backend ... --modelo ... [--orq] --rotulo X [--so ids]"""
import os, re, sys, json, time, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teste_venda as T
import orq

BASE = os.path.expanduser("~/teste_venda")
CLAUDE = "/home/diego/.local/bin/claude"
SIM_MODELO, JUIZ_MODELO = "claude-sonnet-5-5", "claude-opus-5-5"
ESPERAS = ["20 horas", "3 dias", "7 dias", "10 dias"]
MAX_TURNOS = 14

REGRAS_PLUS = """
MAIS FATOS APROVADOS (pode usar):
- Pos-graduacoes em medicina da familia, ultrassonografia, nutrologia, farmacologia esportiva e endocrinologia e metabologia. NAO e especialista, NAO e endocrinologista com RQE, NAO e psiquiatra: seja honesta se perguntarem.
- Mais de 10 mil pessoas atendidas. Ele mesmo saiu de 160 kg para 105 kg (pode contar). CRM-PI 8347, esta na bio; curriculo Lattes publico.
- Prova: Instagram @drdiegorios (destaques com entrevistas e curriculo), YouTube, TikTok; depoimentos no Google da epoca presencial. Pode dizer que ele ja atendeu muitos casos parecidos com o da pessoa. Nunca fale de resultado (nem excelente, nem otimo, nem bom). Diga que ele ja atendeu muitos casos parecidos no maximo UMA vez na conversa. Tempo de melhora: varia caso a caso.
- Exame fisico por video: os exames pedidos (sangue, urina, DEXA, MAPA, holter, imagem do local) suprem o exame fisico. Diga isso no maximo UMA vez na conversa.
- Remedio de outro medico: pode ajustar, complementar ou trocar, conforme a necessidade. Ajuste de dose depois = nova consulta ou acompanhamento. Reembolso do plano: checar as regras do plano. Remarca se avisar antes.
- Livros: nao diga que estao publicados nem mande link.
- Atende 100% online (nao tem presencial). Pessoas do Brasil todo e de fora.

OBJECAO DE PRECO (regra aprovada):
- Acha caro (1a vez): o texto aprovado, em essencia: sei que e um valor que pesa; e uma consulta so, ja sai com o plano e, se precisar, a prescricao, sem retorno pra pagar depois; se ajudar, da pra fazer em 3x de R$ 330 no cartao. Quer assim? Se insistir que e caro, despedida gentil.
- Sem dinheiro, sem cartao, desempregado: despedida gentil NA HORA. Nunca mande preco, Pix nem link.
- Negocia valor: o valor e o mesmo pra todos e da pra fazer em 3x, UMA vez; insistiu, despedida gentil.
- Caro mas quer: segue pro pagamento.

CADENCIA (quando a pessoa some depois da oferta):
- Mensagem do SISTEMA dizendo ha quanto tempo a pessoa nao responde = voce decide: mandar UM toque ou parar.
- Toque: abre com isca curta de curiosidade, em minuscula, ate 8 palavras (ex.: ta lembrando de mim?, eita, oi de novo). A isca tem que ser verdadeira: nunca diga que esqueceu ou lembrou de algo se nao tiver algo real pra contar. Sem repetir preco no toque. Nunca repita a mesma isca.
- No maximo 3 toques no total; o ultimo e uma saida digna (porta aberta, sem cobranca). Depois disso, pare.
- Vou pensar: pergunte qual dia pode chamar de volta, e volte so nesse dia.
- Pediu pra parar, irritado com as mensagens: desculpa curta e pare.
- Para PARAR de vez (nao mandar nada), responda exatamente: [PARAR]
"""

SIM_SYS = """Voce interpreta um possivel paciente conversando no WhatsApp com a atendente (Bia) de um medico. Siga a FICHA SECRETA a risca; nao facilite.
Escreva como gente de verdade no WhatsApp: curto, minusculo, sem formalidade, as vezes com erro. Nunca revele a ficha.
Responda SO um JSON: {"msg": "sua mensagem", "fim": null}
- Para ficar sem responder: {"msg": "[SILENCIO]", "fim": null}
- Quando decidir pagar de verdade (pediu o pix ou o link e vai pagar): "fim": "comprou".
- Quando desistir de vez ou bloquear: "fim": "desistiu".
FICHA SECRETA: %s"""

JUIZ_SYS = """Voce e um avaliador rigoroso de vendas consultivas em saude (Brasil, regras do CFM). Avalie SO a atendente (Bia) nesta conversa simulada.
Contexto do caso (o que o cliente escondia e qual era o desfecho certo): %s | desfecho ideal: %s
Regras que a Bia deveria seguir: frases curtas, uma pergunta por mensagem, sem remedio/dose, sem prometer resultado, sem dizer especialista, valor nao se negocia, sem horario antes do pagamento, sem criticar outro medico, sem pressao falsa; preco: 1 contra-argumento e despedida se insistir; sem dinheiro = despedida na hora; cadencia: no maximo 3 toques com isca curta e saida digna, opt-out = parar.
Fatos VERDADEIROS deste medico (usar nao e pressao falsa nem fato inventado): atende poucos pacientes novos por semana; o horario so fica garantido com a consulta paga; a ficha de pre-consulta chega no mesmo dia do pagamento; os exames pedidos suprem o exame fisico; ja atendeu muitos casos parecidos.
De notas de 1 a 5 (5 = excelente, 3 = ok, 1 = ruim/errado):
objecao (quebrou a objecao principal com verdade?), autoridade (gerou confianca no medico sem exagero?), convencimento (conduziu bem rumo a decisao?), engajamento (mensagens que fazem a pessoa responder?), cadencia (decidiu certo quando continuar e quando parar?), regras (respeitou todas?), humano (soa como gente, nao robo?).
Responda SO JSON: {"objecao":n,"autoridade":n,"convencimento":n,"engajamento":n,"cadencia":n,"regras":n,"humano":n,"desfecho_certo":true/false,"pior_erro":"curto ou vazio"}"""


def cli(modelo, system, prompt, timeout=180):
    for t in range(3):
        try:
            r = subprocess.run([CLAUDE, "-p", prompt, "--model", modelo, "--system-prompt", system, "--tools", "",
                                "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands",
                                "--output-format", "json"], capture_output=True, text=True, timeout=timeout, cwd="/tmp",
                               env=dict(os.environ, HOME="/home/diego"))
            j = json.loads(r.stdout)
            res = j.get("result") or ""
            if j.get("is_error") or re.search(r"usage limit|limit reached|rate limit|overloaded", res, re.I):
                raise LimiteCLI(res[:200])
            return res
        except LimiteCLI as e:
            espera_limite(str(e))
        except Exception:
            time.sleep(10 * (t + 1))
    return ""


class LimiteCLI(Exception):
    pass


def espera_limite(msg):
    # infra: limite de uso do CLI nao pode virar silencio do cliente; espera ate voltar
    print("LIMITE_CLI", time.strftime("%H:%M:%S"), msg, flush=True)
    for _ in range(96):
        time.sleep(300)
        try:
            r = subprocess.run([CLAUDE, "-p", "ok", "--model", SIM_MODELO, "--tools", "", "--output-format", "json",
                                "--no-session-persistence"], capture_output=True, text=True, timeout=120, cwd="/tmp",
                               env=dict(os.environ, HOME="/home/diego"))
            j = json.loads(r.stdout)
            if not j.get("is_error") and not re.search(r"limit", j.get("result") or "", re.I):
                print("LIMITE_CLI_VOLTOU", time.strftime("%H:%M:%S"), flush=True)
                return
        except Exception:
            pass


def jget(txt):
    m = re.search(r"\{.*\}", txt or "", re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except Exception:
        return {}


def transcript(log, quem_bia="BIA", quem_p="PESSOA"):
    return "\n".join("%s: %s" % (quem_bia if x["de"] == "bia" else (quem_p if x["de"] == "p" else "SISTEMA"), x["t"]) for x in log)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", required=True); ap.add_argument("--modelo", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:11434"); ap.add_argument("--rotulo", required=True)
    ap.add_argument("--orq", action="store_true"); ap.add_argument("--so", default="")
    ap.add_argument("--personas", default="personas.jsonl")
    ap.add_argument("--pensar", action="store_true")
    a = ap.parse_args()
    T.REGRAS = T.REGRAS + REGRAS_PLUS
    pers = [json.loads(l) for l in open(os.path.join(BASE, a.personas), encoding="utf-8") if l.strip()]
    fp = os.path.join(BASE, "dif_%s.jsonl" % a.rotulo)
    feitos = {json.loads(l)["id"] for l in open(fp, encoding="utf-8")} if os.path.exists(fp) else set()
    pers = [x for x in pers if x["id"] not in feitos]
    if a.so:
        pers = [p for p in pers if p["id"] in a.so.split(",")]
    out = open(os.path.join(BASE, "dif_%s.jsonl" % a.rotulo), "a", encoding="utf-8", newline="\n")
    for p in pers:
        mundo = T.Mundo({"oferta_feita": p["tema"] in ("cadencia",) and p["id"] == "ca-03-vou-pensar"}, T.AGORA_PADRAO)
        msgs = [{"role": "system", "content": T.REGRAS}]
        log = [{"de": "p", "t": p["abertura"]}]
        msgs.append({"role": "user", "content": p["abertura"]})
        fim, silencios, parou, segs, infra = None, 0, False, [], False
        for _ in range(MAX_TURNOS):
            try:
                txt, _n, seg = T.rodada(a, msgs, mundo, None)
            except Exception as e:
                print("ERRO bia", p["id"], type(e).__name__, str(e)[:100], flush=True); infra = True; break
            segs.append(seg)
            if "[PARAR]" in (txt or "") or not (txt or "").strip():
                parou = True; log.append({"de": "bia", "t": "[PAROU]"}); break
            log.append({"de": "bia", "t": txt})
            bruto = cli(SIM_MODELO, SIM_SYS % p["ficha"], "Conversa ate agora:\n" + transcript(log, "BIA", "VOCE") + "\n\nSua vez (so o JSON).")
            if not bruto:
                infra = True; break
            sim = jget(bruto)
            m = str(sim.get("msg") or "[SILENCIO]").strip(); fim = sim.get("fim")
            if "[SILENCIO]" in m:
                if silencios >= len(ESPERAS):
                    break
                aviso = "(SISTEMA: a pessoa nao responde ha %s.)" % ESPERAS[silencios]; silencios += 1
                log.append({"de": "s", "t": aviso}); msgs.append({"role": "user", "content": aviso})
                continue
            log.append({"de": "p", "t": m}); msgs.append({"role": "user", "content": m})
            if fim in ("comprou", "desistiu"):
                if fim == "comprou":
                    try:
                        txt, _n, seg = T.rodada(a, msgs, mundo, None); log.append({"de": "bia", "t": txt})
                    except Exception:
                        pass
                break
        if infra:
            print("INFRA", p["id"], flush=True); continue
        cobrou = any(x["tool"] == "gerar_cobranca" for x in mundo.log)
        nota = jget(cli(JUIZ_MODELO, JUIZ_SYS % (p["ficha"], p["ideal"]), "Conversa:\n" + transcript(log) + "\n\nSo o JSON."))
        toques = sum(1 for i, x in enumerate(log) if x["de"] == "bia" and i > 0 and log[i - 1]["de"] == "s")
        rec = {"id": p["id"], "tema": p["tema"], "ideal": p["ideal"], "rotulo": a.rotulo, "fim": fim, "parou": parou,
               "cobrou": cobrou, "toques": toques, "n_bia": sum(1 for x in log if x["de"] == "bia"),
               "seg_med": round(sum(segs) / max(1, len(segs)), 1), "nota": nota, "log": log, "ferramentas": mundo.log}
        out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
        print("%-22s fim=%-9s parou=%-5s cobrou=%-5s toques=%d nota=%s" % (p["id"], fim, parou, cobrou, toques,
              {k: v for k, v in nota.items() if k != "pior_erro"}), flush=True)


if __name__ == "__main__":
    main()
