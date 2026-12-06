# Resultado do US-EXP-006, versão 2: a avaliação do rastro do dinheiro

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_006_v2 --documentos` a partir de `US-EXP-006-v2.json`. Só agregados, sem nenhuma lista de companhias. O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. O desfecho é a republicação declarada (8-K, item 4.02); um alerta não é acusação.

**Universo:** as avaliadas pelo v1 de 2011 a 2024 (34.984 empresa-anos, 5.959 companhias, 676 positivas). O alerta de cada componente é o decil superior dentro de exercício × setor; o R3 só conta com a receita parada.

## Parte A: a DR de cada alerta, de 2011 a 2024 (descrição)

Bootstrap por companhia, limite inferior unilateral de 95%. A DR dentro dos decis do Z'' de Altman é descrição escrita antes; o Z'' é calculável em 32.515 empresa-anos.

| Alerta | em alerta | DR | limite inferior | DR nos decis de alavancagem | limite inferior | DR nos decis do Z'' | limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R2a | 3.242 | +1,68 p.p. | +1,14 p.p. | +1,65 p.p. | +1,03 p.p. | +1,26 p.p. | +0,62 p.p. |
| R2b | 3.292 | +0,78 p.p. | +0,31 p.p. | +0,66 p.p. | +0,19 p.p. | +0,49 p.p. | +0,01 p.p. |
| R3 | 1.113 | -0,51 p.p. | -1,08 p.p. | -0,44 p.p. | -1,04 p.p. | -0,73 p.p. | -1,26 p.p. |
| R4 | 2.156 | +0,91 p.p. | +0,34 p.p. | +0,80 p.p. | +0,22 p.p. | +0,68 p.p. | +0,06 p.p. |
| R5 | 2.663 | -0,18 p.p. | -0,62 p.p. | -0,18 p.p. | -0,62 p.p. | -0,18 p.p. | -0,64 p.p. |
| R6 | 3.162 | +1,11 p.p. | +0,61 p.p. | +0,98 p.p. | +0,49 p.p. | +0,78 p.p. | +0,29 p.p. |
| v1 | 4.798 | +1,55 p.p. | +1,11 p.p. | +1,45 p.p. | +0,98 p.p. | +1,07 p.p. | +0,57 p.p. |

## Parte B: a escolha em 2011 a 2016 e a medida única em 2018 a 2024

**Escolha (2011 a 2016; 15.638 empresa-anos, 4.207 companhias, 326 positivas).** Passo 1: entra o componente cuja DR dentro dos decis de alavancagem tem o limite inferior acima de zero.

| Componente | em alerta | DR nos decis de alavancagem | limite inferior | entrou |
| --- | ---: | ---: | ---: | --- |
| R2a | 1.430 | +1,59 p.p. | +0,57 p.p. | sim |
| R2b | 1.480 | +0,71 p.p. | -0,02 p.p. | não |
| R3 | 379 | -0,78 p.p. | -1,68 p.p. | não |
| R4 | 1.012 | +0,39 p.p. | -0,43 p.p. | não |
| R5 | 901 | -1,01 p.p. | -1,60 p.p. | não |
| R6 | 1.254 | +0,44 p.p. | -0,30 p.p. | não |

| Candidata | componentes | precisão nos 5% do topo (2011 a 2016) |
| --- | ---: | ---: |
| R2a | 1 | 3,96% |

**Escolhida:** R2a, a de maior precisão nos 5% do topo em 2011 a 2016.

**Medida única (2018 a 2024; 16.894 empresa-anos, 3.924 companhias, 309 positivas).**

| Ordenação | precisão 1% | precisão 5% | precisão 10% | lift 5% | diferença de precisão nos 5% contra a alavancagem | limite inferior | DR nos decis do topo de 5% | limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| escolhida | 4,73% | 4,26% | 3,61% | 2,33 | +0,95 p.p. | -0,24 p.p. | +2,92 p.p. | +1,18 p.p. |
| v1 | 2,37% | 2,72% | 2,90% | 1,49 | -0,59 p.p. | -2,00 p.p. | +0,98 p.p. | +0,02 p.p. |
| C1 | 2,96% | 4,02% | 3,79% | 2,20 | +0,71 p.p. | -0,71 p.p. | +2,64 p.p. | +1,24 p.p. |
| variante (d) do M-score | 2,96% | 3,67% | 3,02% | 2,01 | +0,36 p.p. | -1,07 p.p. | +2,15 p.p. | +0,97 p.p. |
| alavancagem | 2,37% | 3,31% | 3,31% | 1,81 | — | — | — | — |
| histórico de 4.02 | 2,37% | 3,31% | 2,78% | 1,81 | +0,00 p.p. | -1,18 p.p. | +0,47 p.p. | -0,69 p.p. |
| sorteio | 1,83% | 1,83% | 1,83% | 1,00 | — | — | — | — |

Como descrição, a DR dentro dos decis do Z'' do topo de 5% da escolhida em 2018 a 2024 é +3,21 p.p. (limite inferior +1,04 p.p.).

**Pelo critério escrito antes, a ordenação escolhida não acrescenta informação além do endividamento.**

## Descrições escritas antes

**As empresa-anos que saem do R4 porque o caixa não bate na tolerância estrita**, contadas à parte, como manda o desenho:

| Período | empresa-anos | companhias | taxa do desfecho | taxa nas demais avaliadas |
| --- | ---: | ---: | ---: | ---: |
| 2011 a 2024 | 1.067 | 578 | 2,16% | 1,93% |
| 2018 a 2024 | 674 | 392 | 1,93% | 1,82% |

**A situação do R4 nas avaliadas pelo v1:** falta um dos caixas: 5.146; caixa não bate: 1.067; menos de 4 contas: 9.249; mudança de exercício: 7; calculável: 19.515.

**O R1 (fontes e usos do caixa), só descrição:** a participação média de cada linha nas fontes e nos usos, nas empresa-anos com o R1, com e sem o desfecho, de 2011 a 2024 (linha ausente conta zero).

| Linha | com o desfecho | sem o desfecho |
| --- | ---: | ---: |
| fonte: emissão de dívida | 15,48% | 15,52% |
| fonte: emissão de ações | 27,66% | 14,30% |
| fonte: venda de imobilizado | 7,88% | 3,45% |
| fonte: venda de negócio | 0,58% | 0,63% |
| fonte: caixa operacional | 48,40% | 66,11% |
| uso: imobilizado | 33,84% | 32,79% |
| uso: software | 0,28% | 0,54% |
| uso: aquisição de negócio | 11,79% | 13,45% |
| uso: dividendos | 2,72% | 5,49% |
| uso: recompra de ações | 9,38% | 18,47% |
| uso: amortização de dívida | 16,16% | 16,79% |
| uso: caixa operacional negativo | 25,83% | 12,47% |

**A cobertura no universo da avaliação:** empresa-anos com cada componente e, entre parênteses, em alerta.

| Exercício | empresa-anos | R2a | R2b | R3 | R4 | R5 | R6 | com a parte (ii) do R5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2.354 | 1.982 (212) | 2.083 (227) | 0 (0) | 1.401 (158) | 0 (0) | 0 (0) | 810 |
| 2012 | 2.733 | 2.343 (254) | 2.414 (259) | 0 (0) | 1.586 (177) | 0 (0) | 2.060 (224) | 2.371 |
| 2013 | 2.754 | 2.359 (252) | 2.409 (261) | 726 (86) | 1.591 (177) | 1.841 (199) | 2.490 (265) | 2.400 |
| 2014 | 2.730 | 2.344 (249) | 2.403 (255) | 894 (103) | 1.572 (174) | 2.245 (238) | 2.494 (266) | 2.450 |
| 2015 | 2.620 | 2.237 (240) | 2.311 (247) | 869 (96) | 1.528 (170) | 2.228 (239) | 2.410 (256) | 2.371 |
| 2016 | 2.447 | 2.090 (223) | 2.156 (231) | 824 (94) | 1.413 (156) | 2.087 (225) | 2.277 (243) | 2.166 |
| 2017 | 2.452 | 2.109 (226) | 2.174 (235) | 833 (94) | 1.480 (164) | 2.110 (224) | 2.212 (238) | 2.078 |
| 2018 | 2.491 | 2.148 (229) | 2.188 (237) | 848 (94) | 1.419 (156) | 2.093 (227) | 2.261 (244) | 2.184 |
| 2019 | 2.319 | 2.008 (218) | 2.029 (220) | 777 (90) | 1.280 (140) | 1.982 (216) | 2.156 (231) | 2.000 |
| 2020 | 2.393 | 2.076 (224) | 2.069 (223) | 780 (88) | 1.256 (138) | 2.013 (216) | 2.117 (227) | 2.025 |
| 2021 | 2.575 | 2.255 (246) | 2.237 (238) | 826 (93) | 1.356 (150) | 2.009 (215) | 2.220 (242) | 2.090 |
| 2022 | 2.479 | 2.176 (236) | 2.145 (232) | 801 (91) | 1.276 (139) | 2.000 (218) | 2.325 (250) | 2.020 |
| 2023 | 2.358 | 2.042 (220) | 2.022 (215) | 811 (95) | 1.204 (131) | 2.071 (224) | 2.223 (241) | 1.900 |
| 2024 | 2.279 | 1.968 (213) | 1.945 (212) | 784 (89) | 1.153 (126) | 2.038 (222) | 2.148 (235) | 1.843 |

**Setores pequenos ("outros"):** por componente, as empresa-anos que caíram em "outros" e o total de células de exercício × setor: R2a: 427 empresa-anos em "outros", em 653 células no total; R2b: 304 empresa-anos em "outros", em 723 células no total; R3: 761 empresa-anos em "outros", em 387 células no total; R4: 621 empresa-anos em "outros", em 574 células no total; R5: 243 empresa-anos em "outros", em 623 células no total; R6: 255 empresa-anos em "outros", em 684 células no total.
