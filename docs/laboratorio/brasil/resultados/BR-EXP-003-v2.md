# Resultado do BR-EXP-003: três candidatas para o v3, com 10% de alertas por exercício

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json` ([ficha BR-EXP-003, versão 2](../BR-EXP-003-v2.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das empresa-anos em alerta em cada exercício, alguma das três candidatas acha as quedas melhor que a regra boba e que o histórico de republicações? A queda é a republicação que diminui o patrimônio ou o lucro na DFP seguinte. Exercícios de 2010 a 2022, com a DFP seguinte até a de 2023, dentro do lacre do produto (versões entregues até 31/12/2024). Republicar não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## A resposta

**A escolhida não venceu nem cumpriu a leitura intermediária.** Nas quedas de 2018 a 2022, a R2a não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.

| Condição | Medida | O que se pedia | Cumpriu |
| --- | --- | --- | --- |
| (1) ligada às quedas dentro dos decis de alavancagem | — | z de 1,645 ou mais | não |
| (2) precisão acima da regra boba | — | limite inferior acima de zero | não |
| (3) precisão acima do histórico de republicações | — | limite inferior acima de zero | não |
| a (1), só entre as que nunca republicaram antes | — | z de 1,645 ou mais | não |

A DR é a taxa de quedas das em alerta menos a das outras, dentro de cada decil de alavancagem do exercício, ponderada pelo tamanho do decil; z é a DR dividida pelo erro. A precisão é a parte das em alerta que teve queda. O erro e o limite inferior unilateral de 95% são os de 10.000 reamostragens de companhias (semente `20261225`), com o mesmo sorteio para as duas regras de cada diferença. A última linha só decide quando a (1) e a (2) valem e a (3) não.

## A escolha, em 2010 a 2016

A escolhida é a de maior precisão nas quedas: a R2a. Escolher a melhor de três favorece quem teve sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.

| Regra | Em alerta | Quedas em alerta | Precisão | Alarmes por acerto | Das quedas do período |
| --- | --- | --- | --- | --- | --- |
| R2a | 277 | 13 | 4,69% | 20,3 | 12,26% |
| C1 | 257 | 10 | 3,89% | 24,7 | 9,43% |
| D1 (a medida em dinheiro) | 271 | 10 | 3,69% | 26,1 | 9,43% |
| regra boba | 257 | 8 | 3,11% | 31,1 | 7,55% |
| histórico de republicações | 275 | 18 | 6,55% | 14,3 | 16,98% |
| sorteio com o mesmo orçamento | — | — | 3,85% | 25,0 | — |

O sorteio acerta, em média, a taxa de base: as quedas divididas pelas empresa-anos (106 em 2.754). Alarmes por acerto são as em alerta sem queda divididas pelas com queda.

## A medida única, em 2018 a 2022

Só a escolhida e as duas regras a vencer foram medidas aqui, uma vez. Nenhuma companhia sai desta medida.

| Regra | Em alerta | Quedas em alerta | Precisão | Alarmes por acerto | Das quedas do período |
| --- | --- | --- | --- | --- | --- |
| R2a | 243 | menos de 5 | — | — | — |
| regra boba | 245 | 7 | 2,86% | 34,0 | 13,21% |
| histórico de republicações | 254 | 5 | 1,97% | 49,8 | 9,43% |
| sorteio com o mesmo orçamento | — | — | 2,16% | 45,3 | — |

O sorteio acerta, em média, a taxa de base: as quedas divididas pelas empresa-anos (53 em 2.455). Alarmes por acerto são as em alerta sem queda divididas pelas com queda.

## Só entre as companhias que nunca republicaram antes

São 1.803 empresa-anos de 547 companhias. As outras contagens não aparecem: comparadas com as da medida única, deixariam deduzir uma contagem de 1 a 4. Se cumpriu ou não, está na primeira tabela.

## Como descrição, sem decidir nada

As mesmas medidas nos outros desfechos, em 2018 a 2022, para a R2a.

| Republicação | Em alerta | Republicações em alerta | Precisão | DR nos decis | z | Precisão menos a da regra boba | Precisão menos a do histórico |
| --- | --- | --- | --- | --- | --- | --- | --- |
| quedas e aumentos juntos | 243 | — | — | — | — | — | — |
| só aumentos | 243 | menos de 5 | — | — | — | — | — |

Partes da D1 acima de zero, entre as 6.108 avaliadas: J (juro) em 5.016, F (fornecedores) em 2.870, R (recebíveis) em 2.940 e L (lucro que não virou caixa) em 1.517.

## Quem entrou

O alerta é dado entre todas as avaliadas do exercício; a medida usa as que têm a DFP seguinte comparável. Sem valor, e por isso nunca em alerta: 331 no R2a, 0 na C1 e menos de 5 na D1.

| Exercício | Avaliadas | Alertas de cada regra | Com a DFP seguinte | Já tinham republicado |
| --- | --- | --- | --- | --- |
| 2010 | 408 | 41 | 361 | 0 |
| 2011 | 427 | 43 | 381 | 23 |
| 2012 | 427 | 43 | 394 | 41 |
| 2013 | 445 | 45 | 403 | 95 |
| 2014 | 434 | 44 | 401 | 94 |
| 2015 | 441 | 45 | 407 | 94 |
| 2016 | 432 | 44 | 407 | 100 |
| 2017 | 454 | 46 | 414 | 111 |
| 2018 | 451 | 46 | 409 | 115 |
| 2019 | 450 | 45 | 426 | 126 |
| 2020 | 544 | 55 | 512 | 138 |
| 2021 | 598 | 60 | 549 | 149 |
| 2022 | 597 | 60 | 559 | 153 |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha.
- A execução limpa é a do estudo 1, em cada exercício de 2010 a 2022 e empresa-ano por empresa-ano: cada sinal e cada alerta do v1.
- A contagem das republicações é a de `docs/republicacoes_numeros.json`.
- Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.

## O que este resultado não diz

Os limites estão na ficha. São poucos eventos, e só um efeito grande apareceria. Quem inflou o resultado e nunca corrigiu conta como alarme falso. Os exercícios de 2018 a 2022 já tinham sido usados com o v1, o v2 e a regra boba: nada aqui é confirmação. Depois desta medida, a republicação anual de 2018 a 2022 está gasta. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.

## Execução

Commit `eb918c3b9359a588db3b725762c39b644d378fbb`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 25/12/2026 15:14 UTC a 25/12/2026 15:18 UTC. As entradas e os SHA-256 estão no JSON.
