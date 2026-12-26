# Result of BR-EXP-006: the conduct and the index, measured together, with 10% of alerts per fiscal year

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json` ([card BR-EXP-006, version 2](../BR-EXP-006-v2.md), approved by Roberto on 2026-12-25). The question: with 10% of the company-years in alert in each fiscal year, does the company's conduct up to the cutoff or the learned-weights index find the quarters restated downward better than the naive rule and than the restatement history? A downward quarter is one that the next year's ITR shows with a smaller net income or equity. A correction only for a new accounting standard or policy does not count ([rule](../../../reasons-rule.md)). Everything within the product seal (versions delivered by 2024-12-31). Correcting a number does not prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the signal policy or the product.

## The answer

**The conduct candidate neither won nor met the intermediate reading.** In 2018 to 2022, the candidate “the delay” did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 does not start from it.

**The index neither won nor met the intermediate reading.** In 2018 to 2022, the candidate “the index, with equal weights” did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 does not start from it.

After this measurement, the quarter restated downward of 2018 to 2022 is spent: no other signal is measured against it.

## The conditions of the conduct: the delay

| Condition | Measure | What was required | Met |
| --- | --- | --- | --- |
| (1) linked to the quarter restated downward within the leverage deciles | DR of +3.84 pp, z of 1.36 | z of 1.96 or more | no |
| (2) precision above the naive rule | +3.64 pp, lower limit of +0.14 pp | lower limit above zero | yes |
| (3) precision above the restatement history | +3.68 pp, lower limit of +0.35 pp | lower limit above zero | yes |
| (1), only among those that had never restated | DR of +3.50 pp, z of 1.11 | z of 1.96 or more | no |

## The conditions of the index: the index, with equal weights

| Condition | Measure | What was required | Met |
| --- | --- | --- | --- |
| (1) linked to the quarter restated downward within the leverage deciles | DR of +1.07 pp, z of 0.80 | z of 1.96 or more | no |
| (2) precision above the naive rule | +2.11 pp, lower limit of -0.85 pp | lower limit above zero | no |
| (3) precision above the restatement history | +2.15 pp, lower limit of -0.77 pp | lower limit above zero | no |
| (1), only among those that had never restated | — | z of 1.96 or more | no |

As there are two measurements in the same run, the cut is harder for each one.

The DR is the rate of events of those in alert minus that of the others, within each leverage decile of the fiscal year, weighted by the size of the decile; z is the DR divided by the error. Precision is the share of those in alert with a downward quarter. The error and the lower limit (percentile 2.5) are those of 10,000 company resamples (seed `20261225`), with the same draw for the two rules of each difference. The last row only decides when (1) and (2) hold and (3) does not.

## The choice of the conduct, in 2011 to 2016

The chosen one is the one with the highest precision: “the delay”. Picking the best of three favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.

| Rule | In alert | Downward quarters in alert | Precision | Alarms per hit | Of the period's downward quarters |
| --- | --- | --- | --- | --- | --- |
| the delay | 195 | 12 | 6.15% | 15.2 | — |
| the refiling | 226 | 7 | 3.10% | 31.3 | — |
| the marks together | 197 | 7 | 3.55% | 27.1 | — |
| naive rule | 212 | fewer than 5 | — | — | — |
| restatement history | 213 | 12 | 5.63% | 16.8 | — |
| draw on the same budget | — | — | — | — | — |

This period's total does not appear: compared with what is already published, it would let one deduce a count of 1 to 4.

## The single measurement, in 2018 to 2022

Only the candidates and the two rules to beat were measured here, once, on the same data. Whoever restated the year is out of the count, on both sides.

| Rule | In alert | Downward quarters in alert | Precision | Alarms per hit | Of the period's downward quarters |
| --- | --- | --- | --- | --- | --- |
| the delay | 195 | 13 | 6.67% | 14.0 | 18.31% |
| the index, with equal weights | 214 | 11 | 5.14% | 18.5 | 15.49% |
| naive rule | 231 | 7 | 3.03% | 32.0 | 9.86% |
| restatement history | 234 | 7 | 2.99% | 32.4 | 9.86% |
| draw on the same budget | — | — | 3.07% | 31.5 | — |

The draw hits, on average, the base rate: the cases of a quarter restated downward divided by the company-years (71 in 2,311). Alarms per hit are those in alert without a downward quarter divided by those with a downward quarter.

## Only among the companies that had never restated

“the delay”: They are 1,339 company-years of 442 companies, with 27 events. The list put 103 of them in alert and hit 5. The difference within the deciles is +3.50 pp, with z of 1.11.

“the index, with equal weights”: They are 1,339 company-years of 442 companies, with 27 events. The list put 111 of them in alert and hit fewer than 5. The difference within the deciles is —, with z of —.

## Who entered

The alert is given among all those evaluated in the fiscal year. Without a value, and so never in alert: 0 for the delay, 0 for the refiling and 0 for the marks together. For the index, from 2018 to 2022, they are fewer than 5: net income, operating cash flow or total assets are missing. In a tie of the refiling and of the marks together, the longest delay comes first and then the highest leverage.

| Fiscal year | Evaluated | Alerts of each rule | With the measure | Had already restated |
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

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## Checks before measuring

- The inputs have the card's SHA-256.
- Those evaluated are those of study 1.
- The events, before and after the reasons rule, and the marks up to the cutoff are those of the public counts (`docs/acontecimentos_numeros.json`).
- The frozen index has the SHA-256 of BR-EXP-008's result.
- The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw.

## What this result does not say

The limits are in the card. The CVM keeps only the last version of each ITR: whoever corrected the quarter by filing the ITR itself again does not appear here. There are few events, and only a large effect would show. Fiscal years 2018 to 2022 had already been used with other outcomes: nothing here is confirmation. Brazilian non-financial listed companies; it does not automatically hold for the US.

## Run

Commit `76b6764fc35f0777e2f7e85eb6d7fbcdb3c3dc50`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-26 20:44 UTC to 2026-12-26 20:50 UTC. The inputs and their SHA-256 are in the JSON.
