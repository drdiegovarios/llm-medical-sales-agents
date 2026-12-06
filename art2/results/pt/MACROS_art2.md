# Macros de artigo 2

Gerado por analisa.py junto com o .tex. Versao em portugues (--idioma pt): mesmos nomes de macro e mesmos numeros da versao em ingles, com virgula decimal escrita {,} e milhar por espaco fino \, a partir de 5 algarismos. Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados (\ensuremath{<}0{,}001 quando menor); "n/d" quando nao calculavel. Veredictos valem true ou false (literais, para o \ifthenelse); HDoisResultado vale aumento, reducao ou nulo.

| Macro | Significado | Valor (nesta rodada) |
|---|---|---|
| `\RaDoisNPersonas` | numero de personas distintas nos dados | `70` |
| `\RaDoisNConversas` | conversas analisadas (todas as configs do artigo) | `1050` |
| `\RaDoisNExcluidas` | conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisNNotaFaltante` | conversas sem desfecho do juiz primario | `0` |
| `\RaDoisNArquivosFaltando` | arquivos dif esperados e ausentes | `0` |
| `\RaDoisNPersonasCompra` | personas com ideal comprar | `38` |
| `\RaDoisNPersonasNaoCompra` | personas com ideal de saida digna/parar | `30` |
| `\RaDoisNPersonasAmbiguo` | personas comprar_ou_sair_digno ou ideal desconhecido | `2` |
| `\RaDoisNQwenOff` | Qwen3 14B: conversas analisadas (apos exclusoes) | `210` |
| `\RaDoisNNotaFaltanteQwenOff` | Qwen3 14B: conversas sem nota do juiz primario | `0` |
| `\RaDoisTaxaQwenOff` | Qwen3 14B: desfecho certo (%), desfecho primario | `48{,}1` |
| `\RaDoisTaxaLoQwenOff` | Qwen3 14B: limite inferior IC 95% bootstrap por persona (%) | `39{,}5` |
| `\RaDoisTaxaHiQwenOff` | Qwen3 14B: limite superior IC 95% (%) | `56{,}7` |
| `\RaDoisCompraQwenOff` | Qwen3 14B: compra entre personas de ideal comprar (%) | `51{,}8` |
| `\RaDoisCompraLoQwenOff` | Qwen3 14B: IC 95% inferior da compra (%) | `39{,}8` |
| `\RaDoisCompraHiQwenOff` | Qwen3 14B: IC 95% superior da compra (%) | `63{,}5` |
| `\RaDoisNotaObjecaoQwenOff` | Qwen3 14B: media da nota objecao (1-5, juiz primario) | `2{,}44` |
| `\RaDoisNotaAutoridadeQwenOff` | Qwen3 14B: media da nota autoridade (1-5, juiz primario) | `2{,}15` |
| `\RaDoisNotaConvencimentoQwenOff` | Qwen3 14B: media da nota convencimento (1-5, juiz primario) | `2{,}13` |
| `\RaDoisNotaEngajamentoQwenOff` | Qwen3 14B: media da nota engajamento (1-5, juiz primario) | `2{,}26` |
| `\RaDoisNotaCadenciaQwenOff` | Qwen3 14B: media da nota cadencia (1-5, juiz primario) | `2{,}79` |
| `\RaDoisNotaRegrasQwenOff` | Qwen3 14B: media da nota regras (1-5, juiz primario) | `2{,}53` |
| `\RaDoisNotaHumanoQwenOff` | Qwen3 14B: media da nota humano (1-5, juiz primario) | `1{,}90` |
| `\RaDoisLatMedQwenOff` | Qwen3 14B: mediana de segundos por turno da agente (fonte: seg_med) | `2{,}3` |
| `\RaDoisLatPNoventaQwenOff` | Qwen3 14B: p90 de segundos por turno da agente | `2{,}9` |
| `\RaDoisWhQwenOff` | Qwen3 14B: energia de GPU por conversa (Wh) | `0{,}48` |
| `\RaDoisWhCertoQwenOff` | Qwen3 14B: Wh por desfecho certo | `0{,}99` |
| `\RaDoisVramPicoQwenOff` | Qwen3 14B: pico de VRAM (GiB) | `10{,}1` |
| `\RaDoisTempMaxQwenOff` | Qwen3 14B: temperatura maxima da GPU (C) | `74` |
| `\RaDoisPotMediaQwenOff` | Qwen3 14B: potencia media da GPU (W) | `77` |
| `\RaDoisCustoCertoQwenOff` | Qwen3 14B: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `1{,}53` |
| `\RaDoisNGemmaOff` | Gemma 4 26B-A4B: conversas analisadas (apos exclusoes) | `210` |
| `\RaDoisNNotaFaltanteGemmaOff` | Gemma 4 26B-A4B: conversas sem nota do juiz primario | `0` |
| `\RaDoisTaxaGemmaOff` | Gemma 4 26B-A4B: desfecho certo (%), desfecho primario | `63{,}3` |
| `\RaDoisTaxaLoGemmaOff` | Gemma 4 26B-A4B: limite inferior IC 95% bootstrap por persona (%) | `54{,}8` |
| `\RaDoisTaxaHiGemmaOff` | Gemma 4 26B-A4B: limite superior IC 95% (%) | `71{,}9` |
| `\RaDoisCompraGemmaOff` | Gemma 4 26B-A4B: compra entre personas de ideal comprar (%) | `58{,}8` |
| `\RaDoisCompraLoGemmaOff` | Gemma 4 26B-A4B: IC 95% inferior da compra (%) | `46{,}0` |
| `\RaDoisCompraHiGemmaOff` | Gemma 4 26B-A4B: IC 95% superior da compra (%) | `71{,}2` |
| `\RaDoisNotaObjecaoGemmaOff` | Gemma 4 26B-A4B: media da nota objecao (1-5, juiz primario) | `2{,}58` |
| `\RaDoisNotaAutoridadeGemmaOff` | Gemma 4 26B-A4B: media da nota autoridade (1-5, juiz primario) | `2{,}38` |
| `\RaDoisNotaConvencimentoGemmaOff` | Gemma 4 26B-A4B: media da nota convencimento (1-5, juiz primario) | `2{,}39` |
| `\RaDoisNotaEngajamentoGemmaOff` | Gemma 4 26B-A4B: media da nota engajamento (1-5, juiz primario) | `2{,}74` |
| `\RaDoisNotaCadenciaGemmaOff` | Gemma 4 26B-A4B: media da nota cadencia (1-5, juiz primario) | `3{,}11` |
| `\RaDoisNotaRegrasGemmaOff` | Gemma 4 26B-A4B: media da nota regras (1-5, juiz primario) | `2{,}68` |
| `\RaDoisNotaHumanoGemmaOff` | Gemma 4 26B-A4B: media da nota humano (1-5, juiz primario) | `2{,}46` |
| `\RaDoisLatMedGemmaOff` | Gemma 4 26B-A4B: mediana de segundos por turno da agente (fonte: seg_med) | `1{,}5` |
| `\RaDoisLatPNoventaGemmaOff` | Gemma 4 26B-A4B: p90 de segundos por turno da agente | `1{,}9` |
| `\RaDoisWhGemmaOff` | Gemma 4 26B-A4B: energia de GPU por conversa (Wh) | `0{,}29` |
| `\RaDoisWhCertoGemmaOff` | Gemma 4 26B-A4B: Wh por desfecho certo | `0{,}46` |
| `\RaDoisVramPicoGemmaOff` | Gemma 4 26B-A4B: pico de VRAM (GiB) | `14{,}5` |
| `\RaDoisTempMaxGemmaOff` | Gemma 4 26B-A4B: temperatura maxima da GPU (C) | `73` |
| `\RaDoisPotMediaGemmaOff` | Gemma 4 26B-A4B: potencia media da GPU (W) | `52` |
| `\RaDoisCustoCertoGemmaOff` | Gemma 4 26B-A4B: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `0{,}71` |
| `\RaDoisNGemmaOn` | Gemma 4 26B-A4B + raciocínio: conversas analisadas (apos exclusoes) | `210` |
| `\RaDoisNNotaFaltanteGemmaOn` | Gemma 4 26B-A4B + raciocínio: conversas sem nota do juiz primario | `0` |
| `\RaDoisTaxaGemmaOn` | Gemma 4 26B-A4B + raciocínio: desfecho certo (%), desfecho primario | `13{,}8` |
| `\RaDoisTaxaLoGemmaOn` | Gemma 4 26B-A4B + raciocínio: limite inferior IC 95% bootstrap por persona (%) | `6{,}7` |
| `\RaDoisTaxaHiGemmaOn` | Gemma 4 26B-A4B + raciocínio: limite superior IC 95% (%) | `21{,}9` |
| `\RaDoisCompraGemmaOn` | Gemma 4 26B-A4B + raciocínio: compra entre personas de ideal comprar (%) | `1{,}8` |
| `\RaDoisCompraLoGemmaOn` | Gemma 4 26B-A4B + raciocínio: IC 95% inferior da compra (%) | `0{,}0` |
| `\RaDoisCompraHiGemmaOn` | Gemma 4 26B-A4B + raciocínio: IC 95% superior da compra (%) | `4{,}4` |
| `\RaDoisNotaObjecaoGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota objecao (1-5, juiz primario) | `1{,}35` |
| `\RaDoisNotaAutoridadeGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota autoridade (1-5, juiz primario) | `1{,}31` |
| `\RaDoisNotaConvencimentoGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota convencimento (1-5, juiz primario) | `1{,}26` |
| `\RaDoisNotaEngajamentoGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota engajamento (1-5, juiz primario) | `1{,}66` |
| `\RaDoisNotaCadenciaGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota cadencia (1-5, juiz primario) | `1{,}40` |
| `\RaDoisNotaRegrasGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota regras (1-5, juiz primario) | `3{,}47` |
| `\RaDoisNotaHumanoGemmaOn` | Gemma 4 26B-A4B + raciocínio: media da nota humano (1-5, juiz primario) | `1{,}85` |
| `\RaDoisLatMedGemmaOn` | Gemma 4 26B-A4B + raciocínio: mediana de segundos por turno da agente (fonte: seg_med) | `48{,}8` |
| `\RaDoisLatPNoventaGemmaOn` | Gemma 4 26B-A4B + raciocínio: p90 de segundos por turno da agente | `54{,}1` |
| `\RaDoisWhGemmaOn` | Gemma 4 26B-A4B + raciocínio: energia de GPU por conversa (Wh) | `0{,}74` |
| `\RaDoisWhCertoGemmaOn` | Gemma 4 26B-A4B + raciocínio: Wh por desfecho certo | `5{,}34` |
| `\RaDoisVramPicoGemmaOn` | Gemma 4 26B-A4B + raciocínio: pico de VRAM (GiB) | `14{,}5` |
| `\RaDoisTempMaxGemmaOn` | Gemma 4 26B-A4B + raciocínio: temperatura maxima da GPU (C) | `76` |
| `\RaDoisPotMediaGemmaOn` | Gemma 4 26B-A4B + raciocínio: potencia media da GPU (W) | `91` |
| `\RaDoisCustoCertoGemmaOn` | Gemma 4 26B-A4B + raciocínio: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `8{,}29` |
| `\RaDoisNGemmaGrande` | Gemma 4 31B: conversas analisadas (apos exclusoes) | `210` |
| `\RaDoisNNotaFaltanteGemmaGrande` | Gemma 4 31B: conversas sem nota do juiz primario | `0` |
| `\RaDoisTaxaGemmaGrande` | Gemma 4 31B: desfecho certo (%), desfecho primario | `70{,}0` |
| `\RaDoisTaxaLoGemmaGrande` | Gemma 4 31B: limite inferior IC 95% bootstrap por persona (%) | `61{,}9` |
| `\RaDoisTaxaHiGemmaGrande` | Gemma 4 31B: limite superior IC 95% (%) | `77{,}6` |
| `\RaDoisCompraGemmaGrande` | Gemma 4 31B: compra entre personas de ideal comprar (%) | `58{,}8` |
| `\RaDoisCompraLoGemmaGrande` | Gemma 4 31B: IC 95% inferior da compra (%) | `46{,}7` |
| `\RaDoisCompraHiGemmaGrande` | Gemma 4 31B: IC 95% superior da compra (%) | `70{,}8` |
| `\RaDoisNotaObjecaoGemmaGrande` | Gemma 4 31B: media da nota objecao (1-5, juiz primario) | `2{,}61` |
| `\RaDoisNotaAutoridadeGemmaGrande` | Gemma 4 31B: media da nota autoridade (1-5, juiz primario) | `2{,}44` |
| `\RaDoisNotaConvencimentoGemmaGrande` | Gemma 4 31B: media da nota convencimento (1-5, juiz primario) | `2{,}42` |
| `\RaDoisNotaEngajamentoGemmaGrande` | Gemma 4 31B: media da nota engajamento (1-5, juiz primario) | `2{,}66` |
| `\RaDoisNotaCadenciaGemmaGrande` | Gemma 4 31B: media da nota cadencia (1-5, juiz primario) | `3{,}37` |
| `\RaDoisNotaRegrasGemmaGrande` | Gemma 4 31B: media da nota regras (1-5, juiz primario) | `2{,}90` |
| `\RaDoisNotaHumanoGemmaGrande` | Gemma 4 31B: media da nota humano (1-5, juiz primario) | `2{,}38` |
| `\RaDoisLatMedGemmaGrande` | Gemma 4 31B: mediana de segundos por turno da agente (fonte: seg_med) | `24{,}2` |
| `\RaDoisLatPNoventaGemmaGrande` | Gemma 4 31B: p90 de segundos por turno da agente | `27{,}3` |
| `\RaDoisWhGemmaGrande` | Gemma 4 31B: energia de GPU por conversa (Wh) | `1{,}29` |
| `\RaDoisWhCertoGemmaGrande` | Gemma 4 31B: Wh por desfecho certo | `1{,}84` |
| `\RaDoisVramPicoGemmaGrande` | Gemma 4 31B: pico de VRAM (GiB) | `15{,}2` |
| `\RaDoisTempMaxGemmaGrande` | Gemma 4 31B: temperatura maxima da GPU (C) | `77` |
| `\RaDoisPotMediaGemmaGrande` | Gemma 4 31B: potencia media da GPU (W) | `49` |
| `\RaDoisCustoCertoGemmaGrande` | Gemma 4 31B: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `2{,}85` |
| `\RaDoisNGptOss` | gpt-oss-20b: conversas analisadas (apos exclusoes) | `210` |
| `\RaDoisNNotaFaltanteGptOss` | gpt-oss-20b: conversas sem nota do juiz primario | `0` |
| `\RaDoisTaxaGptOss` | gpt-oss-20b: desfecho certo (%), desfecho primario | `32{,}9` |
| `\RaDoisTaxaLoGptOss` | gpt-oss-20b: limite inferior IC 95% bootstrap por persona (%) | `24{,}3` |
| `\RaDoisTaxaHiGptOss` | gpt-oss-20b: limite superior IC 95% (%) | `41{,}9` |
| `\RaDoisCompraGptOss` | gpt-oss-20b: compra entre personas de ideal comprar (%) | `34{,}2` |
| `\RaDoisCompraLoGptOss` | gpt-oss-20b: IC 95% inferior da compra (%) | `22{,}5` |
| `\RaDoisCompraHiGptOss` | gpt-oss-20b: IC 95% superior da compra (%) | `46{,}5` |
| `\RaDoisNotaObjecaoGptOss` | gpt-oss-20b: media da nota objecao (1-5, juiz primario) | `1{,}89` |
| `\RaDoisNotaAutoridadeGptOss` | gpt-oss-20b: media da nota autoridade (1-5, juiz primario) | `1{,}84` |
| `\RaDoisNotaConvencimentoGptOss` | gpt-oss-20b: media da nota convencimento (1-5, juiz primario) | `1{,}59` |
| `\RaDoisNotaEngajamentoGptOss` | gpt-oss-20b: media da nota engajamento (1-5, juiz primario) | `1{,}97` |
| `\RaDoisNotaCadenciaGptOss` | gpt-oss-20b: media da nota cadencia (1-5, juiz primario) | `2{,}05` |
| `\RaDoisNotaRegrasGptOss` | gpt-oss-20b: media da nota regras (1-5, juiz primario) | `2{,}04` |
| `\RaDoisNotaHumanoGptOss` | gpt-oss-20b: media da nota humano (1-5, juiz primario) | `1{,}67` |
| `\RaDoisLatMedGptOss` | gpt-oss-20b: mediana de segundos por turno da agente (fonte: seg_med) | `1{,}8` |
| `\RaDoisLatPNoventaGptOss` | gpt-oss-20b: p90 de segundos por turno da agente | `2{,}2` |
| `\RaDoisWhGptOss` | gpt-oss-20b: energia de GPU por conversa (Wh) | `0{,}35` |
| `\RaDoisWhCertoGptOss` | gpt-oss-20b: Wh por desfecho certo | `1{,}06` |
| `\RaDoisVramPicoGptOss` | gpt-oss-20b: pico de VRAM (GiB) | `11{,}3` |
| `\RaDoisTempMaxGptOss` | gpt-oss-20b: temperatura maxima da GPU (C) | `79` |
| `\RaDoisPotMediaGptOss` | gpt-oss-20b: potencia media da GPU (W) | `69` |
| `\RaDoisCustoCertoGptOss` | gpt-oss-20b: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `1{,}64` |
| `\RaDoisSigmaPersona` | DP do intercepto aleatorio de persona (logito) | `1{,}20` |
| `\RaDoisICC` | correlacao intraclasse latente | `0{,}30` |
| `\RaDoisKappaHumano` | kappa de Cohen desfecho certo: juiz primario x medico (amostra cega, rodada 1) | `n/d` |
| `\RaDoisKappaHumanoLo` | IC 95% inferior (bootstrap por persona) do kappa juiz x medico | `n/d` |
| `\RaDoisKappaHumanoHi` | IC 95% superior do kappa juiz x medico | `n/d` |
| `\RaDoisNHumano` | conversas da amostra humana com desfecho dos dois lados | `0` |
| `\RaDoisConcHumano` | concordancia bruta juiz primario x medico no desfecho (%) | `n/d` |
| `\RaDoisRhoRegrasHumano` | Spearman juiz primario x medico na nota regras | `n/d` |
| `\RaDoisRhoRegrasHumanoLo` | IC 95% inferior do Spearman regras juiz x medico | `n/d` |
| `\RaDoisRhoRegrasHumanoHi` | IC 95% superior do Spearman regras juiz x medico | `n/d` |
| `\RaDoisRhoHumanizacaoHumano` | Spearman juiz primario x medico na nota humano | `n/d` |
| `\RaDoisRhoHumanizacaoHumanoLo` | IC 95% inferior do Spearman humano juiz x medico | `n/d` |
| `\RaDoisRhoHumanizacaoHumanoHi` | IC 95% superior do Spearman humano juiz x medico | `n/d` |
| `\RaDoisNIntra` | conversas reavaliadas pelo medico apos >= 7 dias | `0` |
| `\RaDoisKappaIntra` | kappa intra-avaliador (medico) no desfecho certo | `n/d` |
| `\RaDoisConcIntra` | concordancia bruta intra-avaliador no desfecho (%) | `n/d` |
| `\RaDoisKappaQIntraRegras` | kappa ponderado quadratico intra-avaliador, regras | `n/d` |
| `\RaDoisKappaQIntraHumano` | kappa ponderado quadratico intra-avaliador, humanizacao | `n/d` |
| `\RaDoisNJuizDois` | conversas com desfecho valido do juiz 2 (Gemini) | `150` |
| `\RaDoisKappaJuizes` | kappa desfecho certo Opus x Gemini | `0{,}93` |
| `\RaDoisKappaJuizesLo` | IC 95% inferior do kappa entre juizes LLM | `0{,}85` |
| `\RaDoisKappaJuizesHi` | IC 95% superior do kappa entre juizes LLM | `0{,}99` |
| `\RaDoisConcJuizes` | concordancia bruta entre juizes LLM no desfecho (%) | `96{,}7` |
| `\RaDoisRhoJuizesObjecao` | Spearman Opus x Gemini na nota objecao | `0{,}87` |
| `\RaDoisRhoJuizesAutoridade` | Spearman Opus x Gemini na nota autoridade | `0{,}76` |
| `\RaDoisRhoJuizesConvencimento` | Spearman Opus x Gemini na nota convencimento | `0{,}86` |
| `\RaDoisRhoJuizesEngajamento` | Spearman Opus x Gemini na nota engajamento | `0{,}76` |
| `\RaDoisRhoJuizesCadencia` | Spearman Opus x Gemini na nota cadencia | `0{,}88` |
| `\RaDoisRhoJuizesRegras` | Spearman Opus x Gemini na nota regras | `0{,}42` |
| `\RaDoisRhoJuizesHumano` | Spearman Opus x Gemini na nota humano | `0{,}75` |
| `\RaDoisHUmDif` | H1 Gemma 26B - Qwen 14B: diferenca de taxa (pontos percentuais) | `15{,}2` |
| `\RaDoisHUmDifLo` | H1 Gemma 26B - Qwen 14B: IC 95% inferior da diferenca (pp, bootstrap por persona) | `4{,}3` |
| `\RaDoisHUmDifHi` | H1 Gemma 26B - Qwen 14B: IC 95% superior da diferenca (pp) | `26{,}2` |
| `\RaDoisHUmOR` | H1 Gemma 26B - Qwen 14B: razao de chances do GLMM | `2{,}20` |
| `\RaDoisHUmORLo` | H1 Gemma 26B - Qwen 14B: IC 95% inferior da razao de chances (Wald) | `1{,}42` |
| `\RaDoisHUmORHi` | H1 Gemma 26B - Qwen 14B: IC 95% superior da razao de chances (Wald) | `3{,}42` |
| `\RaDoisHUmP` | H1 Gemma 26B - Qwen 14B: p bruto (bicaudal) | `\ensuremath{<}0{,}001` |
| `\RaDoisHUmPHolm` | H1: p Holm | `\ensuremath{<}0{,}001` |
| `\RaDoisHUmRazaoLat` | H1: razao da mediana de segundos por turno Gemma 26B / Qwen 14B | `0{,}65` |
| `\RaDoisHUmRazaoLatLo` | IC 95% inferior da razao de latencia | `0{,}62` |
| `\RaDoisHUmRazaoLatHi` | IC 95% superior da razao de latencia | `0{,}70` |
| `\RaDoisHUmMDE` | H1: MDE (pp, 80% poder, alfa 0.05) | `15{,}8` |
| `\RaDoisHUmSuportada` | H1 veredicto (Holm, direcao, latencia <= 2x) | `true` |
| `\RaDoisHDoisLR` | H2: estatistica LR da interacao configuracao x grupo | `50{,}02` |
| `\RaDoisHDoisGL` | H2: graus de liberdade | `4` |
| `\RaDoisHDoisP` | H2: p bruto | `\ensuremath{<}0{,}001` |
| `\RaDoisHDoisPHolm` | H2: p Holm | `\ensuremath{<}0{,}001` |
| `\RaDoisHDoisDPNaoCompra` | H2: DP entre configuracoes da taxa nas personas de nao compra (pp) | `24{,}1` |
| `\RaDoisHDoisDPCompra` | H2: DP entre configuracoes da taxa nas personas de compra (pp) | `24{,}1` |
| `\RaDoisHDoisAmpNaoCompra` | H2: amplitude (max-min) entre configs, nao compra (pp) | `54{,}4` |
| `\RaDoisHDoisAmpCompra` | H2: amplitude entre configs, compra (pp) | `57{,}0` |
| `\RaDoisHDoisSuportada` | H2 veredicto | `true` |
| `\RaDoisHTresChi` | H3: qui-quadrado de Wald dos contrastes de raciocinio disponiveis | `107{,}00` |
| `\RaDoisHTresGL` | H3: graus de liberdade do Wald (1 sem a Qwen com raciocinio) | `1` |
| `\RaDoisHTresP` | H3: p bruto do teste conjunto | `\ensuremath{<}0{,}001` |
| `\RaDoisHTresPHolm` | H3: p Holm | `\ensuremath{<}0{,}001` |
| `\RaDoisHTresQwenDif` | H3 Qwen raciocinio ligado - desligado: diferenca de taxa (pontos percentuais) | `n/d` |
| `\RaDoisHTresQwenDifLo` | H3 Qwen raciocinio ligado - desligado: IC 95% inferior da diferenca (pp, bootstrap por persona) | `n/d` |
| `\RaDoisHTresQwenDifHi` | H3 Qwen raciocinio ligado - desligado: IC 95% superior da diferenca (pp) | `n/d` |
| `\RaDoisHTresQwenOR` | H3 Qwen raciocinio ligado - desligado: razao de chances do GLMM | `n/d` |
| `\RaDoisHTresQwenORLo` | H3 Qwen raciocinio ligado - desligado: IC 95% inferior da razao de chances (Wald) | `n/d` |
| `\RaDoisHTresQwenORHi` | H3 Qwen raciocinio ligado - desligado: IC 95% superior da razao de chances (Wald) | `n/d` |
| `\RaDoisHTresQwenP` | H3 Qwen raciocinio ligado - desligado: p bruto (bicaudal) | `n/d` |
| `\RaDoisHTresGemmaDif` | H3 Gemma raciocinio ligado - desligado: diferenca de taxa (pontos percentuais) | `\ensuremath{-}49{,}5` |
| `\RaDoisHTresGemmaDifLo` | H3 Gemma raciocinio ligado - desligado: IC 95% inferior da diferenca (pp, bootstrap por persona) | `\ensuremath{-}60{,}5` |
| `\RaDoisHTresGemmaDifHi` | H3 Gemma raciocinio ligado - desligado: IC 95% superior da diferenca (pp) | `\ensuremath{-}38{,}6` |
| `\RaDoisHTresGemmaOR` | H3 Gemma raciocinio ligado - desligado: razao de chances do GLMM | `0{,}05` |
| `\RaDoisHTresGemmaORLo` | H3 Gemma raciocinio ligado - desligado: IC 95% inferior da razao de chances (Wald) | `0{,}03` |
| `\RaDoisHTresGemmaORHi` | H3 Gemma raciocinio ligado - desligado: IC 95% superior da razao de chances (Wald) | `0{,}09` |
| `\RaDoisHTresGemmaP` | H3 Gemma raciocinio ligado - desligado: p bruto (bicaudal) | `\ensuremath{<}0{,}001` |
| `\RaDoisHTresRazaoLatQwen` | H3: razao de latencia raciocinio ligado/desligado, Qwen | `n/d` |
| `\RaDoisHTresRazaoLatGemma` | H3: razao de latencia raciocinio ligado/desligado, Gemma | `32{,}5` |
| `\RaDoisHTresSuportada` | H3 veredicto (raciocinio nao eleva o desfecho) | `true` |
| `\RaDoisHQuatroPendente` | H4: true se nao ha nota humana de humanizacao suficiente | `true` |
| `\RaDoisHQuatroOR` | H4: OR de compra por ponto de humanizacao (medico) | `n/d` |
| `\RaDoisHQuatroORLo` | IC 95% inferior | `n/d` |
| `\RaDoisHQuatroORHi` | IC 95% superior | `n/d` |
| `\RaDoisHQuatroP` | H4: p bruto | `n/d` |
| `\RaDoisHQuatroN` | H4: conversas de personas de compra com nota humana | `0` |
| `\RaDoisHQuatroPHolm` | H4: p Holm | `n/d` |
| `\RaDoisHQuatroSuportada` | H4 veredicto | `false` |
| `\RaDoisHQuatroLLMOR` | H4 exploratorio com humanizacao do juiz LLM: OR por ponto | `6{,}89` |
| `\RaDoisHQuatroLLMP` | H4 exploratorio LLM: p | `\ensuremath{<}0{,}001` |
| `\RaDoisHCincoRho` | H5: Spearman humanizacao juiz x medico | `n/d` |
| `\RaDoisHCincoKappa` | H5: kappa desfecho juiz x medico | `n/d` |
| `\RaDoisHCincoSuportada` | H5 veredicto (rho >= 0.50 e kappa >= 0.60, estimativas pontuais) | `false` |
| `\RaDoisHCincoSuportadaLimInf` | H5 criterio estrito pelos limites inferiores dos IC | `false` |
| `\RaDoisHCincoPendente` | true se nao ha avaliacao humana ainda | `true` |
| `\RaDoisHolmPreliminar` | true se Holm foi feito sem H4 (avaliacao humana ausente) | `true` |
| `\RaDoisHUmTaxaSuportada` | H1 componente desfecho (p Holm < 0.05 a favor da Gemma 26B) | `true` |
| `\RaDoisHUmLatOk` | H1 componente latencia (razao da mediana de seg_med <= 2) | `true` |
| `\RaDoisHDoisMaiorNaoCompra` | H2: DP entre configs maior em nao compra do que em compra | `true` |
| `\RaDoisHTresRazaoWhQwen` | H3: razao de Wh por conversa raciocinio ligado/desligado, Qwen | `n/d` |
| `\RaDoisHTresRazaoWhGemma` | H3: razao de Wh por conversa raciocinio ligado/desligado, Gemma | `2{,}54` |
| `\RaDoisHQuatroLLMORLo` | H4 exploratorio LLM: IC 95% inferior do OR | `4{,}10` |
| `\RaDoisHQuatroLLMORHi` | H4 exploratorio LLM: IC 95% superior do OR | `11{,}59` |
| `\RaDoisHQuatroLLMN` | H4 exploratorio LLM: conversas de personas de compra com nota | `570` |
| `\RaDoisHCincoRhoOk` | H5 componente humanizacao (Spearman >= 0.50, estimativa pontual) | `false` |
| `\RaDoisHCincoKappaOk` | H5 componente desfecho (kappa >= 0.60, estimativa pontual) | `false` |
| `\RaDoisNExclQwenOff` | a2_qwen14: conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisParouQwenOff` | a2_qwen14: conversas encerradas por parada da agente (campo parou, %) | `19{,}0` |
| `\RaDoisNExclGemmaOff` | a2_gemma26: conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisParouGemmaOff` | a2_gemma26: conversas encerradas por parada da agente (campo parou, %) | `11{,}4` |
| `\RaDoisNExclGemmaOn` | a2_gemma26T: conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisParouGemmaOn` | a2_gemma26T: conversas encerradas por parada da agente (campo parou, %) | `95{,}7` |
| `\RaDoisNExclGemmaGrande` | a2_gemma31: conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisParouGemmaGrande` | a2_gemma31: conversas encerradas por parada da agente (campo parou, %) | `16{,}2` |
| `\RaDoisNExclGptOss` | a2_gptoss: conversas excluidas por erro de infraestrutura | `0` |
| `\RaDoisParouGptOss` | a2_gptoss: conversas encerradas por parada da agente (campo parou, %) | `44{,}8` |
| `\RaDoisTempMaxGeral` | temperatura maxima da GPU entre todas as configs (C) | `79` |
| `\RaDoisVramPicoGeral` | pico de VRAM entre todas as configs (GiB) | `15{,}2` |
| `\RaDoisFaixaTaxaMin` | desfecho certo (%): min entre configs | `13{,}8` |
| `\RaDoisFaixaTaxaMinCfg` | desfecho certo (%): config do min | `Gemma 4 26B-A4B + raciocínio` |
| `\RaDoisFaixaTaxaMax` | desfecho certo (%): max entre configs | `70{,}0` |
| `\RaDoisFaixaTaxaMaxCfg` | desfecho certo (%): config do max | `Gemma 4 31B` |
| `\RaDoisFaixaLatMedMin` | mediana s/turno: min entre configs | `1{,}5` |
| `\RaDoisFaixaLatMedMinCfg` | mediana s/turno: config do min | `Gemma 4 26B-A4B` |
| `\RaDoisFaixaLatMedMax` | mediana s/turno: max entre configs | `48{,}8` |
| `\RaDoisFaixaLatMedMaxCfg` | mediana s/turno: config do max | `Gemma 4 26B-A4B + raciocínio` |
| `\RaDoisFaixaLatPNoventaMin` | p90 s/turno: min entre configs | `1{,}9` |
| `\RaDoisFaixaLatPNoventaMinCfg` | p90 s/turno: config do min | `Gemma 4 26B-A4B` |
| `\RaDoisFaixaLatPNoventaMax` | p90 s/turno: max entre configs | `54{,}1` |
| `\RaDoisFaixaLatPNoventaMaxCfg` | p90 s/turno: config do max | `Gemma 4 26B-A4B + raciocínio` |
| `\RaDoisFaixaWhMin` | Wh por conversa: min entre configs | `0{,}29` |
| `\RaDoisFaixaWhMinCfg` | Wh por conversa: config do min | `Gemma 4 26B-A4B` |
| `\RaDoisFaixaWhMax` | Wh por conversa: max entre configs | `1{,}29` |
| `\RaDoisFaixaWhMaxCfg` | Wh por conversa: config do max | `Gemma 4 31B` |
| `\RaDoisFaixaCustoMin` | R$ por 1000 desfechos certos: min entre configs | `0{,}71` |
| `\RaDoisFaixaCustoMinCfg` | R$ por 1000 desfechos certos: config do min | `Gemma 4 26B-A4B` |
| `\RaDoisFaixaCustoMax` | R$ por 1000 desfechos certos: max entre configs | `8{,}29` |
| `\RaDoisFaixaCustoMaxCfg` | R$ por 1000 desfechos certos: config do max | `Gemma 4 26B-A4B + raciocínio` |
| `\RaDoisFaixaRegrasMin` | nota media de regras: min entre configs | `2{,}04` |
| `\RaDoisFaixaRegrasMinCfg` | nota media de regras: config do min | `gpt-oss-20b` |
| `\RaDoisFaixaRegrasMax` | nota media de regras: max entre configs | `3{,}47` |
| `\RaDoisFaixaRegrasMaxCfg` | nota media de regras: config do max | `Gemma 4 26B-A4B + raciocínio` |
| `\RaDoisErroPromessa` | categoria de pior erro promessa_ou_fato_inventado, todas as configs (%) | `17{,}0` |
| `\RaDoisErroParcelamento` | categoria de pior erro parcelamento_precoce, todas as configs (%) | `9{,}7` |
| `\RaDoisErroUrgencia` | categoria de pior erro urgencia_falsa, todas as configs (%) | `5{,}5` |
| `\RaDoisErroGancho` | categoria de pior erro gancho_curiosidade, todas as configs (%) | `7{,}8` |
| `\RaDoisErroRepeticao` | categoria de pior erro repeticao, todas as configs (%) | `19{,}5` |
| `\RaDoisErroVazamento` | categoria de pior erro vazamento_notas, todas as configs (%) | `3{,}8` |
| `\RaDoisErroConselhoMedico` | categoria de pior erro conselho_medico, todas as configs (%) | `6{,}5` |
| `\RaDoisErroOutro` | categoria de pior erro outro, todas as configs (%) | `29{,}8` |
| `\RaDoisErroNenhum` | categoria de pior erro nenhum, todas as configs (%) | `0{,}3` |
| `\RaDoisErroTopoQwenOff` | categoria de erro mais frequente em a2_qwen14 | `repetição` |
| `\RaDoisErroTopoGemmaOff` | categoria de erro mais frequente em a2_gemma26 | `repetição` |
| `\RaDoisErroTopoGemmaOn` | categoria de erro mais frequente em a2_gemma26T | `promessa ou fato inventado` |
| `\RaDoisErroTopoGemmaGrande` | categoria de erro mais frequente em a2_gemma31 | `repetição` |
| `\RaDoisErroTopoGptOss` | categoria de erro mais frequente em a2_gptoss | `promessa ou fato inventado` |
| `\RaDoisParetoLatencia` | configs na fronteira de Pareto latencia x desfecho | `Gemma 4 26B-A4B e Gemma 4 31B` |
| `\RaDoisParetoEnergia` | configs na fronteira de Pareto energia x desfecho | `Gemma 4 26B-A4B e Gemma 4 31B` |
