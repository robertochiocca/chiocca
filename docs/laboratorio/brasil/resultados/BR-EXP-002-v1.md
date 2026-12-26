# Resultado do BR-EXP-002: o alerta do v1 contra as republicações de 2010 a 2022

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json` ([ficha BR-EXP-002, versão 1](../BR-EXP-002-v1.md), com o desenho aprovado por Roberto em 25/12/2026). A pergunta: dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais? Exercícios de 2010 a 2022, com a DFP seguinte até a de 2023, dentro do lacre do produto (versões entregues até 31/12/2024). Republicar não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o estudo 2, a política de sinais nem o produto.

## A resposta

**Não apareceu ligação.** As companhias em alerta do v1 não têm mais quedas na DFP seguinte que as outras, além do erro da conta, nem dentro dos decis de alavancagem nem sem eles. Pela leitura escrita antes, o v3 precisa de outros sinais.

**O controle não decide.** Com 71 só aumentos, a conta não diz se o alerta se liga a eles tanto quanto às quedas.

Dentro dos decis, a taxa de quedas das em alerta menos a das outras (a DR) é de +0,58 p.p., com o intervalo de 95% de [-0,28 p.p.; +1,45 p.p.] e z de 1,32. A taxa de quedas nas 5.623 empresa-anos comparadas é de 3,01%.

## A medida principal, nas quatro formas de contar

A queda é a republicação que diminui o patrimônio ou o lucro na DFP seguinte. A DR é a média das diferenças de taxa dos decis de alavancagem, ponderada pelo tamanho de cada decil. O erro é o de 10.000 reamostragens de companhias que refazem os decis (semente `20261225`), e z é a DR dividida pelo erro. Aparece ligação se z passa de 1,645 mesmo dividido pelo maior fator, e não aparece se ele não passa nem dividido pelo menor (os fatores estão adiante).

| Forma de contar | Empresa-anos | Companhias | Em alerta | Republicações | Republicações em alerta | Estratos de fora | DR | Intervalo de 95% | z | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a da confirmação dos EUA | 5.623 | 807 | 2.816 | 169 | 93 | 0 | +0,58 p.p. | [-0,28 p.p.; +1,45 p.p.] | 1,32 | não apareceu ligação |
| sem as empresa-anos com erro de escala | 5.588 | 806 | 2.801 | 169 | 93 | 0 | +0,58 p.p. | [-0,31 p.p.; +1,46 p.p.] | 1,28 | não apareceu ligação |
| o erro de escala com folga de 0,5% | 5.623 | 807 | 2.816 | 166 | — | 0 | — | — | — | não apareceu ligação |
| cada exercício e decil como uma célula | 5.623 | 807 | 2.816 | 169 | 93 | 0 | +0,71 p.p. | [-0,20 p.p.; +1,63 p.p.] | 1,53 | não apareceu ligação |

Um estrato (o decil, o exercício ou o par dos dois) fica de fora quando todas as empresa-anos dele estão em alerta ou nenhuma está.

Na forma com —, a contagem e a DR não aparecem: comparadas com as da primeira, deixariam deduzir uma contagem de 1 a 4. A leitura dessa forma está na tabela e conta como as outras.

## Sem os decis

A mesma conta sem separar pelo endividamento: com todas as empresa-anos juntas, como na seção 7.2 do pré-registro do estudo 2, e dentro de cada exercício.

| Regra | Republicação | Comparação | Em alerta | Republicações | Republicações em alerta | Taxa em alerta | Taxa fora de alerta | DR | Intervalo de 95% | z | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | quedas | sem os decis, todas juntas | 2.816 | 169 | 93 | 3,30% | 2,71% | +0,60 p.p. | [-0,27 p.p.; +1,46 p.p.] | 1,35 | não apareceu ligação |
| v1 | quedas | sem os decis, dentro do exercício | 2.816 | 169 | 93 | 3,30% | 2,71% | +0,72 p.p. | [-0,16 p.p.; +1,60 p.p.] | 1,60 | não apareceu ligação |

## O controle: os só aumentos

Um resultado inflado aparece como queda na republicação. Se o alerta se liga aos só aumentos tanto quanto às quedas, ele mede instabilidade. Como há menos aumentos que quedas, cada DR dentro dos decis é dividida pela taxa do próprio grupo: 0,19 nas quedas e 0,41 nos só aumentos. A diferença é de -0,21, com o intervalo de 95% de [-0,78; 0,35] e z de -0,75.

| Regra | Republicação | Comparação | Em alerta | Republicações | Republicações em alerta | Taxa em alerta | Taxa fora de alerta | DR | Intervalo de 95% | z | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | só aumentos | dentro dos decis | 2.816 | 71 | 42 | 1,49% | 1,03% | +0,52 p.p. | [-0,10 p.p.; +1,14 p.p.] | 1,63 | não apareceu ligação |
| v1 | só aumentos | sem os decis, todas juntas | 2.816 | 71 | 42 | 1,49% | 1,03% | +0,46 p.p. | [-0,15 p.p.; +1,06 p.p.] | 1,49 | não apareceu ligação |
| v1 | só aumentos | sem os decis, dentro do exercício | 2.816 | 71 | 42 | 1,49% | 1,03% | +0,45 p.p. | [-0,17 p.p.; +1,08 p.p.] | 1,42 | não apareceu ligação |

## Como descrição

Nenhuma destas contas decide nada, e são muitas. A regra boba põe em alerta o decil mais endividado; por isso ela só aparece sem os decis. Nas quedas, todas juntas, a DR do v1 menos a da regra boba é de +0,68 p.p., com o intervalo de 95% de [-0,94 p.p.; +2,30 p.p.].

| Regra | Republicação | Comparação | Em alerta | Republicações | Republicações em alerta | Taxa em alerta | Taxa fora de alerta | DR | Intervalo de 95% | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | quedas e aumentos juntos | dentro dos decis | 2.816 | 240 | 135 | 4,79% | 3,74% | +1,10 p.p. | [+0,04 p.p.; +2,16 p.p.] | 2,03 |
| v1 | quedas e aumentos juntos | sem os decis, todas juntas | 2.816 | 240 | 135 | 4,79% | 3,74% | +1,05 p.p. | [-0,00 p.p.; +2,11 p.p.] | 1,96 |
| v1 | quedas e aumentos juntos | sem os decis, dentro do exercício | 2.816 | 240 | 135 | 4,79% | 3,74% | +1,17 p.p. | [+0,10 p.p.; +2,25 p.p.] | 2,14 |
| v2 | quedas | dentro dos decis | 561 | 169 | 18 | 3,21% | 2,98% | +0,01 p.p. | [-1,54 p.p.; +1,55 p.p.] | 0,01 |
| v2 | quedas | sem os decis, todas juntas | 561 | 169 | 18 | 3,21% | 2,98% | +0,23 p.p. | [-1,28 p.p.; +1,73 p.p.] | 0,29 |
| v2 | quedas | sem os decis, dentro do exercício | 561 | 169 | 18 | 3,21% | 2,98% | +0,29 p.p. | [-1,21 p.p.; +1,79 p.p.] | 0,38 |
| v2 | só aumentos | dentro dos decis | 561 | 71 | 10 | 1,78% | 1,21% | +0,91 p.p. | [-0,60 p.p.; +2,42 p.p.] | 1,18 |
| v2 | só aumentos | sem os decis, todas juntas | 561 | 71 | 10 | 1,78% | 1,21% | +0,58 p.p. | [-0,63 p.p.; +1,79 p.p.] | 0,94 |
| v2 | só aumentos | sem os decis, dentro do exercício | 561 | 71 | 10 | 1,78% | 1,21% | +0,60 p.p. | [-0,61 p.p.; +1,82 p.p.] | 0,97 |
| v2 | quedas e aumentos juntos | dentro dos decis | 561 | 240 | 28 | 4,99% | 4,19% | +0,92 p.p. | [-1,19 p.p.; +3,02 p.p.] | 0,85 |
| v2 | quedas e aumentos juntos | sem os decis, todas juntas | 561 | 240 | 28 | 4,99% | 4,19% | +0,80 p.p. | [-1,11 p.p.; +2,72 p.p.] | 0,82 |
| v2 | quedas e aumentos juntos | sem os decis, dentro do exercício | 561 | 240 | 28 | 4,99% | 4,19% | +0,89 p.p. | [-1,00 p.p.; +2,79 p.p.] | 0,92 |
| regra boba | quedas | sem os decis, todas juntas | 546 | 169 | 16 | 2,93% | 3,01% | -0,08 p.p. | [-1,55 p.p.; +1,39 p.p.] | -0,11 |
| regra boba | quedas | sem os decis, dentro do exercício | 546 | 169 | 16 | 2,93% | 3,01% | -0,03 p.p. | [-1,52 p.p.; +1,46 p.p.] | -0,04 |
| regra boba | só aumentos | sem os decis, todas juntas | 546 | 71 | menos de 5 | — | — | — | — | — |
| regra boba | só aumentos | sem os decis, dentro do exercício | 546 | 71 | menos de 5 | — | — | — | — | — |
| regra boba | quedas e aumentos juntos | sem os decis, todas juntas | 546 | 240 | — | — | — | — | — | — |
| regra boba | quedas e aumentos juntos | sem os decis, dentro do exercício | 546 | 240 | — | — | — | — | — | — |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## O que a conta conseguiria ver

Antes do cruzamento, as quedas foram sorteadas de novo dentro de cada exercício e decil, em 500 réplicas com 1.000 reamostragens cada. Sem efeito nenhum, o desvio de z é de 1,037, e z passa de 1,645 em 3,40% das réplicas; o certo seria 5%. A leitura usa os fatores de 1,000 a 1,080: o menor entre 1 e o desvio medido, e o maior entre o desvio medido e 1,08, o da confirmação dos EUA. Com o maior fator, a conta veria em 8 de 10 vezes uma DR de 1,25 p.p.: uma taxa de quedas em alerta 1,53 vezes a das outras. Um efeito menor pode existir e não aparecer aqui.

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha.
- As avaliadas e as em alerta do v1 em cada exercício são as registradas no estudo 1 (`docs/resultados_numeros.json`).
- As avaliadas e as em alerta do v2 em cada exercício são as de `docs/motor_v2_dentro_da_amostra.json`.
- A contagem das republicações é a de `docs/republicacoes_numeros.json`: 6.108 empresa-anos avaliadas, 485 sem a DFP seguinte comparável e 5.623 comparadas, de 807 companhias, com 169 quedas, 71 só aumentos e 35 erros de escala.
- Os decis e o erro da medida principal são os das funções da confirmação dos EUA, no mesmo sorteio.

Em alerta entre as comparadas: 2.816 pelo v1, 561 pelo v2 e 546 pela regra boba. Sem a alavancagem, e por isso sem decil: 0.

## O que este resultado não diz

Os limites estão na ficha. Republicar pode ser correção de erro, mudança de política contábil ou exigência do regulador ou do auditor. Quem inflou o resultado e nunca corrigiu conta como sem queda. São os mesmos exercícios em que o v1 foi medido no estudo 1 e em que o v2 foi desenvolvido: nada aqui é confirmação. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.

## Execução

Commit `1ac79c44f101999bec3092b02c91782f9c5b9f4b`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 25/12/2026 07:02 UTC a 25/12/2026 07:09 UTC. As entradas e os SHA-256 estão no JSON.
