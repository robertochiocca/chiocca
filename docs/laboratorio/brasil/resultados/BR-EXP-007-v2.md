# Resultado do BR-EXP-007: a virada do ano que os trimestres mostram, com 10% de alertas por exercício

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-007-v2.json` ([ficha BR-EXP-007, versão 2](../BR-EXP-007-v2.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das empresa-anos em alerta em cada exercício, quem mais arruma o balanço só para a foto do fim do ano tem mais problema no documento depois? O problema é a DFP entregue de novo, um atraso ou um aviso, nos 12 meses depois do corte. A DFP entregue de novo só por forma não conta ([regra](../../../regra-dos-motivos.md)). Tudo dentro do lacre do produto (versões entregues até 31/12/2024). Um problema no documento não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## A resposta

**A escolhida não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata “a dívida que some” não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.

| Condição | Medida | O que se pedia | Cumpriu |
| --- | --- | --- | --- |
| (1) ligada ao problema no documento dentro dos decis de alavancagem | DR de +3,74 p.p., z de 1,85 | z de 1,645 ou mais | sim |
| (2) precisão acima da regra boba | +2,98 p.p., limite inferior de -0,65 p.p. | limite inferior acima de zero | não |
| (3) precisão acima do histórico de problemas | +0,47 p.p., limite inferior de -3,71 p.p. | limite inferior acima de zero | não |
| a (1), só entre as que nunca tinham tido o problema | DR de +3,85 p.p., z de 1,30 | z de 1,645 ou mais | não |

A DR é a taxa de acontecimentos das em alerta menos a das outras, dentro de cada decil de alavancagem do exercício, ponderada pelo tamanho do decil; z é a DR dividida pelo erro. A precisão é a parte das em alerta com problema. O erro e o limite inferior (o percentil 5) são os de 10.000 reamostragens de companhias (semente `20261225`), com o mesmo sorteio para as duas regras de cada diferença. A última linha só decide quando a (1) e a (2) valem e a (3) não.

## A escolha, em 2012 a 2016

A escolhida é a de maior precisão: “a dívida que some”. Escolher a melhor de três favorece quem teve sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.

| Regra | Em alerta | Problemas em alerta | Precisão | Alarmes por acerto | Dos problemas do período |
| --- | --- | --- | --- | --- | --- |
| a dívida que some | 198 | 18 | 9,09% | 10,0 | 11,84% |
| os fornecedores que incham | 193 | 16 | 8,29% | 11,1 | 10,53% |
| as contas a receber que incham | 188 | 13 | 6,91% | 13,5 | 8,55% |
| regra boba | 184 | 24 | 13,04% | 6,7 | 15,79% |
| histórico de problemas | 185 | 41 | 22,16% | 3,5 | 26,97% |
| sorteio com o mesmo orçamento | — | — | 7,99% | 11,5 | — |

O sorteio acerta, em média, a taxa de base: os problemas no documento divididos pelas empresa-anos (152 em 1.902). Alarmes por acerto são as em alerta sem problema divididas pelas com problema.

## A medida única, em 2018 a 2022

Só a escolhida e as duas regras a vencer foram medidas aqui, uma vez. Quem republicou o ano fica fora da conta, dos dois lados.

| Regra | Em alerta | Problemas em alerta | Precisão | Alarmes por acerto | Dos problemas do período |
| --- | --- | --- | --- | --- | --- |
| a dívida que some | 222 | 19 | 8,56% | 10,7 | 14,84% |
| regra boba | 233 | 13 | 5,58% | 16,9 | 10,16% |
| histórico de problemas | 235 | 19 | 8,09% | 11,4 | 14,84% |
| sorteio com o mesmo orçamento | — | — | 5,44% | 17,4 | — |

O sorteio acerta, em média, a taxa de base: os problemas no documento divididos pelas empresa-anos (128 em 2.352). Alarmes por acerto são as em alerta sem problema divididas pelas com problema.

## Só entre as companhias que nunca tinham tido o problema

São 1.458 empresa-anos de 472 companhias, com 69 acontecimentos. A lista pôs 137 delas em alerta e acertou 11. A diferença dentro dos decis é de +3,85 p.p., com z de 1,30.

## Quem entrou

O alerta é dado entre todas as avaliadas do exercício. Sem valor, e por isso nunca em alerta: 746 na dívida, 746 nos fornecedores e 746 nas contas a receber; falta algum dos seis trimestres, alguma das contas ou a DFP do ano anterior. A virada passou do tamanho do ativo em 105, 48 e 49 casos, em parte por número entregue na escala errada; o número entra como foi entregue.

| Exercício | Avaliadas | Alertas de cada regra | Com a medida | Já tinham tido |
| --- | --- | --- | --- | --- |
| 2012 | 427 | 43 | 334 | 98 |
| 2013 | 445 | 45 | 392 | 125 |
| 2014 | 434 | 44 | 389 | 138 |
| 2015 | 441 | 45 | 396 | 141 |
| 2016 | 432 | 44 | 391 | 147 |
| 2017 | 454 | 46 | 398 | 167 |
| 2018 | 451 | 46 | 387 | 174 |
| 2019 | 450 | 45 | 401 | 179 |
| 2020 | 544 | 55 | 491 | 195 |
| 2021 | 598 | 60 | 531 | 211 |
| 2022 | 597 | 60 | 542 | 223 |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha.
- As avaliadas e a alavancagem delas, refeita das contas lidas, são as do estudo 1.
- Os acontecimentos, antes e depois da regra dos motivos, são os das contagens públicas (`docs/acontecimentos_numeros.json`).
- Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.

## O que este resultado não diz

Os limites estão na ficha. Um atraso ou uma entrega de novo tem muitos motivos, e uma compra, uma captação ou uma venda grande perto do fim do ano também aparece como virada. São poucos acontecimentos, e só um efeito grande apareceria. Os exercícios de 2018 a 2022 já tinham sido usados com outros desfechos: nada aqui é confirmação. Depois desta medida, o problema no documento de 2018 a 2022 está gasto. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.

## Execução

Commit `71bbf31b5a0b4e3a6c67bff9be06e1cd030a9995`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 26/12/2026 19:55 UTC a 26/12/2026 20:00 UTC. As entradas e os SHA-256 estão no JSON.
