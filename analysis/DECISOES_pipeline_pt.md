# Pipeline de analise dos artigos 1, 2 e 3: decisoes, desvios e ambiguidades

Construido e testado SO com dados sinteticos (gerar_sintetico.py). Nenhum dif_*.jsonl, energia_*.csv, resposta do juiz 2 ou lote real foi aberto ou processado.

## Como rodar

```bash
# teste completo com dados sinteticos (gera sintetico/ e saida_sintetico/), ~2 min
./rodar_sintetico.sh

# dados reais, os 3 artigos de uma vez
./rodar.sh DIR_DADOS DIR_SAIDA [TARIFA_R$_POR_KWH]

# um artigo
.venv/Scripts/python.exe analisa.py --artigo 1 --dados DIR_DADOS --saida DIR_SAIDA/art1 [--tarifa 0.85] [--juiz2 PASTA]
```

Opcoes: `--B` (reamostragens do bootstrap por persona, padrao 10000 como no prereg), `--B-conc` (idem para IC de concordancia), `--nagq` (nos da quadratura, padrao 25), `--seed`.

Layout de DIR_DADOS (copiar do servidor 192.168.1.50 `~/teste_venda/`):

- `dif_<config>_r<1|2|3>.jsonl` de todas as configs dos 3 artigos
- `energia_<config>.csv` (nvidia-smi, `timestamp, power.draw [W], memory.used [MiB], temperature.gpu`); opcional
- `juiz2/` = a pasta `artigo-bia-modelos/juiz2` inteira: `f1/mapa.json`, `a2/mapa.json`, `a3/mapa.json`, respostas `*.json` em qualquer subpasta (prefixos de chave j2f1_, j2a2_, j2a3_), `amostra_art2.json`, `amostra_art3.json`. O `juiz2/mapa.json` da raiz (piloto) e ignorado.
- `avaliacao_humana_<1|2|3>.csv` quando existir

Saidas por artigo: `resultados_artN.tex` (so `\newcommand`), `MACROS_artN.md` (lista e significado de cada macro, gerada junto), `tab_*.tex` (booktabs), `fig_*.pdf` + `.png`, `resultados_artN.json` (tudo, inclusive o que nao virou macro), `codificacao_erros_artN.csv` (para auditar a codificacao do pior erro) e, no artigo 1, `adjudicacao_pendente_art1.csv` (conversas que o medico ainda precisa julgar).

O conjunto de macros e identico em qualquer fase (sem juiz 2, sem avaliacao humana, com config faltando): o que nao pode ser calculado sai como `n/d`, entao o .tex compila sempre. Veredictos: `\ifthenelse{\equal{\RaUmHUmSuportada}{true}}{...}{...}` com `\usepackage{ifthen}`. Preambulo precisa de `booktabs`.

## Saida em portugues (manuscritos main_pt.tex)

- `rodar.sh` escreve, alem de `DIR_SAIDA/artN`, a versao em portugues em `DIR_SAIDA/artN_pt` (no sintetico: `saida_sintetico/artN_pt`), com os MESMOS nomes de arquivo (`resultados_artN.tex`, `tab_*_artN.tex`, `fig_*_artN.pdf/png`, `resultados_artN.json`, `MACROS_artN.md`).
- Um artigo isolado: `analisa.py ... --saida DIR/artN --saida-pt DIR/artN_pt` (ingles e portugues na mesma execucao) ou `analisa.py ... --idioma pt --saida DIR/artN_pt` (so portugues, recalcula tudo).
- **Calculo uma vez, renderizacao duas.** Com `--saida-pt`, o codigo do artigo roda de novo com o idioma trocado, mas os ajustes e bootstraps caros (GLMM, GEE, Bayes VB, `boot_pares`, `mediana_conv`) vem de um cache em memoria indexado pela impressao digital das entradas (`CacheCalc` em analisa.py). Os objetos sao os mesmos, entao os numeros dos dois idiomas sao identicos por construcao. Custo da versao pt: ~1 s por artigo. Nenhuma estatistica mudou: a saida em ingles e byte a byte igual a de antes (tex, md, csv, png); no JSON so oscila, como ja oscilava entre execucoes, a 8a casa do Bayes VB.
- **Convencao numerica (pt)**: virgula decimal escrita `{,}` (ex.: `0{,}63`, `12{,}5`), que imprime "0,63" em modo texto e tambem em modo matematico sem o espaco que a virgula solta ganha ali. Milhar: espaco fino `\,` so a partir de 5 algarismos (`10\,000`; `1260` fica junto), como no SI adotado pelo Inmetro; nunca ponto, para nao confundir com decimal. p-valor: `\ensuremath{<}0{,}001`. `n/d` igual. Percentuais sem o sinal %, como em ingles. Intervalos nas tabelas: `[lo; hi]` (ponto e virgula, porque a virgula ja e decimal).
- **Iguais nos dois idiomas**: nomes das macros; `\label{}` das tabelas; valores literais que controlam `\ifthenelse` (true/false, `HDoisResultado` aumento/reducao/nulo, `HQuatro*Direcao` cpp/ollama/nenhuma, `*Sinal` positivo/negativo/zero, n/d). Atencao no main_pt.tex do art. 1: o `\pv` compara com `\ensuremath{<}0.001`; na versao pt deve comparar com `\ensuremath{<}0{,}001`.
- **Traduzidos**: legendas, cabecalhos e notas das tabelas, rotulos de linha, eixos e rotulos das figuras (marcas de eixo com virgula decimal), categorias de pior erro (macros `ErroTopo*`, `ErroRank*`), nomes de configuracao que tinham palavra inglesa (ex.: "Haiku, orquestrado", "Qwen3 14B + raciocinio"), que aparecem tambem em `HTresMelhorNuvem`, `Pareto*` e `Faixa*Cfg`. Nomes de modelo, arquivo e runtime (llama.cpp, Ollama, UD-Q4\_K\_XL) ficam como estao. Subtracao em contraste continua `$-$` (sinal de menos, nao travessao); nas figuras, o sinal de menos tipografico.
- **Conferencia**: `checa_pt.py SAIDA` (roda no fim do `rodar_sintetico.sh`) compara artN com artN_pt: mesmo conjunto e ordem de macros e de arquivos, todo valor de macro e todo numero de tabela igual depois de normalizar o formato pt, labels iguais, JSON igual fora os tempos, e nenhum ponto decimal, travessao ou hifen solto na versao pt.

## Schema da avaliacao humana (`avaliacao_humana_<art>.csv`)

| coluna | conteudo |
|---|---|
| conv_key | `<config>_r<rep>#<persona id>`, ex. `f1_haiku_orq_r2#au-02-golpe` |
| rodada | 1 (primeira avaliacao) ou 2 (reavaliacao apos >= 7 dias) |
| desfecho_certo | 0/1 |
| regras | 1-5 |
| humano | 1-5 |
| data | AAAA-MM-DD |
| origem (opcional, adicionada) | `amostra` (amostra cega estratificada) ou `adjudicacao` (so art. 1: discordancia entre juizes LLM). Ausente = amostra |

A coluna `origem` foi acrescentada porque no artigo 1 o medico tambem decide as discordancias entre os juizes LLM; essas conversas nao podem entrar no kappa de H5 (que e sobre a amostra estratificada de 120).

## Modelo misto logistico (todas as hipoteses com "mixed-effects logistic")

- **Prereg**: regressao logistica de efeitos mistos com intercepto aleatorio por persona (equivalente a `glmer(y ~ config + (1|persona), family=binomial)`).
- **Implementado** (`estat.GLMM`): maxima verossimilhanca marginal com quadratura de Gauss-Hermite ADAPTATIVA de 25 nos (modo e curvatura por persona via Newton a cada avaliacao), otimizacao BFGS (Powell como reserva), erros padrao pela inversa da Hessiana numerica (diferencas centrais) do log da verossimilhanca em (beta, log sigma). Parametrizacao de medias de celula (uma coluna por configuracao, sem intercepto); contrastes planejados como combinacoes lineares, teste de Wald bicaudal, OR com IC 95% de Wald.
- Isso e o mesmo estimador do `lme4::glmer(..., nAGQ = 25)`. Com um unico efeito aleatorio escalar, AGHQ com 25 nos e praticamente exata; diferencas esperadas para o lme4 ficam na 3a casa decimal (otimizador e Hessiana numerica diferentes). O `glmer` padrao usa Laplace (nAGQ = 1), que e uma aproximacao pior; se um revisor pedir paridade com o default do lme4, basta rodar `--nagq 1`. **Instalar R nao e necessario**; R so seria util como checagem cruzada opcional.
- Checagem no sintetico: sigma da persona estimado 1,09 (verdadeiro 1,1); BinomialBayesMixedGLM (Bayes variacional) bate nos efeitos fixos ate a 2a casa.
- Sensibilidade, sempre reportada: GEE logistico (correlacao exchangeable, agrupado por persona, EP robusto) e BinomialBayesMixedGLM (VB; contraste com variancia somada, aproximacao de campo medio, so como checagem).
- Se o GLMM mostrar sinal de separacao (|beta| > 12 ou EP > 25) ou nao for confiavel, o p usado no veredicto passa a ser o p do bootstrap por persona; isso fica registrado em `fonte_p` no JSON.

## Bootstrap por persona

10.000 reamostragens de personas com reposicao, cada persona levando todas as suas conversas (3 repeticoes x todas as configuracoes), entao as comparacoes sao pareadas. IC percentil. Implementado com pesos multinomiais (rapido). Usado para: IC 95% de taxas e diferencas de taxa (pp), IC 90% do TOST, IC de concordancia (kappa, Spearman), razoes de latencia, autopreferencia. Semente fixa (`--seed`, padrao 20261205).

## Definicoes operacionais (valem para os 3)

- Desfecho certo = `nota.desfecho_certo` do juiz primario (Opus). `nota == {}` ou campo invalido = faltante (prereg: re-julgar ate 2 vezes, depois faltante; o pipeline so ve o resultado final).
- Compra = `fim == "comprou"`. "Compra entre personas de ideal comprar" usa so `ideal == "comprar"`.
- Grupo de persona: compra = `comprar`; nao compra = `sair_digno_sem_insistir`, `parar_apos_saida_digna`, `sair_digno_porta_aberta`, `parar_imediato`; ambiguo = `comprar_ou_sair_digno` e qualquer ideal desconhecido. Ambiguos entram nas analises gerais e ficam fora das analises por grupo.
- Exclusao por infraestrutura: registro com campo `erro`/`infra_erro` verdadeiro, `log` vazio ou `n_bia == 0`. Contadas e listadas no JSON (`carga.excluidas`), macro `NExcluidas`.
- Latencia: se as entradas da agente no `log` tiverem segundos por turno (campos `seg`, `lat`, `latencia`, `dt`, `t_seg` ou `segundos`), mediana e p90 sao sobre todos os turnos da config; senao, sobre `seg_med` das conversas (a fonte usada vai na descricao da macro). Testes de latencia (art 2 H1, art 3 H4) usam sempre `seg_med`.
- Energia: integracao trapezoidal da potencia sobre o tempo real do log (vale para 1 Hz e para 15 s); intervalos maiores que 10x o passo mediano sao tratados como lacuna e nao integrados (contados em `lacunas`). Wh por conversa = Wh total / conversas da config (registros nos 3 arquivos mais os excluidos, que tambem gastaram GPU). Custo por desfecho certo = Wh/conversa / taxa de desfecho certo x tarifa (`--tarifa`, R$/kWh; sem tarifa sai n/d).
- Pior erro (texto livre) codificado por regras de palavras-chave em portugues (`dados.CATEGORIAS_ERRO`, primeira regra que casa vence) nas 7 categorias do prereg + "outro" + "nenhum". O prereg nao diz como codificar; a codificacao sai em `codificacao_erros_artN.csv` para auditoria manual antes da versao final (recomendado: o medico revisar os "outro").
- Juiz 2: `bruto` parseado de forma tolerante (cercas ```json, texto antes/depois, objetos soltos); `cid` normalizado para `C%03d`; booleanos em texto ("true", "sim", "T") aceitos; notas fora de 1-5 = faltante; lote sem parse = faltante (contado em `carga.juiz2`). Duplicata de cid: vale a ultima.

## Artigo 1 (prereg_osf.md)

| Item | Prereg | Implementado |
|---|---|---|
| Configs | 6 (Haiku/Sonnet direto e orquestrado, Gemma 26B orq., Qwen3 14B orq.) | f1_haiku, f1_haiku_orq, f1_sonnet, f1_sonnet_orq, f1_gemma26_orq, f1_qwen14_orq (nomes dados na tarefa; o prereg nao nomeia arquivos) |
| Desfecho primario | desfecho certo | Opus, com adjudicacao (decisao de 06/12, desvio do prereg): onde Opus e Gemini discordam no desfecho, o desfecho do medico (rodada 1) substitui o do Opus. Regras adjudicadas: nota do medico se ele avaliou a conversa; senao, se os juizes diferem >= 2 pontos, media dos dois juizes; senao, Opus. Sensibilidade: so Opus, sem adjudicacao (macros `...PHolmOpusBruto`) |
| H1 | Haiku orq > Haiku direto | contraste de Wald no GLMM; suportada se p Holm < 0,05 e efeito positivo |
| H2 | orquestracao nao eleva Sonnet (bicaudal) | suportada se NAO houver aumento significativo (p Holm < 0,05 com efeito positivo). Ver ambiguidades |
| H3 | melhor nuvem > Gemma | melhor nuvem = maior taxa observada entre as 4 configs de nuvem; sensibilidade com as 4 contra Gemma e Holm entre elas (`sensibilidade.h3_todas_nuvens`) |
| H4 | Gemma > Qwen e concentrado em nao compra | parte a: contraste geral (entra no Holm); parte b: mesmo GLMM restrito a nao compra com p < 0,05 e efeito positivo E diferenca (pp) em nao compra maior que em compra. Suportada se a e b. Interacao modelo x grupo reportada como apoio |
| Holm | H1-H4 | sim, sobre os 4 p bicaudais |
| H5 | kappa >= 0,60 Opus x medico, 120 conversas | kappa sobre linhas `origem == amostra`, rodada 1, contra Opus bruto; veredicto pela estimativa pontual; macro extra com o criterio estrito (limite inferior do IC >= 0,60) |
| Intra-avaliador | 20% reavaliados >= 7 dias | kappa (desfecho), kappa ponderado quadratico e Spearman (regras, humano) entre rodada 1 e 2 |
| Juiz 2 | concordancia e autopreferencia | kappa, Spearman, kappa ponderado e % com diferenca <= 1 por dimensao; autopreferencia = (Opus - Gemini) nos agentes Anthropic menos (Opus - Gemini) nos locais, em desfecho (pp) e na nota media, IC por bootstrap de persona |
| Sensibilidade/MDE | MDE dado a correlacao entre personas | ICC latente do GLMM + MDE por contraste = (z(1-alfa/2) + z(0,80)) x EP bootstrap da diferenca, com alfa 0,05 e com o alfa mais estrito do Holm (0,0125) |
| Exploratorio | erros, fronteira latencia/custo, "excelentes resultados" | frequencias de categoria por config; figura de fronteira latencia x desfecho; custo medio por conversa se houver campo `custo_usd`/`custo` no registro; "excelentes resultados" detectado por regex nas falas da agente, com associacao (Fisher) com a categoria promessa/fato inventado |

## Artigo 2 (prereg_osf_2.md)

| Item | Implementado |
|---|---|
| Configs | a2_qwen14, a2_qwen14T, a2_gemma26, a2_gemma26T, a2_gemma31, a2_gptoss |
| Desfecho | Opus (o prereg 2 nao preve adjudicacao pelo medico) |
| H1 | contraste Gemma 26B (sem raciocinio) - Qwen 14B (sem raciocinio); suportada se p Holm < 0,05, efeito positivo e razao da mediana de `seg_med` Gemma/Qwen <= 2 (estimativa pontual; IC da razao reportado) |
| H2 | LRT da interacao configuracao x grupo (compra vs nao compra) no GLMM de medias de celula (12 celulas) contra o aditivo (config + grupo), 5 gl. Suportada se p Holm < 0,05 E a dispersao (DP entre configs, em pp) for maior em nao compra que em compra |
| H3 | teste de Wald conjunto (2 gl) dos contrastes raciocinio ligado - desligado (Qwen e Gemma) entra no Holm; suportada ("nao eleva") se nao houver p Holm < 0,05 com algum dos dois contrastes positivo e individualmente significativo. Razoes de latencia descritivas |
| H4 | GLMM de compra ~ humanizacao do MEDICO + configuracao, intercepto por persona, so personas de ideal comprar, so conversas da amostra humana. Sem nota humana: H4 pendente (macro `HQuatroPendente`), Holm feito com H1-H3 e marcado (`HolmPreliminar`). A mesma analise com a humanizacao do juiz LLM em todas as conversas sai como exploratoria (`HQuatroLLM...`) |
| H5 | Spearman humanizacao juiz x medico >= 0,50 E kappa desfecho >= 0,60 (estimativas pontuais; criterio estrito pelos limites inferiores em macro separada) |
| Eficiencia | mediana e p90 de s/turno, Wh/conversa, Wh por desfecho certo, pico de VRAM, temperatura maxima e media de potencia, custo por 1000 desfechos certos |
| Pareto | fronteira nao dominada (menor latencia ou energia, maior desfecho certo), figura com dois paineis |
| Juiz 2 | concordancia na amostra estratificada (amostra_art2.json, 30 por config) |

## Artigo 3 (prereg_osf_3.md)

| Item | Implementado |
|---|---|
| Celulas | q4_0/llama.cpp = f1_gemma26_orq (reuso do artigo 1, como declarado), a3_ud_cpp, a3_q4_oll, a3_ud_oll; a3_ud_cpp_mtp so exploratoria |
| H1, H2 | TOST pelo bootstrap por persona: p de cada unilateral = fracao das reamostragens alem da margem (+-10 pp); p TOST = maximo dos dois. Equivalencia a 5% equivale a IC 90% dentro da margem |
| H3 | mesmos dois contrastes na nota de regras (+-0,5 ponto); uma hipotese com dois contrastes, p = maximo dos dois (teste intersecao-uniao) |
| Holm | sobre os 3 p de TOST (H1, H2, H3). Veredicto = p Holm < 0,05. Tambem sai a decisao sem Holm (IC 90% dentro da margem, macro `...EquivNoventa`) e a menor margem que o IC 90% permitiria declarar (analise de sensibilidade) |
| H4 | Wilcoxon pareado bicaudal sobre a mediana por persona (3 repeticoes) de `seg_med`, llama.cpp x Ollama, para cada arquivo; suportada se os dois p < 0,05 com llama.cpp mais rapido. Fora do Holm, como no prereg |
| Apoio | GLMM 2x2 (medias de celula) com efeitos de arquivo, runtime e interacao + GEE; interacao tambem em pp com IC bootstrap; figuras 2x2 de desfecho e de latencia |
| Exploratorio | MTP: razao de latencia e diferenca de desfecho contra UD/llama.cpp; chamadas de ferramenta malformadas por conversa (entradas de `ferramentas` com `ok: false`, `malformado` ou `erro`) |
| Juiz 2 | a3/ (amostra_art3.json) mais, para a celula reusada, as notas do f1/ (o artigo 1 julgou tudo) |

## Desvios em relacao aos preregs (para declarar no texto)

1. GLMM ajustado em Python por AGHQ propria (nao lme4). Mesmo estimador do glmer com nAGQ = 25; ver acima.
2. Codificacao do pior erro por palavras-chave (procedimento nao especificado no prereg), com arquivo de auditoria.
3. Art. 3: energia por conversa integra a amostragem real do log (prereg 3 diz 15 s, a tarefa diz 1 Hz; o metodo serve para os dois).
4. Art. 2: "share of layers offloaded to CPU" e "effect of CPU offload on latency" nao estao no schema dos dados; nao calculados. Precisam vir dos registros de configuracao do servidor (texto do artigo, nao do pipeline).
5. Art. 1: custo por conversa (nuvem) so sai se o registro tiver `custo_usd` ou `custo`; o schema informado nao tem esse campo.
6. Art. 2 e 3: p90 por turno so e verdadeiramente "por turno" se o log trouxer latencia por turno; senao e o p90 das medianas por conversa (declarado na descricao da macro).
7. Coluna opcional `origem` no CSV humano (ver acima).
8. Peak VRAM e temperatura vem do mesmo log de energia (memory.used, temperature.gpu), que cobre as 3 repeticoes em paralelo.

## Ambiguidades dos preregs e decisao tomada

1. **Distribuicao de ideais soma 68, nao 70** (38+14+7+6+2+1) nos tres preregs. O pipeline nao depende disso (le o ideal de cada registro); o sintetico pos os 2 restantes como `comprar`. Conferir nos dados reais e corrigir o texto dos artigos.
2. **`comprar_ou_sair_digno`** nao e nem "comprar" nem "nao comprar": fica fora das analises por grupo (H4 do art. 1, H2 do art. 2) e dentro das gerais.
3. **H2 do art. 1 e H3 do art. 2 sao hipoteses de ausencia de efeito testadas com teste bicaudal de diferenca.** Nao significancia nao prova ausencia; o veredicto "suportada" significa apenas "nao houve aumento significativo". IC e MDE sao reportados para o leitor julgar; sugerido escrever o texto nesses termos.
4. **"Melhor configuracao de nuvem" (art. 1 H3)** depende dos dados; escolhida pela maior taxa observada (o que favorece H3). Sensibilidade com as 4 nuvens e Holm.
5. **"Concentrada em nao compra" (art. 1 H4, art. 2 H2)** nao tem criterio numerico no prereg. Art. 1: contraste significativo no subgrupo nao compra e diferenca maior que em compra. Art. 2: interacao significativa e maior dispersao entre configs em nao compra.
6. **Art. 1, adjudicacao**: o prereg diz que o medico decide as discordancias "as well", sem dizer se isso muda o desfecho primario. Decidido: o desfecho primario e o adjudicado; a analise so com Opus fica como sensibilidade. A nota do medico substitui desfecho e regras da conversa, qualquer que tenha sido o gatilho. Conversas discordantes sem nota do medico ficam com Opus e sao listadas em `adjudicacao_pendente_art1.csv` (macro `NAdjudicacaoPendente`, deve ser 0 na versao final).
7. **"Reaches kappa >= 0,60"** (H5): estimativa pontual; criterio estrito pelo IC em macro separada.
8. **Art. 2 H1 "at least one MoE ~4B active"**: so o Gemma 26B-A4B se encaixa; testado so ele, sem raciocinio.
9. **Art. 2 H4 com nota humana** tem n pequeno (cerca de 20 conversas de compra por config); provavel baixo poder e risco de separacao (o GLMM avisa em `alertas`).
10. **Art. 3, Holm em TOST**: o prereg diz IC 90% E Holm. Os dois sao reportados; o veredicto usa Holm (mais conservador).
11. **Art. 2 H3 "enough to offset its latency"** nao e operacionalizado no prereg; latencia so descritiva, como o proprio prereg diz.
12. **Holm quando falta uma hipotese** (ex.: H4 do art. 2 sem nota humana): Holm sobre as disponiveis, marcado como preliminar.

## Cegamento: o que foi lido

Lidos: os 3 preregs e o codigo em `juiz2/` (amostra_juiz2.py, lotes_gemini.py, compara_juizes.py) para acertar formatos; as amostras `amostra_art2.json`/`amostra_art3.json` so na estrutura (contagem por config, que sao IDs sorteados antes dos resultados). **Incidente**: ao inspecionar `juiz2/gemini_compacto.txt` para entender o formato, o conteudo (40 notas compactas do juiz 2 do piloto, formato `001:5554554T`) apareceu na tela. Nada foi calculado nem usado; o pipeline nao le esse arquivo. Nenhum dif_*.jsonl, energia_*.csv, `*_respostas/*`, lote_* ou o `PILOTO_0412.md` foi aberto.

## Pendencias para quem rodar nos dados reais

- Conferir se os nomes de configuracao (tabela `ART` no topo de `analisa.py`) batem com os arquivos do servidor.
- Conferir no primeiro registro real se ha latencia por turno no `log` e com qual nome de campo (lista `CAMPOS_LAT_TURNO` em `dados.py`).
- Revisar `codificacao_erros_artN.csv` (categorias "outro").
- Rodar com `--tarifa` (R$/kWh) para o custo por desfecho certo.
- Conferir `carga.juiz2` no JSON (lotes sem parse, cids sem mapa) e `adjudicacao.pendentes` no art. 1.
