# Resultado do US-EXP-011: o índice de pesos iguais nos EUA

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/US-EXP-011-v1.json` ([ficha](../experimentos/US-EXP-011-v1.md) aprovada por Roberto em 26/12/2026). Usa o desfecho do estudo dos EUA nos exercícios de 2018 a 2024, já vistos: só os de 2025 em diante podem confirmar. Só agregados, sem nenhuma lista de companhias. Um alerta não é acusação.

16.894 empresa-anos avaliadas de 3.924 companhias, nos exercícios de 2018 a 2024, com 309 positivas (1,83%). Sem nota: 171. Sem alavancagem: 151.

O índice é o congelado pelo BR-EXP-008 (SHA-256 `a694fe23d599…`), na versão de pesos iguais, com as constantes dos EUA que já estavam no arquivo.

## A leitura

**Pela leitura escrita antes, o índice não acrescenta.** As duas condições: a precisão da lista do índice menos a da alavancagem tem o limite inferior em -0,18 p.p.; a DR da lista dentro dos decis de alavancagem tem o limite inferior em +1,88 p.p. Só com os dois acima de zero a leitura seria “acrescenta”.

## A lista: os 10% de cada exercício com a maior nota

Cada ordenação põe na lista as mesmas 1.692 empresa-anos em número. Um sorteio com esse tamanho acertaria 30,9 em média (1,83%). Só a primeira linha decide; as outras são descrição.

| Ordenação | Com o desfecho | Precisão | Vezes a taxa de base | Menos a da alavancagem | Limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: |
| índice de pesos iguais | 68 | 4,02% | 2,20 | +0,71 p.p. | -0,18 p.p. |
| índice sem os fornecedores | 67 | 3,96% | 2,16 | +0,65 p.p. | -0,29 p.p. |
| R2a | 59 | 3,49% | 1,91 | +0,18 p.p. | -0,64 p.p. |
| C1 | 64 | 3,78% | 2,07 | +0,47 p.p. | -0,36 p.p. |
| v1 | 49 | 2,90% | 1,58 | -0,41 p.p. | -1,14 p.p. |
| alavancagem | 56 | 3,31% | 1,81 | — | — |

## A lista do índice dentro dos decis

A DR compara, dentro de cada decil do exercício, a taxa de quem está na lista com a de quem não está. Só a dos decis de alavancagem decide.

| Decis de | Empresa-anos | Na lista | DR | Limite inferior |
| --- | ---: | ---: | ---: | ---: |
| alavancagem | 16.743 | 1.682 | +2,79 p.p. | +1,88 p.p. |
| ROA | 16.745 | 1.692 | +2,52 p.p. | +1,63 p.p. |
| crescimento das vendas | 16.844 | oculto | +2,50 p.p. | +1,61 p.p. |

## Os 5% do topo do período inteiro, só como descrição

A mesma medida do US-EXP-005 e do US-EXP-006 v2: 845 empresa-anos no topo da lista de 2018 a 2024. As linhas do R2a, da C1, do v1 e da alavancagem são as já publicadas pelo US-EXP-006 v2, conferidas antes de medir o índice.

| Ordenação | Precisão | Vezes a taxa de base | Menos a da alavancagem | Limite inferior | DR nos decis de alavancagem | Limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| índice de pesos iguais | 3,31% | 1,81 | +0,00 p.p. | -1,18 p.p. | +1,74 p.p. | +0,55 p.p. |
| R2a | 4,26% | 2,33 | +0,95 p.p. | -0,24 p.p. | +2,92 p.p. | +1,18 p.p. |
| C1 | 4,02% | 2,20 | +0,71 p.p. | -0,71 p.p. | +2,64 p.p. | +1,24 p.p. |
| v1 | 2,72% | 1,49 | -0,59 p.p. | -2,00 p.p. | +0,98 p.p. | +0,02 p.p. |
| alavancagem | 3,31% | 1,81 | — | — | — | — |

## A cobertura de cada ingrediente

Entre as 16.723 empresa-anos com nota. Um ingrediente conta zero quando falta uma conta dele, e a empresa-ano continua na medida. O caixa que não rende conta zero para todas nos EUA, por desenho.

| Ingrediente | Acima de zero | Zero com as contas | Zero por falta de conta |
| --- | ---: | ---: | ---: |
| juros acima da taxa | 4.486 | 517 | 11.720 |
| fornecedores | 7.151 | 7.385 | 2.187 |
| recebíveis | 6.975 | 7.555 | 2.193 |
| estoques | 4.298 | 6.756 | 5.669 |
| resto do lucro | 2.246 | 14.477 | 0 |
| caixa que não rende | 0 | 16.723 | 0 |

## Por exercício

Sem os acertos de cada exercício: são poucos, e a soma os revelaria.

| Exercício | Companhias | Empresa-anos | Positivas | Na lista |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 2.491 | 2.491 | 35 | 250 |
| 2019 | 2.319 | 2.319 | 28 | 232 |
| 2020 | 2.393 | 2.393 | 41 | 240 |
| 2021 | 2.575 | 2.575 | 57 | 258 |
| 2022 | 2.479 | 2.479 | 61 | 248 |
| 2023 | 2.358 | 2.358 | 61 | 236 |
| 2024 | 2.279 | 2.279 | 26 | 228 |

## O que isto não diz

O R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem ingredientes parecidos. Por isso o resultado é exploratório. A DR descreve associação, não causa. O desfecho é a companhia avisar que um balanço publicado não vale mais: a falta dele não prova que não houve problema. Nada disto vale para o Brasil.
