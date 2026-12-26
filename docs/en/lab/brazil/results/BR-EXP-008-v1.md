# Result of BR-EXP-008: the learned-weights index (it only learns, it does not measure)

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json` ([card BR-EXP-008, version 1](../BR-EXP-008-v1.md), approved by Roberto on 2026-12-25). The question: does a sum of six balance-sheet ingredients, with weights learned in Brazil and in the US, find the downward corrections better than a draw and than the naive rule, in companies that did not enter the learning? A downward correction is the fall in equity or income in the next DFP, or in the same quarter of the next year. A correction only for a new accounting standard or policy does not count ([rule](../../../reasons-rule.md)). Fiscal years 2010 to 2016 in Brazil and 2011 to 2016 in the US; no fiscal year from 2017 on was read with the event. Correcting a number does not prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the US confirmation, the signal policy or the product.

## The answer

**The index passed the gate.** The version that goes on is the one with equal weights. In Brazil, in companies that did not enter the learning of the weights that judged them, it hit more than a draw and more than the naive rule. By the rule written beforehand, it goes to the single measurement of BR-EXP-006, already frozen. This is not a test yet: the fiscal years are the same as those of the learning.

## The comparison, in companies outside the learning

The companies of Brazil were divided into 5 parts. Each part was judged by the weights learned with the other 4 and with the US. In each fiscal year, 10% of those evaluated are in alert. The equal weights and the naive rule (the highest leverage) learn nothing.

| Rule | In alert | Corrections in alert | Precision | Alarms per hit | Of the period's corrections |
| --- | --- | --- | --- | --- | --- |
| index, with the learned weights | 296 | 20 | 6.76% | 13.8 | 14.39% |
| index, with equal weights | 295 | 24 | 8.14% | 11.3 | 17.27% |
| naive rule | 294 | 14 | 4.76% | 20.0 | 10.07% |
| draw on the same budget | — | — | 4.72% | 20.2 | — |

The draw hits, on average, the base rate: the cases of downward correction divided by the company-years (139 in 2,947). Alarms per hit are those in alert without a correction divided by those with a correction.

## The six weights

The weight says how much the score rises when the ingredient rises one standard deviation; none can be negative. The folds column shows the smallest and the largest weight in the 5 parts. Percentile 99 and the standard deviation are those of Brazil, as a share of average assets. The weight of the cash that does not earn comes only from Brazil.

| Ingredient | Learned weight | In the 5 folds | Percentile 99 | Standard deviation | Above zero | Zero for a missing account |
| --- | --- | --- | --- | --- | --- | --- |
| interest above the CDI rate | 0.036 | 0.021 to 0.056 | 0.347 | 0.055 | 2,354 | 0 |
| payables that grow more than cost | 0.084 | 0.007 to 0.135 | 0.108 | 0.017 | 1,439 | 165 |
| receivables that grow more than revenue | 0.147 | 0.129 to 0.159 | 0.206 | 0.031 | 1,461 | 41 |
| inventories that grow more than cost, without the payables | 0.040 | 0.017 to 0.066 | 0.088 | 0.014 | 699 | 165 |
| the rest of the income that did not become cash | 0.135 | 0.118 to 0.148 | 0.328 | 0.048 | 606 | 0 |
| cash that does not earn | 0.062 | 0.031 to 0.082 | 0.035 | 0.005 | 607 | 0 |

## The penalty

The penalty holds back the size of the weights. The chosen one has the smallest loss outside the fold, in the two countries together: 100. The loss measures the error of the chances the model gives; smaller is better.

| Penalty (λ) | Average loss outside the fold |
| --- | --- |
| 0.01 | 0.14583 |
| 0.1 | 0.14583 |
| 1 | 0.14583 |
| 10 | 0.14582 |
| 100 | 0.14574 |

## A seventh item, only as a description

The item is the smaller of cash and debt, as a share of average assets. With it, the loss outside the fold goes from 0.14574 to 0.14574, and its weight is 0.000. It does not go to the measurement.

| Rule | In alert | Corrections in alert | Precision | Alarms per hit | Of the period's corrections |
| --- | --- | --- | --- | --- | --- |
| index, with the learned weights and a seventh item | 296 | 20 | 6.76% | 13.8 | 14.39% |

## Who entered

The two countries have the same total weight. Out of the learning are those in which the event cannot be seen, those without income, operating cash flow or assets, and those without leverage. In the US, the event is the outcome of the US study.

| Country | Fiscal years | Evaluated | Companies | With the measure | In the learning | With a correction | Weight of each one |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Brazil | 2010 to 2016 | 3,014 | 595 | 2,947 | 2,947 | 139 | 3.002 |
| US | 2011 to 2016 | 15,638 | 4,207 | 15,638 | 14,744 | 303 | 0.600 |

| Fiscal year in Brazil | Evaluated | Alerts of each rule | With the measure |
| --- | --- | --- | --- |
| 2010 | 408 | 41 | 361 |
| 2011 | 427 | 43 | 421 |
| 2012 | 427 | 43 | 420 |
| 2013 | 445 | 45 | 444 |
| 2014 | 434 | 44 | 432 |
| 2015 | 441 | 45 | 437 |
| 2016 | 432 | 44 | 432 |

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## Checks before learning

- The inputs have the card's SHA-256.
- Those evaluated and their leverage, redone from the accounts read, are those of study 1.
- The events of Brazil are those of the public counts (`docs/acontecimentos_numeros.json`).
- The US company-years, those with the outcome and those with the R2a are those already published in each fiscal year.
- The ingredients are those of the check recorded before the card (`docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json`).

## The frozen index

The weights and the constants are in `docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json`, SHA-256 `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`.

## What this result does not say

The limits are in the card. The comparison uses the same fiscal years as the learning: passing the gate is no proof that the index works, and its only measurement, if any, is that of BR-EXP-006. Picking the better of two versions favors whoever was lucky. The US outcome is not Brazil's. Non-financial companies.

## Run

Commit `f03d7d8d93ed4c0d2a1d7275bbeb2f88931a8a1c`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-26 20:18 UTC to 2026-12-26 20:24 UTC. The inputs and their SHA-256 are in the JSON.
