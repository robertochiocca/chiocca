# Resultado do US-EXP-005, versão 1: além do endividamento

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_005 --documentos` a partir de `US-EXP-005-v1.json`. Usa o desfecho (o 8-K com o item 4.02 nos 12 meses depois do corte). O resultado registrado do estudo dos EUA não muda; nada disto vale para o Brasil. Nada é chamado de fraude.

**Divisão no tempo:** escolhas e ajuste em 2011 a 2016; 2017 de intervalo; uma única medida em 2018 a 2024. Pelas regras registradas, a última janela de 2016 fecha em 30/04/2018, antes do primeiro corte possível de 2018 (31/05/2018); a primeira janela de 2017 fecha em 31/05/2018.

**Conferência com o resultado registrado:** o universo (34.984 empresa-anos, 5.959 companhias) e as DR do v1, do v2 e da regra boba batem com `docs/eua_resultado.json`.

## Parte A: as regras e os sinais, sem estratificar e dentro dos decis de alavancagem (2011 a 2024, só descrição)

DR em pontos percentuais, com o limite inferior unilateral de 95% do bootstrap por companhia (10.000 reamostragens, semente 20270430). Positivas: 676; empresa-anos sem alavancagem, fora dos decis: 358.

| Regra ou sinal | em alerta | DR | lim. inf. | DR nos decis | lim. inf. | decis fora |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v1 | 4.798 | +1,55 p.p. | +1,11 p.p. | +1,45 p.p. | +0,98 p.p. | 0 |
| v2 | 4.027 | +0,71 p.p. | +0,28 p.p. | +0,52 p.p. | +0,08 p.p. | 0 |
| M-score | 560 | +0,58 p.p. | -0,47 p.p. | +0,68 p.p. | -0,44 p.p. | 0 |
| TATA | 3.420 | +1,91 p.p. | +1,38 p.p. | +1,85 p.p. | +1,31 p.p. | 0 |
| DSRI | 3.055 | +1,83 p.p. | +1,26 p.p. | +1,84 p.p. | +1,25 p.p. | 0 |
| salto do DPO | 3.024 | +1,72 p.p. | +1,17 p.p. | +1,70 p.p. | +1,04 p.p. | 0 |
| juro implícito | 1.452 | +1,15 p.p. | +0,39 p.p. | +0,79 p.p. | +0,07 p.p. | 0 |
| desvio de Benford | 3.503 | +0,30 p.p. | -0,13 p.p. | +0,24 p.p. | -0,21 p.p. | 0 |

### Os decis de alavancagem

| Decil | empresa-anos | companhias | positivas |
| ---: | ---: | ---: | ---: |
| 1 | 3.468 | 1.130 | 76 |
| 2 | 3.462 | 1.421 | 51 |
| 3 | 3.463 | 1.544 | 66 |
| 4 | 3.460 | 1.592 | 66 |
| 5 | 3.463 | 1.604 | 56 |
| 6 | 3.461 | 1.582 | 47 |
| 7 | 3.459 | 1.548 | 57 |
| 8 | 3.464 | 1.480 | 52 |
| 9 | 3.461 | 1.487 | 89 |
| 10 | 3.465 | 1.475 | 109 |

## Parte B: a escolha em 2011 a 2016 e a medida única em 2018 a 2024

### Passo 1: os sinais com a DR nos decis acima de zero em 2011 a 2016

| Sinal | DR nos decis | lim. inf. | entrou |
| --- | ---: | ---: | --- |
| M-score | +1,76 p.p. | -0,32 p.p. | não |
| TATA | +1,66 p.p. | +0,86 p.p. | sim |
| DSRI | +1,53 p.p. | +0,69 p.p. | sim |
| salto do DPO | +1,89 p.p. | +0,88 p.p. | sim |
| juro implícito | +0,56 p.p. | -0,34 p.p. | não |
| desvio de Benford | +0,68 p.p. | -0,09 p.p. | não |

### Passos 2 e 3: as candidatas em 2011 a 2016

| Candidata | sinais | precisão nos 5% do topo |
| --- | ---: | ---: |
| v1 | 3 | 2,69% |
| v2 | 4 | 3,96% |
| TATA (sozinho) | 1 | 4,73% |
| DSRI (sozinho) | 1 | 3,58% |
| salto do DPO (sozinho) | 1 | 3,45% |
| maior percentil | 3 | 4,99% |
| logística | 3 | 2,81% |

**Escolhida:** maior percentil.

A logística, ajustada em 2011 a 2016 (11.185 empresa-anos, 3.025 companhias), com o erro agrupado por companhia:

| Variável | coeficiente | erro agrupado |
| --- | ---: | ---: |
| `constante` | -3,8742 | 0,301 |
| `decil_2` | -0,2564 | 0,292 |
| `decil_3` | +0,1069 | 0,280 |
| `decil_4` | +0,0279 | 0,296 |
| `decil_5` | -0,2673 | 0,326 |
| `decil_6` | -0,3227 | 0,332 |
| `decil_7` | +0,2715 | 0,280 |
| `decil_8` | +0,0580 | 0,308 |
| `decil_9` | +0,4759 | 0,272 |
| `decil_10` | +0,1543 | 0,310 |
| `percentil_TATA` | -0,1409 | 0,294 |
| `percentil_DSRI` | +0,0322 | 0,282 |
| `percentil_dpo` | +0,0211 | 0,270 |

### A medida única em 2018 a 2024

16.894 empresa-anos, 3.924 companhias, 309 positivas. Diferença de precisão contra a alavancagem e DR nos decis do topo de 5%, com o limite inferior do bootstrap por companhia; o v1 e o v2 são descrição.

| Ordenação | precisão 1% | precisão 5% | precisão 10% | lift 5% | dif. nos 5% contra a alavancagem | lim. inf. | DR nos decis do topo de 5% | lim. inf. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| escolhida | 2,96% | 4,02% | 3,79% | 2,20 | +0,71 p.p. | -0,71 p.p. | +2,64 p.p. | +1,24 p.p. |
| v1 | 2,37% | 2,72% | 2,90% | 1,49 | -0,59 p.p. | -2,00 p.p. | +0,98 p.p. | +0,02 p.p. |
| v2 | 0,59% | 2,13% | 2,43% | 1,16 | -1,18 p.p. | -2,49 p.p. | +0,11 p.p. | -0,70 p.p. |
| alavancagem | 2,37% | 3,31% | 3,31% | 1,81 | — | — | — | — |
| histórico de 4.02 | 0,59% | 0,71% | 1,60% | 0,39 | -2,60 p.p. | -3,79 p.p. | — | — |
| sorteio | 1,83% | 1,83% | 1,83% | 1,00 | — | — | — | — |

### Critério escrito antes

A ordenação escolhida **não acrescenta** informação além do endividamento em 2018 a 2024: o limite inferior da DR nos decis do topo de 5% é +1,24 p.p., e o da diferença de precisão nos 5% contra a alavancagem é -0,71 p.p.; o critério pede os dois acima de zero.
