# Resultado do estudo dos EUA

> Cálculo único de 29/11/2026, autorizado por Roberto depois do PR #18 e da release `eua-congelado`, com o código congelado no commit `dd9b662e1f2d52355722b6fe102d7e5515782115`, conferido pelo registro de SHA-256 antes de ler qualquer dado, e rodado no commit `4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`. Os números saem de [`docs/eua_resultado.json`](eua_resultado.json), cujo SHA-256 é registrado e carimbado num commit à parte. Alerta, não acusação: um 8-K com o item 4.02 declara que demonstrações publicadas não devem mais ser usadas. Só agregados: nenhuma lista ou ordem de companhias por alerta, e nada aqui é recomendação de investimento.

## 1. A amostra e as exclusões, na ordem (seção 4)

| Etapa | Empresa-anos | Restam |
| --- | ---: | ---: |
| 10-K originais com data de referência de 2011 a 2024 | 86.566 | 86.566 |
| (1) sem versão pública com XBRL até o corte | 3.677 | 82.889 |
| (2) financeiras (SIC de 6000 a 6999, exceto 6770) | 18.322 | 64.567 |
| (3) SPACs (SIC 6770) | 2.845 | 61.722 |
| (4) sem receita | 11.467 | 50.255 |
| (5) sem nenhum sinal calculável (nem o v1 nem o v2) | 28 | 50.227 |

Das que restam, 34.984 empresa-anos de 5.959 companhias são avaliadas pelo v1, a base das medidas (seção 6), e 15.243 só pelo v2, contadas à parte.

## 2. O desfecho: episódios de 8-K com o item 4.02 (seção 5)

Episódios abertos até 30/04/2026, a partir dos 8-K desde 2004 (regra (x) das [notas de procedimento](eua-notas-de-procedimento.md)): 6.953; 1.016 caíram na janela de uma empresa-ano da amostra e 5.937 ficaram fora de todas, só na descrição. Taxa do desfecho nas empresa-anos avaliadas pelo v1, com todos os exercícios juntos: 1,93% (676 de 34.984).

| Ano de abertura | Episódios |
| --- | ---: |
| 2004 | 190 |
| 2005 | 950 |
| 2006 | 863 |
| 2007 | 611 |
| 2008 | 436 |
| 2009 | 349 |
| 2010 | 344 |
| 2011 | 304 |
| 2012 | 268 |
| 2013 | 252 |
| 2014 | 185 |
| 2015 | 188 |
| 2016 | 141 |
| 2017 | 120 |
| 2018 | 121 |
| 2019 | 90 |
| 2020 | 92 |
| 2021 | 674 |
| 2022 | 212 |
| 2023 | 211 |
| 2024 | 207 |
| 2025 | 113 |
| 2026 | 32 |

## 3. As taxas de alerta e do desfecho, por exercício

| Exercício | Avaliadas pelo v1 | Alerta do v1 | Avaliadas pelo v2 | Alerta do v2 | Desfecho (avaliadas pelo v1) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2.354 | 16,0% | 3.385 | 10,01% | 3,14% |
| 2012 | 2.733 | 15,7% | 3.923 | 10,02% | 2,56% |
| 2013 | 2.754 | 15,5% | 3.935 | 10,01% | 1,85% |
| 2014 | 2.730 | 14,3% | 3.936 | 10,01% | 2,23% |
| 2015 | 2.620 | 13,5% | 3.763 | 10,02% | 1,37% |
| 2016 | 2.447 | 13,4% | 3.485 | 10,01% | 1,39% |
| 2017 | 2.452 | 13,3% | 3.454 | 10,02% | 1,67% |
| 2018 | 2.491 | 12,5% | 3.529 | 10,00% | 1,41% |
| 2019 | 2.319 | 13,1% | 3.278 | 10,01% | 1,21% |
| 2020 | 2.393 | 13,0% | 3.436 | 10,01% | 1,71% |
| 2021 | 2.575 | 14,4% | 3.731 | 10,02% | 2,21% |
| 2022 | 2.479 | 13,1% | 3.631 | 10,02% | 2,46% |
| 2023 | 2.358 | 11,7% | 3.440 | 10,00% | 2,59% |
| 2024 | 2.279 | 11,9% | 3.301 | 10,03% | 1,14% |

## 4. A medida principal: a diferença de risco (seção 6)

Nas 34.984 empresa-anos avaliadas pelo v1, de 5.959 companhias, com todos os exercícios juntos. DR = taxa do desfecho em alerta menos fora de alerta; RR = a razão das duas. O limite inferior é o do intervalo unilateral de 95% pelo bootstrap por companhia (10.000 reamostragens, semente 20270430, o mesmo sorteio para os três); reamostragens sem DR definida: v1 0, v2 0, regra boba 0. O alerta do v2 vem de todas as empresa-anos que o v2 avalia.

| Regra | Em alerta: empresa-anos | Em alerta: positivas | Em alerta: taxa | Fora: empresa-anos | Fora: positivas | Fora: taxa | DR | Limite inferior da DR | RR | Limite inferior da RR | Resultado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| v1 | 4.798 | 157 | 3,27% | 30.186 | 519 | 1,72% | 1,55 p.p. | 1,11 p.p. | 1,90 | 1,63 | associação positiva |
| v2 | 4.027 | 103 | 2,56% | 30.957 | 573 | 1,85% | 0,71 p.p. | 0,28 p.p. | 1,38 | 1,15 | associação positiva |
| Regra boba | 2.916 | 96 | 3,29% | 32.068 | 580 | 1,81% | 1,48 p.p. | 0,92 p.p. | 1,82 | 1,50 | associação positiva |

## 5. As comparações pareadas (seção 6)

| Comparação | Diferença da DR | Limite inferior | Resultado |
| --- | ---: | ---: | --- |
| v1 menos regra boba | 0,07 p.p. | -0,57 p.p. | sem vencedor declarado |
| v2 menos regra boba | -0,78 p.p. | -1,41 p.p. | sem vencedor declarado |
| v2 menos v1 | -0,85 p.p. | -1,27 p.p. | sem vencedor declarado |

## 6. As descritivas registradas (seção 6)

### 6.1 As métricas de ranking

Precisão e lift no topo e NDCG@k, nas mesmas empresa-anos, pelas ordens do estudo 2: a do v1 (sinais disparados, depois o M-score), a do v2 (o escore) e a da regra boba (a alavancagem). Valor e limite inferior do mesmo bootstrap.

| Topo | k | Métrica | v1 | v2 | Regra boba |
| --- | ---: | --- | ---: | ---: | ---: |
| 1% | 350 | precisão | 3,14% (1,70%) | 2,00% (0,85%) | 3,43% (1,74%) |
| 1% | 350 | lift | 1,63 (0,87) | 1,04 (0,44) | 1,77 (0,95) |
| 1% | 350 | NDCG@k | 0,031 (0,016) | 0,026 (0,009) | 0,035 (0,018) |
| 5% | 1.750 | precisão | 3,14% (2,39%) | 3,03% (2,32%) | 3,31% (2,61%) |
| 5% | 1.750 | lift | 1,63 (1,25) | 1,57 (1,21) | 1,72 (1,36) |
| 5% | 1.750 | NDCG@k | 0,068 (0,052) | 0,067 (0,051) | 0,072 (0,057) |
| 10% | 3.499 | precisão | 3,03% (2,56%) | 2,63% (2,18%) | 3,14% (2,68%) |
| 10% | 3.499 | lift | 1,57 (1,35) | 1,36 (1,15) | 1,63 (1,41) |
| 10% | 3.499 | NDCG@k | 0,118 (0,100) | 0,105 (0,087) | 0,123 (0,106) |

### 6.2 A diferença de risco de cada exercício

| Exercício | DR do v1 | DR do v2 | DR da regra boba |
| --- | ---: | ---: | ---: |
| 2011 | 0,69 p.p. | 0,66 p.p. | -0,06 p.p. |
| 2012 | 1,95 p.p. | 1,42 p.p. | 0,53 p.p. |
| 2013 | 1,96 p.p. | 1,85 p.p. | 3,72 p.p. |
| 2014 | 1,28 p.p. | 0,35 p.p. | 1,26 p.p. |
| 2015 | 2,65 p.p. | 2,11 p.p. | 0,06 p.p. |
| 2016 | 1,22 p.p. | -0,75 p.p. | 1,79 p.p. |
| 2017 | 0,19 p.p. | -0,29 p.p. | 1,54 p.p. |
| 2018 | 0,60 p.p. | 0,42 p.p. | 3,23 p.p. |
| 2019 | 0,88 p.p. | -0,52 p.p. | 0,75 p.p. |
| 2020 | 2,85 p.p. | 0,91 p.p. | 1,83 p.p. |
| 2021 | 0,87 p.p. | 1,70 p.p. | 1,15 p.p. |
| 2022 | 1,43 p.p. | -0,44 p.p. | 0,31 p.p. |
| 2023 | 4,89 p.p. | 1,76 p.p. | 2,96 p.p. |
| 2024 | -0,04 p.p. | 0,38 p.p. | 1,89 p.p. |

As empresa-anos que só o v2 avalia (sem nenhum sinal do v1): 15.243, das quais 1.003 em alerta do v2; taxa do desfecho 2,23%.

### 6.3 Os AAERs de 2009 a 2014 (seção 8)

Casos de Bao et al. com anos afetados de 2009 a 2014: 57; com uma empresa-ano calculada: 25; com uma não financeira avaliada pelo v1: 20. Em alerta em pelo menos um exercício afetado, com a versão pública no corte: v1 3, v2 2, regra boba 0. Só contagens, sem teste e sem lista.

## 7. As previsões escritas antes dos dados (seção 9)

Os critérios estão em `chiocca/eua/relatorio.py`, escritos antes do cálculo único: cada faixa é conferida no número arredondado à precisão em que a previsão foi escrita, com o valor sem arredondar ao lado; uma previsão de várias partes só é confirmada com todas.

| Previsão | Parte | Observado | Na faixa |
| --- | --- | ---: | --- |
| 1. Taxa de alerta do v1 entre 25% e 45% em cada exercício: **não confirmada** | exercícios na faixa | 0 / 14 | não |
| 2. Taxa de alerta do v2 entre 10,0% e 11,0% em cada exercício: **confirmada** | exercícios na faixa | 14 / 14 | sim |
| 3. Taxa do desfecho entre 1,5% e 4,0% das avaliadas: **confirmada** | taxa | 1,9% (1,9323%) | sim |
| 4. DR do v1 positiva, RR entre 1,1 e 1,5 e associação positiva: **não confirmada** | DR positiva | 1,55 p.p. | sim |
|  | RR na faixa | 1,9 (1,9032) | não |
|  | resultado | associação positiva | sim |
| 5. DR do v2 positiva, RR entre 1,2 e 2,0 e associação positiva: **confirmada** | DR positiva | 0,71 p.p. | sim |
|  | RR na faixa | 1,4 (1,3818) | sim |
|  | resultado | associação positiva | sim |
| 6. O v2 separa melhor que o v1: **não confirmada** | diferença positiva | -0,85 p.p. | não |
|  | limite inferior acima de zero | -1,27 p.p. | não |
| 7. O v2 contra a regra boba: sem vencedor declarado: **confirmada** | resultado | sem vencedor declarado | sim |
| 8. AAERs: entre 30% e 60% em alerta no v1 e entre 10% e 30% no v2: **não confirmada** | v1 (de 25 casos) | 3 (12%) | não |
|  | v2 (de 25 casos) | 2 (8%) | não |

## 8. A execução

Commit `4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`; Python 3.13; início 2026-11-29T14:03:50 e fim 2026-11-29T14:31:27 (UTC); código sem alteração local: sim. Os SHA-256 dos 71 arquivos lidos (os trimestres dos Financial Statement Data Sets e o histórico de entregas do EDGAR, baixados de novo no dia, o arquivo do era-py e a série DFF) estão no JSON e no manifesto dos EUA. A tabela por empresa-ano fica em `resultados/eua/`, fora do Git.

## 9. Depois do resultado, não pré-registrado

Nenhuma análise fora do registrado foi feita.
