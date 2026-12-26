# Resultado do BR-EXP-006: a conduta e o índice, medidos juntos, com 10% de alertas por exercício

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json` ([ficha BR-EXP-006, versão 2](../BR-EXP-006-v2.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das empresa-anos em alerta em cada exercício, a conduta da companhia até o corte ou o índice de pesos aprendidos acha os trimestres reapresentados para menos melhor que a regra boba e que o histórico de republicações? O trimestre para menos é o que o ITR do ano seguinte mostra com o lucro ou o patrimônio menor. A correção só por norma ou política contábil nova não conta ([regra](../../../regra-dos-motivos.md)). Tudo dentro do lacre do produto (versões entregues até 31/12/2024). Corrigir um número não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## A resposta

**A conduta não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata “a demora” não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.

**O índice não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata “o índice, com pesos iguais” não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.

Depois desta medida, o trimestre reapresentado para menos de 2018 a 2022 está gasto: nenhum outro sinal é medido contra ele.

## As condições da conduta: a demora

| Condição | Medida | O que se pedia | Cumpriu |
| --- | --- | --- | --- |
| (1) ligada ao trimestre reapresentado para menos dentro dos decis de alavancagem | DR de +3,84 p.p., z de 1,36 | z de 1,96 ou mais | não |
| (2) precisão acima da regra boba | +3,64 p.p., limite inferior de +0,14 p.p. | limite inferior acima de zero | sim |
| (3) precisão acima do histórico de republicações | +3,68 p.p., limite inferior de +0,35 p.p. | limite inferior acima de zero | sim |
| a (1), só entre as que nunca tinham republicado | DR de +3,50 p.p., z de 1,11 | z de 1,96 ou mais | não |

## As condições do índice: o índice, com pesos iguais

| Condição | Medida | O que se pedia | Cumpriu |
| --- | --- | --- | --- |
| (1) ligada ao trimestre reapresentado para menos dentro dos decis de alavancagem | DR de +1,07 p.p., z de 0,80 | z de 1,96 ou mais | não |
| (2) precisão acima da regra boba | +2,11 p.p., limite inferior de -0,85 p.p. | limite inferior acima de zero | não |
| (3) precisão acima do histórico de republicações | +2,15 p.p., limite inferior de -0,77 p.p. | limite inferior acima de zero | não |
| a (1), só entre as que nunca tinham republicado | — | z de 1,96 ou mais | não |

Como são duas medidas na mesma execução, o corte é mais duro para cada uma.

A DR é a taxa de acontecimentos das em alerta menos a das outras, dentro de cada decil de alavancagem do exercício, ponderada pelo tamanho do decil; z é a DR dividida pelo erro. A precisão é a parte das em alerta com trimestre para menos. O erro e o limite inferior (o percentil 2,5) são os de 10.000 reamostragens de companhias (semente `20261225`), com o mesmo sorteio para as duas regras de cada diferença. A última linha só decide quando a (1) e a (2) valem e a (3) não.

## A escolha da conduta, em 2011 a 2016

A escolhida é a de maior precisão: “a demora”. Escolher a melhor de três favorece quem teve sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.

| Regra | Em alerta | Trimestres para menos em alerta | Precisão | Alarmes por acerto | Dos trimestres para menos do período |
| --- | --- | --- | --- | --- | --- |
| a demora | 195 | 12 | 6,15% | 15,2 | — |
| a reentrega | 226 | 7 | 3,10% | 31,3 | — |
| as marcas juntas | 197 | 7 | 3,55% | 27,1 | — |
| regra boba | 212 | menos de 5 | — | — | — |
| histórico de republicações | 213 | 12 | 5,63% | 16,8 | — |
| sorteio com o mesmo orçamento | — | — | — | — | — |

O total deste período não aparece: comparado com o que já está publicado, deixaria deduzir uma contagem de 1 a 4.

## A medida única, em 2018 a 2022

Só as candidatas e as duas regras a vencer foram medidas aqui, uma vez, no mesmo dado. Quem republicou o ano fica fora da conta, dos dois lados.

| Regra | Em alerta | Trimestres para menos em alerta | Precisão | Alarmes por acerto | Dos trimestres para menos do período |
| --- | --- | --- | --- | --- | --- |
| a demora | 195 | 13 | 6,67% | 14,0 | 18,31% |
| o índice, com pesos iguais | 214 | 11 | 5,14% | 18,5 | 15,49% |
| regra boba | 231 | 7 | 3,03% | 32,0 | 9,86% |
| histórico de republicações | 234 | 7 | 2,99% | 32,4 | 9,86% |
| sorteio com o mesmo orçamento | — | — | 3,07% | 31,5 | — |

O sorteio acerta, em média, a taxa de base: os casos de trimestre reapresentado para menos divididos pelas empresa-anos (71 em 2.311). Alarmes por acerto são as em alerta sem trimestre para menos divididas pelas com trimestre para menos.

## Só entre as companhias que nunca tinham republicado

“a demora”: São 1.339 empresa-anos de 442 companhias, com 27 acontecimentos. A lista pôs 103 delas em alerta e acertou 5. A diferença dentro dos decis é de +3,50 p.p., com z de 1,11.

“o índice, com pesos iguais”: São 1.339 empresa-anos de 442 companhias, com 27 acontecimentos. A lista pôs 111 delas em alerta e acertou menos de 5. A diferença dentro dos decis é de —, com z de —.

## Quem entrou

O alerta é dado entre todas as avaliadas do exercício. Sem valor, e por isso nunca em alerta: 0 na demora, 0 na reentrega e 0 nas marcas juntas. No índice, de 2018 a 2022, são menos de 5: falta o lucro, o caixa operacional ou o ativo. No empate da reentrega e das marcas juntas, vale a maior demora e, depois, a maior alavancagem.

| Exercício | Avaliadas | Alertas de cada regra | Com a medida | Já tinham republicado |
| --- | --- | --- | --- | --- |
| 2011 | 427 | 43 | 349 | 23 |
| 2012 | 427 | 43 | 332 | 62 |
| 2013 | 445 | 45 | 390 | 129 |
| 2014 | 434 | 44 | 387 | 142 |
| 2015 | 441 | 45 | 392 | 141 |
| 2016 | 432 | 44 | 388 | 149 |
| 2017 | 454 | 46 | 396 | 170 |
| 2018 | 451 | 46 | 385 | 173 |
| 2019 | 450 | 45 | 399 | 196 |
| 2020 | 544 | 55 | 472 | 226 |
| 2021 | 598 | 60 | 519 | 247 |
| 2022 | 597 | 60 | 536 | 259 |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha.
- As avaliadas são as do estudo 1.
- Os acontecimentos, antes e depois da regra dos motivos, e as marcas até o corte são os das contagens públicas (`docs/acontecimentos_numeros.json`).
- O índice congelado tem o SHA-256 do resultado do BR-EXP-008.
- Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.

## O que este resultado não diz

Os limites estão na ficha. A CVM só guarda a última versão de cada ITR: quem corrigiu o trimestre entregando o próprio ITR de novo não aparece aqui. São poucos acontecimentos, e só um efeito grande apareceria. Os exercícios de 2018 a 2022 já tinham sido usados com outros desfechos: nada aqui é confirmação. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.

## Execução

Commit `76b6764fc35f0777e2f7e85eb6d7fbcdb3c3dc50`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 26/12/2026 20:44 UTC a 26/12/2026 20:50 UTC. As entradas e os SHA-256 estão no JSON.
