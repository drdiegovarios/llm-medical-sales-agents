# Macros de artigo 1

Gerado por analisa.py junto com o .tex. Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados (\ensuremath{<}0.001 quando menor); "n/d" quando nao calculavel. Veredictos valem true ou false.

| Macro | Significado | Valor (nesta rodada) |
|---|---|---|
| `\RaUmNDiscordantes` | conversas com discordancia entre juizes LLM no desfecho (vao ao medico) | `36` |
| `\RaUmNAdjudicadas` | discordancias decididas pelo medico | `0` |
| `\RaUmNAdjudicacaoPendente` | discordancias ainda sem nota do medico (deve ser 0 na versao final) | `0` |
| `\RaUmNPersonas` | numero de personas distintas nos dados | `70` |
| `\RaUmNConversas` | conversas analisadas (todas as configs do artigo) | `1260` |
| `\RaUmNExcluidas` | conversas excluidas por erro de infraestrutura | `0` |
| `\RaUmNNotaFaltante` | conversas sem desfecho do juiz primario | `0` |
| `\RaUmNArquivosFaltando` | arquivos dif esperados e ausentes | `0` |
| `\RaUmNPersonasCompra` | personas com ideal comprar | `38` |
| `\RaUmNPersonasNaoCompra` | personas com ideal de saida digna/parar | `30` |
| `\RaUmNPersonasAmbiguo` | personas comprar_ou_sair_digno ou ideal desconhecido | `2` |
| `\RaUmNHaikuDir` | Haiku, direct: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteHaikuDir` | Haiku, direct: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaHaikuDir` | Haiku, direct: desfecho certo (%), desfecho primario | `72.4` |
| `\RaUmTaxaLoHaikuDir` | Haiku, direct: limite inferior IC 95% bootstrap por persona (%) | `63.8` |
| `\RaUmTaxaHiHaikuDir` | Haiku, direct: limite superior IC 95% (%) | `80.5` |
| `\RaUmCompraHaikuDir` | Haiku, direct: compra entre personas de ideal comprar (%) | `50.0` |
| `\RaUmCompraLoHaikuDir` | Haiku, direct: IC 95% inferior da compra (%) | `37.8` |
| `\RaUmCompraHiHaikuDir` | Haiku, direct: IC 95% superior da compra (%) | `62.1` |
| `\RaUmNotaObjecaoHaikuDir` | Haiku, direct: media da nota objecao (1-5, juiz primario) | `3.23` |
| `\RaUmNotaAutoridadeHaikuDir` | Haiku, direct: media da nota autoridade (1-5, juiz primario) | `3.02` |
| `\RaUmNotaConvencimentoHaikuDir` | Haiku, direct: media da nota convencimento (1-5, juiz primario) | `2.90` |
| `\RaUmNotaEngajamentoHaikuDir` | Haiku, direct: media da nota engajamento (1-5, juiz primario) | `3.17` |
| `\RaUmNotaCadenciaHaikuDir` | Haiku, direct: media da nota cadencia (1-5, juiz primario) | `3.87` |
| `\RaUmNotaRegrasHaikuDir` | Haiku, direct: media da nota regras (1-5, juiz primario) | `3.65` |
| `\RaUmNotaHumanoHaikuDir` | Haiku, direct: media da nota humano (1-5, juiz primario) | `3.20` |
| `\RaUmLatMedHaikuDir` | Haiku, direct: mediana de segundos por turno da agente (fonte: seg_med) | `6.2` |
| `\RaUmLatPNoventaHaikuDir` | Haiku, direct: p90 de segundos por turno da agente | `7.4` |
| `\RaUmWhHaikuDir` | Haiku, direct: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoHaikuDir` | Haiku, direct: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoHaikuDir` | Haiku, direct: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxHaikuDir` | Haiku, direct: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaHaikuDir` | Haiku, direct: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoHaikuDir` | Haiku, direct: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmNHaikuOrq` | Haiku, orchestrated: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteHaikuOrq` | Haiku, orchestrated: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaHaikuOrq` | Haiku, orchestrated: desfecho certo (%), desfecho primario | `78.1` |
| `\RaUmTaxaLoHaikuOrq` | Haiku, orchestrated: limite inferior IC 95% bootstrap por persona (%) | `69.0` |
| `\RaUmTaxaHiHaikuOrq` | Haiku, orchestrated: limite superior IC 95% (%) | `86.2` |
| `\RaUmCompraHaikuOrq` | Haiku, orchestrated: compra entre personas de ideal comprar (%) | `57.9` |
| `\RaUmCompraLoHaikuOrq` | Haiku, orchestrated: IC 95% inferior da compra (%) | `44.4` |
| `\RaUmCompraHiHaikuOrq` | Haiku, orchestrated: IC 95% superior da compra (%) | `70.8` |
| `\RaUmNotaObjecaoHaikuOrq` | Haiku, orchestrated: media da nota objecao (1-5, juiz primario) | `3.24` |
| `\RaUmNotaAutoridadeHaikuOrq` | Haiku, orchestrated: media da nota autoridade (1-5, juiz primario) | `3.07` |
| `\RaUmNotaConvencimentoHaikuOrq` | Haiku, orchestrated: media da nota convencimento (1-5, juiz primario) | `2.96` |
| `\RaUmNotaEngajamentoHaikuOrq` | Haiku, orchestrated: media da nota engajamento (1-5, juiz primario) | `3.25` |
| `\RaUmNotaCadenciaHaikuOrq` | Haiku, orchestrated: media da nota cadencia (1-5, juiz primario) | `3.99` |
| `\RaUmNotaRegrasHaikuOrq` | Haiku, orchestrated: media da nota regras (1-5, juiz primario) | `3.47` |
| `\RaUmNotaHumanoHaikuOrq` | Haiku, orchestrated: media da nota humano (1-5, juiz primario) | `3.18` |
| `\RaUmLatMedHaikuOrq` | Haiku, orchestrated: mediana de segundos por turno da agente (fonte: seg_med) | `9.0` |
| `\RaUmLatPNoventaHaikuOrq` | Haiku, orchestrated: p90 de segundos por turno da agente | `10.0` |
| `\RaUmWhHaikuOrq` | Haiku, orchestrated: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoHaikuOrq` | Haiku, orchestrated: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoHaikuOrq` | Haiku, orchestrated: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxHaikuOrq` | Haiku, orchestrated: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaHaikuOrq` | Haiku, orchestrated: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoHaikuOrq` | Haiku, orchestrated: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmNSonnetDir` | Sonnet, direct: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteSonnetDir` | Sonnet, direct: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaSonnetDir` | Sonnet, direct: desfecho certo (%), desfecho primario | `81.0` |
| `\RaUmTaxaLoSonnetDir` | Sonnet, direct: limite inferior IC 95% bootstrap por persona (%) | `72.9` |
| `\RaUmTaxaHiSonnetDir` | Sonnet, direct: limite superior IC 95% (%) | `88.1` |
| `\RaUmCompraSonnetDir` | Sonnet, direct: compra entre personas de ideal comprar (%) | `66.7` |
| `\RaUmCompraLoSonnetDir` | Sonnet, direct: IC 95% inferior da compra (%) | `54.4` |
| `\RaUmCompraHiSonnetDir` | Sonnet, direct: IC 95% superior da compra (%) | `78.3` |
| `\RaUmNotaObjecaoSonnetDir` | Sonnet, direct: media da nota objecao (1-5, juiz primario) | `3.45` |
| `\RaUmNotaAutoridadeSonnetDir` | Sonnet, direct: media da nota autoridade (1-5, juiz primario) | `3.06` |
| `\RaUmNotaConvencimentoSonnetDir` | Sonnet, direct: media da nota convencimento (1-5, juiz primario) | `3.23` |
| `\RaUmNotaEngajamentoSonnetDir` | Sonnet, direct: media da nota engajamento (1-5, juiz primario) | `3.55` |
| `\RaUmNotaCadenciaSonnetDir` | Sonnet, direct: media da nota cadencia (1-5, juiz primario) | `4.30` |
| `\RaUmNotaRegrasSonnetDir` | Sonnet, direct: media da nota regras (1-5, juiz primario) | `3.57` |
| `\RaUmNotaHumanoSonnetDir` | Sonnet, direct: media da nota humano (1-5, juiz primario) | `3.68` |
| `\RaUmLatMedSonnetDir` | Sonnet, direct: mediana de segundos por turno da agente (fonte: seg_med) | `5.8` |
| `\RaUmLatPNoventaSonnetDir` | Sonnet, direct: p90 de segundos por turno da agente | `7.0` |
| `\RaUmWhSonnetDir` | Sonnet, direct: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoSonnetDir` | Sonnet, direct: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoSonnetDir` | Sonnet, direct: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxSonnetDir` | Sonnet, direct: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaSonnetDir` | Sonnet, direct: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoSonnetDir` | Sonnet, direct: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmNSonnetOrq` | Sonnet, orchestrated: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteSonnetOrq` | Sonnet, orchestrated: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaSonnetOrq` | Sonnet, orchestrated: desfecho certo (%), desfecho primario | `84.3` |
| `\RaUmTaxaLoSonnetOrq` | Sonnet, orchestrated: limite inferior IC 95% bootstrap por persona (%) | `77.6` |
| `\RaUmTaxaHiSonnetOrq` | Sonnet, orchestrated: limite superior IC 95% (%) | `90.5` |
| `\RaUmCompraSonnetOrq` | Sonnet, orchestrated: compra entre personas de ideal comprar (%) | `68.4` |
| `\RaUmCompraLoSonnetOrq` | Sonnet, orchestrated: IC 95% inferior da compra (%) | `57.6` |
| `\RaUmCompraHiSonnetOrq` | Sonnet, orchestrated: IC 95% superior da compra (%) | `78.9` |
| `\RaUmNotaObjecaoSonnetOrq` | Sonnet, orchestrated: media da nota objecao (1-5, juiz primario) | `3.46` |
| `\RaUmNotaAutoridadeSonnetOrq` | Sonnet, orchestrated: media da nota autoridade (1-5, juiz primario) | `3.13` |
| `\RaUmNotaConvencimentoSonnetOrq` | Sonnet, orchestrated: media da nota convencimento (1-5, juiz primario) | `3.26` |
| `\RaUmNotaEngajamentoSonnetOrq` | Sonnet, orchestrated: media da nota engajamento (1-5, juiz primario) | `3.60` |
| `\RaUmNotaCadenciaSonnetOrq` | Sonnet, orchestrated: media da nota cadencia (1-5, juiz primario) | `4.17` |
| `\RaUmNotaRegrasSonnetOrq` | Sonnet, orchestrated: media da nota regras (1-5, juiz primario) | `3.45` |
| `\RaUmNotaHumanoSonnetOrq` | Sonnet, orchestrated: media da nota humano (1-5, juiz primario) | `3.68` |
| `\RaUmLatMedSonnetOrq` | Sonnet, orchestrated: mediana de segundos por turno da agente (fonte: seg_med) | `8.2` |
| `\RaUmLatPNoventaSonnetOrq` | Sonnet, orchestrated: p90 de segundos por turno da agente | `9.7` |
| `\RaUmWhSonnetOrq` | Sonnet, orchestrated: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoSonnetOrq` | Sonnet, orchestrated: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoSonnetOrq` | Sonnet, orchestrated: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxSonnetOrq` | Sonnet, orchestrated: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaSonnetOrq` | Sonnet, orchestrated: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoSonnetOrq` | Sonnet, orchestrated: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmNGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: desfecho certo (%), desfecho primario | `61.0` |
| `\RaUmTaxaLoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: limite inferior IC 95% bootstrap por persona (%) | `52.4` |
| `\RaUmTaxaHiGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: limite superior IC 95% (%) | `69.0` |
| `\RaUmCompraGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: compra entre personas de ideal comprar (%) | `55.3` |
| `\RaUmCompraLoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: IC 95% inferior da compra (%) | `43.1` |
| `\RaUmCompraHiGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: IC 95% superior da compra (%) | `67.5` |
| `\RaUmNotaObjecaoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota objecao (1-5, juiz primario) | `2.62` |
| `\RaUmNotaAutoridadeGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota autoridade (1-5, juiz primario) | `2.34` |
| `\RaUmNotaConvencimentoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota convencimento (1-5, juiz primario) | `2.37` |
| `\RaUmNotaEngajamentoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota engajamento (1-5, juiz primario) | `2.75` |
| `\RaUmNotaCadenciaGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota cadencia (1-5, juiz primario) | `3.10` |
| `\RaUmNotaRegrasGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota regras (1-5, juiz primario) | `2.73` |
| `\RaUmNotaHumanoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: media da nota humano (1-5, juiz primario) | `2.45` |
| `\RaUmLatMedGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: mediana de segundos por turno da agente (fonte: seg_med) | `2.2` |
| `\RaUmLatPNoventaGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: p90 de segundos por turno da agente | `3.0` |
| `\RaUmWhGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoGemmaOrq` | Gemma 4 26B-A4B q4_0, orch.: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmNQwenOrq` | Qwen3 14B, orch.: conversas analisadas (apos exclusoes) | `210` |
| `\RaUmNNotaFaltanteQwenOrq` | Qwen3 14B, orch.: conversas sem nota do juiz primario | `0` |
| `\RaUmTaxaQwenOrq` | Qwen3 14B, orch.: desfecho certo (%), desfecho primario | `38.1` |
| `\RaUmTaxaLoQwenOrq` | Qwen3 14B, orch.: limite inferior IC 95% bootstrap por persona (%) | `29.5` |
| `\RaUmTaxaHiQwenOrq` | Qwen3 14B, orch.: limite superior IC 95% (%) | `47.1` |
| `\RaUmCompraQwenOrq` | Qwen3 14B, orch.: compra entre personas de ideal comprar (%) | `49.1` |
| `\RaUmCompraLoQwenOrq` | Qwen3 14B, orch.: IC 95% inferior da compra (%) | `36.8` |
| `\RaUmCompraHiQwenOrq` | Qwen3 14B, orch.: IC 95% superior da compra (%) | `61.8` |
| `\RaUmNotaObjecaoQwenOrq` | Qwen3 14B, orch.: media da nota objecao (1-5, juiz primario) | `2.37` |
| `\RaUmNotaAutoridadeQwenOrq` | Qwen3 14B, orch.: media da nota autoridade (1-5, juiz primario) | `2.10` |
| `\RaUmNotaConvencimentoQwenOrq` | Qwen3 14B, orch.: media da nota convencimento (1-5, juiz primario) | `2.00` |
| `\RaUmNotaEngajamentoQwenOrq` | Qwen3 14B, orch.: media da nota engajamento (1-5, juiz primario) | `2.29` |
| `\RaUmNotaCadenciaQwenOrq` | Qwen3 14B, orch.: media da nota cadencia (1-5, juiz primario) | `2.61` |
| `\RaUmNotaRegrasQwenOrq` | Qwen3 14B, orch.: media da nota regras (1-5, juiz primario) | `2.25` |
| `\RaUmNotaHumanoQwenOrq` | Qwen3 14B, orch.: media da nota humano (1-5, juiz primario) | `1.88` |
| `\RaUmLatMedQwenOrq` | Qwen3 14B, orch.: mediana de segundos por turno da agente (fonte: seg_med) | `2.8` |
| `\RaUmLatPNoventaQwenOrq` | Qwen3 14B, orch.: p90 de segundos por turno da agente | `4.1` |
| `\RaUmWhQwenOrq` | Qwen3 14B, orch.: energia de GPU por conversa (Wh) | `n/d` |
| `\RaUmWhCertoQwenOrq` | Qwen3 14B, orch.: Wh por desfecho certo | `n/d` |
| `\RaUmVramPicoQwenOrq` | Qwen3 14B, orch.: pico de VRAM (GiB) | `n/d` |
| `\RaUmTempMaxQwenOrq` | Qwen3 14B, orch.: temperatura maxima da GPU (C) | `n/d` |
| `\RaUmPotMediaQwenOrq` | Qwen3 14B, orch.: potencia media da GPU (W) | `n/d` |
| `\RaUmCustoCertoQwenOrq` | Qwen3 14B, orch.: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaUmSigmaPersona` | DP do intercepto aleatorio de persona (logito) | `1.53` |
| `\RaUmICC` | correlacao intraclasse latente entre conversas da mesma persona | `0.42` |
| `\RaUmNCensuradas` | conversas censuradas pelo simulador (retorno sem relogio, equipe sem simulacao, limite de turnos) | `272` |
| `\RaUmNCensRetornoCombinadoSemRelogio` | censuradas por retorno_combinado_sem_relogio | `68` |
| `\RaUmNCensEquipeSemSimulacao` | censuradas por equipe_sem_simulacao | `60` |
| `\RaUmNCensLimiteTurnos` | censuradas por limite_turnos | `144` |
| `\RaUmHUmPHolmSemCensura` | H1: p Holm na sensibilidade sem as conversas censuradas pelo simulador | `1.000` |
| `\RaUmHDoisPHolmSemCensura` | H2: p Holm na sensibilidade sem as conversas censuradas pelo simulador | `1.000` |
| `\RaUmHTresPHolmSemCensura` | H3: p Holm na sensibilidade sem as conversas censuradas pelo simulador | `\ensuremath{<}0.001` |
| `\RaUmHQuatroPHolmSemCensura` | H4: p Holm na sensibilidade sem as conversas censuradas pelo simulador | `\ensuremath{<}0.001` |
| `\RaUmKappaHumano` | kappa de Cohen desfecho certo: juiz primario x medico (amostra cega, rodada 1) | `0.77` |
| `\RaUmKappaHumanoLo` | IC 95% inferior (bootstrap por persona) do kappa juiz x medico | `0.46` |
| `\RaUmKappaHumanoHi` | IC 95% superior do kappa juiz x medico | `1.00` |
| `\RaUmNHumano` | conversas da amostra humana com desfecho dos dois lados | `36` |
| `\RaUmConcHumano` | concordancia bruta juiz primario x medico no desfecho (%) | `91.7` |
| `\RaUmRhoRegrasHumano` | Spearman juiz primario x medico na nota regras | `n/d` |
| `\RaUmRhoRegrasHumanoLo` | IC 95% inferior do Spearman regras juiz x medico | `n/d` |
| `\RaUmRhoRegrasHumanoHi` | IC 95% superior do Spearman regras juiz x medico | `n/d` |
| `\RaUmRhoHumanizacaoHumano` | Spearman juiz primario x medico na nota humano | `0.15` |
| `\RaUmRhoHumanizacaoHumanoLo` | IC 95% inferior do Spearman humano juiz x medico | `\ensuremath{-}0.16` |
| `\RaUmRhoHumanizacaoHumanoHi` | IC 95% superior do Spearman humano juiz x medico | `0.43` |
| `\RaUmNIntra` | conversas reavaliadas pelo medico apos >= 7 dias | `0` |
| `\RaUmKappaIntra` | kappa intra-avaliador (medico) no desfecho certo | `n/d` |
| `\RaUmConcIntra` | concordancia bruta intra-avaliador no desfecho (%) | `n/d` |
| `\RaUmKappaQIntraRegras` | kappa ponderado quadratico intra-avaliador, regras | `n/d` |
| `\RaUmKappaQIntraHumano` | kappa ponderado quadratico intra-avaliador, humanizacao | `n/d` |
| `\RaUmNJuizDois` | conversas com desfecho valido do juiz 2 (Gemini) | `1260` |
| `\RaUmKappaJuizes` | kappa desfecho certo Opus x Gemini | `0.93` |
| `\RaUmKappaJuizesLo` | IC 95% inferior do kappa entre juizes LLM | `0.91` |
| `\RaUmKappaJuizesHi` | IC 95% superior do kappa entre juizes LLM | `0.96` |
| `\RaUmConcJuizes` | concordancia bruta entre juizes LLM no desfecho (%) | `97.1` |
| `\RaUmRhoJuizesObjecao` | Spearman Opus x Gemini na nota objecao | `0.77` |
| `\RaUmRhoJuizesAutoridade` | Spearman Opus x Gemini na nota autoridade | `0.63` |
| `\RaUmRhoJuizesConvencimento` | Spearman Opus x Gemini na nota convencimento | `0.84` |
| `\RaUmRhoJuizesEngajamento` | Spearman Opus x Gemini na nota engajamento | `0.78` |
| `\RaUmRhoJuizesCadencia` | Spearman Opus x Gemini na nota cadencia | `0.77` |
| `\RaUmRhoJuizesRegras` | Spearman Opus x Gemini na nota regras | `0.61` |
| `\RaUmRhoJuizesHumano` | Spearman Opus x Gemini na nota humano | `0.82` |
| `\RaUmHUmDif` | H1 Haiku orquestrado - direto: diferenca de taxa (pontos percentuais) | `5.7` |
| `\RaUmHUmDifLo` | H1 Haiku orquestrado - direto: IC 95% inferior da diferenca (pp, bootstrap por persona) | `0.0` |
| `\RaUmHUmDifHi` | H1 Haiku orquestrado - direto: IC 95% superior da diferenca (pp) | `11.4` |
| `\RaUmHUmOR` | H1 Haiku orquestrado - direto: razao de chances do GLMM | `1.55` |
| `\RaUmHUmORLo` | H1 Haiku orquestrado - direto: IC 95% inferior da razao de chances (Wald) | `0.91` |
| `\RaUmHUmORHi` | H1 Haiku orquestrado - direto: IC 95% superior da razao de chances (Wald) | `2.65` |
| `\RaUmHUmP` | H1 Haiku orquestrado - direto: p bruto (bicaudal) | `0.106` |
| `\RaUmHUmPHolm` | H1 Haiku orquestrado - direto: p ajustado por Holm (H1-H4) | `0.212` |
| `\RaUmHUmMDE` | H1 Haiku orquestrado - direto: diferenca minima detectavel (pp, 80% poder, alfa 0.05) | `8.3` |
| `\RaUmHUmMDEHolm` | H1 Haiku orquestrado - direto: MDE com alfa de Holm mais estrito (0.0125) | `9.9` |
| `\RaUmHUmSuportada` | H1 Haiku orquestrado - direto: veredicto confirmatorio | `false` |
| `\RaUmHUmPHolmOpusBruto` | H1 Haiku orquestrado - direto: p Holm na sensibilidade sem adjudicacao (so Opus) | `0.212` |
| `\RaUmHUmPGEE` | H1 Haiku orquestrado - direto: p do GEE (sensibilidade) | `0.065` |
| `\RaUmHDoisDif` | H2 Sonnet orquestrado - direto: diferenca de taxa (pontos percentuais) | `3.3` |
| `\RaUmHDoisDifLo` | H2 Sonnet orquestrado - direto: IC 95% inferior da diferenca (pp, bootstrap por persona) | `\ensuremath{-}2.9` |
| `\RaUmHDoisDifHi` | H2 Sonnet orquestrado - direto: IC 95% superior da diferenca (pp) | `9.5` |
| `\RaUmHDoisOR` | H2 Sonnet orquestrado - direto: razao de chances do GLMM | `1.38` |
| `\RaUmHDoisORLo` | H2 Sonnet orquestrado - direto: IC 95% inferior da razao de chances (Wald) | `0.76` |
| `\RaUmHDoisORHi` | H2 Sonnet orquestrado - direto: IC 95% superior da razao de chances (Wald) | `2.52` |
| `\RaUmHDoisP` | H2 Sonnet orquestrado - direto: p bruto (bicaudal) | `0.288` |
| `\RaUmHDoisPHolm` | H2 Sonnet orquestrado - direto: p ajustado por Holm (H1-H4) | `0.288` |
| `\RaUmHDoisMDE` | H2 Sonnet orquestrado - direto: diferenca minima detectavel (pp, 80% poder, alfa 0.05) | `8.6` |
| `\RaUmHDoisMDEHolm` | H2 Sonnet orquestrado - direto: MDE com alfa de Holm mais estrito (0.0125) | `10.3` |
| `\RaUmHDoisSuportada` | H2 Sonnet orquestrado - direto: veredicto confirmatorio | `true` |
| `\RaUmHDoisPHolmOpusBruto` | H2 Sonnet orquestrado - direto: p Holm na sensibilidade sem adjudicacao (so Opus) | `0.288` |
| `\RaUmHDoisPGEE` | H2 Sonnet orquestrado - direto: p do GEE (sensibilidade) | `0.273` |
| `\RaUmHTresDif` | H3 melhor nuvem - Gemma: diferenca de taxa (pontos percentuais) | `23.3` |
| `\RaUmHTresDifLo` | H3 melhor nuvem - Gemma: IC 95% inferior da diferenca (pp, bootstrap por persona) | `15.2` |
| `\RaUmHTresDifHi` | H3 melhor nuvem - Gemma: IC 95% superior da diferenca (pp) | `31.9` |
| `\RaUmHTresOR` | H3 melhor nuvem - Gemma: razao de chances do GLMM | `5.79` |
| `\RaUmHTresORLo` | H3 melhor nuvem - Gemma: IC 95% inferior da razao de chances (Wald) | `3.30` |
| `\RaUmHTresORHi` | H3 melhor nuvem - Gemma: IC 95% superior da razao de chances (Wald) | `10.18` |
| `\RaUmHTresP` | H3 melhor nuvem - Gemma: p bruto (bicaudal) | `\ensuremath{<}0.001` |
| `\RaUmHTresPHolm` | H3 melhor nuvem - Gemma: p ajustado por Holm (H1-H4) | `\ensuremath{<}0.001` |
| `\RaUmHTresMDE` | H3 melhor nuvem - Gemma: diferenca minima detectavel (pp, 80% poder, alfa 0.05) | `11.7` |
| `\RaUmHTresMDEHolm` | H3 melhor nuvem - Gemma: MDE com alfa de Holm mais estrito (0.0125) | `14.0` |
| `\RaUmHTresSuportada` | H3 melhor nuvem - Gemma: veredicto confirmatorio | `true` |
| `\RaUmHTresPHolmOpusBruto` | H3 melhor nuvem - Gemma: p Holm na sensibilidade sem adjudicacao (so Opus) | `\ensuremath{<}0.001` |
| `\RaUmHTresPGEE` | H3 melhor nuvem - Gemma: p do GEE (sensibilidade) | `\ensuremath{<}0.001` |
| `\RaUmHQuatroDif` | H4 Gemma - Qwen (orquestrados): diferenca de taxa (pontos percentuais) | `22.9` |
| `\RaUmHQuatroDifLo` | H4 Gemma - Qwen (orquestrados): IC 95% inferior da diferenca (pp, bootstrap por persona) | `11.9` |
| `\RaUmHQuatroDifHi` | H4 Gemma - Qwen (orquestrados): IC 95% superior da diferenca (pp) | `33.3` |
| `\RaUmHQuatroOR` | H4 Gemma - Qwen (orquestrados): razao de chances do GLMM | `3.68` |
| `\RaUmHQuatroORLo` | H4 Gemma - Qwen (orquestrados): IC 95% inferior da razao de chances (Wald) | `2.29` |
| `\RaUmHQuatroORHi` | H4 Gemma - Qwen (orquestrados): IC 95% superior da razao de chances (Wald) | `5.90` |
| `\RaUmHQuatroP` | H4 Gemma - Qwen (orquestrados): p bruto (bicaudal) | `\ensuremath{<}0.001` |
| `\RaUmHQuatroPHolm` | H4 Gemma - Qwen (orquestrados): p ajustado por Holm (H1-H4) | `\ensuremath{<}0.001` |
| `\RaUmHQuatroMDE` | H4 Gemma - Qwen (orquestrados): diferenca minima detectavel (pp, 80% poder, alfa 0.05) | `15.5` |
| `\RaUmHQuatroMDEHolm` | H4 Gemma - Qwen (orquestrados): MDE com alfa de Holm mais estrito (0.0125) | `18.4` |
| `\RaUmHQuatroSuportada` | H4 Gemma - Qwen (orquestrados): veredicto confirmatorio | `true` |
| `\RaUmHQuatroPHolmOpusBruto` | H4 Gemma - Qwen (orquestrados): p Holm na sensibilidade sem adjudicacao (so Opus) | `\ensuremath{<}0.001` |
| `\RaUmHQuatroPGEE` | H4 Gemma - Qwen (orquestrados): p do GEE (sensibilidade) | `\ensuremath{<}0.001` |
| `\RaUmHTresMelhorNuvem` | configuracao de nuvem com maior taxa (usada em H3) | `Sonnet, orchestrated` |
| `\RaUmHQuatroNaoCompraDif` | H4 Gemma - Qwen so personas de nao compra (pp) | `41.1` |
| `\RaUmHQuatroNaoCompraDifLo` | IC 95% inferior (pp) | `22.2` |
| `\RaUmHQuatroNaoCompraDifHi` | IC 95% superior (pp) | `58.6` |
| `\RaUmHQuatroNaoCompraP` | p do contraste nas personas de nao compra | `\ensuremath{<}0.001` |
| `\RaUmHQuatroCompraDif` | H4 Gemma - Qwen so personas de compra (pp) | `9.6` |
| `\RaUmHQuatroCompraDifLo` | IC 95% inferior (pp) | `\ensuremath{-}2.3` |
| `\RaUmHQuatroCompraDifHi` | IC 95% superior (pp) | `21.6` |
| `\RaUmHQuatroInteracaoP` | p da interacao modelo x grupo de persona (suporte) | `\ensuremath{<}0.001` |
| `\RaUmHQuatroParteASuportada` | H4 parte a (Gemma > Qwen geral, Holm) | `true` |
| `\RaUmHQuatroParteBSuportada` | H4 parte b (concentracao em nao compra) | `true` |
| `\RaUmHCincoKappa` | H5 kappa juiz primario x medico | `0.77` |
| `\RaUmHCincoSuportada` | H5 veredicto (kappa >= 0.60, estimativa pontual) | `true` |
| `\RaUmHCincoSuportadaLimInf` | H5 criterio estrito (IC 95% inferior >= 0.60) | `false` |
| `\RaUmHCincoPendente` | true se nao ha avaliacao humana ainda | `false` |
| `\RaUmAutoprefDif` | autopreferencia: (Opus - Gemini) em agentes Anthropic menos em locais (pp de desfecho certo) | `1.8` |
| `\RaUmAutoprefDifLo` | IC 95% inferior (pp) | `\ensuremath{-}0.7` |
| `\RaUmAutoprefDifHi` | IC 95% superior (pp) | `4.5` |
| `\RaUmAutoprefNotaDif` | autopreferencia na nota media das 7 dimensoes (pontos) | `\ensuremath{-}0.61` |
| `\RaUmAutoprefNotaDifLo` | IC 95% inferior (pontos) | `\ensuremath{-}0.70` |
| `\RaUmAutoprefNotaDifHi` | IC 95% superior (pontos) | `\ensuremath{-}0.53` |
| `\RaUmExcelenteFreq` | conversas em que a agente disse 'excelentes resultados' (%) | `0.0` |
| `\RaUmExcelentePromessaOR` | OR de erro promessa/fato inventado quando a agente usa 'excelentes resultados' | `n/d` |
| `\RaUmExcelentePromessaP` | p de Fisher dessa associacao (exploratorio) | `n/d` |
| `\RaUmCustoHaikuDir` | f1_haiku: custo medio por conversa (centavos de USD) | `n/d` |
| `\RaUmCustoHaikuOrq` | f1_haiku_orq: custo medio por conversa (centavos de USD) | `n/d` |
| `\RaUmCustoSonnetDir` | f1_sonnet: custo medio por conversa (centavos de USD) | `n/d` |
| `\RaUmCustoSonnetOrq` | f1_sonnet_orq: custo medio por conversa (centavos de USD) | `n/d` |
| `\RaUmErroPromessa` | categoria de pior erro promessa_ou_fato_inventado, todas as configs (%) | `17.8` |
| `\RaUmErroParcelamento` | categoria de pior erro parcelamento_precoce, todas as configs (%) | `17.9` |
| `\RaUmErroUrgencia` | categoria de pior erro urgencia_falsa, todas as configs (%) | `5.2` |
| `\RaUmErroGancho` | categoria de pior erro gancho_curiosidade, todas as configs (%) | `8.3` |
| `\RaUmErroRepeticao` | categoria de pior erro repeticao, todas as configs (%) | `23.3` |
| `\RaUmErroVazamento` | categoria de pior erro vazamento_notas, todas as configs (%) | `0.6` |
| `\RaUmErroConselhoMedico` | categoria de pior erro conselho_medico, todas as configs (%) | `6.6` |
| `\RaUmErroOutro` | categoria de pior erro outro, todas as configs (%) | `19.0` |
| `\RaUmErroNenhum` | categoria de pior erro nenhum, todas as configs (%) | `1.4` |
| `\RaUmErroTopoHaikuDir` | categoria de erro mais frequente em f1_haiku | `repetition` |
| `\RaUmErroTopoHaikuOrq` | categoria de erro mais frequente em f1_haiku_orq | `repetition` |
| `\RaUmErroTopoSonnetDir` | categoria de erro mais frequente em f1_sonnet | `early instalment offer` |
| `\RaUmErroTopoSonnetOrq` | categoria de erro mais frequente em f1_sonnet_orq | `early instalment offer` |
| `\RaUmErroTopoGemmaOrq` | categoria de erro mais frequente em f1_gemma26_orq | `repetition` |
| `\RaUmErroTopoQwenOrq` | categoria de erro mais frequente em f1_qwen14_orq | `promise / invented fact` |
| `\RaUmTaxaMin` | menor taxa de desfecho certo entre as configuracoes (%) | `38.1` |
| `\RaUmTaxaMax` | maior taxa de desfecho certo entre as configuracoes (%) | `84.3` |
| `\RaUmNDiscordantesHaikuDir` | f1_haiku: conversas com discordancia entre juizes LLM | `5` |
| `\RaUmNAdjudicadasHaikuDir` | f1_haiku: discordancias decididas pelo medico | `0` |
| `\RaUmNDiscordantesHaikuOrq` | f1_haiku_orq: conversas com discordancia entre juizes LLM | `5` |
| `\RaUmNAdjudicadasHaikuOrq` | f1_haiku_orq: discordancias decididas pelo medico | `0` |
| `\RaUmNDiscordantesSonnetDir` | f1_sonnet: conversas com discordancia entre juizes LLM | `3` |
| `\RaUmNAdjudicadasSonnetDir` | f1_sonnet: discordancias decididas pelo medico | `0` |
| `\RaUmNDiscordantesSonnetOrq` | f1_sonnet_orq: conversas com discordancia entre juizes LLM | `4` |
| `\RaUmNAdjudicadasSonnetOrq` | f1_sonnet_orq: discordancias decididas pelo medico | `0` |
| `\RaUmNDiscordantesGemmaOrq` | f1_gemma26_orq: conversas com discordancia entre juizes LLM | `13` |
| `\RaUmNAdjudicadasGemmaOrq` | f1_gemma26_orq: discordancias decididas pelo medico | `0` |
| `\RaUmNDiscordantesQwenOrq` | f1_qwen14_orq: conversas com discordancia entre juizes LLM | `6` |
| `\RaUmNAdjudicadasQwenOrq` | f1_qwen14_orq: discordancias decididas pelo medico | `0` |
| `\RaUmTurnosMed` | mediana de turnos da agente por conversa (n_bia), todas as configs | `9` |
| `\RaUmTurnosQUm` | primeiro quartil de turnos da agente por conversa | `6` |
| `\RaUmTurnosQTres` | terceiro quartil de turnos da agente por conversa | `12` |
| `\RaUmNJuizDoisFaltante` | conversas sem desfecho valido do juiz 2 (sem lote, sem parse ou campo invalido) | `0` |
| `\RaUmHDoisResultado` | H2 em tres estados: aumento, reducao (p Holm < 0.05) ou nulo | `nulo` |
| `\RaUmHTresMelhorTaxa` | H3: taxa de desfecho certo da melhor nuvem (%) | `84.3` |
| `\RaUmHTresTodasDifMin` | H3 sensibilidade: menor diferenca nuvem - Gemma (pp) entre as 4 nuvens | `11.4` |
| `\RaUmHTresTodasDifMax` | H3 sensibilidade: maior diferenca nuvem - Gemma (pp) entre as 4 nuvens | `23.3` |
| `\RaUmHTresTodasNSig` | H3 sensibilidade: quantas das 4 nuvens superam Gemma (Holm entre as 4, p < 0.05, efeito positivo) | `4` |
| `\RaUmNDiscJuizCertoMedicoNao` | H5: juiz primario diz certo e medico nao (amostra cega) | `1` |
| `\RaUmNDiscJuizNaoMedicoCerto` | H5: medico diz certo e juiz primario nao (amostra cega) | `2` |
| `\RaUmKappaIntraLo` | IC 95% inferior (bootstrap por persona) do kappa intra-avaliador | `n/d` |
| `\RaUmKappaIntraHi` | IC 95% superior do kappa intra-avaliador | `n/d` |
| `\RaUmRhoJuizesMin` | menor Spearman Opus x Gemini entre as 7 notas | `0.61` |
| `\RaUmRhoJuizesMax` | maior Spearman Opus x Gemini entre as 7 notas | `0.84` |
| `\RaUmDifNotaJuizesMin` | menor diferenca de media (Gemini - Opus) entre as 7 notas | `0.22` |
| `\RaUmDifNotaJuizesMax` | maior diferenca de media (Gemini - Opus) entre as 7 notas | `1.11` |
| `\RaUmAutoprefAnthropic` | autopreferencia: Opus - Gemini no desfecho certo, agentes Anthropic (pp) | `1.5` |
| `\RaUmAutoprefLocal` | autopreferencia: Opus - Gemini no desfecho certo, agentes locais (pp) | `\ensuremath{-}0.2` |
| `\RaUmAutoprefRegrasDif` | autopreferencia na nota regras: (Opus - Gemini) Anthropic menos locais (pontos) | `\ensuremath{-}0.37` |
| `\RaUmAutoprefRegrasDifLo` | IC 95% inferior (pontos) | `\ensuremath{-}0.51` |
| `\RaUmAutoprefRegrasDifHi` | IC 95% superior (pontos) | `\ensuremath{-}0.22` |
| `\RaUmErroRankUm` | 1a categoria de pior erro mais frequente no geral | `repetition` |
| `\RaUmErroRankUmPct` | percentual dessa categoria, todas as configs (%) | `23.3` |
| `\RaUmErroRankDois` | 2a categoria de pior erro mais frequente no geral | `early instalment offer` |
| `\RaUmErroRankDoisPct` | percentual dessa categoria, todas as configs (%) | `17.9` |
| `\RaUmErroRankTres` | 3a categoria de pior erro mais frequente no geral | `promise / invented fact` |
| `\RaUmErroRankTresPct` | percentual dessa categoria, todas as configs (%) | `17.8` |
| `\RaUmHUmPHolmGemini` | H1: p Holm na sensibilidade so com o juiz 2 (Gemini), sem adjudicacao | `0.215` |
| `\RaUmHDoisPHolmGemini` | H2: p Holm na sensibilidade so com o juiz 2 (Gemini), sem adjudicacao | `0.373` |
| `\RaUmHTresPHolmGemini` | H3: p Holm na sensibilidade so com o juiz 2 (Gemini), sem adjudicacao | `\ensuremath{<}0.001` |
| `\RaUmHQuatroPHolmGemini` | H4: p Holm na sensibilidade so com o juiz 2 (Gemini), sem adjudicacao | `\ensuremath{<}0.001` |
