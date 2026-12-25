# Result of BR-EXP-002: v1's alert against the restatements of 2010 to 2022

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json` ([card BR-EXP-002, version 1](../BR-EXP-002-v1.md), with the design approved by Roberto on 2026-12-25). The question: within the same fiscal year and the same leverage decile, do the companies in v1's alert restate more? Fiscal years 2010 to 2022, with the next DFP up to that of 2023, within the product seal (versions delivered by 2024-12-31). A restatement does not prove an irregularity, and an alert is not an accusation. The result does not change v1, study 2, the signal policy or the product.

## The answer

**No link appeared.** The companies in v1's alert do not have more falls in the next DFP than the others, beyond the calculation's error, either within the leverage deciles or without them. By the reading written beforehand, v3 needs other signals.

**The control does not decide.** With 71 only-increases, the calculation does not say whether the alert is linked to them as much as to the falls.

Within the deciles, the rate of falls among those in alert minus that of the others (the DR) is +0.58 pp, with a 95% interval of [-0.28 pp; +1.45 pp] and z of 1.32. The rate of falls in the 5,623 company-years compared is 3.01%.

## The main measure, in the four ways of counting

The fall is the restatement that reduces equity or net income in the next DFP. The DR is the average of the rate differences of the leverage deciles, weighted by the size of each decile. The error is that of 10,000 company resamples that recompute the deciles (seed `20261225`), and z is the DR divided by the error. A link appears if z passes 1.645 even divided by the largest factor, and no link appears if it does not pass even divided by the smallest (the factors are further on).

| Way of counting | Company-years | Companies | In alert | Restatements | Restatements in alert | Strata left out | DR | 95% interval | z | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| the US confirmation's | 5,623 | 807 | 2,816 | 169 | 93 | 0 | +0.58 pp | [-0.28 pp; +1.45 pp] | 1.32 | no link appeared |
| without the company-years with a scale error | 5,588 | 806 | 2,801 | 169 | 93 | 0 | +0.58 pp | [-0.31 pp; +1.46 pp] | 1.28 | no link appeared |
| the scale error with a 0.5% tolerance | 5,623 | 807 | 2,816 | 166 | — | 0 | — | — | — | no link appeared |
| each fiscal year and decile as one cell | 5,623 | 807 | 2,816 | 169 | 93 | 0 | +0.71 pp | [-0.20 pp; +1.63 pp] | 1.53 | no link appeared |

A stratum (the decile, the fiscal year or the pair of the two) is left out when all of its company-years are in alert or none is.

In the way with —, the count and the DR do not appear: compared with those of the first, they would let one deduce a count of 1 to 4. The reading of that way is in the table and counts like the others.

## Without the deciles

The same calculation without separating by leverage: with all the company-years together, as in section 7.2 of the study 2 pre-registration, and within each fiscal year.

| Rule | Restatement | Comparison | In alert | Restatements | Restatements in alert | Rate in alert | Rate outside alert | DR | 95% interval | z | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | falls | without the deciles, all together | 2,816 | 169 | 93 | 3.30% | 2.71% | +0.60 pp | [-0.27 pp; +1.46 pp] | 1.35 | no link appeared |
| v1 | falls | without the deciles, within the fiscal year | 2,816 | 169 | 93 | 3.30% | 2.71% | +0.72 pp | [-0.16 pp; +1.60 pp] | 1.60 | no link appeared |

## The control: the only-increases

Inflated earnings appear as a fall in the restatement. If the alert is linked to the only-increases as much as to the falls, it measures instability. As there are fewer increases than falls, each DR within the deciles is divided by the rate of its own group: 0.19 for the falls and 0.41 for the only-increases. The difference is -0.21, with a 95% interval of [-0.78; 0.35] and z of -0.75.

| Rule | Restatement | Comparison | In alert | Restatements | Restatements in alert | Rate in alert | Rate outside alert | DR | 95% interval | z | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | only increases | within the deciles | 2,816 | 71 | 42 | 1.49% | 1.03% | +0.52 pp | [-0.10 pp; +1.14 pp] | 1.63 | no link appeared |
| v1 | only increases | without the deciles, all together | 2,816 | 71 | 42 | 1.49% | 1.03% | +0.46 pp | [-0.15 pp; +1.06 pp] | 1.49 | no link appeared |
| v1 | only increases | without the deciles, within the fiscal year | 2,816 | 71 | 42 | 1.49% | 1.03% | +0.45 pp | [-0.17 pp; +1.08 pp] | 1.42 | no link appeared |

## As description

None of these calculations decides anything, and there are many. The naive rule puts the most indebted decile in alert; that is why it appears only without the deciles. On the falls, all together, v1's DR minus the naive rule's is +0.68 pp, with a 95% interval of [-0.94 pp; +2.30 pp].

| Rule | Restatement | Comparison | In alert | Restatements | Restatements in alert | Rate in alert | Rate outside alert | DR | 95% interval | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | falls and increases together | within the deciles | 2,816 | 240 | 135 | 4.79% | 3.74% | +1.10 pp | [+0.04 pp; +2.16 pp] | 2.03 |
| v1 | falls and increases together | without the deciles, all together | 2,816 | 240 | 135 | 4.79% | 3.74% | +1.05 pp | [-0.00 pp; +2.11 pp] | 1.96 |
| v1 | falls and increases together | without the deciles, within the fiscal year | 2,816 | 240 | 135 | 4.79% | 3.74% | +1.17 pp | [+0.10 pp; +2.25 pp] | 2.14 |
| v2 | falls | within the deciles | 561 | 169 | 18 | 3.21% | 2.98% | +0.01 pp | [-1.54 pp; +1.55 pp] | 0.01 |
| v2 | falls | without the deciles, all together | 561 | 169 | 18 | 3.21% | 2.98% | +0.23 pp | [-1.28 pp; +1.73 pp] | 0.29 |
| v2 | falls | without the deciles, within the fiscal year | 561 | 169 | 18 | 3.21% | 2.98% | +0.29 pp | [-1.21 pp; +1.79 pp] | 0.38 |
| v2 | only increases | within the deciles | 561 | 71 | 10 | 1.78% | 1.21% | +0.91 pp | [-0.60 pp; +2.42 pp] | 1.18 |
| v2 | only increases | without the deciles, all together | 561 | 71 | 10 | 1.78% | 1.21% | +0.58 pp | [-0.63 pp; +1.79 pp] | 0.94 |
| v2 | only increases | without the deciles, within the fiscal year | 561 | 71 | 10 | 1.78% | 1.21% | +0.60 pp | [-0.61 pp; +1.82 pp] | 0.97 |
| v2 | falls and increases together | within the deciles | 561 | 240 | 28 | 4.99% | 4.19% | +0.92 pp | [-1.19 pp; +3.02 pp] | 0.85 |
| v2 | falls and increases together | without the deciles, all together | 561 | 240 | 28 | 4.99% | 4.19% | +0.80 pp | [-1.11 pp; +2.72 pp] | 0.82 |
| v2 | falls and increases together | without the deciles, within the fiscal year | 561 | 240 | 28 | 4.99% | 4.19% | +0.89 pp | [-1.00 pp; +2.79 pp] | 0.92 |
| naive rule | falls | without the deciles, all together | 546 | 169 | 16 | 2.93% | 3.01% | -0.08 pp | [-1.55 pp; +1.39 pp] | -0.11 |
| naive rule | falls | without the deciles, within the fiscal year | 546 | 169 | 16 | 2.93% | 3.01% | -0.03 pp | [-1.52 pp; +1.46 pp] | -0.04 |
| naive rule | only increases | without the deciles, all together | 546 | 71 | fewer than 5 | — | — | — | — | — |
| naive rule | only increases | without the deciles, within the fiscal year | 546 | 71 | fewer than 5 | — | — | — | — | — |
| naive rule | falls and increases together | without the deciles, all together | 546 | 240 | — | — | — | — | — | — |
| naive rule | falls and increases together | without the deciles, within the fiscal year | 546 | 240 | — | — | — | — | — | — |

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## What the calculation could see

Before the crossing, the falls were drawn again within each fiscal year and decile, in 500 replicates with 1,000 resamples each. With no effect at all, the standard deviation of z is 1.037, and z passes 1.645 in 3.40% of the replicates; it should be 5%. The reading uses the factors from 1.000 to 1.080: the smaller of 1 and the measured deviation, and the larger of the measured deviation and 1.08, that of the US confirmation. With the largest factor, the calculation would see in 8 out of 10 times a DR of 1.25 pp: a rate of falls in alert 1.53 times that of the others. A smaller effect may exist and not show here.

## Checks before measuring

- The inputs have the card's SHA-256.
- The company-years evaluated and in alert by v1 in each fiscal year are those registered in study 1 (`docs/resultados_numeros.json`).
- The company-years evaluated and in alert by v2 in each fiscal year are those of `docs/motor_v2_dentro_da_amostra.json`.
- The restatement count is that of `docs/republicacoes_numeros.json`: 6,108 company-years evaluated, 485 without a comparable next DFP and 5,623 compared, from 807 companies, with 169 falls, 71 only-increases and 35 scale errors.
- The deciles and the error of the main measure are those of the US confirmation's functions, in the same draw.

In alert among those compared: 2,816 by v1, 561 by v2 and 546 by the naive rule. Without leverage, and so without a decile: 0.

## What this result does not say

The limits are in the card. A restatement can be the correction of an error, a change in accounting policy or a demand from the regulator or the auditor. Whoever inflated earnings and never corrected them counts as no fall. These are the same fiscal years in which v1 was measured in study 1 and in which v2 was developed: nothing here is confirmation. Brazilian non-financial listed companies; it does not automatically hold for the US.

## Run

Commit `1ac79c44f101999bec3092b02c91782f9c5b9f4b`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-25 07:02 UTC to 2026-12-25 07:09 UTC. The inputs and their SHA-256 are in the JSON.
