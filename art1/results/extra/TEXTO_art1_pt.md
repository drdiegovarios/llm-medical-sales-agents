# Macros de artigo 1 (extra_art1_texto.py)

Gerado por analisa.py junto com o .tex. Versao em portugues (--idioma pt): mesmos nomes de macro e mesmos numeros da versao em ingles, com virgula decimal escrita {,} e milhar por espaco fino \, a partir de 5 algarismos. Percentuais e pontos percentuais vem sem o sinal %; p-valores ja formatados (\ensuremath{<}0{,}001 quando menor); "n/d" quando nao calculavel. Veredictos valem true ou false (literais, para o \ifthenelse); HDoisResultado vale aumento, reducao ou nulo.

| Macro | Significado | Valor (nesta rodada) |
|---|---|---|
| `\RaUmTNMedicoAvaliadas` | conversas com nota do medico no CSV travado | `40` |
| `\RaUmTNMedicoErrado` | desfecho errado segundo o medico (CSV travado) | `11` |
| `\RaUmTNMedicoErradoAmostra` | desfecho errado segundo o medico, so a amostra de 36 | `8` |
| `\RaUmTNMedicoRegrasCinco` | conversas com regras = 5 pelo medico | `40` |
| `\RaUmTCodMultiPct` | pior erro que casa 2+ categorias (%) | `38{,}6` |
| `\RaUmTCodMultiN` | pior erro que casa 2+ categorias (n) | `486` |
| `\RaUmTCodNegN` | pior erro com negacao proxima da palavra-chave (n) | `29` |
| `\RaUmTCodN` | textos de pior erro | `1260` |
| `\RaUmTHUmORSemCens` | OR sem censuradas | `1{,}11` |
| `\RaUmTHUmORSemCensLo` | IC 95% inferior | `0{,}51` |
| `\RaUmTHUmORSemCensHi` | IC 95% superior | `2{,}44` |
| `\RaUmTHUmPSemCens` | p sem ajuste | `0{,}793` |
| `\RaUmTHDoisORSemCens` | OR sem censuradas | `0{,}93` |
| `\RaUmTHDoisORSemCensLo` | IC 95% inferior | `0{,}41` |
| `\RaUmTHDoisORSemCensHi` | IC 95% superior | `2{,}14` |
| `\RaUmTHDoisPSemCens` | p sem ajuste | `0{,}873` |
| `\RaUmTHTresORSemCens` | OR sem censuradas | `4{,}62` |
| `\RaUmTHTresORSemCensLo` | IC 95% inferior | `2{,}14` |
| `\RaUmTHTresORSemCensHi` | IC 95% superior | `9{,}94` |
| `\RaUmTHTresPSemCens` | p sem ajuste | `\ensuremath{<}0{,}001` |
| `\RaUmTHQuatroORSemCens` | OR sem censuradas | `6{,}67` |
| `\RaUmTHQuatroORSemCensLo` | IC 95% inferior | `3{,}57` |
| `\RaUmTHQuatroORSemCensHi` | IC 95% superior | `12{,}45` |
| `\RaUmTHQuatroPSemCens` | p sem ajuste | `\ensuremath{<}0{,}001` |
| `\RaUmTDiscPct` | discordancias Opus x Gemini no desfecho (% das conversas) | `2{,}9` |
| `\RaUmTRegrasMediaOpus` | media da nota de regras, juiz primario (todas) | `3{,}19` |
| `\RaUmTRegrasMediaGemini` | media da nota de regras, juiz 2 (todas) | `4{,}29` |
