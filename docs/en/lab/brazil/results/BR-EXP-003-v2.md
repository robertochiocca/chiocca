# Result of BR-EXP-003: three candidates for v3, with 10% of alerts per fiscal year

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json` ([card BR-EXP-003, version 2](../BR-EXP-003-v2.md), approved by Roberto on 2026-12-25). The question: with 10% of the company-years in alert in each fiscal year, does any of the three candidates find the falls better than the naive rule and than the restatement history? The fall is the restatement that reduces equity or net income in the next DFP. Fiscal years 2010 to 2022, with the next DFP up to that of 2023, within the product seal (versions delivered by 2024-12-31). A restatement does not prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the signal policy or the product.

## The answer

**The chosen candidate neither won nor met the intermediate reading.** On the falls of 2018 to 2022, R2a did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 does not start from it.

| Condition | Measure | What was required | Met |
| --- | --- | --- | --- |
| (1) linked to the falls within the leverage deciles | — | z of 1.645 or more | no |
| (2) precision above the naive rule | — | lower limit above zero | no |
| (3) precision above the restatement history | — | lower limit above zero | no |
| (1), only among those that had never restated before | — | z of 1.645 or more | no |

The DR is the rate of falls of those in alert minus that of the others, within each leverage decile of the fiscal year, weighted by the size of the decile; z is the DR divided by the error. Precision is the share of those in alert that had a fall. The error and the one-sided 95% lower limit are those of 10,000 company resamples (seed `20261225`), with the same draw for the two rules of each difference. The last row only decides when (1) and (2) hold and (3) does not.

## The choice, in 2010 to 2016

The chosen one is the one with the highest precision on the falls: R2a. Picking the best of three favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.

| Rule | In alert | Falls in alert | Precision | Alarms per hit | Of the period's falls |
| --- | --- | --- | --- | --- | --- |
| R2a | 277 | 13 | 4.69% | 20.3 | 12.26% |
| C1 | 257 | 10 | 3.89% | 24.7 | 9.43% |
| D1 (the money measure) | 271 | 10 | 3.69% | 26.1 | 9.43% |
| naive rule | 257 | 8 | 3.11% | 31.1 | 7.55% |
| restatement history | 275 | 18 | 6.55% | 14.3 | 16.98% |
| draw on the same budget | — | — | 3.85% | 25.0 | — |

The draw hits, on average, the base rate: the falls divided by the company-years (106 in 2,754). Alarms per hit are those in alert without a fall divided by those with a fall.

## The single measurement, in 2018 to 2022

Only the chosen candidate and the two rules to beat were measured here, once. No company leaves this measure.

| Rule | In alert | Falls in alert | Precision | Alarms per hit | Of the period's falls |
| --- | --- | --- | --- | --- | --- |
| R2a | 243 | fewer than 5 | — | — | — |
| naive rule | 245 | 7 | 2.86% | 34.0 | 13.21% |
| restatement history | 254 | 5 | 1.97% | 49.8 | 9.43% |
| draw on the same budget | — | — | 2.16% | 45.3 | — |

The draw hits, on average, the base rate: the falls divided by the company-years (53 in 2,455). Alarms per hit are those in alert without a fall divided by those with a fall.

## Only among the companies that had never restated before

They are 1,803 company-years of 547 companies. The other counts do not appear: compared with those of the single measurement, they would let one deduce a count of 1 to 4. Whether it was met is in the first table.

## As description, deciding nothing

The same measures on the other outcomes, in 2018 to 2022, for R2a.

| Restatement | In alert | Restatements in alert | Precision | DR within deciles | z | Precision minus the naive rule's | Precision minus the history's |
| --- | --- | --- | --- | --- | --- | --- | --- |
| falls and increases together | 243 | — | — | — | — | — | — |
| only increases | 243 | fewer than 5 | — | — | — | — | — |

Parts of D1 above zero, among the 6,108 evaluated: J (interest) in 5,016, F (payables) in 2,870, R (receivables) in 2,940 and L (profit that did not become cash) in 1,517.

## Who entered

The alert is given among all those evaluated in the fiscal year; the measure uses those with a comparable next DFP. Without a value, and so never in alert: 331 in R2a, 0 in C1 and fewer than 5 in D1.

| Fiscal year | Evaluated | Alerts of each rule | With the next DFP | Had already restated |
| --- | --- | --- | --- | --- |
| 2010 | 408 | 41 | 361 | 0 |
| 2011 | 427 | 43 | 381 | 23 |
| 2012 | 427 | 43 | 394 | 41 |
| 2013 | 445 | 45 | 403 | 95 |
| 2014 | 434 | 44 | 401 | 94 |
| 2015 | 441 | 45 | 407 | 94 |
| 2016 | 432 | 44 | 407 | 100 |
| 2017 | 454 | 46 | 414 | 111 |
| 2018 | 451 | 46 | 409 | 115 |
| 2019 | 450 | 45 | 426 | 126 |
| 2020 | 544 | 55 | 512 | 138 |
| 2021 | 598 | 60 | 549 | 149 |
| 2022 | 597 | 60 | 559 | 153 |

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## Checks before measuring

- The inputs have the card's SHA-256.
- The clean run is that of study 1, in each fiscal year from 2010 to 2022 and company-year by company-year: each signal and each alert of v1.
- The restatement count is that of `docs/republicacoes_numeros.json`.
- The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw.

## What this result does not say

The limits are in the card. There are few events, and only a large effect would show. Whoever inflated earnings and never corrected them counts as a false alarm. Fiscal years 2018 to 2022 had already been used with v1, v2 and the naive rule: nothing here is confirmation. After this measurement, the annual restatement of 2018 to 2022 is spent. Brazilian non-financial listed companies; it does not automatically hold for the US.

## Run

Commit `eb918c3b9359a588db3b725762c39b644d378fbb`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-25 15:14 UTC to 2026-12-25 15:18 UTC. The inputs and their SHA-256 are in the JSON.
