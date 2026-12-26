# Result of BR-EXP-007: the year-end turn that the quarters show, with 10% of alerts per fiscal year

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-007-v2.json` ([card BR-EXP-007, version 2](../BR-EXP-007-v2.md), approved by Roberto on 2026-12-25). The question: with 10% of the company-years in alert in each fiscal year, do those that tidy the balance sheet most only for the year-end picture have more problems in the filing afterwards? The problem is the DFP filed again, a delay or a notice, in the 12 months after the cutoff. A DFP filed again only for form does not count ([rule](../../../reasons-rule.md)). Everything within the product seal (versions delivered by 2024-12-31). A problem in the filing does not prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the signal policy or the product.

## The answer

**The chosen candidate neither won nor met the intermediate reading.** In 2018 to 2022, the candidate “the debt that vanishes” did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 does not start from it.

| Condition | Measure | What was required | Met |
| --- | --- | --- | --- |
| (1) linked to the problem in the filing within the leverage deciles | DR of +3.74 pp, z of 1.85 | z of 1.645 or more | yes |
| (2) precision above the naive rule | +2.98 pp, lower limit of -0.65 pp | lower limit above zero | no |
| (3) precision above the history of problems | +0.47 pp, lower limit of -3.71 pp | lower limit above zero | no |
| (1), only among those that had never had the problem | DR of +3.85 pp, z of 1.30 | z of 1.645 or more | no |

The DR is the rate of events of those in alert minus that of the others, within each leverage decile of the fiscal year, weighted by the size of the decile; z is the DR divided by the error. Precision is the share of those in alert with a problem. The error and the lower limit (percentile 5) are those of 10,000 company resamples (seed `20261225`), with the same draw for the two rules of each difference. The last row only decides when (1) and (2) hold and (3) does not.

## The choice, in 2012 to 2016

The chosen one is the one with the highest precision: “the debt that vanishes”. Picking the best of three favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.

| Rule | In alert | Problems in alert | Precision | Alarms per hit | Of the period's problems |
| --- | --- | --- | --- | --- | --- |
| the debt that vanishes | 198 | 18 | 9.09% | 10.0 | 11.84% |
| the payables that swell | 193 | 16 | 8.29% | 11.1 | 10.53% |
| the receivables that swell | 188 | 13 | 6.91% | 13.5 | 8.55% |
| naive rule | 184 | 24 | 13.04% | 6.7 | 15.79% |
| history of problems | 185 | 41 | 22.16% | 3.5 | 26.97% |
| draw on the same budget | — | — | 7.99% | 11.5 | — |

The draw hits, on average, the base rate: the problems in the filing divided by the company-years (152 in 1,902). Alarms per hit are those in alert without a problem divided by those with a problem.

## The single measurement, in 2018 to 2022

Only the chosen candidate and the two rules to beat were measured here, once. Whoever restated the year is out of the count, on both sides.

| Rule | In alert | Problems in alert | Precision | Alarms per hit | Of the period's problems |
| --- | --- | --- | --- | --- | --- |
| the debt that vanishes | 222 | 19 | 8.56% | 10.7 | 14.84% |
| naive rule | 233 | 13 | 5.58% | 16.9 | 10.16% |
| history of problems | 235 | 19 | 8.09% | 11.4 | 14.84% |
| draw on the same budget | — | — | 5.44% | 17.4 | — |

The draw hits, on average, the base rate: the problems in the filing divided by the company-years (128 in 2,352). Alarms per hit are those in alert without a problem divided by those with a problem.

## Only among the companies that had never had the problem

They are 1,458 company-years of 472 companies, with 69 events. The list put 137 of them in alert and hit 11. The difference within the deciles is +3.85 pp, with z of 1.30.

## Who entered

The alert is given among all those evaluated in the fiscal year. Without a value, and so never in alert: 746 for debt, 746 for payables and 746 for receivables; one of the six quarters, one of the accounts or the previous year's DFP is missing. The turn exceeded the size of total assets in 105, 48 and 49 cases, in part because of a number delivered on the wrong scale; the number enters as it was delivered.

| Fiscal year | Evaluated | Alerts of each rule | With the measure | Had already had it |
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

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## Checks before measuring

- The inputs have the card's SHA-256.
- Those evaluated and their leverage, redone from the accounts read, are those of study 1.
- The events, before and after the reasons rule, are those of the public counts (`docs/acontecimentos_numeros.json`).
- The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw.

## What this result does not say

The limits are in the card. A delay or a new filing has many reasons, and an acquisition, a borrowing or a large sale near the year-end also shows up as a turn. There are few events, and only a large effect would show. Fiscal years 2018 to 2022 had already been used with other outcomes: nothing here is confirmation. After this measurement, the problem in the filing of 2018 to 2022 is spent. Brazilian non-financial listed companies; it does not automatically hold for the US.

## Run

Commit `71bbf31b5a0b4e3a6c67bff9be06e1cd030a9995`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-26 19:55 UTC to 2026-12-26 20:00 UTC. The inputs and their SHA-256 are in the JSON.
