# Result of US-EXP-009: R2a and C1 within ROA and sales-growth deciles

> **Exploratory, not registered.** Generated from `docs/laboratorio/resultados/US-EXP-009-v1.json` (card US-EXP-009, version 1, approved by Roberto on 2026-12-13 with the adjustments to the artifact reading and to the barrier). Description only, in fiscal years 2011 to 2024, already seen: it is not a test and neither chooses nor discards a candidate. An alert is not an accusation.

Universe: 34,984 company-years of 5,959 companies, 676 positives. Common sample (with ROA, sales growth and leverage): 33,668 company-years of 5,825 companies, 654 positives.

## Part A: the question, in the common sample

R2a's alert RD, unstratified: +1.58 pp (3,170 in alert). Below, the RD within the deciles of each variable (the error from the bootstrap by company that redoes the deciles) and the coefficient of C1's percentile in the logistic regression with the decile dummies (the error clustered by company), with the 95% interval (estimate ± 1.96 × error) and its width.

| Signal | Deciles of | Estimate | Error | z | 95% interval | Width |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| R2a (alert RD) | leverage | +1.59 pp | 0.39 pp | 4.08 | [+0.82 pp; +2.35 pp] | 1.52 pp |
| C1 (percentile coefficient) | leverage | +0.4979 | 0.2098 | 2.37 | [+0.0866; +0.9091] | 0.8225 |
| R2a (alert RD) | ROA | +1.25 pp | 0.37 pp | 3.37 | [+0.52 pp; +1.98 pp] | 1.46 pp |
| C1 (percentile coefficient) | ROA | +0.5635 | 0.1873 | 3.01 | [+0.1964; +0.9305] | 0.7341 |
| R2a (alert RD) | sales growth | +1.24 pp | 0.34 pp | 3.60 | [+0.57 pp; +1.92 pp] | 1.35 pp |
| C1 (percentile coefficient) | sales growth | +0.4596 | 0.1924 | 2.39 | [+0.0825; +0.8367] | 0.7541 |

The reading written beforehand (card): linked, with the interval above zero; artifact, with the interval including zero and the estimate at most half of the one within the leverage deciles; inconclusive for power, with the interval including zero and the estimate above that half; the sample does not distinguish, with the leverage interval also not above zero.

| Signal | Deciles of | Reading |
| --- | --- | --- |
| R2a (alert RD) | ROA | linked |
| R2a (alert RD) | sales growth | linked |
| C1 (percentile coefficient) | ROA | linked |
| C1 (percentile coefficient) | sales growth | linked |

## Bridge to the confirmation: the whole universe, within the leverage deciles

In 34,984 company-years: R2a's alert RD +1.65 pp, interval [+0.89 pp; +2.41 pp]; C1's coefficient +0.5431, interval [+0.1381; +0.9480].

## Part B: the precision

Whole list from 2011 to 2024, in the whole universe (34,984 company-years), base rate 1.93%; the difference against leverage with the one-sided 95% lower bound of the bootstrap by company.

| Ranking | Precision 5% | Lift 5% | Diff. against leverage 5% | Lower bound | Precision 10% | Lift 10% | Diff. against leverage 10% | Lower bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R2a | 4.11% | 2.13 | +0.80 pp | +0.06 pp | 3.37% | 1.75 | +0.23 pp | -0.34 pp |
| C1 | 4.46% | 2.31 | +1.14 pp | +0.12 pp | 3.80% | 1.97 | +0.66 pp | +0.00 pp |
| leverage | 3.31% | 1.72 | — | — | 3.14% | 1.63 | — | — |
| random draw (base rate) | 1.93% | 1.00 | — | — | 1.93% | 1.00 | — | — |

Whole list from 2011 to 2024, in the common sample (33,668 company-years), base rate 1.94%; the difference against leverage with the one-sided 95% lower bound of the bootstrap by company.

| Ranking | Precision 5% | Lift 5% | Diff. against leverage 5% | Lower bound | Precision 10% | Lift 10% | Diff. against leverage 10% | Lower bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R2a | 4.10% | 2.11 | +0.83 pp | +0.00 pp | 3.33% | 1.71 | +0.09 pp | -0.42 pp |
| C1 | 4.51% | 2.32 | +1.25 pp | +0.24 pp | 3.80% | 1.96 | +0.56 pp | -0.06 pp |
| leverage | 3.27% | 1.68 | — | — | 3.24% | 1.67 | — | — |
| random draw (base rate) | 1.94% | 1.00 | — | — | 1.94% | 1.00 | — | — |

The top chosen within each fiscal year × decile cell, pooled over 2011 to 2024, in the common sample (base rate 1.94%): the precision of someone who cannot choose by ROA or by growth.

| Signal | Deciles of | Budget | In the top | Precision | Lift |
| --- | --- | ---: | ---: | ---: | ---: |
| R2a | leverage | 5% | 1,744 | 3.78% | 1.95 |
| R2a | leverage | 10% | 3,434 | 3.03% | 1.56 |
| C1 | leverage | 5% | 1,744 | 4.36% | 2.24 |
| C1 | leverage | 10% | 3,434 | 3.76% | 1.93 |
| R2a | ROA | 5% | 1,744 | 2.92% | 1.51 |
| R2a | ROA | 10% | 3,434 | 2.77% | 1.42 |
| C1 | ROA | 5% | 1,744 | 3.90% | 2.01 |
| C1 | ROA | 10% | 3,434 | 3.58% | 1.84 |
| R2a | sales growth | 5% | 1,744 | 3.15% | 1.62 |
| R2a | sales growth | 10% | 3,434 | 2.85% | 1.47 |
| C1 | sales growth | 5% | 1,744 | 3.44% | 1.77 |
| C1 | sales growth | 10% | 3,434 | 3.12% | 1.60 |

## Description without the outcome

Outside the common sample: 1,316 company-years of the universe, with 22 positives, as an aggregate. By fiscal year, in the universe, with the reasons (which do not exclude each other):

| Fiscal year | Company-years | With ROA | With growth | With both | In the common sample | ROA: missing account | ROA: average assets ≤ 0 | Growth: missing account | Growth: revenue at t−1 ≤ 0 | No leverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2,354 | 2,239 | 2,338 | 2,225 | 2,204 | 115 | 0 | 11 | 5 | 34 |
| 2012 | 2,733 | 2,577 | 2,721 | 2,565 | 2,549 | 156 | 0 | 10 | fewer than 5 | 23 |
| 2013 | 2,754 | 2,612 | 2,744 | 2,603 | 2,583 | 142 | 0 | 9 | fewer than 5 | 30 |
| 2014 | 2,730 | 2,618 | 2,727 | 2,615 | 2,597 | 112 | 0 | fewer than 5 | fewer than 5 | 24 |
| 2015 | 2,620 | 2,517 | 2,607 | 2,505 | 2,480 | 103 | 0 | 11 | fewer than 5 | 32 |
| 2016 | 2,447 | 2,353 | 2,440 | 2,346 | 2,320 | 94 | 0 | 6 | fewer than 5 | 32 |
| 2017 | 2,452 | 2,399 | 2,448 | 2,395 | 2,368 | 53 | 0 | fewer than 5 | fewer than 5 | 32 |
| 2018 | 2,491 | 2,454 | 2,481 | 2,444 | 2,417 | 37 | 0 | 8 | fewer than 5 | 33 |
| 2019 | 2,319 | 2,286 | 2,311 | 2,278 | 2,256 | 33 | 0 | 6 | fewer than 5 | 28 |
| 2020 | 2,393 | 2,368 | 2,384 | 2,359 | 2,339 | 25 | 0 | 6 | fewer than 5 | 24 |
| 2021 | 2,575 | 2,557 | 2,569 | 2,551 | 2,533 | 18 | 0 | fewer than 5 | fewer than 5 | 20 |
| 2022 | 2,479 | 2,463 | 2,472 | 2,456 | 2,438 | 16 | 0 | fewer than 5 | fewer than 5 | 21 |
| 2023 | 2,358 | 2,347 | 2,353 | 2,342 | 2,327 | 11 | 0 | fewer than 5 | fewer than 5 | 17 |
| 2024 | 2,279 | 2,270 | 2,274 | 2,265 | 2,257 | 9 | 0 | fewer than 5 | fewer than 5 | 8 |

In the common sample, in each decile (from lowest to highest, within each fiscal year), the fraction in R2a's alert and C1's mean percentile:

| Deciles of | Decile | Company-years | In R2a's alert | C1's mean percentile |
| --- | ---: | ---: | ---: | ---: |
| ROA | 1 | 3,371 | 35.98% | 67.8 |
| ROA | 2 | 3,368 | 14.01% | 69.0 |
| ROA | 3 | 3,363 | 8.18% | 67.6 |
| ROA | 4 | 3,367 | 6.92% | 67.4 |
| ROA | 5 | 3,369 | 5.55% | 69.0 |
| ROA | 6 | 3,362 | 4.67% | 69.8 |
| ROA | 7 | 3,366 | 4.69% | 71.6 |
| ROA | 8 | 3,364 | 3.45% | 71.9 |
| ROA | 9 | 3,367 | 4.13% | 73.4 |
| ROA | 10 | 3,371 | 6.53% | 77.3 |
| sales growth | 1 | 3,371 | 29.49% | 78.8 |
| sales growth | 2 | 3,368 | 10.12% | 70.7 |
| sales growth | 3 | 3,363 | 6.75% | 69.2 |
| sales growth | 4 | 3,367 | 5.41% | 69.6 |
| sales growth | 5 | 3,369 | 5.34% | 70.2 |
| sales growth | 6 | 3,362 | 5.26% | 70.4 |
| sales growth | 7 | 3,366 | 5.02% | 70.6 |
| sales growth | 8 | 3,364 | 6.45% | 70.4 |
| sales growth | 9 | 3,367 | 8.58% | 70.5 |
| sales growth | 10 | 3,371 | 11.69% | 64.3 |

In the common sample, the Spearman correlation within each fiscal year (the median across fiscal years, with the smallest and the largest):

| Signal | With | Fiscal years | Median | Smallest | Largest |
| --- | --- | ---: | ---: | ---: | ---: |
| R2a | ROA | 14 | -0.02 | -0.07 | 0.04 |
| R2a | sales growth | 14 | -0.22 | -0.30 | -0.19 |
| C1 | ROA | 14 | 0.01 | -0.04 | 0.05 |
| C1 | sales growth | 14 | -0.08 | -0.14 | 0.02 |

Limits (from the card): the fiscal years have already been seen; ten deciles are a coarse control; the definitions are the confirmation's, with no sensitivity test; there are many measures, with no correction for multiple comparisons; the common sample leaves out the company-years without t−1, with revenue at t−1 missing or ≤ 0 and with average assets ≤ 0. The RD describes association, not cause, and the absence of the outcome does not prove the absence of a problem.
