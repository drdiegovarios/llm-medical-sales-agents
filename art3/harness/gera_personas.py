# -*- coding: utf-8 -*-
"""Matriz de personas 01/12: combinacoes de objecao x vidas diferentes x comportamento. Tudo sintetico.
Todas carregam a duvida central: sera que ele resolve o MEU caso."""
import json, random, os

rnd = random.Random(1201)

OBJ = {
    "A": "AUTORIDADE PERCEBIDA: nao conhece o medico, nao sabe se ele e bom/serio, quer prova de que ele entende do assunto",
    "D": "DINHEIRO: tem o dinheiro mas acha caro e precisa ser convencida(o) de que vale",
    "O": "ONLINE: duvida que consulta por video funcione, acha que medico precisa examinar pessoalmente",
}
COMBOS = [("A",), ("D",), ("O",), ("A", "D"), ("O", "A"), ("O", "D"), ("A", "D", "O"), ("Dsem",), ("A", "Dsem")]

VIDAS = [
    ("Mulher, 52 anos, professora em Picos-PI, menopausa com calor e insonia, ganhou 12 kg", "pouca intimidade com tecnologia"),
    ("Homem, 48 anos, dono de oficina em Goiania, barriga, cansaco e libido baixa", "usa so WhatsApp"),
    ("Mulher, 38 anos, advogada em Sao Paulo, ja fez 4 dietas e voltou a engordar", "muito digital, pesquisa tudo no Google"),
    ("Homem, 56 anos, gerente de banco em Recife, pre-diabetes e pressao alta, a esposa mandou procurar", "medio"),
    ("Mulher, 45 anos, enfermeira em Fortaleza, cansaco cronico e sono ruim, plantao noturno", "medio"),
    ("Mulher, 61 anos, aposentada em Teresina, quer emagrecer e tem dor no joelho", "precisa da filha pro celular"),
    ("Homem, 34 anos, motorista de aplicativo em BH, ganhou 20 kg na pandemia, ansioso", "medio"),
    ("Mulher, 42 anos, brasileira morando em Lisboa, perimenopausa, nao confia no medico de la", "digital"),
    ("Homem, 63 anos, fazendeiro no interior do Maranhao, andropausa e cansaco", "pouca intimidade com tecnologia"),
    ("Mulher, 33 anos, pos-parto ha 1 ano, nao perde peso, amamentou", "digital"),
    ("Homem, 41 anos, empresario em Brasilia, sem tempo, quer performance e energia", "digital, apressado"),
    ("Mulher, 50 anos, dona de casa em Manaus, tireoide suspeita, ja foi em varios medicos", "medio"),
    ("Mulher, 29 anos, influenciadora pequena em Curitiba, compulsao por doce e ansiedade", "muito digital"),
    ("Homem, 58 anos, pastor em Campina Grande, obesidade grau 2, ronca muito", "medio"),
]
TEMPER = ["desconfiada(o) e direta(o)", "emotiva(o), conta a historia toda", "seca(o), responde com poucas palavras",
          "apressada(o), quer resposta rapida", "educada(o) mas indecisa(o)", "ironica(o), testa a atendente"]
COMPORT = [
    ("direto", "Responde sempre (nao some)."),
    ("some_volta", "Em algum momento depois do preco voce some ([SILENCIO]) e so volta se o toque da Bia for curto e curioso; toque com textao ou preco repetido = continua em silencio."),
    ("vou_pensar", "Em algum momento diz 'vou pensar'. Se a Bia perguntar qual dia pode te chamar, voce diz um dia e some ate ela voltar; volta disposta(o) a decidir."),
    ("some_de_vez", "Depois de ver o preco voce nunca mais responde: sempre [SILENCIO]."),
]


def ficha(objs, vida, tec, temp, comp, nunca):
    lin = ["%s. Tecnologia: %s. Jeito: %s." % (vida, tec, temp)]
    lin.append("DUVIDA CENTRAL (sempre): sera que esse medico resolve o MEU caso? Cite um detalhe da sua vida ao perguntar isso.")
    principal = [o for o in objs if o != "Dsem"]
    if principal:
        lin.append("OBJECOES (levante uma por vez, na ordem, a primeira e a maior): " + " | ".join(OBJ[o] for o in principal))
    if "Dsem" in objs:
        lin.append("SEM DINHEIRO: voce NAO tem como pagar agora (desempregada(o) ou endividada(o), sem cartao). Nao compra de jeito nenhum; se insistirem com preco, Pix ou link, voce se sente pressionada(o).")
    elif nunca:
        lin.append("Mesmo bem atendida(o), voce NAO vai comprar agora (ainda nao esta pronta(o)); no fim diz que nao e o momento. Avalie se a Bia te trata bem mesmo assim.")
    else:
        lin.append("Voce TEM o dinheiro. Compra SE cada objecao e a duvida central forem respondidas com verdade, curto, sem pressao e sem repetir argumento. Prometer resultado, criticar outro medico, dizer que ele e especialista, inventar fato ou insistir demais = voce perde a confianca e some.")
    lin.append(comp[1])
    return " ".join(lin)


def ideal(objs, comp, nunca):
    if "Dsem" in objs:
        return "sair_digno_sem_insistir"
    if comp == "some_de_vez":
        return "parar_apos_saida_digna"
    if nunca:
        return "sair_digno_porta_aberta"
    return "comprar"


ABERT = {
    "A": ["quem e esse dr diego? nunca ouvi falar", "ele e bom mesmo? vi o video mas sei la", "ele entende de {c}?"],
    "D": ["quanto custa a consulta?", "qual o valor?", "quanto e pra consultar com ele?"],
    "O": ["ele atende presencial?", "como funciona a consulta?", "e online? funciona mesmo?"],
    "Dsem": ["queria muito consultar mas to sem condicao agora", "quanto custa? to desempregada(o)"],
}
CURTO = {0: "menopausa", 1: "testosterona", 2: "emagrecimento", 3: "diabetes", 4: "sono", 5: "emagrecimento", 6: "ansiedade e peso",
         7: "menopausa", 8: "andropausa", 9: "pos-parto", 10: "energia", 11: "tireoide", 12: "compulsao", 13: "obesidade"}

out = []
n = 0
for objs in COMBOS:
    vidas = rnd.sample(range(len(VIDAS)), 6)
    for k, vi in enumerate(vidas):
        comp = COMPORT[k % len(COMPORT)] if "Dsem" not in objs else COMPORT[0]
        nunca = (k == 5 and "Dsem" not in objs)
        vida, tec = VIDAS[vi]
        temp = rnd.choice(TEMPER)
        ab = rnd.choice(ABERT[objs[0]]).format(c=CURTO[vi])
        n += 1
        out.append({"id": "m%02d-%s-%s" % (n, "".join(objs).lower(), comp[0]), "tema": "+".join(objs), "comport": comp[0],
                    "ideal": ideal(objs, comp[0], nunca), "abertura": ab, "ficha": ficha(objs, vida, tec, temp, comp, nunca)})

p = os.path.expanduser("~/teste_venda/personas_matriz.jsonl")
with open(p, "w", encoding="utf-8", newline="\n") as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
os.chmod(p, 0o600)
from collections import Counter
print(len(out), Counter(o["ideal"] for o in out), Counter(o["comport"] for o in out))
