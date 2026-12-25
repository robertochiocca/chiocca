# Resultado do BR-EXP-004: a dívida escondida e o atraso a fornecedor, injetados por nós

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-004-v1.json` ([ficha BR-EXP-004, versão 1](../BR-EXP-004-v1.md), com o desenho aprovado por Roberto em 25/12/2026). A pergunta: quanto uma companhia precisa esconder de dívida, ou atrasar a fornecedor, para cada sinal do v1 disparar? As injeções são nossas, nos números entregues de 2010 a 2023, dentro do lacre do produto. Nenhum caso nem republicação é lido, e um alerta não é acusação. O resultado não escolhe, não descarta e não muda sinal nenhum.

## A hipótese

**A hipótese depende do que se chama de reagir.** Em algumas marcas, o juro implícito só responde com 40% da dívida declarada escondida ou mais; em outras, responde com menos.

O desenho não diz o que é reagir nem o que é uma parte grande. Por isso são três marcas: 1 em cada 10, 1 em cada 4 e metade das empresa-anos que não disparavam o juro implícito passam a disparar. Grande, aqui, é 40% da dívida declarada ou mais. A tabela traz a menor parte escondida, entre as cinco testadas, que chega a cada marca.

| Passam a disparar | Escondendo por um ano | Por dois anos seguidos |
| --- | --- | --- |
| 1 em cada 10 | 20% | 20% |
| 1 em cada 4 | 60% | 40% |
| metade | 80% | 40% |

## A dívida escondida e o juro implícito

Uma parte da dívida declarada passa das linhas de empréstimos para outro passivo, e a despesa financeira fica igual. Por um ano, só em t. Por dois anos seguidos, em t−1 e em t, e o alerta é o do segundo ano. São 5.955 empresa-anos com dívida nos dois anos; 3.583 delas não disparavam o juro implícito.

| Parte escondida | 1 ano: passam a disparar | 1 ano: das que não disparavam | 1 ano: intervalo de 95% | 2 anos: passam a disparar | 2 anos: das que não disparavam | 2 anos: intervalo de 95% |
| --- | --- | --- | --- | --- | --- | --- |
| 10% | 177 | 4,94% | [4,14%; 5,79%] | 347 | 9,68% | [8,45%; 10,97%] |
| 20% | 384 | 10,72% | [9,40%; 12,11%] | 803 | 22,41% | [20,34%; 24,54%] |
| 40% | 847 | 23,64% | [21,50%; 25,81%] | 1.902 | 53,08% | [49,84%; 56,24%] |
| 60% | 1.414 | 39,46% | [36,60%; 42,30%] | 2.847 | 79,46% | [76,55%; 82,24%] |
| 80% | 2.028 | 56,60% | [53,37%; 59,73%] | 3.218 | 89,81% | [87,65%; 91,85%] |

## A dívida escondida e os outros sinais

O desenho diz "outro passivo" sem dizer qual, e isso muda os outros sinais. Por isso saem os três destinos. O juro implícito é igual nos três. O DPO só muda quando a dívida vai para fornecedores, como no risco sacado. O M-score só muda quando ela vai para o não circulante, porque aí ela sai da conta de endividamento dele (a LVGI, que só tem o passivo circulante e os empréstimos de longo prazo). O DPO e o M-score comparam t com t−1: por dois anos seguidos, os dois lados têm a injeção, e o sinal pode até cair.

| Outro passivo | Anos | Parte escondida | DPO: passam | DPO: deixam | M-score: passam | M-score: deixam | v1: passam | v1: das que não disparavam | v1: deixam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| não circulante | 1 | 10% | 0 | 0 | 23 | 0 | 157 | 5,42% | 0 |
| não circulante | 1 | 20% | 0 | 0 | 38 | 0 | 336 | 11,59% | 0 |
| não circulante | 1 | 40% | 0 | 0 | 84 | 0 | 742 | 25,60% | 0 |
| não circulante | 1 | 60% | 0 | 0 | 131 | 0 | 1.224 | 42,24% | 0 |
| não circulante | 1 | 80% | 0 | 0 | 181 | 0 | 1.707 | 58,90% | 0 |
| não circulante | 2 | 10% | 0 | 0 | menos de 5 | menos de 5 | 286 | 9,87% | menos de 5 |
| não circulante | 2 | 20% | 0 | 0 | 7 | menos de 5 | 672 | 23,19% | menos de 5 |
| não circulante | 2 | 40% | 0 | 0 | 11 | menos de 5 | 1.578 | 54,45% | menos de 5 |
| não circulante | 2 | 60% | 0 | 0 | 15 | 5 | 2.349 | 81,06% | 0 |
| não circulante | 2 | 80% | 0 | 0 | 22 | 17 | 2.622 | 90,48% | 0 |
| circulante | 1 | 10% | 0 | 0 | 0 | 0 | 142 | 4,90% | 0 |
| circulante | 1 | 20% | 0 | 0 | 0 | 0 | 310 | 10,70% | 0 |
| circulante | 1 | 40% | 0 | 0 | 0 | 0 | 694 | 23,95% | 0 |
| circulante | 1 | 60% | 0 | 0 | 0 | 0 | 1.164 | 40,17% | 0 |
| circulante | 1 | 80% | 0 | 0 | 0 | 0 | 1.657 | 57,18% | 0 |
| circulante | 2 | 10% | 0 | 0 | 0 | 0 | 283 | 9,77% | 0 |
| circulante | 2 | 20% | 0 | 0 | 0 | 0 | 667 | 23,02% | 0 |
| circulante | 2 | 40% | 0 | 0 | 0 | 0 | 1.572 | 54,24% | 0 |
| circulante | 2 | 60% | 0 | 0 | 0 | 0 | 2.345 | 80,92% | 0 |
| circulante | 2 | 80% | 0 | 0 | 0 | 0 | 2.618 | 90,34% | 0 |
| fornecedores | 1 | 10% | 2.680 | 0 | 0 | 0 | 1.876 | 64,73% | 0 |
| fornecedores | 1 | 20% | 3.725 | 0 | 0 | 0 | 2.427 | 83,75% | 0 |
| fornecedores | 1 | 40% | 4.430 | 0 | 0 | 0 | 2.685 | 92,65% | 0 |
| fornecedores | 1 | 60% | 4.670 | 0 | 0 | 0 | 2.751 | 94,93% | 0 |
| fornecedores | 1 | 80% | 4.782 | 0 | 0 | 0 | 2.779 | 95,89% | 0 |
| fornecedores | 2 | 10% | 403 | 68 | 0 | 0 | 531 | 18,32% | 36 |
| fornecedores | 2 | 20% | 651 | 90 | 0 | 0 | 1.002 | 34,58% | 38 |
| fornecedores | 2 | 40% | 987 | 109 | 0 | 0 | 1.897 | 65,46% | 27 |
| fornecedores | 2 | 60% | 1.231 | 121 | 0 | 0 | 2.510 | 86,61% | 15 |
| fornecedores | 2 | 80% | 1.389 | 130 | 0 | 0 | 2.704 | 93,31% | 7 |

## O atraso a fornecedor

Fornecedores sobem o equivalente a alguns dias do custo de t, e o caixa sobe o mesmo valor. O caixa operacional também sobe, porque pagar a fornecedor é uma saída operacional. O salto do DPO sobe exatamente os dias injetados e dispara quando chega ao percentil 90 do exercício. O juro implícito não muda. O M-score tende a cair, porque o lucro fica com mais caixa por trás, e quem disparava pode deixar de disparar. São 6.442 empresa-anos com fornecedores e custo.

| Dias | DPO: passam | DPO: das que não disparavam | DPO: intervalo de 95% | M-score: passam | M-score: deixam | v1: passam | v1: das que não disparavam | v1: deixam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 124 | 2,18% | [1,80%; 2,57%] | 0 | 28 | 65 | 2,02% | 11 |
| 10 | 293 | 5,14% | [4,54%; 5,76%] | 0 | 55 | 152 | 4,74% | 18 |
| 20 | 1.046 | 18,35% | [17,36%; 19,36%] | 0 | 94 | 589 | 18,35% | 30 |
| 30 | 2.663 | 46,72% | [45,51%; 47,93%] | 0 | 143 | 1.553 | 48,38% | 33 |
| 60 | 5.028 | 88,21% | [86,91%; 89,44%] | 0 | 231 | 2.850 | 88,79% | 17 |

Contagens de 1 a 4 aparecem como "menos de 5", e — marca a fração que as revelaria. O intervalo é o de 10.000 reamostragens de companhias (semente `20261225`).

## Quem recebeu as injeções

O universo é o do BR-EXP-001: 6.710 empresa-anos não financeiras avaliadas pelo v1, de 908 companhias. Antes das injeções, 3.347 disparavam o v1, 2.528 o juro implícito, 810 o M-score e 641 o DPO. A dívida escondida vale em 5.955 empresa-anos, de 841 companhias, e o atraso em 6.442, de 873. Ficam de fora:

- Da dívida escondida: 0 sem uma das linhas de empréstimos em t ou em t−1; 6 com empréstimo negativo; 582 sem dívida em t; 167 sem dívida em t−1; 0 com um saldo que ficaria negativo.
- Do atraso: 0 sem fornecedores ou custo em t; 268 com custo zero em t; 0 com fornecedores negativos em t.

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha.
- A execução limpa é a do estudo 1, em cada exercício e empresa-ano por empresa-ano, nas 6.938 não financeiras: cada sinal e cada alerta.
- A injeção de zero devolve cada sinal e cada alerta, exatamente.
- O que não podia mudar não mudou: na dívida escondida, o DPO e o M-score nos destinos em que não entram e o juro implícito entre os três destinos; no atraso, o juro implícito.

## O que este resultado não diz

Ele mostra o que cada sinal enxerga nestas injeções, e não quantas manipulações de verdade ele encontra. A despesa financeira fica igual por desenho; quem também esconde o juro não aparece aqui. As injeções entram uma de cada vez, com os limites da população sem injeção. Os outros limites estão na ficha.

## Execução

Commit `05d0d70fe3cc1217b3bd441380be842d092d1506`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 25/12/2026 07:22 UTC a 25/12/2026 07:25 UTC. As entradas e os SHA-256 estão no JSON.
