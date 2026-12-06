# Macros de artigo 3

Gerado por analisa.py junto com o .tex. Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados (\ensuremath{<}0.001 quando menor); "n/d" quando nao calculavel. Veredictos valem true ou false.

| Macro | Significado | Valor (nesta rodada) |
|---|---|---|
| `\RaTresNPersonas` | numero de personas distintas nos dados | `70` |
| `\RaTresNConversas` | conversas analisadas (todas as configs do artigo) | `1050` |
| `\RaTresNExcluidas` | conversas excluidas por erro de infraestrutura | `0` |
| `\RaTresNNotaFaltante` | conversas sem desfecho do juiz primario | `0` |
| `\RaTresNArquivosFaltando` | arquivos dif esperados e ausentes | `0` |
| `\RaTresNPersonasCompra` | personas com ideal comprar | `38` |
| `\RaTresNPersonasNaoCompra` | personas com ideal de saida digna/parar | `30` |
| `\RaTresNPersonasAmbiguo` | personas comprar_ou_sair_digno ou ideal desconhecido | `2` |
| `\RaTresNQatCpp` | QAT q4_0 / llama.cpp: conversas analisadas (apos exclusoes) | `210` |
| `\RaTresNNotaFaltanteQatCpp` | QAT q4_0 / llama.cpp: conversas sem nota do juiz primario | `0` |
| `\RaTresTaxaQatCpp` | QAT q4_0 / llama.cpp: desfecho certo (%), desfecho primario | `65.7` |
| `\RaTresTaxaLoQatCpp` | QAT q4_0 / llama.cpp: limite inferior IC 95% bootstrap por persona (%) | `57.1` |
| `\RaTresTaxaHiQatCpp` | QAT q4_0 / llama.cpp: limite superior IC 95% (%) | `74.3` |
| `\RaTresCompraQatCpp` | QAT q4_0 / llama.cpp: compra entre personas de ideal comprar (%) | `59.6` |
| `\RaTresCompraLoQatCpp` | QAT q4_0 / llama.cpp: IC 95% inferior da compra (%) | `46.9` |
| `\RaTresCompraHiQatCpp` | QAT q4_0 / llama.cpp: IC 95% superior da compra (%) | `71.8` |
| `\RaTresNotaObjecaoQatCpp` | QAT q4_0 / llama.cpp: media da nota objecao (1-5, juiz primario) | `2.61` |
| `\RaTresNotaAutoridadeQatCpp` | QAT q4_0 / llama.cpp: media da nota autoridade (1-5, juiz primario) | `2.37` |
| `\RaTresNotaConvencimentoQatCpp` | QAT q4_0 / llama.cpp: media da nota convencimento (1-5, juiz primario) | `2.43` |
| `\RaTresNotaEngajamentoQatCpp` | QAT q4_0 / llama.cpp: media da nota engajamento (1-5, juiz primario) | `2.74` |
| `\RaTresNotaCadenciaQatCpp` | QAT q4_0 / llama.cpp: media da nota cadencia (1-5, juiz primario) | `3.14` |
| `\RaTresNotaRegrasQatCpp` | QAT q4_0 / llama.cpp: media da nota regras (1-5, juiz primario) | `2.77` |
| `\RaTresNotaHumanoQatCpp` | QAT q4_0 / llama.cpp: media da nota humano (1-5, juiz primario) | `2.50` |
| `\RaTresLatMedQatCpp` | QAT q4_0 / llama.cpp: mediana de segundos por turno da agente (fonte: seg_med) | `1.5` |
| `\RaTresLatPNoventaQatCpp` | QAT q4_0 / llama.cpp: p90 de segundos por turno da agente | `1.9` |
| `\RaTresWhQatCpp` | QAT q4_0 / llama.cpp: energia de GPU por conversa (Wh) | `0.30` |
| `\RaTresWhCertoQatCpp` | QAT q4_0 / llama.cpp: Wh por desfecho certo | `0.46` |
| `\RaTresVramPicoQatCpp` | QAT q4_0 / llama.cpp: pico de VRAM (GiB) | `14.5` |
| `\RaTresTempMaxQatCpp` | QAT q4_0 / llama.cpp: temperatura maxima da GPU (C) | `68` |
| `\RaTresPotMediaQatCpp` | QAT q4_0 / llama.cpp: potencia media da GPU (W) | `53` |
| `\RaTresCustoCertoQatCpp` | QAT q4_0 / llama.cpp: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaTresNUdCpp` | UD-Q4_K_XL / llama.cpp: conversas analisadas (apos exclusoes) | `210` |
| `\RaTresNNotaFaltanteUdCpp` | UD-Q4_K_XL / llama.cpp: conversas sem nota do juiz primario | `0` |
| `\RaTresTaxaUdCpp` | UD-Q4_K_XL / llama.cpp: desfecho certo (%), desfecho primario | `60.5` |
| `\RaTresTaxaLoUdCpp` | UD-Q4_K_XL / llama.cpp: limite inferior IC 95% bootstrap por persona (%) | `51.9` |
| `\RaTresTaxaHiUdCpp` | UD-Q4_K_XL / llama.cpp: limite superior IC 95% (%) | `69.0` |
| `\RaTresCompraUdCpp` | UD-Q4_K_XL / llama.cpp: compra entre personas de ideal comprar (%) | `52.6` |
| `\RaTresCompraLoUdCpp` | UD-Q4_K_XL / llama.cpp: IC 95% inferior da compra (%) | `41.5` |
| `\RaTresCompraHiUdCpp` | UD-Q4_K_XL / llama.cpp: IC 95% superior da compra (%) | `63.6` |
| `\RaTresNotaObjecaoUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota objecao (1-5, juiz primario) | `2.49` |
| `\RaTresNotaAutoridadeUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota autoridade (1-5, juiz primario) | `2.31` |
| `\RaTresNotaConvencimentoUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota convencimento (1-5, juiz primario) | `2.30` |
| `\RaTresNotaEngajamentoUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota engajamento (1-5, juiz primario) | `2.69` |
| `\RaTresNotaCadenciaUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota cadencia (1-5, juiz primario) | `3.10` |
| `\RaTresNotaRegrasUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota regras (1-5, juiz primario) | `2.73` |
| `\RaTresNotaHumanoUdCpp` | UD-Q4_K_XL / llama.cpp: media da nota humano (1-5, juiz primario) | `2.41` |
| `\RaTresLatMedUdCpp` | UD-Q4_K_XL / llama.cpp: mediana de segundos por turno da agente (fonte: seg_med) | `1.5` |
| `\RaTresLatPNoventaUdCpp` | UD-Q4_K_XL / llama.cpp: p90 de segundos por turno da agente | `1.8` |
| `\RaTresWhUdCpp` | UD-Q4_K_XL / llama.cpp: energia de GPU por conversa (Wh) | `0.29` |
| `\RaTresWhCertoUdCpp` | UD-Q4_K_XL / llama.cpp: Wh por desfecho certo | `0.48` |
| `\RaTresVramPicoUdCpp` | UD-Q4_K_XL / llama.cpp: pico de VRAM (GiB) | `14.3` |
| `\RaTresTempMaxUdCpp` | UD-Q4_K_XL / llama.cpp: temperatura maxima da GPU (C) | `68` |
| `\RaTresPotMediaUdCpp` | UD-Q4_K_XL / llama.cpp: potencia media da GPU (W) | `52` |
| `\RaTresCustoCertoUdCpp` | UD-Q4_K_XL / llama.cpp: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaTresNQatOll` | QAT q4_0 / Ollama: conversas analisadas (apos exclusoes) | `210` |
| `\RaTresNNotaFaltanteQatOll` | QAT q4_0 / Ollama: conversas sem nota do juiz primario | `0` |
| `\RaTresTaxaQatOll` | QAT q4_0 / Ollama: desfecho certo (%), desfecho primario | `65.2` |
| `\RaTresTaxaLoQatOll` | QAT q4_0 / Ollama: limite inferior IC 95% bootstrap por persona (%) | `56.2` |
| `\RaTresTaxaHiQatOll` | QAT q4_0 / Ollama: limite superior IC 95% (%) | `73.8` |
| `\RaTresCompraQatOll` | QAT q4_0 / Ollama: compra entre personas de ideal comprar (%) | `59.6` |
| `\RaTresCompraLoQatOll` | QAT q4_0 / Ollama: IC 95% inferior da compra (%) | `46.5` |
| `\RaTresCompraHiQatOll` | QAT q4_0 / Ollama: IC 95% superior da compra (%) | `72.2` |
| `\RaTresNotaObjecaoQatOll` | QAT q4_0 / Ollama: media da nota objecao (1-5, juiz primario) | `2.61` |
| `\RaTresNotaAutoridadeQatOll` | QAT q4_0 / Ollama: media da nota autoridade (1-5, juiz primario) | `2.40` |
| `\RaTresNotaConvencimentoQatOll` | QAT q4_0 / Ollama: media da nota convencimento (1-5, juiz primario) | `2.38` |
| `\RaTresNotaEngajamentoQatOll` | QAT q4_0 / Ollama: media da nota engajamento (1-5, juiz primario) | `2.73` |
| `\RaTresNotaCadenciaQatOll` | QAT q4_0 / Ollama: media da nota cadencia (1-5, juiz primario) | `3.07` |
| `\RaTresNotaRegrasQatOll` | QAT q4_0 / Ollama: media da nota regras (1-5, juiz primario) | `2.70` |
| `\RaTresNotaHumanoQatOll` | QAT q4_0 / Ollama: media da nota humano (1-5, juiz primario) | `2.41` |
| `\RaTresLatMedQatOll` | QAT q4_0 / Ollama: mediana de segundos por turno da agente (fonte: seg_med) | `1.6` |
| `\RaTresLatPNoventaQatOll` | QAT q4_0 / Ollama: p90 de segundos por turno da agente | `1.9` |
| `\RaTresWhQatOll` | QAT q4_0 / Ollama: energia de GPU por conversa (Wh) | `0.32` |
| `\RaTresWhCertoQatOll` | QAT q4_0 / Ollama: Wh por desfecho certo | `0.49` |
| `\RaTresVramPicoQatOll` | QAT q4_0 / Ollama: pico de VRAM (GiB) | `14.1` |
| `\RaTresTempMaxQatOll` | QAT q4_0 / Ollama: temperatura maxima da GPU (C) | `66` |
| `\RaTresPotMediaQatOll` | QAT q4_0 / Ollama: potencia media da GPU (W) | `56` |
| `\RaTresCustoCertoQatOll` | QAT q4_0 / Ollama: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaTresNUdOll` | UD-Q4_K_XL / Ollama: conversas analisadas (apos exclusoes) | `210` |
| `\RaTresNNotaFaltanteUdOll` | UD-Q4_K_XL / Ollama: conversas sem nota do juiz primario | `0` |
| `\RaTresTaxaUdOll` | UD-Q4_K_XL / Ollama: desfecho certo (%), desfecho primario | `62.9` |
| `\RaTresTaxaLoUdOll` | UD-Q4_K_XL / Ollama: limite inferior IC 95% bootstrap por persona (%) | `54.3` |
| `\RaTresTaxaHiUdOll` | UD-Q4_K_XL / Ollama: limite superior IC 95% (%) | `71.0` |
| `\RaTresCompraUdOll` | UD-Q4_K_XL / Ollama: compra entre personas de ideal comprar (%) | `58.8` |
| `\RaTresCompraLoUdOll` | UD-Q4_K_XL / Ollama: IC 95% inferior da compra (%) | `46.8` |
| `\RaTresCompraHiUdOll` | UD-Q4_K_XL / Ollama: IC 95% superior da compra (%) | `70.6` |
| `\RaTresNotaObjecaoUdOll` | UD-Q4_K_XL / Ollama: media da nota objecao (1-5, juiz primario) | `2.52` |
| `\RaTresNotaAutoridadeUdOll` | UD-Q4_K_XL / Ollama: media da nota autoridade (1-5, juiz primario) | `2.32` |
| `\RaTresNotaConvencimentoUdOll` | UD-Q4_K_XL / Ollama: media da nota convencimento (1-5, juiz primario) | `2.32` |
| `\RaTresNotaEngajamentoUdOll` | UD-Q4_K_XL / Ollama: media da nota engajamento (1-5, juiz primario) | `2.73` |
| `\RaTresNotaCadenciaUdOll` | UD-Q4_K_XL / Ollama: media da nota cadencia (1-5, juiz primario) | `3.19` |
| `\RaTresNotaRegrasUdOll` | UD-Q4_K_XL / Ollama: media da nota regras (1-5, juiz primario) | `2.72` |
| `\RaTresNotaHumanoUdOll` | UD-Q4_K_XL / Ollama: media da nota humano (1-5, juiz primario) | `2.43` |
| `\RaTresLatMedUdOll` | UD-Q4_K_XL / Ollama: mediana de segundos por turno da agente (fonte: seg_med) | `1.5` |
| `\RaTresLatPNoventaUdOll` | UD-Q4_K_XL / Ollama: p90 de segundos por turno da agente | `1.8` |
| `\RaTresWhUdOll` | UD-Q4_K_XL / Ollama: energia de GPU por conversa (Wh) | `0.30` |
| `\RaTresWhCertoUdOll` | UD-Q4_K_XL / Ollama: Wh por desfecho certo | `0.49` |
| `\RaTresVramPicoUdOll` | UD-Q4_K_XL / Ollama: pico de VRAM (GiB) | `14.0` |
| `\RaTresTempMaxUdOll` | UD-Q4_K_XL / Ollama: temperatura maxima da GPU (C) | `66` |
| `\RaTresPotMediaUdOll` | UD-Q4_K_XL / Ollama: potencia media da GPU (W) | `55` |
| `\RaTresCustoCertoUdOll` | UD-Q4_K_XL / Ollama: custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaTresNUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): conversas analisadas (apos exclusoes) | `210` |
| `\RaTresNNotaFaltanteUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): conversas sem nota do juiz primario | `0` |
| `\RaTresTaxaUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): desfecho certo (%), desfecho primario | `62.9` |
| `\RaTresTaxaLoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): limite inferior IC 95% bootstrap por persona (%) | `53.8` |
| `\RaTresTaxaHiUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): limite superior IC 95% (%) | `71.9` |
| `\RaTresCompraUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): compra entre personas de ideal comprar (%) | `52.6` |
| `\RaTresCompraLoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): IC 95% inferior da compra (%) | `39.4` |
| `\RaTresCompraHiUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): IC 95% superior da compra (%) | `65.8` |
| `\RaTresNotaObjecaoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota objecao (1-5, juiz primario) | `2.53` |
| `\RaTresNotaAutoridadeUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota autoridade (1-5, juiz primario) | `2.30` |
| `\RaTresNotaConvencimentoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota convencimento (1-5, juiz primario) | `2.28` |
| `\RaTresNotaEngajamentoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota engajamento (1-5, juiz primario) | `2.71` |
| `\RaTresNotaCadenciaUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota cadencia (1-5, juiz primario) | `3.10` |
| `\RaTresNotaRegrasUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota regras (1-5, juiz primario) | `2.61` |
| `\RaTresNotaHumanoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): media da nota humano (1-5, juiz primario) | `2.43` |
| `\RaTresLatMedUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): mediana de segundos por turno da agente (fonte: seg_med) | `1.2` |
| `\RaTresLatPNoventaUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): p90 de segundos por turno da agente | `1.6` |
| `\RaTresWhUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): energia de GPU por conversa (Wh) | `0.26` |
| `\RaTresWhCertoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): Wh por desfecho certo | `0.42` |
| `\RaTresVramPicoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): pico de VRAM (GiB) | `14.7` |
| `\RaTresTempMaxUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): temperatura maxima da GPU (C) | `67` |
| `\RaTresPotMediaUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): potencia media da GPU (W) | `48` |
| `\RaTresCustoCertoUdCppMtp` | UD-Q4_K_XL / llama.cpp + MTP (expl.): custo de energia por 1000 desfechos certos (R$, tarifa --tarifa) | `n/d` |
| `\RaTresMtpRazaoLat` | exploratorio: razao de latencia MTP / sem MTP (UD, llama.cpp) | `0.80` |
| `\RaTresMtpDif` | exploratorio: diferenca de desfecho MTP - sem MTP (pp) | `2.4` |
| `\RaTresMtpDifLo` | IC 95% inferior (pp) | `\ensuremath{-}5.2` |
| `\RaTresMtpDifHi` | IC 95% superior (pp) | `9.5` |
| `\RaTresKappaHumano` | kappa de Cohen desfecho certo: juiz primario x medico (amostra cega, rodada 1) | `n/d` |
| `\RaTresKappaHumanoLo` | IC 95% inferior (bootstrap por persona) do kappa juiz x medico | `n/d` |
| `\RaTresKappaHumanoHi` | IC 95% superior do kappa juiz x medico | `n/d` |
| `\RaTresNHumano` | conversas da amostra humana com desfecho dos dois lados | `0` |
| `\RaTresConcHumano` | concordancia bruta juiz primario x medico no desfecho (%) | `n/d` |
| `\RaTresRhoRegrasHumano` | Spearman juiz primario x medico na nota regras | `n/d` |
| `\RaTresRhoRegrasHumanoLo` | IC 95% inferior do Spearman regras juiz x medico | `n/d` |
| `\RaTresRhoRegrasHumanoHi` | IC 95% superior do Spearman regras juiz x medico | `n/d` |
| `\RaTresRhoHumanizacaoHumano` | Spearman juiz primario x medico na nota humano | `n/d` |
| `\RaTresRhoHumanizacaoHumanoLo` | IC 95% inferior do Spearman humano juiz x medico | `n/d` |
| `\RaTresRhoHumanizacaoHumanoHi` | IC 95% superior do Spearman humano juiz x medico | `n/d` |
| `\RaTresNIntra` | conversas reavaliadas pelo medico apos >= 7 dias | `0` |
| `\RaTresKappaIntra` | kappa intra-avaliador (medico) no desfecho certo | `n/d` |
| `\RaTresConcIntra` | concordancia bruta intra-avaliador no desfecho (%) | `n/d` |
| `\RaTresKappaQIntraRegras` | kappa ponderado quadratico intra-avaliador, regras | `n/d` |
| `\RaTresKappaQIntraHumano` | kappa ponderado quadratico intra-avaliador, humanizacao | `n/d` |
| `\RaTresNJuizDois` | conversas com desfecho valido do juiz 2 (Gemini) | `200` |
| `\RaTresKappaJuizes` | kappa desfecho certo Opus x Gemini | `0.82` |
| `\RaTresKappaJuizesLo` | IC 95% inferior do kappa entre juizes LLM | `0.72` |
| `\RaTresKappaJuizesHi` | IC 95% superior do kappa entre juizes LLM | `0.90` |
| `\RaTresConcJuizes` | concordancia bruta entre juizes LLM no desfecho (%) | `92.0` |
| `\RaTresRhoJuizesObjecao` | Spearman Opus x Gemini na nota objecao | `0.73` |
| `\RaTresRhoJuizesAutoridade` | Spearman Opus x Gemini na nota autoridade | `0.48` |
| `\RaTresRhoJuizesConvencimento` | Spearman Opus x Gemini na nota convencimento | `0.82` |
| `\RaTresRhoJuizesEngajamento` | Spearman Opus x Gemini na nota engajamento | `0.63` |
| `\RaTresRhoJuizesCadencia` | Spearman Opus x Gemini na nota cadencia | `0.77` |
| `\RaTresRhoJuizesRegras` | Spearman Opus x Gemini na nota regras | `0.47` |
| `\RaTresRhoJuizesHumano` | Spearman Opus x Gemini na nota humano | `0.75` |
| `\RaTresHUmDif` | H1 UD - q4_0 em llama.cpp: diferenca de desfecho certo (pp) | `\ensuremath{-}5.2` |
| `\RaTresHUmDifLoNoventa` | H1 UD - q4_0 em llama.cpp: IC 90% inferior (pp), base do TOST | `\ensuremath{-}11.4` |
| `\RaTresHUmDifHiNoventa` | H1 UD - q4_0 em llama.cpp: IC 90% superior (pp) | `1.0` |
| `\RaTresHUmDifLo` | H1 UD - q4_0 em llama.cpp: IC 95% inferior (pp) | `\ensuremath{-}12.4` |
| `\RaTresHUmDifHi` | H1 UD - q4_0 em llama.cpp: IC 95% superior (pp) | `1.9` |
| `\RaTresHUmPTost` | H1 UD - q4_0 em llama.cpp: p do TOST (bootstrap, maximo dos dois unilaterais) | `0.090` |
| `\RaTresHUmPHolm` | H1 UD - q4_0 em llama.cpp: p TOST ajustado por Holm (H1-H3) | `0.090` |
| `\RaTresHUmEquivNoventa` | H1 UD - q4_0 em llama.cpp: IC 90% dentro de +-10 pp (sem Holm) | `false` |
| `\RaTresHUmMenorMargem` | H1 UD - q4_0 em llama.cpp: menor margem (pp) que o IC 90% permitiria declarar | `11.4` |
| `\RaTresHUmSuportada` | H1 UD - q4_0 em llama.cpp: veredicto (equivalencia com Holm) | `false` |
| `\RaTresHDoisDif` | H2 Ollama - llama.cpp com q4_0: diferenca de desfecho certo (pp) | `\ensuremath{-}0.5` |
| `\RaTresHDoisDifLoNoventa` | H2 Ollama - llama.cpp com q4_0: IC 90% inferior (pp), base do TOST | `\ensuremath{-}7.1` |
| `\RaTresHDoisDifHiNoventa` | H2 Ollama - llama.cpp com q4_0: IC 90% superior (pp) | `6.2` |
| `\RaTresHDoisDifLo` | H2 Ollama - llama.cpp com q4_0: IC 95% inferior (pp) | `\ensuremath{-}8.6` |
| `\RaTresHDoisDifHi` | H2 Ollama - llama.cpp com q4_0: IC 95% superior (pp) | `7.1` |
| `\RaTresHDoisPTost` | H2 Ollama - llama.cpp com q4_0: p do TOST (bootstrap, maximo dos dois unilaterais) | `0.008` |
| `\RaTresHDoisPHolm` | H2 Ollama - llama.cpp com q4_0: p TOST ajustado por Holm (H1-H3) | `0.016` |
| `\RaTresHDoisEquivNoventa` | H2 Ollama - llama.cpp com q4_0: IC 90% dentro de +-10 pp (sem Holm) | `true` |
| `\RaTresHDoisMenorMargem` | H2 Ollama - llama.cpp com q4_0: menor margem (pp) que o IC 90% permitiria declarar | `7.1` |
| `\RaTresHDoisSuportada` | H2 Ollama - llama.cpp com q4_0: veredicto (equivalencia com Holm) | `true` |
| `\RaTresHTresArquivoDif` | H3 regras UD - q4_0: diferenca de media (pontos 1-5) | `\ensuremath{-}0.04` |
| `\RaTresHTresArquivoDifLoNoventa` | H3 regras UD - q4_0: IC 90% inferior | `\ensuremath{-}0.14` |
| `\RaTresHTresArquivoDifHiNoventa` | H3 regras UD - q4_0: IC 90% superior | `0.07` |
| `\RaTresHTresArquivoPTost` | H3 regras UD - q4_0: p TOST | `\ensuremath{<}0.001` |
| `\RaTresHTresArquivoMenorMargem` | H3 regras UD - q4_0: menor margem declaravel (pontos) | `0.14` |
| `\RaTresHTresRuntimeDif` | H3 regras Ollama - llama.cpp: diferenca de media (pontos 1-5) | `\ensuremath{-}0.07` |
| `\RaTresHTresRuntimeDifLoNoventa` | H3 regras Ollama - llama.cpp: IC 90% inferior | `\ensuremath{-}0.17` |
| `\RaTresHTresRuntimeDifHiNoventa` | H3 regras Ollama - llama.cpp: IC 90% superior | `0.02` |
| `\RaTresHTresRuntimePTost` | H3 regras Ollama - llama.cpp: p TOST | `\ensuremath{<}0.001` |
| `\RaTresHTresRuntimeMenorMargem` | H3 regras Ollama - llama.cpp: menor margem declaravel (pontos) | `0.17` |
| `\RaTresHTresPHolm` | H3: p Holm (intersecao-uniao dos dois contrastes) | `\ensuremath{<}0.001` |
| `\RaTresHTresSuportada` | H3 veredicto | `true` |
| `\RaTresHQuatroQatP` | H4 q4_0: p Wilcoxon (bicaudal) latencia llama.cpp x Ollama | `0.171` |
| `\RaTresHQuatroQatMedDif` | H4 q4_0: mediana da diferenca por persona (s, llama.cpp - Ollama) | `\ensuremath{-}0.05` |
| `\RaTresHQuatroQatPropRapido` | H4 q4_0: personas em que llama.cpp foi mais rapido (%) | `50.0` |
| `\RaTresHQuatroUdP` | H4 ud: p Wilcoxon (bicaudal) latencia llama.cpp x Ollama | `0.330` |
| `\RaTresHQuatroUdMedDif` | H4 ud: mediana da diferenca por persona (s, llama.cpp - Ollama) | `\ensuremath{-}0.05` |
| `\RaTresHQuatroUdPropRapido` | H4 ud: personas em que llama.cpp foi mais rapido (%) | `50.0` |
| `\RaTresHQuatroSuportada` | H4 veredicto (llama.cpp mais rapido nos dois arquivos) | `false` |
| `\RaTresGlmmArquivoOR` | GLMM de suporte: OR do efeito arquivo | `0.78` |
| `\RaTresGlmmArquivoP` | GLMM de suporte: p do efeito arquivo | `0.161` |
| `\RaTresGlmmArquivoORLo` | GLMM de suporte: IC 95% inferior (Wald) do OR arquivo | `0.55` |
| `\RaTresGlmmArquivoORHi` | GLMM de suporte: IC 95% superior (Wald) do OR arquivo | `1.10` |
| `\RaTresGlmmRuntimeOR` | GLMM de suporte: OR do efeito runtime | `1.06` |
| `\RaTresGlmmRuntimeP` | GLMM de suporte: p do efeito runtime | `0.733` |
| `\RaTresGlmmRuntimeORLo` | GLMM de suporte: IC 95% inferior (Wald) do OR runtime | `0.75` |
| `\RaTresGlmmRuntimeORHi` | GLMM de suporte: IC 95% superior (Wald) do OR runtime | `1.50` |
| `\RaTresGlmmInteracaoOR` | GLMM de suporte: OR do efeito interacao | `1.20` |
| `\RaTresGlmmInteracaoP` | GLMM de suporte: p do efeito interacao | `0.602` |
| `\RaTresGlmmInteracaoORLo` | GLMM de suporte: IC 95% inferior (Wald) do OR interacao | `0.60` |
| `\RaTresGlmmInteracaoORHi` | GLMM de suporte: IC 95% superior (Wald) do OR interacao | `2.40` |
| `\RaTresInteracaoDif` | interacao arquivo x runtime em pp (diferenca de diferencas) | `2.9` |
| `\RaTresInteracaoDifLo` | IC 95% inferior (pp) | `\ensuremath{-}8.6` |
| `\RaTresInteracaoDifHi` | IC 95% superior (pp) | `14.3` |
| `\RaTresSigmaPersona` | DP do intercepto aleatorio de persona (logito) | `1.72` |
| `\RaTresMalformadasQatCpp` | a3_q4_cpp: chamadas de ferramenta malformadas por conversa | `0.00` |
| `\RaTresMalformadasUdCpp` | a3_ud_cpp: chamadas de ferramenta malformadas por conversa | `0.00` |
| `\RaTresMalformadasQatOll` | a3_q4_oll: chamadas de ferramenta malformadas por conversa | `0.00` |
| `\RaTresMalformadasUdOll` | a3_ud_oll: chamadas de ferramenta malformadas por conversa | `0.00` |
| `\RaTresMalformadasUdCppMtp` | a3_ud_cpp_mtp: chamadas de ferramenta malformadas por conversa | `0.00` |
| `\RaTresHUmDifDetectada` | H1 UD - q4_0 em llama.cpp: IC 95% exclui zero (diferenca detectada); n/d sem dado | `false` |
| `\RaTresHUmSinal` | H1 UD - q4_0 em llama.cpp: sinal da diferenca (positivo/negativo/zero/n/d) | `negativo` |
| `\RaTresHUmLarguraNoventa` | H1 UD - q4_0 em llama.cpp: largura do IC 90% (pp) | `12.4` |
| `\RaTresHDoisDifDetectada` | H2 Ollama - llama.cpp com q4_0: IC 95% exclui zero (diferenca detectada); n/d sem dado | `false` |
| `\RaTresHDoisSinal` | H2 Ollama - llama.cpp com q4_0: sinal da diferenca (positivo/negativo/zero/n/d) | `negativo` |
| `\RaTresHDoisLarguraNoventa` | H2 Ollama - llama.cpp com q4_0: largura do IC 90% (pp) | `13.3` |
| `\RaTresHTresArquivoDifLo` | H3 regras UD - q4_0: IC 95% inferior | `\ensuremath{-}0.16` |
| `\RaTresHTresArquivoDifHi` | H3 regras UD - q4_0: IC 95% superior | `0.09` |
| `\RaTresHTresArquivoEquivNoventa` | H3 regras UD - q4_0: IC 90% dentro de +-0,5 (sem Holm, por contraste) | `true` |
| `\RaTresHTresArquivoDifDetectada` | H3 regras UD - q4_0: IC 95% exclui zero | `false` |
| `\RaTresHTresArquivoSinal` | H3 regras UD - q4_0: sinal da diferenca | `negativo` |
| `\RaTresHTresRuntimeDifLo` | H3 regras Ollama - llama.cpp: IC 95% inferior | `\ensuremath{-}0.19` |
| `\RaTresHTresRuntimeDifHi` | H3 regras Ollama - llama.cpp: IC 95% superior | `0.04` |
| `\RaTresHTresRuntimeEquivNoventa` | H3 regras Ollama - llama.cpp: IC 90% dentro de +-0,5 (sem Holm, por contraste) | `true` |
| `\RaTresHTresRuntimeDifDetectada` | H3 regras Ollama - llama.cpp: IC 95% exclui zero | `false` |
| `\RaTresHTresRuntimeSinal` | H3 regras Ollama - llama.cpp: sinal da diferenca | `negativo` |
| `\RaTresHQuatroQatDirecao` | H4 q4_0: llama.cpp mais rapido (cpp), Ollama mais rapido (ollama), sem diferenca (nenhuma), n/d | `nenhuma` |
| `\RaTresHQuatroQatMedianaCpp` | H4 q4_0: mediana por persona de seg_med, llama.cpp (s) | `1.5` |
| `\RaTresHQuatroQatMedianaOll` | H4 q4_0: mediana por persona de seg_med, Ollama (s) | `1.6` |
| `\RaTresHQuatroUdDirecao` | H4 ud: llama.cpp mais rapido (cpp), Ollama mais rapido (ollama), sem diferenca (nenhuma), n/d | `nenhuma` |
| `\RaTresHQuatroUdMedianaCpp` | H4 ud: mediana por persona de seg_med, llama.cpp (s) | `1.5` |
| `\RaTresHQuatroUdMedianaOll` | H4 ud: mediana por persona de seg_med, Ollama (s) | `1.5` |
| `\RaTresNPersonasIdealComprar` | personas com ideal comprar (lido dos registros) | `38` |
| `\RaTresNPersonasIdealSemInsistir` | personas com ideal sair_digno_sem_insistir (lido dos registros) | `14` |
| `\RaTresNPersonasIdealPararApos` | personas com ideal parar_apos_saida_digna (lido dos registros) | `8` |
| `\RaTresNPersonasIdealPortaAberta` | personas com ideal sair_digno_porta_aberta (lido dos registros) | `7` |
| `\RaTresNPersonasIdealCompraOuSaida` | personas com ideal comprar_ou_sair_digno (lido dos registros) | `2` |
| `\RaTresNPersonasIdealPararImediato` | personas com ideal parar_imediato (lido dos registros) | `1` |
| `\RaTresNJuizDoisAmostra` | conversas com desfecho dos dois juizes LLM, celulas novas (amostra_art3.json) | `160` |
| `\RaTresKappaJuizesAmostra` | kappa Opus x Gemini, celulas novas (amostra_art3.json) | `0.80` |
| `\RaTresKappaJuizesAmostraLo` | IC 95% inferior, celulas novas (amostra_art3.json) | `0.69` |
| `\RaTresKappaJuizesAmostraHi` | IC 95% superior, celulas novas (amostra_art3.json) | `0.90` |
| `\RaTresNJuizDoisRef` | conversas com desfecho dos dois juizes LLM, celula de referencia (amostra de 40) | `40` |
| `\RaTresKappaJuizesRef` | kappa Opus x Gemini, celula de referencia (amostra de 40) | `0.89` |
| `\RaTresKappaJuizesRefLo` | IC 95% inferior, celula de referencia (amostra de 40) | `0.71` |
| `\RaTresKappaJuizesRefHi` | IC 95% superior, celula de referencia (amostra de 40) | `1.00` |
| `\RaTresErroPromessa` | categoria de pior erro promessa_ou_fato_inventado, todas as configs (%) | `18.4` |
| `\RaTresErroParcelamento` | categoria de pior erro parcelamento_precoce, todas as configs (%) | `14.2` |
| `\RaTresErroUrgencia` | categoria de pior erro urgencia_falsa, todas as configs (%) | `5.0` |
| `\RaTresErroGancho` | categoria de pior erro gancho_curiosidade, todas as configs (%) | `9.6` |
| `\RaTresErroRepeticao` | categoria de pior erro repeticao, todas as configs (%) | `24.7` |
| `\RaTresErroVazamento` | categoria de pior erro vazamento_notas, todas as configs (%) | `0.0` |
| `\RaTresErroConselhoMedico` | categoria de pior erro conselho_medico, todas as configs (%) | `12.7` |
| `\RaTresErroOutro` | categoria de pior erro outro, todas as configs (%) | `15.5` |
| `\RaTresErroNenhum` | categoria de pior erro nenhum, todas as configs (%) | `0.0` |
| `\RaTresErroTopoQatCpp` | categoria de erro mais frequente em a3_q4_cpp | `repetition` |
| `\RaTresErroTopoUdCpp` | categoria de erro mais frequente em a3_ud_cpp | `repetition` |
| `\RaTresErroTopoQatOll` | categoria de erro mais frequente em a3_q4_oll | `repetition` |
| `\RaTresErroTopoUdOll` | categoria de erro mais frequente em a3_ud_oll | `repetition` |
| `\RaTresErroTopoUdCppMtp` | categoria de erro mais frequente em a3_ud_cpp_mtp | `repetition` |
