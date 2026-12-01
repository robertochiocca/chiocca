# Resultado do US-EXP-008, versão 1: o M-score com cobertura ampliada

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_008 --documentos` a partir de `US-EXP-008-v1.json`. A parte 1 não usa o desfecho; as partes 2 e 3 usam (o 8-K com o item 4.02 nos 12 meses depois do corte). O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. Nada é chamado de fraude.

**Conferência:** o M-score refeito das contas do mapa congelado, sem completar nada, bate com o da tabela em cada empresa-ano, e as contagens registradas do EUA-03 (50.255 não financeiras, 8.406 com o M-score calculável) também; com o desfecho, o universo e as DR registradas do v1, do v2 e da regra boba batem com `docs/eua_resultado.json`, e a C1 refeita tem as precisões do US-EXP-005.

## Parte 1: a cobertura do M-score, sem o desfecho (2011 a 2024)

| Universo | empresa-anos | companhias | M-score congelado | (a) mesmo conceito | (b) e dívida zero | (c) e valores neutros | (d) (b) e (c) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| avaliadas pelo v1 | 34.984 | 5.959 | 8.406 (24,03%) | 10.607 (30,32%) | 13.833 (39,54%) | 13.977 (39,95%) | 17.996 (51,44%) |
| não financeiras | 50.255 | 8.088 | 8.406 (16,73%) | 10.734 (21,36%) | 14.347 (28,55%) | 14.355 (28,56%) | 18.926 (37,66%) |

Células em "outros": 0; células suprimidas (menos de 5 companhias): 0.

| Universo | (a) mesmo conceito | (b) e dívida zero | (c) e valores neutros | (d) (b) e (c) |
| --- | ---: | ---: | ---: | ---: |
| avaliadas pelo v1 | 2.201 | 5.427 | 5.571 | 9.590 |
| não financeiras | 2.328 | 5.941 | 5.949 | 10.520 |

Empresa-anos sem o M-score congelado que passam a ter o M-score em cada variante.

### Por quintil de tamanho (ativo total, dentro do exercício)

| Quintil | empresa-anos | companhias | M-score congelado | (a) mesmo conceito | (b) e dívida zero | (c) e valores neutros | (d) (b) e (c) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 10.028 | 2.872 | 234 (2,33%) | 425 (4,24%) | 1.056 (10,53%) | 617 (6,15%) | 1.666 (16,61%) |
| 2 | 10.018 | 2.470 | 895 (8,93%) | 1.500 (14,97%) | 2.773 (27,68%) | 1.959 (19,55%) | 3.503 (34,97%) |
| 3 | 10.018 | 2.261 | 1.471 (14,68%) | 2.136 (21,32%) | 3.259 (32,53%) | 2.757 (27,52%) | 4.012 (40,05%) |
| 4 | 10.018 | 1.930 | 2.706 (27,01%) | 3.223 (32,17%) | 3.693 (36,86%) | 4.245 (42,37%) | 4.816 (48,07%) |
| 5 | 10.024 | 1.324 | 3.100 (30,93%) | 3.450 (34,42%) | 3.566 (35,57%) | 4.777 (47,66%) | 4.929 (49,17%) |
| sem ativo | 149 | 94 | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) |

Células em "outros": 0; células suprimidas (menos de 5 companhias): 0.

### Por exercício

| Exercício | empresa-anos | companhias | M-score congelado | (a) mesmo conceito | (b) e dívida zero | (c) e valores neutros | (d) (b) e (c) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 3.386 | 3.386 | 589 (17,40%) | 717 (21,18%) | 962 (28,41%) | 906 (26,76%) | 1.212 (35,79%) |
| 2012 | 3.928 | 3.928 | 687 (17,49%) | 854 (21,74%) | 1.149 (29,25%) | 1.047 (26,65%) | 1.406 (35,79%) |
| 2013 | 3.940 | 3.939 | 702 (17,82%) | 881 (22,36%) | 1.166 (29,59%) | 1.092 (27,72%) | 1.438 (36,50%) |
| 2014 | 3.940 | 3.936 | 697 (17,69%) | 885 (22,46%) | 1.179 (29,92%) | 1.108 (28,12%) | 1.463 (37,13%) |
| 2015 | 3.768 | 3.767 | 681 (18,07%) | 869 (23,06%) | 1.138 (30,20%) | 1.073 (28,48%) | 1.402 (37,21%) |
| 2016 | 3.487 | 3.486 | 649 (18,61%) | 821 (23,54%) | 1.063 (30,48%) | 1.027 (29,45%) | 1.330 (38,14%) |
| 2017 | 3.454 | 3.453 | 677 (19,60%) | 861 (24,93%) | 1.133 (32,80%) | 1.079 (31,24%) | 1.410 (40,82%) |
| 2018 | 3.529 | 3.528 | 670 (18,99%) | 839 (23,77%) | 1.105 (31,31%) | 1.081 (30,63%) | 1.420 (40,24%) |
| 2019 | 3.278 | 3.278 | 590 (18,00%) | 749 (22,85%) | 982 (29,96%) | 1.014 (30,93%) | 1.307 (39,87%) |
| 2020 | 3.437 | 3.437 | 535 (15,57%) | 687 (19,99%) | 887 (25,81%) | 1.005 (29,24%) | 1.261 (36,69%) |
| 2021 | 3.734 | 3.734 | 524 (14,03%) | 708 (18,96%) | 923 (24,72%) | 1.068 (28,60%) | 1.364 (36,53%) |
| 2022 | 3.631 | 3.631 | 489 (13,47%) | 650 (17,90%) | 915 (25,20%) | 1.001 (27,57%) | 1.354 (37,29%) |
| 2023 | 3.441 | 3.441 | 462 (13,43%) | 616 (17,90%) | 887 (25,78%) | 947 (27,52%) | 1.310 (38,07%) |
| 2024 | 3.302 | 3.301 | 454 (13,75%) | 597 (18,08%) | 858 (25,98%) | 907 (27,47%) | 1.249 (37,83%) |

Células em "outros": 0; células suprimidas (menos de 5 companhias): 0.

### Por setor (SIC de 2 dígitos)

| Setor | empresa-anos | companhias | M-score congelado | (a) mesmo conceito | (b) e dívida zero | (c) e valores neutros | (d) (b) e (c) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 01 | 190 | 44 | 71 (37,37%) | 75 (39,47%) | 97 (51,05%) | 94 (49,47%) | 119 (62,63%) |
| 07 | 103 | 19 | 20 (19,42%) | 21 (20,39%) | 24 (23,30%) | 31 (30,10%) | 36 (34,95%) |
| 09 | 26 | 6 | 1 (3,85%) | 7 (26,92%) | 7 (26,92%) | 14 (53,85%) | 14 (53,85%) |
| 10 | 348 | 103 | 33 (9,48%) | 35 (10,06%) | 38 (10,92%) | 53 (15,23%) | 69 (19,83%) |
| 12 | 181 | 32 | 20 (11,05%) | 21 (11,60%) | 21 (11,60%) | 31 (17,13%) | 31 (17,13%) |
| 13 | 2.528 | 467 | 55 (2,18%) | 56 (2,22%) | 57 (2,25%) | 228 (9,02%) | 261 (10,32%) |
| 14 | 186 | 28 | 59 (31,72%) | 60 (32,26%) | 65 (34,95%) | 83 (44,62%) | 91 (48,92%) |
| 15 | 269 | 51 | 10 (3,72%) | 17 (6,32%) | 18 (6,69%) | 33 (12,27%) | 38 (14,13%) |
| 16 | 211 | 25 | 34 (16,11%) | 50 (23,70%) | 50 (23,70%) | 75 (35,55%) | 75 (35,55%) |
| 17 | 203 | 35 | 47 (23,15%) | 51 (25,12%) | 61 (30,05%) | 72 (35,47%) | 91 (44,83%) |
| 20 | 1.251 | 226 | 390 (31,18%) | 508 (40,61%) | 592 (47,32%) | 610 (48,76%) | 713 (56,99%) |
| 21 | 115 | 20 | 24 (20,87%) | 25 (21,74%) | 26 (22,61%) | 61 (53,04%) | 64 (55,65%) |
| 22 | 124 | 16 | 58 (46,77%) | 72 (58,06%) | 73 (58,87%) | 86 (69,35%) | 87 (70,16%) |
| 23 | 326 | 56 | 131 (40,18%) | 132 (40,49%) | 177 (54,29%) | 140 (42,94%) | 190 (58,28%) |
| 24 | 200 | 32 | 77 (38,50%) | 90 (45,00%) | 110 (55,00%) | 127 (63,50%) | 147 (73,50%) |
| 25 | 256 | 32 | 103 (40,23%) | 114 (44,53%) | 142 (55,47%) | 160 (62,50%) | 194 (75,78%) |
| 26 | 322 | 51 | 138 (42,86%) | 151 (46,89%) | 151 (46,89%) | 200 (62,11%) | 201 (62,42%) |
| 27 | 377 | 69 | 89 (23,61%) | 115 (30,50%) | 119 (31,56%) | 152 (40,32%) | 161 (42,71%) |
| 28 | 6.832 | 1.231 | 1.140 (16,69%) | 1.336 (19,56%) | 1.624 (23,77%) | 1.682 (24,62%) | 2.110 (30,88%) |
| 29 | 210 | 34 | 44 (20,95%) | 51 (24,29%) | 51 (24,29%) | 102 (48,57%) | 103 (49,05%) |
| 30 | 441 | 63 | 149 (33,79%) | 182 (41,27%) | 202 (45,80%) | 206 (46,71%) | 253 (57,37%) |
| 31 | 140 | 18 | 30 (21,43%) | 44 (31,43%) | 56 (40,00%) | 74 (52,86%) | 99 (70,71%) |
| 32 | 193 | 32 | 70 (36,27%) | 85 (44,04%) | 85 (44,04%) | 108 (55,96%) | 109 (56,48%) |
| 33 | 570 | 66 | 257 (45,09%) | 273 (47,89%) | 293 (51,40%) | 329 (57,72%) | 349 (61,23%) |
| 34 | 763 | 98 | 234 (30,67%) | 260 (34,08%) | 332 (43,51%) | 306 (40,10%) | 382 (50,07%) |
| 35 | 2.383 | 339 | 655 (27,49%) | 866 (36,34%) | 1.095 (45,95%) | 1.110 (46,58%) | 1.385 (58,12%) |
| 36 | 3.862 | 589 | 816 (21,13%) | 1.098 (28,43%) | 1.690 (43,76%) | 1.301 (33,69%) | 1.985 (51,40%) |
| 37 | 1.381 | 202 | 488 (35,34%) | 564 (40,84%) | 647 (46,85%) | 721 (52,21%) | 816 (59,09%) |
| 38 | 3.836 | 572 | 674 (17,57%) | 1.001 (26,09%) | 1.581 (41,21%) | 1.176 (30,66%) | 1.845 (48,10%) |
| 39 | 450 | 83 | 82 (18,22%) | 106 (23,56%) | 116 (25,78%) | 151 (33,56%) | 169 (37,56%) |
| 40 | 104 | 14 | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) |
| 42 | 266 | 33 | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 1 (0,38%) | 1 (0,38%) |
| 44 | 223 | 28 | 20 (8,97%) | 20 (8,97%) | 20 (8,97%) | 24 (10,76%) | 25 (11,21%) |
| 45 | 298 | 41 | 0 (0,00%) | 3 (1,01%) | 7 (2,35%) | 5 (1,68%) | 11 (3,69%) |
| 46 | 189 | 24 | 9 (4,76%) | 9 (4,76%) | 9 (4,76%) | 26 (13,76%) | 26 (13,76%) |
| 47 | 292 | 58 | 15 (5,14%) | 24 (8,22%) | 33 (11,30%) | 52 (17,81%) | 64 (21,92%) |
| 48 | 1.457 | 244 | 212 (14,55%) | 240 (16,47%) | 287 (19,70%) | 324 (22,24%) | 396 (27,18%) |
| 49 | 1.843 | 287 | 123 (6,67%) | 125 (6,78%) | 148 (8,03%) | 410 (22,25%) | 443 (24,04%) |
| 50 | 996 | 168 | 289 (29,02%) | 317 (31,83%) | 391 (39,26%) | 437 (43,88%) | 525 (52,71%) |
| 51 | 752 | 128 | 237 (31,52%) | 254 (33,78%) | 272 (36,17%) | 351 (46,68%) | 373 (49,60%) |
| 52 | 158 | 18 | 50 (31,65%) | 52 (32,91%) | 59 (37,34%) | 65 (41,14%) | 76 (48,10%) |
| 53 | 267 | 31 | 83 (31,09%) | 83 (31,09%) | 83 (31,09%) | 97 (36,33%) | 97 (36,33%) |
| 54 | 214 | 40 | 21 (9,81%) | 24 (11,21%) | 31 (14,49%) | 99 (46,26%) | 120 (56,07%) |
| 55 | 352 | 49 | 138 (39,20%) | 142 (40,34%) | 146 (41,48%) | 190 (53,98%) | 194 (55,11%) |
| 56 | 479 | 57 | 106 (22,13%) | 109 (22,76%) | 195 (40,71%) | 124 (25,89%) | 215 (44,89%) |
| 57 | 205 | 33 | 52 (25,37%) | 56 (27,32%) | 78 (38,05%) | 70 (34,15%) | 95 (46,34%) |
| 58 | 802 | 129 | 43 (5,36%) | 62 (7,73%) | 64 (7,98%) | 132 (16,46%) | 149 (18,58%) |
| 59 | 1.047 | 208 | 147 (14,04%) | 197 (18,82%) | 280 (26,74%) | 287 (27,41%) | 405 (38,68%) |
| 70 | 429 | 67 | 7 (1,63%) | 7 (1,63%) | 8 (1,86%) | 10 (2,33%) | 11 (2,56%) |
| 72 | 261 | 58 | 43 (16,48%) | 57 (21,84%) | 80 (30,65%) | 80 (30,65%) | 104 (39,85%) |
| 73 | 7.868 | 1.525 | 510 (6,48%) | 1.136 (14,44%) | 2.078 (26,41%) | 1.495 (19,00%) | 2.642 (33,58%) |
| 75 | 121 | 23 | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 1 (0,83%) | 6 (4,96%) |
| 76 | 35 | 8 | 9 (25,71%) | 9 (25,71%) | 9 (25,71%) | 15 (42,86%) | 16 (45,71%) |
| 78 | 297 | 71 | 8 (2,69%) | 9 (3,03%) | 13 (4,38%) | 9 (3,03%) | 23 (7,74%) |
| 79 | 527 | 123 | 30 (5,69%) | 33 (6,26%) | 41 (7,78%) | 50 (9,49%) | 70 (13,28%) |
| 80 | 961 | 188 | 67 (6,97%) | 90 (9,37%) | 132 (13,74%) | 185 (19,25%) | 237 (24,66%) |
| 82 | 347 | 65 | 20 (5,76%) | 25 (7,20%) | 51 (14,70%) | 44 (12,68%) | 82 (23,63%) |
| 83 | 32 | 8 | 12 (37,50%) | 12 (37,50%) | 13 (40,62%) | 12 (37,50%) | 13 (40,62%) |
| 87 | 1.056 | 214 | 146 (13,83%) | 163 (15,44%) | 205 (19,41%) | 228 (21,59%) | 296 (28,03%) |
| 99 | 19 | 7 | 0 (0,00%) | 0 (0,00%) | 4 (21,05%) | 0 (0,00%) | 4 (21,05%) |
| outros | 75 | 14 | 10 (13,33%) | 10 (13,33%) | 10 (13,33%) | 16 (21,33%) | 20 (26,67%) |

Células em "outros": 5; células suprimidas (menos de 5 companhias): 1.

### O que foi completado

| O que | empresa-anos |
| --- | ---: |
| (a) dívida de longo prazo completada em t | 254 |
| (a) dívida de longo prazo completada em t−1 | 306 |
| (a) SG&A completada em t | 11.408 |
| (a) SG&A completada em t−1 | 11.266 |
| (a) dívida total menor que a parcela corrente (continua ausente) | 31 |
| (b) dívida igual a zero: sem tag de dívida e sem juros em t e em t−1 | 8.863 |
| (c) AQI com o valor neutro | 7.862 |
| (c) DEPI com o valor neutro | 9.091 |
| (c) SGAI com o valor neutro | 15.607 |
| (d) AQI com o valor neutro | 7.862 |
| (d) DEPI com o valor neutro | 9.091 |
| (d) SGAI com o valor neutro | 15.607 |
| (c) sem M-score que o teriam com a regra do teste de robustez do estudo 1 | 1 |
| (d) sem M-score que o teriam com a regra do teste de robustez do estudo 1 | 3 |

Contagens de empresa-anos entre as 50.255 não financeiras; a regra do teste de robustez (chiocca/robustez.py) também neutraliza o DEPI e o SGAI com denominador zero e fica só como descrição.

### Os componentes que continuam faltando

| Variante | sem M-score | DSRI | GMI | AQI | SGI | DEPI | SGAI | TATA | LVGI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M-score congelado | 41.849 | 10.535 | 14.997 | 7.862 | 1.751 | 9.167 | 26.889 | 1.364 | 26.981 |
| (a) mesmo conceito | 39.521 | 10.535 | 14.997 | 7.862 | 1.751 | 9.167 | 15.757 | 1.364 | 26.799 |
| (b) e dívida zero | 35.908 | 10.535 | 14.997 | 7.862 | 1.751 | 9.167 | 15.757 | 1.364 | 18.529 |
| (c) e valores neutros | 35.900 | 10.535 | 14.997 | 0 | 1.751 | 76 | 150 | 1.364 | 26.799 |
| (d) (b) e (c) | 31.329 | 10.535 | 14.997 | 0 | 1.751 | 76 | 150 | 1.364 | 18.529 |

Entre as não financeiras que continuam sem o M-score em cada variante, quantas não têm cada componente (uma empresa-ano pode faltar em mais de um).

## Parte 2: o alerta de cada variante, sem estratificar e dentro dos decis de alavancagem (2011 a 2024, só descrição)

Nas avaliadas pelo v1. Alerta: M > −1,78. DR em pontos percentuais, com o limite inferior unilateral de 95% do bootstrap por companhia (10.000 reamostragens, semente 20270430). Positivas: 676; empresa-anos sem alavancagem, fora dos decis: 358. O histórico de 4.02 entra como descrição.

| Alerta | em alerta | DR | lim. inf. | DR nos decis | lim. inf. | decis fora |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M-score congelado | 560 | +0,58 p.p. | -0,47 p.p. | +0,68 p.p. | -0,44 p.p. | 0 |
| (a) mesmo conceito | 762 | +1,78 p.p. | +0,66 p.p. | +1,91 p.p. | +0,68 p.p. | 0 |
| (b) e dívida zero | 1.282 | +1,64 p.p. | +0,80 p.p. | +1,89 p.p. | +0,92 p.p. | 0 |
| (c) e valores neutros | 1.066 | +1,88 p.p. | +0,92 p.p. | +1,90 p.p. | +0,89 p.p. | 0 |
| (d) (b) e (c) | 1.743 | +1,89 p.p. | +1,14 p.p. | +2,09 p.p. | +1,24 p.p. | 0 |
| histórico de 4.02 | 9.509 | +0,84 p.p. | +0,53 p.p. | +0,79 p.p. | +0,48 p.p. | 0 |

### Só nas empresa-anos que cada variante acrescenta

| Variante | empresa-anos | companhias | em alerta | DR | lim. inf. | DR nos decis | lim. inf. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| (a) mesmo conceito | 2.201 | 573 | 202 | +5,03 p.p. | +2,28 p.p. | +5,81 p.p. | +2,71 p.p. |
| (b) e dívida zero | 5.427 | 1.377 | 722 | +2,85 p.p. | +1,65 p.p. | +2,97 p.p. | +1,71 p.p. |
| (c) e valores neutros | 5.571 | 1.351 | 506 | +3,74 p.p. | +2,18 p.p. | +4,15 p.p. | +2,42 p.p. |
| (d) (b) e (c) | 9.590 | 2.364 | 1.183 | +2,91 p.p. | +1,95 p.p. | +3,14 p.p. | +2,11 p.p. |

Células em "outros": 0; células suprimidas (menos de 5 companhias): 0.

## Parte 3: a escolha em 2011 a 2016 e a medida única em 2018 a 2024

### Passo 1: as variantes com a DR do alerta nos decis acima de zero em 2011 a 2016

| Variante | DR nos decis | lim. inf. | entrou | precisão nos 5% do topo |
| --- | ---: | ---: | --- | ---: |
| (a) mesmo conceito | +2,50 p.p. | +0,60 p.p. | sim | 2,94% |
| (b) e dívida zero | +2,33 p.p. | +0,67 p.p. | sim | 3,45% |
| (c) e valores neutros | +2,09 p.p. | +0,49 p.p. | sim | 3,07% |
| (d) (b) e (c) | +1,91 p.p. | +0,59 p.p. | sim | 3,45% |

**Escolhida:** (b) e dívida zero.

### A medida única em 2018 a 2024

16.894 empresa-anos, 3.924 companhias, 309 positivas. Diferença de precisão contra a alavancagem e DR nos decis do topo de 5%, com o limite inferior do bootstrap por companhia; o congelado, o v1, a C1 e o histórico de 4.02 (desempatado pela alavancagem) são descrição.

| Ordenação | precisão 1% | precisão 5% | precisão 10% | lift 5% | dif. nos 5% contra a alavancagem | lim. inf. | DR nos decis do topo de 5% | lim. inf. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| escolhida | 3,55% | 3,55% | 2,66% | 1,94 | +0,24 p.p. | -1,31 p.p. | +1,75 p.p. | +0,60 p.p. |
| M-score congelado | 0,59% | 2,01% | 1,24% | 1,10 | -1,30 p.p. | -2,71 p.p. | +0,13 p.p. | -0,70 p.p. |
| v1 | 2,37% | 2,72% | 2,90% | 1,49 | -0,59 p.p. | -2,00 p.p. | +0,98 p.p. | +0,02 p.p. |
| C1 (US-EXP-005) | 2,96% | 4,02% | 3,79% | 2,20 | +0,71 p.p. | -0,71 p.p. | +2,64 p.p. | +1,24 p.p. |
| alavancagem | 2,37% | 3,31% | 3,31% | 1,81 | — | — | — | — |
| histórico de 4.02 | 2,37% | 3,31% | 2,78% | 1,81 | +0,00 p.p. | -1,18 p.p. | +0,47 p.p. | -0,69 p.p. |
| sorteio | 1,83% | 1,83% | 1,83% | 1,00 | — | — | — | — |

### Critério escrito antes

A variante escolhida **não acrescenta** informação além do endividamento em 2018 a 2024: o limite inferior da DR nos decis do topo de 5% é +0,60 p.p., e o da diferença de precisão nos 5% contra a alavancagem é -1,31 p.p.; o critério pede os dois acima de zero.
