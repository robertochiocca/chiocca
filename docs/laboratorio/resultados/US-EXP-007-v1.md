# Resultado do US-EXP-007, versão 1: a linha de base no estilo Bao, um logit nos itens brutos

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_007 --documentos` a partir de `US-EXP-007-v1.json`. Só agregados, sem nenhuma lista de companhias; os coeficientes são do modelo, não de uma companhia. O modelo é caixa-preta para quem lê o alerta e nunca entra no produto nem mexe nos motores. O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. O desfecho é a republicação declarada (8-K, item 4.02); um alerta não é acusação. Não é comparável com os números de Bao e outros (2020): outro desfecho, outro período, outra fonte, sem o preço e outro modelo.

**Universo:** as avaliadas pelo v1 de 2011 a 2024 (34.984 empresa-anos, 5.959 companhias, 676 positivas), com 27 itens de Bao e outros (2020), sem o preço de fechamento, da versão pública no corte de cada empresa-ano, pelo mapa congelado e pelas tags da ficha, com o sinal do XBRL. O log com sinal item a item, o item ausente em zero com um indicador de ausência por item e a padronização pelo treino; um logit com penalidade L2, o intercepto sem penalidade.

## A escolha da penalidade (2011 a 2016)

**Treino e escolha (2011 a 2016; 15.638 empresa-anos, 4.207 companhias, 326 positivas).** Um rótulo só entra no treino se a janela dele fechou antes do primeiro corte do período de medida: a última janela da escolha fecha em 30/04/2018 e o primeiro corte da medida é 31/05/2018; 0 empresa-anos de 2011 a 2016 ficaram fora do treino por essa regra. A validação cruzada usa 5 dobras por companhia (todas as empresa-anos de uma companhia na mesma dobra). A menor perda logarítmica média fora da dobra escolhe; o empate fica com o λ maior. A precisão nos 5% do topo das dobras é só descrição (ajuste de Roberto de 07/12/2026).

| λ | perda logarítmica média fora da dobra | deviance somada nas dobras | precisão nos 5% do topo das dobras (descrição) | escolhido |
| ---: | ---: | ---: | ---: | --- |
| 0,01 | 0,10076 | 3.151,3 | 2,68% (21 de 784) | não |
| 0,1 | 0,10075 | 3.150,9 | 2,68% (21 de 784) | não |
| 1 | 0,10063 | 3.147,4 | 2,68% (21 de 784) | não |
| 10 | 0,10010 | 3.130,7 | 3,06% (24 de 784) | não |
| 100 | 0,09946 | 3.110,7 | 3,32% (26 de 784) | sim |

**O modelo final:** reestimado com λ = 100 em todas as empresa-anos do treino, em 9 passos de Newton, e aplicado uma única vez a 2018 a 2024; não há ajuste depois da medida. Colunas constantes no treino, que só são centradas: `ausente_sale`.

## A medida única (2018 a 2024)

**Medida única (2018 a 2024; 16.894 empresa-anos, 3.924 companhias, 309 positivas).** Bootstrap por companhia, limite inferior unilateral de 95%. As linhas de base são descrição; o sorteio é o esperado (a taxa do desfecho no período), sem semente.

| Ordenação | precisão 1% | precisão 5% | precisão 10% | lift 5% | diferença de precisão nos 5% contra a alavancagem | limite inferior | DR nos decis de alavancagem do topo de 5% | limite inferior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| logit nos itens brutos | 4,14% | 3,20% | 3,20% | 1,75 | -0,12 p.p. | -1,30 p.p. | +1,57 p.p. | +0,18 p.p. |
| alavancagem | 2,37% | 3,31% | 3,31% | 1,81 | — | — | — | — |
| R2a (US-EXP-006 v2) | 4,73% | 4,26% | 3,61% | 2,33 | +0,95 p.p. | -0,24 p.p. | +2,92 p.p. | +1,18 p.p. |
| C1 (US-EXP-005) | 2,96% | 4,02% | 3,79% | 2,20 | +0,71 p.p. | -0,71 p.p. | +2,64 p.p. | +1,24 p.p. |
| variante (d) do M-score (US-EXP-008) | 2,96% | 3,67% | 3,02% | 2,01 | +0,36 p.p. | -1,07 p.p. | +2,15 p.p. | +0,97 p.p. |
| v1 | 2,37% | 2,72% | 2,90% | 1,49 | -0,59 p.p. | -2,00 p.p. | +0,98 p.p. | +0,02 p.p. |
| histórico de 4.02 | 2,37% | 3,31% | 2,78% | 1,81 | +0,00 p.p. | -1,18 p.p. | +0,47 p.p. | -0,69 p.p. |
| sorteio (esperado) | 1,83% | 1,83% | 1,83% | 1,00 | — | — | — | — |

Como descrição escrita antes, a DR dentro dos decis do Z'' de Altman do topo de 5% do logit em 2018 a 2024 é +0,25 p.p. (limite inferior -0,97 p.p.).

**Pelo critério escrito antes, a ordenação do logit não acrescenta informação além do endividamento.**

## Descrições

**O NDCG@k** (relevância 0 ou 1 e desconto 1 ÷ log2(posição + 1), a função congelada do estudo 2), como em Bao e outros e na nota de Gow; não entra em nenhuma decisão. O do sorteio é o esperado.

| Ordenação | NDCG@1% | NDCG@2% | NDCG@3% |
| --- | ---: | ---: | ---: |
| logit nos itens brutos | 0,039 | 0,030 | 0,044 |
| alavancagem | 0,025 | 0,024 | 0,040 |
| R2a (US-EXP-006 v2) | 0,038 | 0,040 | 0,064 |
| C1 (US-EXP-005) | 0,026 | 0,029 | 0,050 |
| variante (d) do M-score (US-EXP-008) | 0,027 | 0,043 | 0,067 |
| v1 | 0,021 | 0,026 | 0,040 |
| histórico de 4.02 | 0,018 | 0,033 | 0,050 |
| sorteio (esperado) | 0,018 | 0,020 | 0,027 |

**A sobreposição, sem o desfecho:** das 845 empresa-anos do topo de 5% do logit em 2018 a 2024, 22,13% também estão no topo de 5% da C1 e 23,08% no do R2a.

**Os coeficientes padronizados do modelo final** (λ = 100; o intercepto é -4,002): o do log com sinal de cada item e o do indicador de ausência, nas colunas padronizadas pelo treino. Descrevem o modelo, não uma companhia, e não dizem qual item importa para uma companhia; com itens correlacionados e a penalidade, o sinal de um coeficiente isolado não tem leitura causal.

| Item | log com sinal | indicador de ausência |
| --- | ---: | ---: |
| `act` | -0,022 | 0,060 |
| `ap` | -0,029 | 0,026 |
| `at` | -0,011 | -0,066 |
| `ceq` | -0,007 | 0,006 |
| `che` | -0,114 | -0,002 |
| `cogs` | 0,013 | -0,042 |
| `csho` | 0,048 | -0,004 |
| `dlc` | -0,014 | 0,003 |
| `dltis` | -0,035 | 0,009 |
| `dltt` | 0,026 | -0,061 |
| `dp` | -0,055 | -0,030 |
| `ib` | -0,041 | 0,043 |
| `invt` | 0,008 | 0,018 |
| `ivao` | -0,048 | -0,015 |
| `ivst` | -0,115 | -0,111 |
| `lct` | -0,034 | -0,028 |
| `lt` | -0,071 | 0,024 |
| `ni` | -0,055 | 0,005 |
| `ppegt` | 0,018 | 0,007 |
| `pstk` | 0,105 | 0,047 |
| `re` | -0,154 | 0,058 |
| `rect` | -0,021 | 0,026 |
| `sale` | -0,030 | — |
| `sstk` | 0,011 | -0,052 |
| `txp` | 0,011 | -0,057 |
| `txt` | -0,137 | -0,075 |
| `xint` | -0,005 | -0,010 |

**A cobertura de cada item no universo, por exercício** (a fração das empresa-anos com o item; sem o desfecho). A tag não prova o mesmo conceito do Compustat.

| Item | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `act` | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `ap` | 96% | 96% | 96% | 96% | 96% | 96% | 96% | 96% | 96% | 96% | 97% | 97% | 96% | 96% |
| `at` | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `ceq` | 98% | 99% | 98% | 98% | 98% | 98% | 98% | 98% | 98% | 98% | 98% | 98% | 99% | 99% |
| `che` | 96% | 95% | 95% | 96% | 95% | 95% | 95% | 94% | 92% | 92% | 91% | 88% | 87% | 86% |
| `cogs` | 88% | 89% | 89% | 89% | 89% | 89% | 90% | 89% | 90% | 90% | 90% | 90% | 90% | 89% |
| `csho` | 71% | 71% | 71% | 72% | 72% | 72% | 73% | 72% | 72% | 73% | 73% | 73% | 73% | 72% |
| `dlc` | 48% | 47% | 46% | 47% | 49% | 48% | 48% | 47% | 47% | 47% | 45% | 44% | 44% | 44% |
| `dltis` | 25% | 25% | 27% | 27% | 29% | 29% | 27% | 27% | 27% | 26% | 25% | 23% | 23% | 20% |
| `dltt` | 55% | 54% | 55% | 55% | 56% | 57% | 58% | 58% | 58% | 56% | 54% | 53% | 54% | 54% |
| `dp` | 95% | 95% | 94% | 94% | 94% | 93% | 93% | 93% | 93% | 91% | 91% | 91% | 91% | 91% |
| `ib` | 92% | 91% | 91% | 91% | 91% | 91% | 93% | 94% | 94% | 95% | 96% | 96% | 96% | 96% |
| `invt` | 77% | 78% | 76% | 76% | 76% | 75% | 75% | 72% | 73% | 72% | 71% | 72% | 71% | 71% |
| `ivao` | 7% | 7% | 7% | 7% | 6% | 6% | 6% | 6% | 6% | 6% | 6% | 6% | 6% | 6% |
| `ivst` | 18% | 17% | 16% | 17% | 17% | 16% | 16% | 15% | 16% | 15% | 15% | 18% | 19% | 19% |
| `lct` | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 100% | 100% | 100% | 100% | 100% | 100% |
| `lt` | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 100% |
| `ni` | 95% | 94% | 95% | 96% | 96% | 96% | 98% | 99% | 99% | 99% | 99% | 99% | 100% | 100% |
| `ppegt` | 18% | 17% | 16% | 14% | 14% | 14% | 13% | 13% | 11% | 10% | 8% | 8% | 7% | 7% |
| `pstk` | 23% | 27% | 30% | 32% | 32% | 32% | 33% | 33% | 34% | 35% | 36% | 38% | 38% | 38% |
| `re` | 95% | 95% | 95% | 95% | 96% | 96% | 96% | 97% | 97% | 97% | 98% | 98% | 98% | 98% |
| `rect` | 90% | 89% | 88% | 89% | 89% | 89% | 89% | 89% | 88% | 87% | 88% | 87% | 86% | 86% |
| `sale` | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `sstk` | 30% | 28% | 27% | 29% | 27% | 28% | 28% | 26% | 26% | 28% | 29% | 29% | 24% | 23% |
| `txp` | 23% | 23% | 22% | 21% | 20% | 19% | 20% | 19% | 19% | 18% | 17% | 17% | 17% | 17% |
| `txt` | 85% | 84% | 85% | 86% | 86% | 86% | 87% | 87% | 88% | 87% | 87% | 88% | 89% | 89% |
| `xint` | 74% | 72% | 71% | 69% | 69% | 68% | 67% | 66% | 65% | 65% | 64% | 62% | 62% | 63% |
| empresa-anos | 2.354 | 2.733 | 2.754 | 2.730 | 2.620 | 2.447 | 2.452 | 2.491 | 2.319 | 2.393 | 2.575 | 2.479 | 2.358 | 2.279 |

**Detalhes de implementação, que a ficha não fixa:** o objetivo do logit é −Σ log-verossimilhança + (λ ÷ 2) × ‖β‖², sem o intercepto na penalidade, e o Newton para quando nenhum coeficiente muda mais de 10⁻¹⁰ (no máximo 100 passos); o item ausente vale zero depois do log com sinal, e as colunas (itens e indicadores) são padronizadas pela média e pelo desvio populacional de todas as linhas do treino (o da dobra, na validação); as dobras sorteiam os CIK em ordem crescente com a semente da ficha, e a dobra é a posição na permutação módulo 5; o empate na perda é uma diferença relativa de no máximo 10⁻¹²; a precisão das dobras soma as positivas do topo de 5% de cada dobra de validação (com o desempate pelo CIK e pelo exercício) e divide pela soma dos topos.
