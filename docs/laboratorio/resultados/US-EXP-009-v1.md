# Resultado do US-EXP-009: o R2a e a C1 dentro dos decis de ROA e de crescimento das vendas

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/US-EXP-009-v1.json` (ficha US-EXP-009, versão 1, aprovada por Roberto em 13/12/2026 com os ajustes da leitura de artefato e da barreira). Só descrição, nos exercícios de 2011 a 2024, já vistos: não é teste e não escolhe nem descarta candidata. Um alerta não é acusação.

Universo: 34.984 empresa-anos de 5.959 companhias, 676 positivas. Amostra comum (com o ROA, o crescimento das vendas e a alavancagem): 33.668 empresa-anos de 5.825 companhias, 654 positivas.

## Parte A: a pergunta, na amostra comum

A DR do alerta do R2a sem estratificar: +1,58 p.p. (3.170 em alerta). Abaixo, a DR dentro dos decis de cada variável (o erro pelo bootstrap por companhia que refaz os decis) e o coeficiente do percentil da C1 na logística com as dummies dos decis (o erro agrupado por companhia), com o intervalo de 95% (estimativa ± 1,96 × erro) e a largura dele.

| Sinal | Decis de | Estimativa | Erro | z | Intervalo de 95% | Largura |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| R2a (DR do alerta) | alavancagem | +1,59 p.p. | 0,39 p.p. | 4,08 | [+0,82 p.p.; +2,35 p.p.] | 1,52 p.p. |
| C1 (coeficiente do percentil) | alavancagem | +0,4979 | 0,2098 | 2,37 | [+0,0866; +0,9091] | 0,8225 |
| R2a (DR do alerta) | ROA | +1,25 p.p. | 0,37 p.p. | 3,37 | [+0,52 p.p.; +1,98 p.p.] | 1,46 p.p. |
| C1 (coeficiente do percentil) | ROA | +0,5635 | 0,1873 | 3,01 | [+0,1964; +0,9305] | 0,7341 |
| R2a (DR do alerta) | crescimento das vendas | +1,24 p.p. | 0,34 p.p. | 3,60 | [+0,57 p.p.; +1,92 p.p.] | 1,35 p.p. |
| C1 (coeficiente do percentil) | crescimento das vendas | +0,4596 | 0,1924 | 2,39 | [+0,0825; +0,8367] | 0,7541 |

A leitura escrita antes (ficha): ligado, com o intervalo acima de zero; artefato, com o intervalo incluindo o zero e a estimativa no máximo a metade da de dentro dos decis de alavancagem; inconclusivo por poder, com o intervalo incluindo o zero e a estimativa acima dessa metade; a amostra não distingue, com o intervalo da alavancagem também não acima de zero.

| Sinal | Decis de | Leitura |
| --- | --- | --- |
| R2a (DR do alerta) | ROA | ligado |
| R2a (DR do alerta) | crescimento das vendas | ligado |
| C1 (coeficiente do percentil) | ROA | ligado |
| C1 (coeficiente do percentil) | crescimento das vendas | ligado |

## Ponte para a confirmação: o universo inteiro, dentro dos decis de alavancagem

Em 34.984 empresa-anos: a DR do alerta do R2a +1,65 p.p., intervalo [+0,89 p.p.; +2,41 p.p.]; o coeficiente da C1 +0,5431, intervalo [+0,1381; +0,9480].

## Parte B: a precisão

Lista inteira de 2011 a 2024, no universo inteiro (34.984 empresa-anos), taxa de base 1,93%; a diferença contra a alavancagem com o limite inferior unilateral de 95% do bootstrap por companhia.

| Ordenação | Precisão 5% | Lift 5% | Dif. contra a alavancagem 5% | Limite inferior | Precisão 10% | Lift 10% | Dif. contra a alavancagem 10% | Limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R2a | 4,11% | 2,13 | +0,80 p.p. | +0,06 p.p. | 3,37% | 1,75 | +0,23 p.p. | -0,34 p.p. |
| C1 | 4,46% | 2,31 | +1,14 p.p. | +0,12 p.p. | 3,80% | 1,97 | +0,66 p.p. | +0,00 p.p. |
| alavancagem | 3,31% | 1,72 | — | — | 3,14% | 1,63 | — | — |
| sorteio (taxa de base) | 1,93% | 1,00 | — | — | 1,93% | 1,00 | — | — |

Lista inteira de 2011 a 2024, na amostra comum (33.668 empresa-anos), taxa de base 1,94%; a diferença contra a alavancagem com o limite inferior unilateral de 95% do bootstrap por companhia.

| Ordenação | Precisão 5% | Lift 5% | Dif. contra a alavancagem 5% | Limite inferior | Precisão 10% | Lift 10% | Dif. contra a alavancagem 10% | Limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R2a | 4,10% | 2,11 | +0,83 p.p. | +0,00 p.p. | 3,33% | 1,71 | +0,09 p.p. | -0,42 p.p. |
| C1 | 4,51% | 2,32 | +1,25 p.p. | +0,24 p.p. | 3,80% | 1,96 | +0,56 p.p. | -0,06 p.p. |
| alavancagem | 3,27% | 1,68 | — | — | 3,24% | 1,67 | — | — |
| sorteio (taxa de base) | 1,94% | 1,00 | — | — | 1,94% | 1,00 | — | — |

O topo escolhido dentro de cada célula de exercício × decil, juntado em 2011 a 2024, na amostra comum (taxa de base 1,94%): a precisão de quem não pode escolher pelo ROA nem pelo crescimento.

| Sinal | Decis de | Orçamento | No topo | Precisão | Lift |
| --- | --- | ---: | ---: | ---: | ---: |
| R2a | alavancagem | 5% | 1.744 | 3,78% | 1,95 |
| R2a | alavancagem | 10% | 3.434 | 3,03% | 1,56 |
| C1 | alavancagem | 5% | 1.744 | 4,36% | 2,24 |
| C1 | alavancagem | 10% | 3.434 | 3,76% | 1,93 |
| R2a | ROA | 5% | 1.744 | 2,92% | 1,51 |
| R2a | ROA | 10% | 3.434 | 2,77% | 1,42 |
| C1 | ROA | 5% | 1.744 | 3,90% | 2,01 |
| C1 | ROA | 10% | 3.434 | 3,58% | 1,84 |
| R2a | crescimento das vendas | 5% | 1.744 | 3,15% | 1,62 |
| R2a | crescimento das vendas | 10% | 3.434 | 2,85% | 1,47 |
| C1 | crescimento das vendas | 5% | 1.744 | 3,44% | 1,77 |
| C1 | crescimento das vendas | 10% | 3.434 | 3,12% | 1,60 |

## Descrição sem o desfecho

Fora da amostra comum: 1.316 empresa-anos do universo, com 22 positivas, como agregado. Por exercício, no universo, com os motivos (que não se excluem):

| Exercício | Empresa-anos | Com o ROA | Com o crescimento | Com os dois | Na amostra comum | ROA: conta ausente | ROA: ativo médio ≤ 0 | Crescimento: conta ausente | Crescimento: receita em t−1 ≤ 0 | Sem alavancagem |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2.354 | 2.239 | 2.338 | 2.225 | 2.204 | 115 | 0 | 11 | 5 | 34 |
| 2012 | 2.733 | 2.577 | 2.721 | 2.565 | 2.549 | 156 | 0 | 10 | menos de 5 | 23 |
| 2013 | 2.754 | 2.612 | 2.744 | 2.603 | 2.583 | 142 | 0 | 9 | menos de 5 | 30 |
| 2014 | 2.730 | 2.618 | 2.727 | 2.615 | 2.597 | 112 | 0 | menos de 5 | menos de 5 | 24 |
| 2015 | 2.620 | 2.517 | 2.607 | 2.505 | 2.480 | 103 | 0 | 11 | menos de 5 | 32 |
| 2016 | 2.447 | 2.353 | 2.440 | 2.346 | 2.320 | 94 | 0 | 6 | menos de 5 | 32 |
| 2017 | 2.452 | 2.399 | 2.448 | 2.395 | 2.368 | 53 | 0 | menos de 5 | menos de 5 | 32 |
| 2018 | 2.491 | 2.454 | 2.481 | 2.444 | 2.417 | 37 | 0 | 8 | menos de 5 | 33 |
| 2019 | 2.319 | 2.286 | 2.311 | 2.278 | 2.256 | 33 | 0 | 6 | menos de 5 | 28 |
| 2020 | 2.393 | 2.368 | 2.384 | 2.359 | 2.339 | 25 | 0 | 6 | menos de 5 | 24 |
| 2021 | 2.575 | 2.557 | 2.569 | 2.551 | 2.533 | 18 | 0 | menos de 5 | menos de 5 | 20 |
| 2022 | 2.479 | 2.463 | 2.472 | 2.456 | 2.438 | 16 | 0 | menos de 5 | menos de 5 | 21 |
| 2023 | 2.358 | 2.347 | 2.353 | 2.342 | 2.327 | 11 | 0 | menos de 5 | menos de 5 | 17 |
| 2024 | 2.279 | 2.270 | 2.274 | 2.265 | 2.257 | 9 | 0 | menos de 5 | menos de 5 | 8 |

Na amostra comum, em cada decil (do menor para o maior, dentro de cada exercício), a fração em alerta do R2a e o percentil médio da C1:

| Decis de | Decil | Empresa-anos | Em alerta do R2a | Percentil médio da C1 |
| --- | ---: | ---: | ---: | ---: |
| ROA | 1 | 3.371 | 35,98% | 67,8 |
| ROA | 2 | 3.368 | 14,01% | 69,0 |
| ROA | 3 | 3.363 | 8,18% | 67,6 |
| ROA | 4 | 3.367 | 6,92% | 67,4 |
| ROA | 5 | 3.369 | 5,55% | 69,0 |
| ROA | 6 | 3.362 | 4,67% | 69,8 |
| ROA | 7 | 3.366 | 4,69% | 71,6 |
| ROA | 8 | 3.364 | 3,45% | 71,9 |
| ROA | 9 | 3.367 | 4,13% | 73,4 |
| ROA | 10 | 3.371 | 6,53% | 77,3 |
| crescimento das vendas | 1 | 3.371 | 29,49% | 78,8 |
| crescimento das vendas | 2 | 3.368 | 10,12% | 70,7 |
| crescimento das vendas | 3 | 3.363 | 6,75% | 69,2 |
| crescimento das vendas | 4 | 3.367 | 5,41% | 69,6 |
| crescimento das vendas | 5 | 3.369 | 5,34% | 70,2 |
| crescimento das vendas | 6 | 3.362 | 5,26% | 70,4 |
| crescimento das vendas | 7 | 3.366 | 5,02% | 70,6 |
| crescimento das vendas | 8 | 3.364 | 6,45% | 70,4 |
| crescimento das vendas | 9 | 3.367 | 8,58% | 70,5 |
| crescimento das vendas | 10 | 3.371 | 11,69% | 64,3 |

Na amostra comum, a correlação de Spearman dentro de cada exercício (a mediana entre os exercícios, com a menor e a maior):

| Sinal | Com | Exercícios | Mediana | Menor | Maior |
| --- | --- | ---: | ---: | ---: | ---: |
| R2a | ROA | 14 | -0,02 | -0,07 | 0,04 |
| R2a | crescimento das vendas | 14 | -0,22 | -0,30 | -0,19 |
| C1 | ROA | 14 | 0,01 | -0,04 | 0,05 |
| C1 | crescimento das vendas | 14 | -0,08 | -0,14 | 0,02 |

Limites (da ficha): os exercícios já foram vistos; dez decis são um controle grosso; as definições são as da confirmação, sem teste de sensibilidade; são muitas medidas, sem correção para comparações múltiplas; a amostra comum deixa de fora as empresa-anos sem t−1, com a receita em t−1 ausente ou ≤ 0 e com o ativo médio ≤ 0. A DR descreve associação, não causa, e a ausência do desfecho não prova ausência de problema.
