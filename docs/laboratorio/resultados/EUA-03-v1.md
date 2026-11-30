# Resultado do EUA-03, versão 1: conta ausente ou outra tag no M-score

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.eua_03 --documentos` a partir de `EUA-03-v1.json`. Só contagens, sem o desfecho; o mapa congelado e o resultado registrado não mudam. Células com menos de 5 companhias: 0 suprimidas, 6 setores em "outros".

## Contagens registradas, refeitas

| Contagem | Registrado | Refeito |
| --- | ---: | ---: |
| não financeiras | 50.255 | 50.255 |
| com o M-score calculável | 8.406 | 8.406 |
| sem a dívida de longo prazo | 25.427 | 25.427 |
| sem a SG&A | 26.653 | 26.653 |

Leitura dos grupos: cada empresa-ano ausente fica no primeiro grupo que cobre todas as datas em que a conta do mapa falta (o pior grupo dessas datas).

## Sem a dívida de longo prazo (LVGI)

| Quintil de tamanho | empresa-anos | companhias | 1 · mesmo conceito | 2 · só partes | 3 · conceito mais largo | 4 · nenhuma | sem data de t-1 | sem falta nas datas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| todas | 25.427 | 5.528 | 203 (0,8%) | 6.904 (27,2%) | 712 (2,8%) | 17.607 (69,2%) | 1 (0,0%) | 0 (0,0%) |
| 1 | 8.562 | 2.584 | 34 (0,4%) | 1.948 (22,8%) | 116 (1,4%) | 6.463 (75,5%) | 1 (0,0%) | 0 (0,0%) |
| 2 | 7.000 | 1.999 | 37 (0,5%) | 1.961 (28,0%) | 103 (1,5%) | 4.899 (70,0%) | 0 (0,0%) | 0 (0,0%) |
| 3 | 5.662 | 1.479 | 44 (0,8%) | 1.486 (26,2%) | 168 (3,0%) | 3.964 (70,0%) | 0 (0,0%) | 0 (0,0%) |
| 4 | 2.893 | 762 | 40 (1,4%) | 1.015 (35,1%) | 164 (5,7%) | 1.674 (57,9%) | 0 (0,0%) | 0 (0,0%) |
| 5 | 1.229 | 297 | 48 (3,9%) | 486 (39,5%) | 161 (13,1%) | 534 (43,4%) | 0 (0,0%) | 0 (0,0%) |
| sem ativo | 81 | 55 | 0 (0,0%) | 8 (9,9%) | 0 (0,0%) | 73 (90,1%) | 0 (0,0%) | 0 (0,0%) |

Do grupo 4, sem nenhuma tag de juros do mapa: 9.625 empresa-anos.

Empresa-anos ausentes com cada tag candidata (com valor zero entre parênteses):

- `LongTermDebt`: 1.122 (169)
- `LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities`: 16 (0)
- `LongTermDebtCurrent`: 1.771 (326)
- `LongTermDebtAndCapitalLeaseObligationsCurrent`: 253 (16)
- `LongTermNotesPayable`: 2.735 (400)
- `LongTermLineOfCredit`: 1.521 (304)
- `SeniorLongTermNotes`: 444 (42)
- `ConvertibleLongTermNotesPayable`: 1.300 (249)
- `LongTermLoansPayable`: 787 (106)
- `SecuredLongTermDebt`: 616 (92)
- `UnsecuredLongTermDebt`: 199 (29)
- `OtherLongTermDebtNoncurrent`: 649 (79)
- `NotesPayableRelatedPartiesNoncurrent`: 835 (149)
- `FinanceLeaseLiabilityNoncurrent`: 1.199 (144)
- `DebtLongtermAndShorttermCombinedAmount`: 1 (0)
- `DebtInstrumentCarryingAmount`: 36 (5)

## Sem a SG&A (SGAI)

| Quintil de tamanho | empresa-anos | companhias | 1 · mesmo conceito | 2 · só partes | 3 · conceito mais largo | 4 · nenhuma | sem data de t-1 | sem falta nas datas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| todas | 26.653 | 5.298 | 11.241 (42,2%) | 11.278 (42,3%) | 2.848 (10,7%) | 1.284 (4,8%) | 2 (0,0%) | 0 (0,0%) |
| 1 | 7.186 | 2.262 | 2.579 (35,9%) | 3.801 (52,9%) | 462 (6,4%) | 342 (4,8%) | 2 (0,0%) | 0 (0,0%) |
| 2 | 6.075 | 1.695 | 3.154 (51,9%) | 2.458 (40,5%) | 348 (5,7%) | 115 (1,9%) | 0 (0,0%) | 0 (0,0%) |
| 3 | 5.217 | 1.353 | 2.854 (54,7%) | 1.876 (36,0%) | 334 (6,4%) | 153 (2,9%) | 0 (0,0%) | 0 (0,0%) |
| 4 | 4.120 | 958 | 1.709 (41,5%) | 1.528 (37,1%) | 605 (14,7%) | 278 (6,7%) | 0 (0,0%) | 0 (0,0%) |
| 5 | 3.960 | 620 | 928 (23,4%) | 1.566 (39,5%) | 1.094 (27,6%) | 372 (9,4%) | 0 (0,0%) | 0 (0,0%) |
| sem ativo | 95 | 69 | 17 (17,9%) | 49 (51,6%) | 5 (5,3%) | 24 (25,3%) | 0 (0,0%) | 0 (0,0%) |

Empresa-anos ausentes com cada tag candidata (com valor zero entre parênteses):

- `GeneralAndAdministrativeExpense`: 22.098 (8)
- `SellingAndMarketingExpense`: 9.376 (33)
- `SellingExpense`: 1.558 (13)
- `MarketingAndAdvertisingExpense`: 752 (17)
- `MarketingExpense`: 415 (4)
- `OtherSellingGeneralAndAdministrativeExpense`: 322 (3)
- `OperatingExpenses`: 16.518 (4)
- `CostsAndExpenses`: 6.801 (5)

## Cobertura do M-score

### Por quintil de tamanho

| Quintil de tamanho | empresa-anos | companhias | com o M-score | fração |
| --- | ---: | ---: | ---: | ---: |
| 1 | 10.028 | 2.872 | 234 | 2,3% |
| 2 | 10.018 | 2.470 | 895 | 8,9% |
| 3 | 10.018 | 2.261 | 1.471 | 14,7% |
| 4 | 10.018 | 1.930 | 2.706 | 27,0% |
| 5 | 10.024 | 1.324 | 3.100 | 30,9% |
| sem ativo | 149 | 94 | 0 | 0,0% |

### Por setor (SIC de 2 dígitos)

| Setor | empresa-anos | companhias | com o M-score | fração |
| --- | ---: | ---: | ---: | ---: |
| 01 | 190 | 44 | 71 | 37,4% |
| 07 | 103 | 19 | 20 | 19,4% |
| 09 | 26 | 6 | 1 | 3,8% |
| 10 | 348 | 103 | 33 | 9,5% |
| 12 | 181 | 32 | 20 | 11,0% |
| 13 | 2.528 | 467 | 55 | 2,2% |
| 14 | 186 | 28 | 59 | 31,7% |
| 15 | 269 | 51 | 10 | 3,7% |
| 16 | 211 | 25 | 34 | 16,1% |
| 17 | 203 | 35 | 47 | 23,2% |
| 20 | 1.251 | 226 | 390 | 31,2% |
| 21 | 115 | 20 | 24 | 20,9% |
| 22 | 124 | 16 | 58 | 46,8% |
| 23 | 326 | 56 | 131 | 40,2% |
| 24 | 200 | 32 | 77 | 38,5% |
| 25 | 256 | 32 | 103 | 40,2% |
| 26 | 322 | 51 | 138 | 42,9% |
| 27 | 377 | 69 | 89 | 23,6% |
| 28 | 6.832 | 1.231 | 1.140 | 16,7% |
| 29 | 210 | 34 | 44 | 21,0% |
| 30 | 441 | 63 | 149 | 33,8% |
| 31 | 140 | 18 | 30 | 21,4% |
| 32 | 193 | 32 | 70 | 36,3% |
| 33 | 570 | 66 | 257 | 45,1% |
| 34 | 763 | 98 | 234 | 30,7% |
| 35 | 2.383 | 339 | 655 | 27,5% |
| 36 | 3.862 | 589 | 816 | 21,1% |
| 37 | 1.381 | 202 | 488 | 35,3% |
| 38 | 3.836 | 572 | 674 | 17,6% |
| 39 | 450 | 83 | 82 | 18,2% |
| 40 | 104 | 14 | 0 | 0,0% |
| 42 | 266 | 33 | 0 | 0,0% |
| 44 | 223 | 28 | 20 | 9,0% |
| 45 | 298 | 41 | 0 | 0,0% |
| 46 | 189 | 24 | 9 | 4,8% |
| 47 | 292 | 58 | 15 | 5,1% |
| 48 | 1.457 | 244 | 212 | 14,6% |
| 49 | 1.843 | 287 | 123 | 6,7% |
| 50 | 996 | 168 | 289 | 29,0% |
| 51 | 752 | 128 | 237 | 31,5% |
| 52 | 158 | 18 | 50 | 31,6% |
| 53 | 267 | 31 | 83 | 31,1% |
| 54 | 214 | 40 | 21 | 9,8% |
| 55 | 352 | 49 | 138 | 39,2% |
| 56 | 479 | 57 | 106 | 22,1% |
| 57 | 205 | 33 | 52 | 25,4% |
| 58 | 802 | 129 | 43 | 5,4% |
| 59 | 1.047 | 208 | 147 | 14,0% |
| 70 | 429 | 67 | 7 | 1,6% |
| 72 | 261 | 58 | 43 | 16,5% |
| 73 | 7.868 | 1.525 | 510 | 6,5% |
| 75 | 121 | 23 | 0 | 0,0% |
| 76 | 35 | 8 | 9 | 25,7% |
| 78 | 297 | 71 | 8 | 2,7% |
| 79 | 527 | 123 | 30 | 5,7% |
| 80 | 961 | 188 | 67 | 7,0% |
| 82 | 347 | 65 | 20 | 5,8% |
| 83 | 32 | 8 | 12 | 37,5% |
| 87 | 1.056 | 214 | 146 | 13,8% |
| 99 | 19 | 7 | 0 | 0,0% |
| outros | 81 | 17 | 10 | 12,3% |

### Por exercício (só descrição)

| Exercício | empresa-anos | companhias | com o M-score | fração |
| --- | ---: | ---: | ---: | ---: |
| 2011 | 3.386 | 3.386 | 589 | 17,4% |
| 2012 | 3.928 | 3.928 | 687 | 17,5% |
| 2013 | 3.940 | 3.939 | 702 | 17,8% |
| 2014 | 3.940 | 3.936 | 697 | 17,7% |
| 2015 | 3.768 | 3.767 | 681 | 18,1% |
| 2016 | 3.487 | 3.486 | 649 | 18,6% |
| 2017 | 3.454 | 3.453 | 677 | 19,6% |
| 2018 | 3.529 | 3.528 | 670 | 19,0% |
| 2019 | 3.278 | 3.278 | 590 | 18,0% |
| 2020 | 3.437 | 3.437 | 535 | 15,6% |
| 2021 | 3.734 | 3.734 | 524 | 14,0% |
| 2022 | 3.631 | 3.631 | 489 | 13,5% |
| 2023 | 3.441 | 3.441 | 462 | 13,4% |
| 2024 | 3.302 | 3.301 | 454 | 13,7% |
