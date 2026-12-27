# Result of US-EXP-011: the equal-weights index in the US

> **Exploratory, not registered.** Generated from `docs/laboratorio/resultados/US-EXP-011-v1.json` ([card](../experiments/US-EXP-011-v1.md) approved by Roberto on 2026-12-26). It uses the outcome of the US study in fiscal years 2018 to 2024, already seen: only those from 2025 on can confirm. Aggregates only, with no list of companies. An alert is not an accusation.

16,894 evaluated company-years of 3,924 companies, in fiscal years 2018 to 2024, with 309 positives (1.83%). Without a score: 171. Without leverage: 151.

The index is the one frozen by BR-EXP-008 (SHA-256 `a694fe23d599…`), in the equal-weights version, with the US constants that were already in the file.

## The reading

**By the reading written beforehand, the index does not add.** The two conditions: the precision of the index's list minus that of leverage has its lower bound at -0.18 pp; the RD of the list within the leverage deciles has its lower bound at +1.88 pp. Only with both above zero would the reading be “adds”.

## The list: the 10% of each fiscal year with the highest score

Each ranking puts the same number of company-years on the list, 1,692. A random draw of this size would hit 30.9 on average (1.83%). Only the first row decides; the others are description.

| Ranking | With the outcome | Precision | Times the base rate | Minus that of leverage | Lower bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| equal-weights index | 68 | 4.02% | 2.20 | +0.71 pp | -0.18 pp |
| index without payables | 67 | 3.96% | 2.16 | +0.65 pp | -0.29 pp |
| R2a | 59 | 3.49% | 1.91 | +0.18 pp | -0.64 pp |
| C1 | 64 | 3.78% | 2.07 | +0.47 pp | -0.36 pp |
| v1 | 49 | 2.90% | 1.58 | -0.41 pp | -1.14 pp |
| leverage | 56 | 3.31% | 1.81 | — | — |

## The index's list within the deciles

The RD compares, within each decile of the fiscal year, the rate of those on the list with that of those off it. Only the one within the leverage deciles decides.

| Deciles of | Company-years | On the list | RD | Lower bound |
| --- | ---: | ---: | ---: | ---: |
| leverage | 16,743 | 1,682 | +2.79 pp | +1.88 pp |
| ROA | 16,745 | 1,692 | +2.52 pp | +1.63 pp |
| sales growth | 16,844 | hidden | +2.50 pp | +1.61 pp |

## The top 5% of the whole period, as description only

The same measure as US-EXP-005 and US-EXP-006 v2: 845 company-years at the top of the 2018 to 2024 list. The rows of R2a, C1, v1 and leverage are those already published by US-EXP-006 v2, checked before measuring the index.

| Ranking | Precision | Times the base rate | Minus that of leverage | Lower bound | RD within the leverage deciles | Lower bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| equal-weights index | 3.31% | 1.81 | +0.00 pp | -1.18 pp | +1.74 pp | +0.55 pp |
| R2a | 4.26% | 2.33 | +0.95 pp | -0.24 pp | +2.92 pp | +1.18 pp |
| C1 | 4.02% | 2.20 | +0.71 pp | -0.71 pp | +2.64 pp | +1.24 pp |
| v1 | 2.72% | 1.49 | -0.59 pp | -2.00 pp | +0.98 pp | +0.02 pp |
| leverage | 3.31% | 1.81 | — | — | — | — |

## The coverage of each ingredient

Among the 16,723 company-years with a score. An ingredient counts zero when one of its accounts is missing, and the company-year stays in the measure. Cash that yields nothing counts zero for all in the US, by design.

| Ingredient | Above zero | Zero with the accounts | Zero for lack of an account |
| --- | ---: | ---: | ---: |
| interest above the rate | 4,486 | 517 | 11,720 |
| payables | 7,151 | 7,385 | 2,187 |
| receivables | 6,975 | 7,555 | 2,193 |
| inventories | 4,298 | 6,756 | 5,669 |
| rest of earnings | 2,246 | 14,477 | 0 |
| cash that yields nothing | 0 | 16,723 | 0 |

## By fiscal year

Without the hits of each fiscal year: they are few, and the sum would reveal them.

| Fiscal year | Companies | Company-years | Positives | On the list |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 2,491 | 2,491 | 35 | 250 |
| 2019 | 2,319 | 2,319 | 28 | 232 |
| 2020 | 2,393 | 2,393 | 41 | 240 |
| 2021 | 2,575 | 2,575 | 57 | 258 |
| 2022 | 2,479 | 2,479 | 61 | 248 |
| 2023 | 2,358 | 2,358 | 61 | 236 |
| 2024 | 2,279 | 2,279 | 26 | 228 |

## What this does not say

R2a, TATA and DSRI were already measured in these fiscal years, and the index has similar ingredients. That is why the result is exploratory. The RD describes association, not cause. The outcome is the company saying that a published balance sheet is no longer reliable: its absence does not prove there was no problem. None of this carries over to Brazil.
