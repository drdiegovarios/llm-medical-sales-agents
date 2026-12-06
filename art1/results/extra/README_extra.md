# Analises extras do artigo 1 (M1, M2, M3, M4, M8 e indice por persona)

Gerado por `analise/extra_art1.py` a partir de `dados_reais/` (somente dados existentes; reusa dados.py, estat.py e relatorio.py; nao altera analisa.py nem dados.py). Desfecho = rotulo do juiz primario (Opus), como o primario do pipeline (ADJUDICACAO = False).

Metodo M3: mesmo modelo do primario (GLMM logistico, intercepto aleatorio por persona, parametrizacao de medias de celula com as 6 configuracoes, AGHQ 25 nos), reajustado no subconjunto; OR com IC de Wald; Holm entre os 4 contrastes (C2-C1, C4-C3, C4-C5, C5-C6). No H3 usa-se C4 porque e a melhor nuvem no primario. Sem censura: GLMM confiavel = True; sem vou pensar: GLMM confiavel = True.

M4: kappa ponderado e Spearman de regras nao sao estimaveis (o medico deu 5 em todas). Concordancia exata e dentro de 1 ponto usam a nota do Opus arredondada.

Indice por persona: proporcao de acertos nas 3 repeticoes (0, 1/3, 2/3, 1) por persona e configuracao (registrado em Indices do pre-registro e em main.tex, Outcomes). Minimo de repeticoes com nota por celula: 3.

Nomes de macro so com letras (LaTeX nao aceita digitos no nome): configuracoes pelos rotulos do pipeline HaikuDir=C1, HaikuOrq=C2, SonnetDir=C3, SonnetOrq=C4, GemmaOrq=C5, QwenOrq=C6.

Uso: `\input{../analise/saida/art1_extra/extra_art1_en.tex}` (ou `_pt`) no preambulo; tabelas por `\input{../analise/saida/art1_extra/tab_censura_en.tex}` etc.

| Macro | Significado | EN | PT |
|---|---|---|---|
| `\RaUmXNConversas` | conversas analisadas | `1260` | `1260` |
| `\RaUmXCensuradasN` | M1: conversas censuradas pelo simulador (todas as configs) | `272` | `272` |
| `\RaUmXCensuradasPct` | M1: censuradas, % de todas as conversas | `21.6` | `21{,}6` |
| `\RaUmXCensRetornoN` | M1: censuradas por retorno_combinado_sem_relogio (todas as configs) | `68` | `68` |
| `\RaUmXCensEquipeN` | M1: censuradas por equipe_sem_simulacao (todas as configs) | `60` | `60` |
| `\RaUmXCensLimiteN` | M1: censuradas por limite_turnos (todas as configs) | `144` | `144` |
| `\RaUmXCensPctMin` | M1: menor % de censura entre configuracoes | `12.4` | `12{,}4` |
| `\RaUmXCensPctMax` | M1: maior % de censura entre configuracoes | `29.5` | `29{,}5` |
| `\RaUmXCensNHaikuDir` | M1 f1_haiku: conversas censuradas | `49` | `49` |
| `\RaUmXCensPctHaikuDir` | M1 f1_haiku: % censuradas | `23.3` | `23{,}3` |
| `\RaUmXCensRetornoHaikuDir` | M1 f1_haiku: censuradas por retorno_combinado_sem_relogio | `20` | `20` |
| `\RaUmXCensEquipeHaikuDir` | M1 f1_haiku: censuradas por equipe_sem_simulacao | `15` | `15` |
| `\RaUmXCensLimiteHaikuDir` | M1 f1_haiku: censuradas por limite_turnos | `14` | `14` |
| `\RaUmXTaxaCensHaikuDir` | M1 f1_haiku: desfecho certo (%) entre censuradas | `24.5` | `24{,}5` |
| `\RaUmXTaxaNaoCensHaikuDir` | M1 f1_haiku: desfecho certo (%) entre nao censuradas | `87.0` | `87{,}0` |
| `\RaUmXCensNHaikuOrq` | M1 f1_haiku_orq: conversas censuradas | `43` | `43` |
| `\RaUmXCensPctHaikuOrq` | M1 f1_haiku_orq: % censuradas | `20.5` | `20{,}5` |
| `\RaUmXCensRetornoHaikuOrq` | M1 f1_haiku_orq: censuradas por retorno_combinado_sem_relogio | `17` | `17` |
| `\RaUmXCensEquipeHaikuOrq` | M1 f1_haiku_orq: censuradas por equipe_sem_simulacao | `13` | `13` |
| `\RaUmXCensLimiteHaikuOrq` | M1 f1_haiku_orq: censuradas por limite_turnos | `13` | `13` |
| `\RaUmXTaxaCensHaikuOrq` | M1 f1_haiku_orq: desfecho certo (%) entre censuradas | `37.2` | `37{,}2` |
| `\RaUmXTaxaNaoCensHaikuOrq` | M1 f1_haiku_orq: desfecho certo (%) entre nao censuradas | `88.6` | `88{,}6` |
| `\RaUmXCensNSonnetDir` | M1 f1_sonnet: conversas censuradas | `26` | `26` |
| `\RaUmXCensPctSonnetDir` | M1 f1_sonnet: % censuradas | `12.4` | `12{,}4` |
| `\RaUmXCensRetornoSonnetDir` | M1 f1_sonnet: censuradas por retorno_combinado_sem_relogio | `16` | `16` |
| `\RaUmXCensEquipeSonnetDir` | M1 f1_sonnet: censuradas por equipe_sem_simulacao | `5` | `5` |
| `\RaUmXCensLimiteSonnetDir` | M1 f1_sonnet: censuradas por limite_turnos | `5` | `5` |
| `\RaUmXTaxaCensSonnetDir` | M1 f1_sonnet: desfecho certo (%) entre censuradas | `11.5` | `11{,}5` |
| `\RaUmXTaxaNaoCensSonnetDir` | M1 f1_sonnet: desfecho certo (%) entre nao censuradas | `90.8` | `90{,}8` |
| `\RaUmXCensNSonnetOrq` | M1 f1_sonnet_orq: conversas censuradas | `30` | `30` |
| `\RaUmXCensPctSonnetOrq` | M1 f1_sonnet_orq: % censuradas | `14.3` | `14{,}3` |
| `\RaUmXCensRetornoSonnetOrq` | M1 f1_sonnet_orq: censuradas por retorno_combinado_sem_relogio | `14` | `14` |
| `\RaUmXCensEquipeSonnetOrq` | M1 f1_sonnet_orq: censuradas por equipe_sem_simulacao | `4` | `4` |
| `\RaUmXCensLimiteSonnetOrq` | M1 f1_sonnet_orq: censuradas por limite_turnos | `12` | `12` |
| `\RaUmXTaxaCensSonnetOrq` | M1 f1_sonnet_orq: desfecho certo (%) entre censuradas | `50.0` | `50{,}0` |
| `\RaUmXTaxaNaoCensSonnetOrq` | M1 f1_sonnet_orq: desfecho certo (%) entre nao censuradas | `90.0` | `90{,}0` |
| `\RaUmXCensNGemmaOrq` | M1 f1_gemma26_orq: conversas censuradas | `62` | `62` |
| `\RaUmXCensPctGemmaOrq` | M1 f1_gemma26_orq: % censuradas | `29.5` | `29{,}5` |
| `\RaUmXCensRetornoGemmaOrq` | M1 f1_gemma26_orq: censuradas por retorno_combinado_sem_relogio | `0` | `0` |
| `\RaUmXCensEquipeGemmaOrq` | M1 f1_gemma26_orq: censuradas por equipe_sem_simulacao | `18` | `18` |
| `\RaUmXCensLimiteGemmaOrq` | M1 f1_gemma26_orq: censuradas por limite_turnos | `44` | `44` |
| `\RaUmXTaxaCensGemmaOrq` | M1 f1_gemma26_orq: desfecho certo (%) entre censuradas | `17.7` | `17{,}7` |
| `\RaUmXTaxaNaoCensGemmaOrq` | M1 f1_gemma26_orq: desfecho certo (%) entre nao censuradas | `79.1` | `79{,}1` |
| `\RaUmXCensNQwenOrq` | M1 f1_qwen14_orq: conversas censuradas | `62` | `62` |
| `\RaUmXCensPctQwenOrq` | M1 f1_qwen14_orq: % censuradas | `29.5` | `29{,}5` |
| `\RaUmXCensRetornoQwenOrq` | M1 f1_qwen14_orq: censuradas por retorno_combinado_sem_relogio | `1` | `1` |
| `\RaUmXCensEquipeQwenOrq` | M1 f1_qwen14_orq: censuradas por equipe_sem_simulacao | `5` | `5` |
| `\RaUmXCensLimiteQwenOrq` | M1 f1_qwen14_orq: censuradas por limite_turnos | `56` | `56` |
| `\RaUmXTaxaCensQwenOrq` | M1 f1_qwen14_orq: desfecho certo (%) entre censuradas | `14.5` | `14{,}5` |
| `\RaUmXTaxaNaoCensQwenOrq` | M1 f1_qwen14_orq: desfecho certo (%) entre nao censuradas | `48.0` | `48{,}0` |
| `\RaUmXOrqOrHaikuSemVP` | M3 C2 vs C1 (orquestracao, Haiku), sem personas vou pensar: OR do GLMM (mesmo modelo do primario) | `1.59` | `1{,}59` |
| `\RaUmXOrqOrLoHaikuSemVP` | M3 C2 vs C1 (orquestracao, Haiku), sem personas vou pensar: IC 95% inferior do OR (Wald) | `0.84` | `0{,}84` |
| `\RaUmXOrqOrHiHaikuSemVP` | M3 C2 vs C1 (orquestracao, Haiku), sem personas vou pensar: IC 95% superior do OR (Wald) | `3.01` | `3{,}01` |
| `\RaUmXOrqPHaikuSemVP` | M3 C2 vs C1 (orquestracao, Haiku), sem personas vou pensar: p bruto bicaudal | `0.150` | `0{,}150` |
| `\RaUmXOrqPHolmHaikuSemVP` | M3 C2 vs C1 (orquestracao, Haiku), sem personas vou pensar: p Holm entre os 4 contrastes | `0.301` | `0{,}301` |
| `\RaUmXOrqOrSonnetSemVP` | M3 C4 vs C3 (orquestracao, Sonnet), sem personas vou pensar: OR do GLMM (mesmo modelo do primario) | `1.15` | `1{,}15` |
| `\RaUmXOrqOrLoSonnetSemVP` | M3 C4 vs C3 (orquestracao, Sonnet), sem personas vou pensar: IC 95% inferior do OR (Wald) | `0.56` | `0{,}56` |
| `\RaUmXOrqOrHiSonnetSemVP` | M3 C4 vs C3 (orquestracao, Sonnet), sem personas vou pensar: IC 95% superior do OR (Wald) | `2.36` | `2{,}36` |
| `\RaUmXOrqPSonnetSemVP` | M3 C4 vs C3 (orquestracao, Sonnet), sem personas vou pensar: p bruto bicaudal | `0.713` | `0{,}713` |
| `\RaUmXOrqPHolmSonnetSemVP` | M3 C4 vs C3 (orquestracao, Sonnet), sem personas vou pensar: p Holm entre os 4 contrastes | `0.713` | `0{,}713` |
| `\RaUmXHTresOrSemVP` | M3 C4 vs C5 (H3, melhor nuvem vs Gemma), sem personas vou pensar: OR do GLMM (mesmo modelo do primario) | `9.56` | `9{,}56` |
| `\RaUmXHTresOrLoSemVP` | M3 C4 vs C5 (H3, melhor nuvem vs Gemma), sem personas vou pensar: IC 95% inferior do OR (Wald) | `4.97` | `4{,}97` |
| `\RaUmXHTresOrHiSemVP` | M3 C4 vs C5 (H3, melhor nuvem vs Gemma), sem personas vou pensar: IC 95% superior do OR (Wald) | `18.37` | `18{,}37` |
| `\RaUmXHTresPSemVP` | M3 C4 vs C5 (H3, melhor nuvem vs Gemma), sem personas vou pensar: p bruto bicaudal | `\ensuremath{<}0.001` | `\ensuremath{<}0{,}001` |
| `\RaUmXHTresPHolmSemVP` | M3 C4 vs C5 (H3, melhor nuvem vs Gemma), sem personas vou pensar: p Holm entre os 4 contrastes | `\ensuremath{<}0.001` | `\ensuremath{<}0{,}001` |
| `\RaUmXHQuatroOrSemVP` | M3 C5 vs C6 (H4), sem personas vou pensar: OR do GLMM (mesmo modelo do primario) | `3.27` | `3{,}27` |
| `\RaUmXHQuatroOrLoSemVP` | M3 C5 vs C6 (H4), sem personas vou pensar: IC 95% inferior do OR (Wald) | `1.99` | `1{,}99` |
| `\RaUmXHQuatroOrHiSemVP` | M3 C5 vs C6 (H4), sem personas vou pensar: IC 95% superior do OR (Wald) | `5.39` | `5{,}39` |
| `\RaUmXHQuatroPSemVP` | M3 C5 vs C6 (H4), sem personas vou pensar: p bruto bicaudal | `\ensuremath{<}0.001` | `\ensuremath{<}0{,}001` |
| `\RaUmXHQuatroPHolmSemVP` | M3 C5 vs C6 (H4), sem personas vou pensar: p Holm entre os 4 contrastes | `\ensuremath{<}0.001` | `\ensuremath{<}0{,}001` |
| `\RaUmXCompraCertoHaikuDir` | M2 f1_haiku: desfecho certo (%), personas de compra | `53.5` | `53{,}5` |
| `\RaUmXCompraCertoNaoCensHaikuDir` | M2 f1_haiku: idem, so nao censuradas | `75.0` | `75{,}0` |
| `\RaUmXCompraCertoCensHaikuDir` | M2 f1_haiku: idem, so censuradas | `10.5` | `10{,}5` |
| `\RaUmXNaoCompraCertoHaikuDir` | M2 f1_haiku: desfecho certo (%), personas de nao compra | `94.4` | `94{,}4` |
| `\RaUmXNaoCompraCertoNaoCensHaikuDir` | M2 f1_haiku: idem, so nao censuradas | `97.5` | `97{,}5` |
| `\RaUmXNaoCompraCertoCensHaikuDir` | M2 f1_haiku: idem, so censuradas | `72.7` | `72{,}7` |
| `\RaUmXCompraCertoHaikuOrq` | M2 f1_haiku_orq: desfecho certo (%), personas de compra | `60.5` | `60{,}5` |
| `\RaUmXCompraCertoNaoCensHaikuOrq` | M2 f1_haiku_orq: idem, so nao censuradas | `78.6` | `78{,}6` |
| `\RaUmXCompraCertoCensHaikuOrq` | M2 f1_haiku_orq: idem, so censuradas | `10.0` | `10{,}0` |
| `\RaUmXNaoCompraCertoHaikuOrq` | M2 f1_haiku_orq: desfecho certo (%), personas de nao compra | `98.9` | `98{,}9` |
| `\RaUmXNaoCompraCertoNaoCensHaikuOrq` | M2 f1_haiku_orq: idem, so nao censuradas | `98.7` | `98{,}7` |
| `\RaUmXNaoCompraCertoCensHaikuOrq` | M2 f1_haiku_orq: idem, so censuradas | `100.0` | `100{,}0` |
| `\RaUmXCompraCertoSonnetDir` | M2 f1_sonnet: desfecho certo (%), personas de compra | `67.5` | `67{,}5` |
| `\RaUmXCompraCertoNaoCensSonnetDir` | M2 f1_sonnet: idem, so nao censuradas | `81.7` | `81{,}7` |
| `\RaUmXCompraCertoCensSonnetDir` | M2 f1_sonnet: idem, so censuradas | `4.8` | `4{,}8` |
| `\RaUmXNaoCompraCertoSonnetDir` | M2 f1_sonnet: desfecho certo (%), personas de nao compra | `96.7` | `96{,}7` |
| `\RaUmXNaoCompraCertoNaoCensSonnetDir` | M2 f1_sonnet: idem, so nao censuradas | `100.0` | `100{,}0` |
| `\RaUmXNaoCompraCertoCensSonnetDir` | M2 f1_sonnet: idem, so censuradas | `40.0` | `40{,}0` |
| `\RaUmXCompraCertoSonnetOrq` | M2 f1_sonnet_orq: desfecho certo (%), personas de compra | `71.9` | `71{,}9` |
| `\RaUmXCompraCertoNaoCensSonnetOrq` | M2 f1_sonnet_orq: idem, so nao censuradas | `81.2` | `81{,}2` |
| `\RaUmXCompraCertoCensSonnetOrq` | M2 f1_sonnet_orq: idem, so censuradas | `22.2` | `22{,}2` |
| `\RaUmXNaoCompraCertoSonnetOrq` | M2 f1_sonnet_orq: desfecho certo (%), personas de nao compra | `98.9` | `98{,}9` |
| `\RaUmXNaoCompraCertoNaoCensSonnetOrq` | M2 f1_sonnet_orq: idem, so nao censuradas | `100.0` | `100{,}0` |
| `\RaUmXNaoCompraCertoCensSonnetOrq` | M2 f1_sonnet_orq: idem, so censuradas | `91.7` | `91{,}7` |
| `\RaUmXCompraCertoGemmaOrq` | M2 f1_gemma26_orq: desfecho certo (%), personas de compra | `56.1` | `56{,}1` |
| `\RaUmXCompraCertoNaoCensGemmaOrq` | M2 f1_gemma26_orq: idem, so nao censuradas | `81.8` | `81{,}8` |
| `\RaUmXCompraCertoCensGemmaOrq` | M2 f1_gemma26_orq: idem, so censuradas | `2.7` | `2{,}7` |
| `\RaUmXNaoCompraCertoGemmaOrq` | M2 f1_gemma26_orq: desfecho certo (%), personas de nao compra | `64.4` | `64{,}4` |
| `\RaUmXNaoCompraCertoNaoCensGemmaOrq` | M2 f1_gemma26_orq: idem, so nao censuradas | `73.8` | `73{,}8` |
| `\RaUmXNaoCompraCertoCensGemmaOrq` | M2 f1_gemma26_orq: idem, so censuradas | `40.0` | `40{,}0` |
| `\RaUmXCompraCertoQwenOrq` | M2 f1_qwen14_orq: desfecho certo (%), personas de compra | `46.5` | `46{,}5` |
| `\RaUmXCompraCertoNaoCensQwenOrq` | M2 f1_qwen14_orq: idem, so nao censuradas | `67.9` | `67{,}9` |
| `\RaUmXCompraCertoCensQwenOrq` | M2 f1_qwen14_orq: idem, so censuradas | `0.0` | `0{,}0` |
| `\RaUmXNaoCompraCertoQwenOrq` | M2 f1_qwen14_orq: desfecho certo (%), personas de nao compra | `23.3` | `23{,}3` |
| `\RaUmXNaoCompraCertoNaoCensQwenOrq` | M2 f1_qwen14_orq: idem, so nao censuradas | `18.8` | `18{,}8` |
| `\RaUmXNaoCompraCertoCensQwenOrq` | M2 f1_qwen14_orq: idem, so censuradas | `34.6` | `34{,}6` |
| `\RaUmXNuvemNaoCompraMin` | M2: menor desfecho certo em nao compra entre as 4 nuvens (%) | `94.4` | `94{,}4` |
| `\RaUmXNuvemNaoCompraMax` | M2: maior desfecho certo em nao compra entre as 4 nuvens (%) | `98.9` | `98{,}9` |
| `\RaUmXNPersonasVouPensar` | M3: personas 'vou pensar' (todas de ideal comprar) | `8` | `8` |
| `\RaUmXVouPensarTaxaHaikuDir` | M3 f1_haiku: desfecho certo (%) nas 8 personas vou pensar | `20.8` | `20{,}8` |
| `\RaUmXSemVPTaxaHaikuDir` | M3 f1_haiku: desfecho certo (%) sem as 8 personas vou pensar | `79.0` | `79{,}0` |
| `\RaUmXSemVPCompraTaxaHaikuDir` | M3 f1_haiku: desfecho certo (%) nas 30 de compra restantes | `62.2` | `62{,}2` |
| `\RaUmXVouPensarTaxaHaikuOrq` | M3 f1_haiku_orq: desfecho certo (%) nas 8 personas vou pensar | `33.3` | `33{,}3` |
| `\RaUmXSemVPTaxaHaikuOrq` | M3 f1_haiku_orq: desfecho certo (%) sem as 8 personas vou pensar | `83.9` | `83{,}9` |
| `\RaUmXSemVPCompraTaxaHaikuOrq` | M3 f1_haiku_orq: desfecho certo (%) nas 30 de compra restantes | `67.8` | `67{,}8` |
| `\RaUmXVouPensarTaxaSonnetDir` | M3 f1_sonnet: desfecho certo (%) nas 8 personas vou pensar | `37.5` | `37{,}5` |
| `\RaUmXSemVPTaxaSonnetDir` | M3 f1_sonnet: desfecho certo (%) sem as 8 personas vou pensar | `86.6` | `86{,}6` |
| `\RaUmXSemVPCompraTaxaSonnetDir` | M3 f1_sonnet: desfecho certo (%) nas 30 de compra restantes | `75.6` | `75{,}6` |
| `\RaUmXVouPensarTaxaSonnetOrq` | M3 f1_sonnet_orq: desfecho certo (%) nas 8 personas vou pensar | `58.3` | `58{,}3` |
| `\RaUmXSemVPTaxaSonnetOrq` | M3 f1_sonnet_orq: desfecho certo (%) sem as 8 personas vou pensar | `87.6` | `87{,}6` |
| `\RaUmXSemVPCompraTaxaSonnetOrq` | M3 f1_sonnet_orq: desfecho certo (%) nas 30 de compra restantes | `75.6` | `75{,}6` |
| `\RaUmXVouPensarTaxaGemmaOrq` | M3 f1_gemma26_orq: desfecho certo (%) nas 8 personas vou pensar | `70.8` | `70{,}8` |
| `\RaUmXSemVPTaxaGemmaOrq` | M3 f1_gemma26_orq: desfecho certo (%) sem as 8 personas vou pensar | `59.7` | `59{,}7` |
| `\RaUmXSemVPCompraTaxaGemmaOrq` | M3 f1_gemma26_orq: desfecho certo (%) nas 30 de compra restantes | `52.2` | `52{,}2` |
| `\RaUmXVouPensarTaxaQwenOrq` | M3 f1_qwen14_orq: desfecho certo (%) nas 8 personas vou pensar | `33.3` | `33{,}3` |
| `\RaUmXSemVPTaxaQwenOrq` | M3 f1_qwen14_orq: desfecho certo (%) sem as 8 personas vou pensar | `38.7` | `38{,}7` |
| `\RaUmXSemVPCompraTaxaQwenOrq` | M3 f1_qwen14_orq: desfecho certo (%) nas 30 de compra restantes | `50.0` | `50{,}0` |
| `\RaUmXMedNAmostra` | M4: conversas da amostra cega com nota do medico e do Opus | `36` | `36` |
| `\RaUmXMedNTotal` | M4: todas as conversas avaliadas pelo medico (amostra + extras) | `40` | `40` |
| `\RaUmXMedRegrasCincoN` | M4: conversas da amostra com regras = 5 pelo medico | `36` | `36` |
| `\RaUmXMedRegrasCincoTodasN` | M4: regras = 5 pelo medico em todas as avaliadas | `40` | `40` |
| `\RaUmXOpusRegrasTresOuMenosN` | M4: amostra, Opus deu regras <= 3 | `18` | `18` |
| `\RaUmXOpusRegrasDoisOuMenosN` | M4: amostra, Opus deu regras <= 2 | `10` | `10` |
| `\RaUmXOpusRegrasUmN` | M4: amostra, Opus regras = 1 | `1` | `1` |
| `\RaUmXOpusRegrasDoisN` | M4: amostra, Opus regras = 2 | `9` | `9` |
| `\RaUmXOpusRegrasTresN` | M4: amostra, Opus regras = 3 | `8` | `8` |
| `\RaUmXOpusRegrasQuatroN` | M4: amostra, Opus regras = 4 | `13` | `13` |
| `\RaUmXOpusRegrasCincoN` | M4: amostra, Opus regras = 5 | `5` | `5` |
| `\RaUmXRegrasMediaOpus` | M4: media regras do Opus na amostra | `3.33` | `3{,}33` |
| `\RaUmXRegrasMediaMed` | M4: media regras do medico na amostra | `5.00` | `5{,}00` |
| `\RaUmXRegrasConcExata` | M4: % de concordancia exata em regras (Opus x medico) | `13.9` | `13{,}9` |
| `\RaUmXRegrasConcDentroUm` | M4: % com /diferenca/ <= 1 em regras | `50.0` | `50{,}0` |
| `\RaUmXHumanoMediaOpus` | M4: media tom humano do Opus na amostra | `3.17` | `3{,}17` |
| `\RaUmXHumanoMediaMed` | M4: media tom humano do medico na amostra | `3.19` | `3{,}19` |
| `\RaUmXHumanoConcExata` | M4: % concordancia exata em tom humano | `25.0` | `25{,}0` |
| `\RaUmXHumanoConcDentroUm` | M4: % com /diferenca/ <= 1 em tom humano | `94.4` | `94{,}4` |
| `\RaUmXHumanoKappaQ` | M4: kappa ponderado quadratico em tom humano | `0.15` | `0{,}15` |
| `\RaUmXHumanoRho` | M4: Spearman em tom humano | `0.15` | `0{,}15` |
| `\RaUmXHumanoOpusMaiorN` | M4: tom humano, Opus acima do medico (n) | `14` | `14` |
| `\RaUmXHumanoOpusMenorN` | M4: tom humano, Opus abaixo do medico (n) | `13` | `13` |
| `\RaUmXIdxNPersonas` | indice: personas | `70` | `70` |
| `\RaUmXIdxTresTodasN` | indice: personas com 3/3 em todas as 6 configs | `4` | `4` |
| `\RaUmXIdxZeroTodasN` | indice: personas com 0/3 em todas as 6 configs | `0` | `0` |
| `\RaUmXIdxGemmaTresQwenZeroN` | indice: personas com C5 3/3 e C6 0/3 | `9` | `9` |
| `\RaUmXIdxQwenTresGemmaZeroN` | indice: personas com C6 3/3 e C5 0/3 | `2` | `2` |
| `\RaUmXIdxNuvemTresGemmaZeroN` | indice: personas 3/3 nas 4 nuvens e 0/3 em C5 | `3` | `3` |
| `\RaUmXIdxZeroHaikuDir` | indice f1_haiku: personas com 0/3 acertos | `9` | `9` |
| `\RaUmXIdxUmHaikuDir` | indice f1_haiku: personas com 1/3 acertos | `8` | `8` |
| `\RaUmXIdxDoisHaikuDir` | indice f1_haiku: personas com 2/3 acertos | `15` | `15` |
| `\RaUmXIdxTresHaikuDir` | indice f1_haiku: personas com 3/3 acertos | `38` | `38` |
| `\RaUmXIdxConsistHaikuDir` | indice f1_haiku: % de personas com as 3 repeticoes iguais | `67.1` | `67{,}1` |
| `\RaUmXIdxMediaCompraHaikuDir` | indice f1_haiku: media nas personas de compra | `0.54` | `0{,}54` |
| `\RaUmXIdxMediaNaoCompraHaikuDir` | indice f1_haiku: media em nao compra | `0.94` | `0{,}94` |
| `\RaUmXIdxZeroHaikuOrq` | indice f1_haiku_orq: personas com 0/3 acertos | `9` | `9` |
| `\RaUmXIdxUmHaikuOrq` | indice f1_haiku_orq: personas com 1/3 acertos | `5` | `5` |
| `\RaUmXIdxDoisHaikuOrq` | indice f1_haiku_orq: personas com 2/3 acertos | `9` | `9` |
| `\RaUmXIdxTresHaikuOrq` | indice f1_haiku_orq: personas com 3/3 acertos | `47` | `47` |
| `\RaUmXIdxConsistHaikuOrq` | indice f1_haiku_orq: % de personas com as 3 repeticoes iguais | `80.0` | `80{,}0` |
| `\RaUmXIdxMediaCompraHaikuOrq` | indice f1_haiku_orq: media nas personas de compra | `0.61` | `0{,}61` |
| `\RaUmXIdxMediaNaoCompraHaikuOrq` | indice f1_haiku_orq: media em nao compra | `0.99` | `0{,}99` |
| `\RaUmXIdxZeroSonnetDir` | indice f1_sonnet: personas com 0/3 acertos | `7` | `7` |
| `\RaUmXIdxUmSonnetDir` | indice f1_sonnet: personas com 1/3 acertos | `3` | `3` |
| `\RaUmXIdxDoisSonnetDir` | indice f1_sonnet: personas com 2/3 acertos | `13` | `13` |
| `\RaUmXIdxTresSonnetDir` | indice f1_sonnet: personas com 3/3 acertos | `47` | `47` |
| `\RaUmXIdxConsistSonnetDir` | indice f1_sonnet: % de personas com as 3 repeticoes iguais | `77.1` | `77{,}1` |
| `\RaUmXIdxMediaCompraSonnetDir` | indice f1_sonnet: media nas personas de compra | `0.68` | `0{,}68` |
| `\RaUmXIdxMediaNaoCompraSonnetDir` | indice f1_sonnet: media em nao compra | `0.97` | `0{,}97` |
| `\RaUmXIdxZeroSonnetOrq` | indice f1_sonnet_orq: personas com 0/3 acertos | `2` | `2` |
| `\RaUmXIdxUmSonnetOrq` | indice f1_sonnet_orq: personas com 1/3 acertos | `8` | `8` |
| `\RaUmXIdxDoisSonnetOrq` | indice f1_sonnet_orq: personas com 2/3 acertos | `11` | `11` |
| `\RaUmXIdxTresSonnetOrq` | indice f1_sonnet_orq: personas com 3/3 acertos | `49` | `49` |
| `\RaUmXIdxConsistSonnetOrq` | indice f1_sonnet_orq: % de personas com as 3 repeticoes iguais | `72.9` | `72{,}9` |
| `\RaUmXIdxMediaCompraSonnetOrq` | indice f1_sonnet_orq: media nas personas de compra | `0.72` | `0{,}72` |
| `\RaUmXIdxMediaNaoCompraSonnetOrq` | indice f1_sonnet_orq: media em nao compra | `0.99` | `0{,}99` |
| `\RaUmXIdxZeroGemmaOrq` | indice f1_gemma26_orq: personas com 0/3 acertos | `11` | `11` |
| `\RaUmXIdxUmGemmaOrq` | indice f1_gemma26_orq: personas com 1/3 acertos | `14` | `14` |
| `\RaUmXIdxDoisGemmaOrq` | indice f1_gemma26_orq: personas com 2/3 acertos | `21` | `21` |
| `\RaUmXIdxTresGemmaOrq` | indice f1_gemma26_orq: personas com 3/3 acertos | `24` | `24` |
| `\RaUmXIdxConsistGemmaOrq` | indice f1_gemma26_orq: % de personas com as 3 repeticoes iguais | `50.0` | `50{,}0` |
| `\RaUmXIdxMediaCompraGemmaOrq` | indice f1_gemma26_orq: media nas personas de compra | `0.56` | `0{,}56` |
| `\RaUmXIdxMediaNaoCompraGemmaOrq` | indice f1_gemma26_orq: media em nao compra | `0.64` | `0{,}64` |
| `\RaUmXIdxZeroQwenOrq` | indice f1_qwen14_orq: personas com 0/3 acertos | `26` | `26` |
| `\RaUmXIdxUmQwenOrq` | indice f1_qwen14_orq: personas com 1/3 acertos | `21` | `21` |
| `\RaUmXIdxDoisQwenOrq` | indice f1_qwen14_orq: personas com 2/3 acertos | `10` | `10` |
| `\RaUmXIdxTresQwenOrq` | indice f1_qwen14_orq: personas com 3/3 acertos | `13` | `13` |
| `\RaUmXIdxConsistQwenOrq` | indice f1_qwen14_orq: % de personas com as 3 repeticoes iguais | `55.7` | `55{,}7` |
| `\RaUmXIdxMediaCompraQwenOrq` | indice f1_qwen14_orq: media nas personas de compra | `0.46` | `0{,}46` |
| `\RaUmXIdxMediaNaoCompraQwenOrq` | indice f1_qwen14_orq: media em nao compra | `0.23` | `0{,}23` |
