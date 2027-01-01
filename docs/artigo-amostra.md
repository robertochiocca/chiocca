# As tabelas da amostra, para o artigo

> **Só descrição.** Estas tabelas dizem quem entra nos estudos do Chiocca e quem fica de fora. Nada aqui é cruzado com correção, caso, alerta ou índice. Foram feitas em 01/01/2027, a pedido de Roberto (mensagem de 31/12/2026), com os dados que os estudos já usaram. Nenhuma companhia é citada. A página acompanha o [esqueleto do artigo](artigo-esqueleto.md) e, como ele, fica fora do README, do site e da API. Em inglês: [as mesmas tabelas](en/article-sample.md).

## 1. Como ler

- **Empresa-ano:** uma companhia em um exercício. Quem tem dez exercícios conta dez vezes.
- **Entra** a empresa-ano em que dá para calcular pelo menos um sinal do motor v1.
- **Fica de fora** a que cai num destes motivos. Vale o primeiro da lista:
  - **sem versão:** os dados não têm uma versão da demonstração entregue até a data de corte, o último dia do quarto mês depois do fim do exercício;
  - **financeira,** só nos EUA: bancos, seguradoras e parecidas, pelo código de setor (SIC) de 6000 a 6999, fora o 6770. No Brasil elas entram: as que usam o plano de contas dos bancos ou das seguradoras, com um sinal só; as outras do setor, como não financeiras;
  - **SPAC,** só nos EUA, pelo código 6770: companhia sem negócio, criada para comprar outra;
  - **sem receita:** a receita não aparece ou é zero, como nas holdings e nas que ainda não começaram a operar;
  - **nenhum sinal:** faltam contas para todos os sinais.
- **Tamanho:** o ativo total, em milhões de reais ou de dólares, sem trocar a moeda e sem descontar a inflação. Os valores dos dois países não se comparam direto.
- **Dívida:** a alavancagem dos estudos, isto é, a parte do ativo que é paga com dinheiro dos outros. No Brasil, é o ativo total menos o patrimônio líquido, dividido pelo ativo total. Nos EUA, é o passivo total dividido pelo ativo total. Ela passa de 100% quando a companhia deve mais do que tem.
- **Mediana:** metade fica abaixo dela. **1º quartil:** um quarto fica abaixo. **3º quartil:** três quartos ficam abaixo.
- **Números pequenos:** de 1 a 4 sai “menos de 5”. “Oculto” é um número de 5 ou mais que vem de menos de 5 companhias, ou que deixaria achar outro pela conta.

## 2. O Brasil, de 2010 a 2023

De 9.474 empresa-anos, entram 7.010 (74,0%), de 948 companhias. A amostra do [estudo 1](resultados.md), de 7.455 empresa-anos, soma as que entram e as sem nenhum sinal.

### Tabela 1. Brasil: quem entra e quem fica de fora, por exercício

| Exercício | Todas | Entram | Sem versão | Sem receita | Nenhum sinal |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010 | 663 | 421 | 94 | 102 | 46 |
| 2011 | 684 | 446 | 81 | 118 | 39 |
| 2012 | 662 | 448 | 67 | 113 | 34 |
| 2013 | 652 | 467 | 50 | 96 | 39 |
| 2014 | 652 | 456 | 66 | 90 | 40 |
| 2015 | 633 | 463 | 44 | 91 | 35 |
| 2016 | 626 | 451 | 54 | 83 | 38 |
| 2017 | 632 | 474 | 46 | 77 | 35 |
| 2018 | 631 | 471 | 55 | 70 | 35 |
| 2019 | 671 | 468 | 114 | 59 | 30 |
| 2020 | 733 | 569 | 83 | 61 | 20 |
| 2021 | 771 | 624 | 44 | 76 | 27 |
| 2022 | 731 | 625 | 39 | 53 | 14 |
| 2023 | 733 | 627 | 43 | 50 | 13 |
| **Total** | **9.474** | **7.010** | **880** | **1.139** | **445** |

### Tabela 2. Brasil: quem entra e quem fica de fora, por setor

O setor é o que a companhia informou à CVM, e a holding vai para o das companhias dela. Quem mudou de setor conta como companhia em cada um: por isso, a soma passa do total.

| Setor | Entram | Companhias | Sem versão | Sem receita | Nenhum sinal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agricultura, pesca e florestas | 161 | 21 | 18 | oculto | menos de 5 |
| Mineração | 73 | 16 | 12 | 57 | menos de 5 |
| Petróleo e gás | 117 | 20 | 20 | 15 | menos de 5 |
| Construção | 659 | 83 | 58 | 32 | oculto |
| Alimentos, bebidas, fumo e roupas | 562 | 74 | 48 | 40 | menos de 5 |
| Remédios e higiene | 89 | 14 | 11 | oculto | menos de 5 |
| Química e borracha | 127 | 18 | 7 | 0 | 0 |
| Máquinas, metais e outras indústrias | 886 | 99 | 58 | 35 | menos de 5 |
| Energia elétrica, água e gás | 1.257 | 159 | 158 | 85 | 8 |
| Transporte | 961 | 122 | 112 | 47 | menos de 5 |
| Telecomunicações | 182 | 40 | 30 | 91 | menos de 5 |
| Comércio | 438 | 71 | 56 | oculto | 7 |
| Serviços | 416 | 73 | 69 | 40 | oculto |
| Bancos, seguros e crédito | 439 | 63 | 41 | 62 | 229 |
| Securitizadoras e bolsas | 364 | 75 | 87 | 235 | 159 |
| Sem setor | 279 | 46 | 95 | 376 | 17 |
| **Total** | **7.010** | **948** | **880** | **1.139** | **445** |

### Tabela 3. Brasil: o tamanho e a dívida, por exercício

Só as não financeiras que entram, porque o balanço de um banco é outro. O ativo está em milhões de reais.

| Exercício | Empresa-anos | Ativo: 1º quartil | Ativo: mediana | Ativo: 3º quartil | Dívida: 1º quartil | Dívida: mediana | Dívida: 3º quartil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2010 | 408 | 322,3 | 1.377,9 | 3.994,4 | 44,7% | 59,0% | 74,0% |
| 2011 | 427 | 411,8 | 1.518,0 | 4.296,3 | 45,5% | 61,1% | 76,0% |
| 2012 | 427 | 399,4 | 1.430,6 | 4.677,8 | 45,9% | 61,5% | 76,2% |
| 2013 | 445 | 416,9 | 1.586,5 | 5.003,5 | 46,4% | 62,3% | 77,8% |
| 2014 | 434 | 425,2 | 1.680,2 | 5.530,4 | 47,3% | 62,8% | 78,4% |
| 2015 | 441 | 423,2 | 1.747,2 | 6.023,5 | 50,0% | 66,4% | 82,7% |
| 2016 | 432 | 368,4 | 1.740,3 | 5.416,2 | 48,8% | 65,0% | 84,1% |
| 2017 | 454 | 367,5 | 1.688,5 | 5.863,2 | 47,0% | 66,3% | 81,2% |
| 2018 | 451 | 347,9 | 1.815,5 | 6.543,5 | 46,6% | 65,8% | 82,7% |
| 2019 | 450 | 456,8 | 2.008,0 | 7.900,8 | 48,8% | 65,7% | 82,8% |
| 2020 | 544 | 483,1 | 2.045,5 | 6.801,1 | 49,7% | 67,3% | 84,0% |
| 2021 | 598 | 635,6 | 2.431,7 | 7.476,2 | 50,2% | 66,1% | 81,5% |
| 2022 | 597 | 925,7 | 2.808,8 | 10.026,1 | 49,6% | 66,3% | 80,1% |
| 2023 | 602 | 978,2 | 3.053,8 | 11.054,6 | 49,3% | 67,1% | 80,5% |
| **Todas** | **6.710** | **506,8** | **2.006,6** | **6.552,8** | **47,8%** | **64,8%** | **80,2%** |

### Tabela 4. Brasil: o tamanho e a dívida, por setor

Todas as que entram. O ativo está em milhões de reais.

| Setor | Empresa-anos | Ativo: 1º quartil | Ativo: mediana | Ativo: 3º quartil | Dívida: 1º quartil | Dívida: mediana | Dívida: 3º quartil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agricultura, pesca e florestas | 161 | 828,4 | 3.116,6 | 11.566,7 | 51,3% | 64,0% | 75,0% |
| Mineração | 73 | 405,4 | 3.794,9 | 14.281,3 | 50,5% | 57,5% | 80,7% |
| Petróleo e gás | 117 | 1.082,4 | 3.430,3 | 8.137,1 | 31,1% | 62,7% | 78,4% |
| Construção | 659 | 515,8 | 1.774,3 | 4.295,8 | 43,6% | 60,4% | 77,6% |
| Alimentos, bebidas, fumo e roupas | 562 | 403,0 | 1.168,5 | 3.920,8 | 44,2% | 60,6% | 82,3% |
| Remédios e higiene | 89 | 388,8 | 1.253,4 | 9.395,0 | 42,6% | 61,0% | 83,3% |
| Química e borracha | 127 | 460,6 | 1.009,4 | 2.724,9 | 47,3% | 72,8% | 89,7% |
| Máquinas, metais e outras indústrias | 886 | 226,5 | 913,4 | 4.489,9 | 47,6% | 63,8% | 87,7% |
| Energia elétrica, água e gás | 1.257 | 1.928,0 | 4.575,8 | 13.190,9 | 54,1% | 65,7% | 75,5% |
| Transporte | 961 | 867,4 | 2.004,0 | 4.838,8 | 58,9% | 72,3% | 81,2% |
| Telecomunicações | 182 | 2.052,9 | 5.768,7 | 47.778,0 | 48,1% | 65,3% | 78,6% |
| Comércio | 438 | 1.295,9 | 3.593,1 | 12.276,0 | 49,1% | 64,9% | 78,6% |
| Serviços | 416 | 416,8 | 1.433,6 | 3.869,3 | 40,1% | 55,9% | 73,0% |
| Bancos, seguros e crédito | 439 | 3.236,6 | 13.402,2 | 42.674,3 | 68,1% | 86,1% | 90,6% |
| Securitizadoras e bolsas | 364 | 3,1 | 22,5 | 111,3 | 39,2% | 80,9% | 99,4% |
| Sem setor | 279 | 323,3 | 1.487,7 | 3.562,4 | 28,7% | 48,5% | 75,7% |
| **Todas** | **7.010** | **532,8** | **2.198,2** | **7.905,5** | **48,6%** | **65,7%** | **82,5%** |

Ficam fora dos quartis por faltar o número: o ativo total em 0 e a dívida em menos de 5.

## 3. Os EUA, de 2011 a 2024

De 86.566 empresa-anos, entram 34.984 (40,4%), de 5.959 companhias. As sem nenhum sinal são as que o motor v1 não avalia. O v2, que tem outros sinais, avaliou quase todas elas ([resultado dos EUA](eua-resultado.md)).

### Tabela 5. EUA: quem entra e quem fica de fora, por exercício

| Exercício | Todas | Entram | Sem versão | Financeira | SPAC | Sem receita | Nenhum sinal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 6.049 | 2.354 | 178 | 1.492 | 149 | 844 | 1.032 |
| 2012 | 6.993 | 2.733 | 273 | 1.529 | 179 | 1.084 | 1.195 |
| 2013 | 6.955 | 2.754 | 279 | 1.496 | 156 | 1.084 | 1.186 |
| 2014 | 6.832 | 2.730 | 280 | 1.471 | 137 | 1.004 | 1.210 |
| 2015 | 6.514 | 2.620 | 310 | 1.409 | 131 | 896 | 1.148 |
| 2016 | 6.004 | 2.447 | 306 | 1.327 | 100 | 784 | 1.040 |
| 2017 | 5.931 | 2.452 | 280 | 1.300 | 106 | 791 | 1.002 |
| 2018 | 5.781 | 2.491 | 257 | 1.260 | 114 | 621 | 1.038 |
| 2019 | 5.623 | 2.319 | 440 | 1.192 | 124 | 589 | 959 |
| 2020 | 5.780 | 2.393 | 262 | 1.187 | 269 | 625 | 1.044 |
| 2021 | 6.482 | 2.575 | 163 | 1.188 | 619 | 778 | 1.159 |
| 2022 | 6.252 | 2.479 | 221 | 1.175 | 422 | 803 | 1.152 |
| 2023 | 5.824 | 2.358 | 245 | 1.149 | 182 | 807 | 1.083 |
| 2024 | 5.546 | 2.279 | 183 | 1.147 | 157 | 757 | 1.023 |
| **Total** | **86.566** | **34.984** | **3.677** | **18.322** | **2.845** | **11.467** | **15.271** |

### Tabela 6. EUA: quem entra e quem fica de fora, por setor

O setor vem do código SIC, que está no próprio documento. Por isso, as sem versão ficam sem setor. Quem mudou de setor conta como companhia em cada um: por isso, a soma passa do total. Entram menos de 5 companhias sem setor: elas foram somadas a Serviços.

| Setor | Entram | Companhias | Sem versão | Financeira | SPAC | Sem receita | Nenhum sinal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agricultura, pesca e florestas | 294 | 62 | 0 | 0 | 0 | 77 | 70 |
| Mineração | 429 | 89 | 0 | 0 | 0 | 1.236 | 286 |
| Petróleo e gás | 857 | 203 | 0 | 0 | 0 | 732 | 1.881 |
| Construção | 369 | 64 | 0 | 0 | 0 | 179 | 314 |
| Alimentos, bebidas, fumo e roupas | 1.753 | 292 | 0 | 0 | 0 | 242 | 203 |
| Remédios e higiene | 2.795 | 601 | 0 | 0 | 0 | 3.154 | 2.594 |
| Química e borracha | 1.642 | 243 | 0 | 0 | 0 | 238 | 242 |
| Máquinas, metais e outras indústrias | 12.723 | 1.887 | 0 | 0 | 0 | 1.347 | 1.870 |
| Energia elétrica, água e gás | 1.246 | 224 | 0 | 0 | 0 | 679 | 597 |
| Transporte | 595 | 127 | 0 | 0 | 0 | 151 | 780 |
| Telecomunicações | 878 | 176 | 0 | 0 | 0 | 141 | 579 |
| Comércio | 4.043 | 679 | 0 | 0 | 0 | 665 | 1.229 |
| Serviços | 7.360 | 1.544 | 0 | 0 | 0 | 2.169 | 4.612 |
| Bancos, seguros e crédito | 0 | 0 | 0 | 18.322 | 2.845 | 0 | 0 |
| Sem setor | em Serviços | em Serviços | 3.677 | 0 | 0 | 457 | 14 |
| **Total** | **34.984** | **5.959** | **3.677** | **18.322** | **2.845** | **11.467** | **15.271** |

### Tabela 7. EUA: o tamanho e a dívida, por exercício

Só as que entram. O ativo está em milhões de dólares.

| Exercício | Empresa-anos | Ativo: 1º quartil | Ativo: mediana | Ativo: 3º quartil | Dívida: 1º quartil | Dívida: mediana | Dívida: 3º quartil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2.354 | 50,1 | 453,9 | 2.365,6 | 33,6% | 53,9% | 74,8% |
| 2012 | 2.733 | 43,3 | 368,7 | 2.074,4 | 33,3% | 53,8% | 75,7% |
| 2013 | 2.754 | 45,6 | 406,3 | 2.234,2 | 33,1% | 53,9% | 75,2% |
| 2014 | 2.730 | 48,0 | 455,6 | 2.391,1 | 34,3% | 55,4% | 76,1% |
| 2015 | 2.620 | 51,9 | 475,1 | 2.464,1 | 35,5% | 57,6% | 78,4% |
| 2016 | 2.447 | 56,1 | 573,5 | 2.758,3 | 38,0% | 59,0% | 79,8% |
| 2017 | 2.452 | 60,8 | 618,8 | 2.941,6 | 37,3% | 57,3% | 76,9% |
| 2018 | 2.491 | 62,6 | 672,8 | 3.010,4 | 38,0% | 57,5% | 76,6% |
| 2019 | 2.319 | 94,0 | 828,8 | 3.679,2 | 38,9% | 58,5% | 76,6% |
| 2020 | 2.393 | 79,1 | 797,2 | 3.657,4 | 39,5% | 58,9% | 78,3% |
| 2021 | 2.575 | 103,7 | 777,5 | 3.492,4 | 34,9% | 55,1% | 74,8% |
| 2022 | 2.479 | 99,4 | 797,7 | 3.817,4 | 37,6% | 56,8% | 76,5% |
| 2023 | 2.358 | 107,3 | 939,8 | 4.508,8 | 38,6% | 57,2% | 76,4% |
| 2024 | 2.279 | 118,2 | 1.032,6 | 4.894,7 | 38,0% | 56,4% | 77,8% |
| **Todas** | **34.984** | **66,8** | **619,0** | **3.057,2** | **36,4%** | **56,5%** | **76,7%** |

### Tabela 8. EUA: o tamanho e a dívida, por setor

As mesmas da tabela anterior. O ativo está em milhões de dólares.

| Setor | Empresa-anos | Ativo: 1º quartil | Ativo: mediana | Ativo: 3º quartil | Dívida: 1º quartil | Dívida: mediana | Dívida: 3º quartil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agricultura, pesca e florestas | 294 | 37,3 | 207,3 | 744,9 | 26,2% | 41,3% | 61,4% |
| Mineração | 429 | 187,5 | 1.093,4 | 2.678,0 | 38,2% | 53,9% | 69,0% |
| Petróleo e gás | 857 | 306,7 | 1.654,8 | 9.264,9 | 41,7% | 54,9% | 74,1% |
| Construção | 369 | 226,7 | 773,8 | 2.604,0 | 51,7% | 61,2% | 69,9% |
| Alimentos, bebidas, fumo e roupas | 1.753 | 78,4 | 907,2 | 5.139,1 | 34,8% | 55,4% | 75,1% |
| Remédios e higiene | 2.795 | 31,1 | 183,9 | 1.243,1 | 31,1% | 55,0% | 84,6% |
| Química e borracha | 1.642 | 97,4 | 1.045,0 | 3.534,0 | 40,0% | 57,5% | 74,2% |
| Máquinas, metais e outras indústrias | 12.723 | 56,6 | 464,9 | 2.331,9 | 29,9% | 49,3% | 68,7% |
| Energia elétrica, água e gás | 1.246 | 2.036,0 | 9.362,0 | 26.736,6 | 61,5% | 68,8% | 74,3% |
| Transporte | 595 | 627,9 | 1.924,1 | 5.870,4 | 51,3% | 66,2% | 82,2% |
| Telecomunicações | 878 | 203,9 | 1.190,1 | 11.928,3 | 53,7% | 71,0% | 93,8% |
| Comércio | 4.043 | 241,9 | 1.213,4 | 4.309,8 | 46,9% | 64,6% | 81,6% |
| Serviços | 7.360 | 35,2 | 420,6 | 2.072,3 | 37,9% | 59,3% | 85,0% |
| **Todas** | **34.984** | **66,8** | **619,0** | **3.057,2** | **36,4%** | **56,5%** | **76,7%** |

Ficam fora dos quartis por faltar o número: o ativo total em 49 e a dívida em 358.

## 4. As contas que faltam

Aqui a base é outra: são as não financeiras com receita, entrem ou não, porque a falta de contas é um dos motivos para ficar de fora. São 6.923 empresa-anos no Brasil, sem as que usam o plano de contas dos bancos ou das seguradoras, e 50.255 nos EUA.

- **Falta:** a conta não está no documento no exercício ou, quando os sinais a usam nos dois anos, no ano anterior.
- **Zero:** a conta está lá, mas vale zero em pelo menos um desses anos.
- **Sem o ano anterior no documento:** 20 no Brasil e menos de 5 nos EUA. Nessas, falta toda conta que os sinais usam nos dois anos.
- **Usada em:** M-score; prazo (os dias para pagar os fornecedores); juro (o juro implícito); lucro sem caixa; dívida (a alavancagem); e índice (os índices do laboratório). O traço marca a conta que o estudo do país não usa.

### Tabela 9. As contas que faltam e as que vêm com zero

| Conta | Usada em | Brasil: falta | Brasil: zero | EUA: falta | EUA: zero |
| --- | --- | ---: | ---: | ---: | ---: |
| Ativo total | M-score, lucro sem caixa, dívida, índice | 20 (0,3%) | 57 (0,8%) | 256 (0,5%) | 53 (0,1%) |
| Receita | M-score, índice | 20 (0,3%) | 153 (2,2%) | 1.257 (2,5%) | 476 (0,9%) |
| Contas a receber | M-score, índice | 20 (0,3%) | 386 (5,6%) | 9.867 (19,6%) | 561 (1,1%) |
| Estoques | índice | 20 (0,3%) | 2.368 (34,2%) | 19.353 (38,5%) | 430 (0,9%) |
| Ativo circulante | M-score | 20 (0,3%) | 61 (0,9%) | 1.298 (2,6%) | 45 (0,1%) |
| Imobilizado | M-score | 20 (0,3%) | 708 (10,2%) | 5.984 (11,9%) | 278 (0,6%) |
| Fornecedores | prazo, índice | 20 (0,3%) | 481 (6,9%) | 5.663 (11,3%) | 124 (0,2%) |
| Passivo circulante | M-score | 20 (0,3%) | 81 (1,2%) | 1.610 (3,2%) | 16 (<0,1%) |
| Dívida de curto prazo | juro, índice | 20 (0,3%) | 1.128 (16,3%) | 32.471 (64,6%) | 2.365 (4,7%) |
| Dívida de longo prazo | M-score, juro, índice | 20 (0,3%) | 1.298 (18,7%) | 26.903 (53,5%) | 1.104 (2,2%) |
| Custo das vendas | prazo, índice | 20 (0,3%) | 562 (8,1%) | 16.518 (32,9%) | 409 (0,8%) |
| Resultado bruto | M-score | 20 (0,3%) | 166 (2,4%) | 14.703 (29,3%) | 272 (0,5%) |
| Despesas de vendas e administrativas | M-score | 20 (0,3%) | 167 (2,4%) | 26.653 (53,0%) | menos de 5 |
| Depreciação | M-score | 1.135 (16,4%) | 194 (2,8%) | 5.443 (10,8%) | 169 (0,3%) |
| Despesas financeiras (juros) | juro, índice | 0 | 274 (4,0%) | 18.624 (37,1%) | 295 (0,6%) |
| Lucro das operações continuadas | M-score | 0 | 35 (0,5%) | 1.055 (2,1%) | 13 (<0,1%) |
| Lucro líquido | lucro sem caixa, índice | 0 | 32 (0,5%) | 1.282 (2,6%) | oculto |
| Caixa das operações | M-score, lucro sem caixa, índice | 0 | 20 (0,3%) | 192 (0,4%) | menos de 5 |
| Patrimônio líquido | dívida | 0 | menos de 5 | — | — |
| Passivo total | dívida | — | — | 801 (1,6%) | 17 (<0,1%) |
| Caixa e equivalentes | índice | oculto | 165 (2,4%) | — | — |
| Aplicações financeiras | índice | 20 (0,3%) | 3.438 (49,7%) | — | — |
| Receitas financeiras | índice | 0 | 288 (4,2%) | — | — |

O sinal das financeiras do Brasil usa duas linhas da demonstração de resultado. Nas 517 empresa-anos delas, as outras receitas operacionais faltam em menos de 5, e o resultado antes dos tributos, em 215.

## 5. Os setores, e de onde vêm os números

Os grupos têm o mesmo nome nos dois países, para a comparação ser possível, mas ela é aproximada: o material de construção, por exemplo, fica em construção no Brasil e em máquinas, metais e outras indústrias nos EUA. Eles foram feitos para esta página, e nenhum teste os usa.

### Tabela 10. O que entra em cada setor

| Setor | Brasil: nomes da CVM | EUA: códigos SIC |
| --- | --- | --- |
| Agricultura, pesca e florestas | Agricultura (Açúcar, Álcool e Cana); Reflorestamento; Pesca | 100 a 999 |
| Mineração | Extração Mineral | 1000 a 1299; 1400 a 1499 |
| Petróleo e gás | Petróleo e Gás | 1300 a 1399; 2900 a 2999 |
| Construção | Construção Civil, Mat. Constr. e Decoração | 1500 a 1999 |
| Alimentos, bebidas, fumo e roupas | Alimentos; Bebidas e Fumo; Têxtil e Vestuário | 2000 a 2399; 3100 a 3199 |
| Remédios e higiene | Farmacêutico e Higiene | 2830 a 2849 |
| Química e borracha | Petroquímicos e Borracha | 2800 a 2829; 2850 a 2899; 3000 a 3099 |
| Máquinas, metais e outras indústrias | Máquinas, Equipamentos, Veículos e Peças; Metalurgia e Siderurgia; Papel e Celulose; Embalagens; Gráficas e Editoras; Brinquedos e Lazer | 2400 a 2799; 3200 a 3999 |
| Energia elétrica, água e gás | Energia Elétrica; Saneamento, Serv. Água e Gás | 4900 a 4999 |
| Transporte | Serviços Transporte e Logística | 4000 a 4799 |
| Telecomunicações | Telecomunicações | 4800 a 4899 |
| Comércio | Comércio (Atacado e Varejo) | 5000 a 5999 |
| Serviços | Comunicação e Informática; Hospedagem e Turismo; Educação; Serviços médicos | 7000 a 8999 |
| Bancos, seguros e crédito | Bancos; Intermediação Financeira; Arrendamento Mercantil; Seguradoras e Corretoras; Crédito Imobiliário | 6000 a 6999 |
| Securitizadoras e bolsas | Securitização de Recebíveis; Factoring; Bolsas de Valores/Mercadorias e Futuros; Emp. Adm. Part.-Bolsas de Valores/Mercadorias e Futuros | — |
| Sem setor | Sem Setor Principal; Cooperativas | sem código, ou com outro código |

- **Os números:** todos saem do [resultado gravado](laboratorio/amostra-do-artigo-v1.json), com o commit `4759078`. O comando é `python -m chiocca.laboratorio.amostra_do_artigo`.
- **Os arquivos lidos** são os que os estudos já usaram: o SHA-256 de cada um está no resultado e é o da cópia guardada.
- **A conferência:** a dívida de cada empresa-ano foi refeita a partir das contas e saiu igual à dos estudos.
- **As tabelas por companhia** ficam só no repositório privado do projeto.

## 6. O que as tabelas mostram sobre a diferença entre os dois países

- **Quem entra:** são 34.984 empresa-anos nos EUA, de 5.959 companhias, e 7.010 no Brasil, de 948. Mas entram 40,4% das empresa-anos dos EUA e 74,0% das do Brasil. O estudo dos EUA tira as financeiras e as SPACs (24,5%), e em 17,6% não dá para calcular nenhum sinal, contra 4,7% no Brasil.
- **Setores,** pela parte das que entram: no Brasil pesam mais energia elétrica, água e gás (17,9% contra 3,6% nos EUA), transporte (13,7% contra 1,7%) e construção (9,4% contra 1,1%); nos EUA, máquinas, metais e outras indústrias (36,4% contra 12,6% no Brasil), serviços (21,0% contra 5,9%) e remédios e higiene (8,0% contra 1,3%). A comparação é aproximada (seção 5).
- **Tamanho:** as não financeiras dos EUA são mais desiguais. O ativo do 3º quartil é 46 vezes o do 1º; no Brasil, 13 vezes.
- **Dívida:** na mediana das não financeiras, ela é 64,8% do ativo no Brasil e 56,5% nos EUA.
- **Contas que faltam:** é a diferença mais clara. No Brasil, o formulário da CVM tem linhas fixas: uma conta só falta bastante, depreciação (16,4%), mas muitas vêm com zero. Nos EUA, cada companhia escolhe as etiquetas dos números, e as contas que mais faltam são dívida de curto prazo (64,6%), dívida de longo prazo (53,5%) e despesas de vendas e administrativas (53,0%).
- **O que as tabelas não dizem:** se essas diferenças mudam o resultado dos sinais. E a mesma situação pode aparecer como zero no Brasil e como conta que falta nos EUA: uma companhia sem dívida, por exemplo.
