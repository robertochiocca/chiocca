# US-EXP-010 result: synthetic injection of known manipulation

> **Exploratory, not registered.** Generated from `docs/laboratorio/resultados/US-EXP-010-v1.json` (card US-EXP-010, version 1, approved by Roberto on 2026-12-14 with three adjustments). It measures sensitivity, not effectiveness: the mechanics are chosen by us, and the result says how much each alert responds to this manipulation, not how much real manipulation it finds. It does not use the outcome; fiscal years 2011 to 2024. It runs before the confirmation freeze and does not choose, discard or reorder any signal; it does not change the confirmation or the secondary questions. An alert is not an accusation.

Universe: 34,984 company-years of 5,959 companies, those evaluated by v1.

## Checks before measuring

- The universe and v1's alert rate in each fiscal year match the registered result (`docs/eua_resultado.json`, without reading the outcome).
- The clean run reproduces v1's signals and alerts from the US study table, R2a, R2b and R4 from the US-EXP-006 v2 intermediate table, and C1 from `us_exp_008.c1`.
- The 0% injection reproduces each signal and each alert: 29,138 company-years under expense, 30,822 under revenue and 14,221 under margin.

The exact negative controls: at each size, no alert changes; values change only by rounding (the largest relative deviation beside them).

| Mechanic | Signal | Where | Size | Company-years | Alerts that change | Largest relative deviation |
| --- | --- | --- | --- | --- | --- | --- |
| expense through current liabilities | R2b | all eligible company-years | 1% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R4 | all eligible company-years | 1% | 29,138 | 0 | 2.8e-16 |
| expense through current liabilities | R2a | only with the narrow payables tag | 1% | 26,278 | 0 | 0.0e+00 |
| expense through current liabilities | implied interest rate (part of v1) | all eligible company-years | 1% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R2b | all eligible company-years | 2% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R4 | all eligible company-years | 2% | 29,138 | 0 | 4.2e-16 |
| expense through current liabilities | R2a | only with the narrow payables tag | 2% | 26,278 | 0 | 0.0e+00 |
| expense through current liabilities | implied interest rate (part of v1) | all eligible company-years | 2% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R2b | all eligible company-years | 5% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R4 | all eligible company-years | 5% | 29,138 | 0 | 2.1e-16 |
| expense through current liabilities | R2a | only with the narrow payables tag | 5% | 26,278 | 0 | 0.0e+00 |
| expense through current liabilities | implied interest rate (part of v1) | all eligible company-years | 5% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R2b | all eligible company-years | 10% | 29,138 | 0 | 0.0e+00 |
| expense through current liabilities | R4 | all eligible company-years | 10% | 29,138 | 0 | 4.2e-16 |
| expense through current liabilities | R2a | only with the narrow payables tag | 10% | 26,278 | 0 | 0.0e+00 |
| expense through current liabilities | implied interest rate (part of v1) | all eligible company-years | 10% | 29,138 | 0 | 0.0e+00 |
| revenue through receivables | implied interest rate (part of v1) | all eligible company-years | 1% | 30,822 | 0 | 0.0e+00 |
| revenue through receivables | implied interest rate (part of v1) | all eligible company-years | 2% | 30,822 | 0 | 0.0e+00 |
| revenue through receivables | implied interest rate (part of v1) | all eligible company-years | 5% | 30,822 | 0 | 0.0e+00 |
| revenue through receivables | implied interest rate (part of v1) | all eligible company-years | 10% | 30,822 | 0 | 0.0e+00 |
| margin | implied interest rate (part of v1) | all eligible company-years | 1% | 14,221 | 0 | 0.0e+00 |
| margin | implied interest rate (part of v1) | all eligible company-years | 2% | 14,221 | 0 | 0.0e+00 |
| margin | implied interest rate (part of v1) | all eligible company-years | 5% | 14,221 | 0 | 0.0e+00 |
| margin | implied interest rate (part of v1) | all eligible company-years | 10% | 14,221 | 0 | 0.0e+00 |

## Who receives each injection

Eligibility is judged at the largest size (10%), so the same company-years receive the four sizes. The reasons are counted in the card's order (the first one that fails).

| Mechanic | Eligible | Companies | Not eligible, by reason |
| --- | --- | --- | --- |
| expense through current liabilities | 29,138 | 5,449 | total assets at t−1 missing or not positive: 46; current liabilities missing: 195; current liabilities below 10% of assets at t−1: 4,403; payables (broad tag) below 10% of assets at t−1: 1,202 |
| revenue through receivables | 30,822 | 5,309 | total assets at t−1 missing or not positive: 46; revenue missing: 0; receivables missing: 4,116 |
| margin | 14,221 | 1,652 | total assets at t−1 missing or not positive: 46; revenue missing: 0; receivables missing: 4,116; cost of sales missing: 3,207; payables missing: 946; fewer than 3 other fiscal years with the margin: 3,185; median margin not positive: 9,263 |

## The main measures

For each mechanic, size and signal: the alert rate before and after the injection in the same company-years, the difference (after − before) with the 95% interval (difference ± 1.96 × error from the bootstrap by company, 10,000 resamples) and its width, and the shares of those not in alert that enter and of those in alert that leave. The reading is the one written beforehand, in the card; the mark † points to a pair that changes only through the assets in the denominator and gave "sensitive".

### Expense through current liabilities

| Signal | Size | Company-years | Companies | Before | After | Difference | 95% interval | Width | Enter | Leave | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alert) | 1% | 29,138 | 5,449 | 14.36% | 14.29% | -0.07 pp | [-0.14 pp; +0.00 pp] | 0.15 pp | 0.13% | 1.27% | no distinguishable difference |
| v1 (alert) | 2% | 29,138 | 5,449 | 14.36% | 14.23% | -0.12 pp | [-0.23 pp; -0.02 pp] | 0.20 pp | 0.24% | 2.27% | in the opposite direction |
| v1 (alert) | 5% | 29,138 | 5,449 | 14.36% | 14.44% | +0.08 pp | [-0.09 pp; +0.25 pp] | 0.34 pp | 0.89% | 4.73% | no distinguishable difference |
| v1 (alert) | 10% | 29,138 | 5,449 | 14.36% | 16.19% | +1.83 pp | [+1.53 pp; +2.13 pp] | 0.60 pp | 3.29% | 6.89% | sensitive |
| M-score (part of v1) | 1% | 7,472 | 1,398 | 6.79% | 7.29% | +0.51 pp | [+0.34 pp; +0.67 pp] | 0.33 pp | 0.55% | 0.00% | sensitive |
| M-score (part of v1) | 2% | 7,472 | 1,398 | 6.79% | 7.71% | +0.92 pp | [+0.70 pp; +1.14 pp] | 0.44 pp | 0.99% | 0.00% | sensitive |
| M-score (part of v1) | 5% | 7,472 | 1,398 | 6.79% | 10.06% | +3.28 pp | [+2.86 pp; +3.70 pp] | 0.84 pp | 3.52% | 0.00% | sensitive |
| M-score (part of v1) | 10% | 7,472 | 1,398 | 6.79% | 18.62% | +11.83 pp | [+11.02 pp; +12.64 pp] | 1.62 pp | 12.69% | 0.00% | sensitive |
| DPO jump (part of v1) | 1% | 25,621 | 4,800 | 10.16% | 9.94% | -0.22 pp | [-0.29 pp; -0.15 pp] | 0.14 pp | 0.00% | 2.15% | in the opposite direction |
| DPO jump (part of v1) | 2% | 25,621 | 4,800 | 10.16% | 9.78% | -0.39 pp | [-0.49 pp; -0.29 pp] | 0.20 pp | 0.00% | 3.80% | in the opposite direction |
| DPO jump (part of v1) | 5% | 25,621 | 4,800 | 10.16% | 9.36% | -0.80 pp | [-0.95 pp; -0.65 pp] | 0.30 pp | 0.00% | 7.91% | in the opposite direction |
| DPO jump (part of v1) | 10% | 25,621 | 4,800 | 10.16% | 8.99% | -1.17 pp | [-1.35 pp; -0.99 pp] | 0.36 pp | 0.00% | 11.52% | in the opposite direction |
| implied interest rate (part of v1) | 1% | 9,036 | 2,056 | 14.33% | 14.33% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 2% | 9,036 | 2,056 | 14.33% | 14.33% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 5% | 9,036 | 2,056 | 14.33% | 14.33% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 10% | 9,036 | 2,056 | 14.33% | 14.33% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| C1 (top decile) | 1% | 29,128 | 5,448 | 9.92% | 10.20% | +0.28 pp | [+0.21 pp; +0.35 pp] | 0.14 pp | 0.35% | 0.35% | sensitive |
| C1 (top decile) | 2% | 29,128 | 5,448 | 9.92% | 10.55% | +0.63 pp | [+0.52 pp; +0.73 pp] | 0.21 pp | 0.78% | 0.76% | sensitive |
| C1 (top decile) | 5% | 29,128 | 5,448 | 9.92% | 12.07% | +2.16 pp | [+1.96 pp; +2.36 pp] | 0.40 pp | 2.58% | 1.70% | sensitive |
| C1 (top decile) | 10% | 29,128 | 5,448 | 9.92% | 19.69% | +9.77 pp | [+9.30 pp; +10.24 pp] | 0.94 pp | 11.16% | 2.80% | sensitive |
| R2a | 1% | 25,622 | 4,798 | 12.04% | 11.77% | -0.27 pp | [-0.34 pp; -0.19 pp] | 0.14 pp | 0.00% | 2.20% | in the opposite direction |
| R2a | 2% | 25,622 | 4,798 | 12.04% | 11.56% | -0.48 pp | [-0.57 pp; -0.38 pp] | 0.20 pp | 0.00% | 3.96% | in the opposite direction |
| R2a | 5% | 25,622 | 4,798 | 12.04% | 11.11% | -0.92 pp | [-1.07 pp; -0.78 pp] | 0.29 pp | 0.00% | 7.68% | in the opposite direction |
| R2a | 10% | 25,622 | 4,798 | 12.04% | 10.66% | -1.37 pp | [-1.56 pp; -1.19 pp] | 0.38 pp | 0.00% | 11.41% | in the opposite direction |
| R2b | 1% | 25,535 | 4,810 | 11.45% | 11.45% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R2b | 2% | 25,535 | 4,810 | 11.45% | 11.45% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R2b | 5% | 25,535 | 4,810 | 11.45% | 11.45% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R2b | 10% | 25,535 | 4,810 | 11.45% | 11.45% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R4 | 1% | 16,749 | 3,519 | 11.28% | 11.28% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R4 | 2% | 16,749 | 3,519 | 11.28% | 11.28% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R4 | 5% | 16,749 | 3,519 | 11.28% | 11.28% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| R4 | 10% | 16,749 | 3,519 | 11.28% | 11.28% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |

### Revenue through receivables

| Signal | Size | Company-years | Companies | Before | After | Difference | 95% interval | Width | Enter | Leave | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alert) | 1% | 30,822 | 5,309 | 13.03% | 13.65% | +0.62 pp | [+0.48 pp; +0.76 pp] | 0.28 pp | 0.75% | 0.22% | sensitive |
| v1 (alert) | 2% | 30,822 | 5,309 | 13.03% | 14.55% | +1.52 pp | [+1.28 pp; +1.77 pp] | 0.49 pp | 1.81% | 0.37% | sensitive |
| v1 (alert) | 5% | 30,822 | 5,309 | 13.03% | 19.25% | +6.22 pp | [+5.66 pp; +6.78 pp] | 1.13 pp | 7.20% | 0.32% | sensitive |
| v1 (alert) | 10% | 30,822 | 5,309 | 13.03% | 29.65% | +16.62 pp | [+15.59 pp; +17.65 pp] | 2.06 pp | 19.13% | 0.17% | sensitive |
| M-score (part of v1) | 1% | 8,406 | 1,490 | 6.66% | 9.26% | +2.59 pp | [+2.05 pp; +3.13 pp] | 1.08 pp | 2.92% | 1.96% | sensitive |
| M-score (part of v1) | 2% | 8,406 | 1,490 | 6.66% | 12.84% | +6.17 pp | [+5.29 pp; +7.06 pp] | 1.77 pp | 6.83% | 3.04% | sensitive |
| M-score (part of v1) | 5% | 8,406 | 1,490 | 6.66% | 31.30% | +24.64 pp | [+22.87 pp; +26.41 pp] | 3.54 pp | 26.56% | 2.32% | sensitive |
| M-score (part of v1) | 10% | 8,406 | 1,490 | 6.66% | 71.58% | +64.92 pp | [+63.07 pp; +66.76 pp] | 3.69 pp | 69.64% | 1.25% | sensitive |
| DPO jump (part of v1) | 1% | 26,600 | 4,618 | 8.96% | 8.96% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| DPO jump (part of v1) | 2% | 26,600 | 4,618 | 8.96% | 8.96% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| DPO jump (part of v1) | 5% | 26,600 | 4,618 | 8.96% | 8.96% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| DPO jump (part of v1) | 10% | 26,600 | 4,618 | 8.96% | 8.96% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 1% | 9,983 | 2,128 | 13.05% | 13.05% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 2% | 9,983 | 2,128 | 13.05% | 13.05% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 5% | 9,983 | 2,128 | 13.05% | 13.05% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 10% | 9,983 | 2,128 | 13.05% | 13.05% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| C1 (top decile) | 1% | 30,814 | 5,306 | 9.32% | 12.72% | +3.40 pp | [+3.05 pp; +3.74 pp] | 0.69 pp | 3.75% | 0.03% | sensitive |
| C1 (top decile) | 2% | 30,814 | 5,306 | 9.32% | 16.64% | +7.31 pp | [+6.77 pp; +7.86 pp] | 1.09 pp | 8.07% | 0.03% | sensitive |
| C1 (top decile) | 5% | 30,814 | 5,306 | 9.32% | 27.58% | +18.25 pp | [+17.36 pp; +19.15 pp] | 1.79 pp | 20.13% | 0.03% | sensitive |
| C1 (top decile) | 10% | 30,814 | 5,306 | 9.32% | 44.17% | +34.85 pp | [+33.80 pp; +35.90 pp] | 2.09 pp | 38.45% | 0.10% | sensitive |
| R2a | 1% | 26,602 | 4,618 | 9.81% | 9.76% | -0.05 pp | [-0.08 pp; -0.02 pp] | 0.06 pp | 0.00% | 0.50% | in the opposite direction |
| R2a | 2% | 26,602 | 4,618 | 9.81% | 9.73% | -0.08 pp | [-0.12 pp; -0.05 pp] | 0.07 pp | 0.00% | 0.84% | in the opposite direction |
| R2a | 5% | 26,602 | 4,618 | 9.81% | 9.61% | -0.20 pp | [-0.25 pp; -0.14 pp] | 0.11 pp | 0.00% | 2.03% | in the opposite direction |
| R2a | 10% | 26,602 | 4,618 | 9.81% | 9.42% | -0.39 pp | [-0.46 pp; -0.31 pp] | 0.15 pp | 0.00% | 3.95% | in the opposite direction |
| R2b | 1% | 30,585 | 5,248 | 10.76% | 8.12% | -2.64 pp | [-2.83 pp; -2.45 pp] | 0.38 pp | 0.04% | 24.85% | in the opposite direction |
| R2b | 2% | 30,585 | 5,248 | 10.76% | 6.61% | -4.15 pp | [-4.39 pp; -3.91 pp] | 0.48 pp | 0.05% | 38.97% | in the opposite direction |
| R2b | 5% | 30,585 | 5,248 | 10.76% | 4.14% | -6.62 pp | [-6.94 pp; -6.31 pp] | 0.63 pp | 0.07% | 62.09% | in the opposite direction |
| R2b | 10% | 30,585 | 5,248 | 10.76% | 2.55% | -8.21 pp | [-8.58 pp; -7.85 pp] | 0.74 pp | 0.10% | 77.10% | in the opposite direction |
| R4 | 1% | 18,385 | 3,625 | 10.90% | 10.83% | -0.07 pp | [-0.10 pp; -0.03 pp] | 0.07 pp | 0.00% | 0.60% | in the opposite direction |
| R4 | 2% | 18,385 | 3,625 | 10.90% | 10.73% | -0.17 pp | [-0.23 pp; -0.11 pp] | 0.12 pp | 0.00% | 1.55% | in the opposite direction |
| R4 | 5% | 18,385 | 3,625 | 10.90% | 10.40% | -0.50 pp | [-0.60 pp; -0.40 pp] | 0.21 pp | 0.00% | 4.59% | in the opposite direction |
| R4 | 10% | 18,385 | 3,625 | 10.90% | 9.77% | -1.13 pp | [-1.29 pp; -0.96 pp] | 0.33 pp | 0.00% | 10.33% | in the opposite direction |

### Margin

| Signal | Size | Company-years | Companies | Before | After | Difference | 95% interval | Width | Enter | Leave | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alert) | 1% | 14,220 | 1,652 | 6.74% | 86.55% | +79.80 pp | [+78.31 pp; +81.29 pp] | 2.98 pp | 86.07% | 6.88% | sensitive |
| v1 (alert) | 2% | 14,220 | 1,652 | 6.74% | 96.34% | +89.60 pp | [+88.58 pp; +90.62 pp] | 2.04 pp | 96.61% | 7.40% | sensitive |
| v1 (alert) | 5% | 14,220 | 1,652 | 6.74% | 98.00% | +91.25 pp | [+90.33 pp; +92.17 pp] | 1.84 pp | 98.39% | 7.51% | sensitive |
| v1 (alert) | 10% | 14,220 | 1,652 | 6.74% | 98.14% | +91.39 pp | [+90.48 pp; +92.31 pp] | 1.83 pp | 98.57% | 7.82% | sensitive |
| M-score (part of v1) | 1% | 5,626 | 788 | 4.37% | 71.56% | +67.19 pp | [+64.46 pp; +69.91 pp] | 5.45 pp | 70.26% | 0.00% | sensitive |
| M-score (part of v1) | 2% | 5,626 | 788 | 4.37% | 93.97% | +89.60 pp | [+88.29 pp; +90.91 pp] | 2.62 pp | 93.72% | 0.41% | sensitive |
| M-score (part of v1) | 5% | 5,626 | 788 | 4.37% | 99.68% | +95.31 pp | [+94.62 pp; +96.00 pp] | 1.38 pp | 99.67% | 0.00% | sensitive |
| M-score (part of v1) | 10% | 5,626 | 788 | 4.37% | 99.96% | +95.59 pp | [+94.95 pp; +96.24 pp] | 1.29 pp | 99.96% | 0.00% | sensitive |
| DPO jump (part of v1) | 1% | 14,202 | 1,650 | 3.13% | 83.85% | +80.71 pp | [+79.11 pp; +82.32 pp] | 3.20 pp | 83.90% | 17.75% | sensitive |
| DPO jump (part of v1) | 2% | 14,202 | 1,650 | 3.13% | 95.46% | +92.33 pp | [+91.30 pp; +93.35 pp] | 2.05 pp | 95.94% | 19.33% | sensitive |
| DPO jump (part of v1) | 5% | 14,202 | 1,650 | 3.13% | 97.63% | +94.50 pp | [+93.63 pp; +95.37 pp] | 1.75 pp | 98.22% | 20.45% | sensitive |
| DPO jump (part of v1) | 10% | 14,202 | 1,650 | 3.13% | 97.85% | +94.71 pp | [+93.86 pp; +95.57 pp] | 1.71 pp | 98.46% | 21.12% | sensitive |
| implied interest rate (part of v1) | 1% | 4,477 | 792 | 7.15% | 7.15% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 2% | 4,477 | 792 | 7.15% | 7.15% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 5% | 4,477 | 792 | 7.15% | 7.15% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 10% | 4,477 | 792 | 7.15% | 7.15% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| C1 (top decile) | 1% | 14,220 | 1,652 | 4.14% | 53.84% | +49.70 pp | [+47.57 pp; +51.83 pp] | 4.26 pp | 52.04% | 4.41% | sensitive |
| C1 (top decile) | 2% | 14,220 | 1,652 | 4.14% | 77.27% | +73.13 pp | [+71.40 pp; +74.86 pp] | 3.46 pp | 76.38% | 2.04% | sensitive |
| C1 (top decile) | 5% | 14,220 | 1,652 | 4.14% | 95.56% | +91.41 pp | [+90.55 pp; +92.28 pp] | 1.73 pp | 95.42% | 1.36% | sensitive |
| C1 (top decile) | 10% | 14,220 | 1,652 | 4.14% | 98.85% | +94.70 pp | [+94.12 pp; +95.29 pp] | 1.17 pp | 98.84% | 1.02% | sensitive |
| R2a | 1% | 14,203 | 1,650 | 5.41% | 83.95% | +78.54 pp | [+77.10 pp; +79.98 pp] | 2.88 pp | 83.19% | 2.86% | sensitive |
| R2a | 2% | 14,203 | 1,650 | 5.41% | 92.71% | +87.31 pp | [+86.28 pp; +88.33 pp] | 2.06 pp | 92.47% | 2.99% | sensitive |
| R2a | 5% | 14,203 | 1,650 | 5.41% | 96.37% | +90.97 pp | [+90.14 pp; +91.79 pp] | 1.64 pp | 96.35% | 3.12% | sensitive |
| R2a | 10% | 14,203 | 1,650 | 5.41% | 97.15% | +91.74 pp | [+90.97 pp; +92.51 pp] | 1.53 pp | 97.17% | 3.26% | sensitive |
| R2b | 1% | 14,192 | 1,650 | 7.73% | 0.55% | -7.18 pp | [-7.71 pp; -6.65 pp] | 1.06 pp | 0.02% | 93.16% | in the opposite direction |
| R2b | 2% | 14,192 | 1,650 | 7.73% | 0.35% | -7.38 pp | [-7.92 pp; -6.83 pp] | 1.09 pp | 0.05% | 96.08% | in the opposite direction |
| R2b | 5% | 14,192 | 1,650 | 7.73% | 0.17% | -7.56 pp | [-8.12 pp; -7.01 pp] | 1.11 pp | 0.05% | 98.45% | in the opposite direction |
| R2b | 10% | 14,192 | 1,650 | 7.73% | 0.16% | -7.57 pp | [-8.13 pp; -7.02 pp] | 1.12 pp | 0.06% | 98.72% | in the opposite direction |
| R4 | 1% | 9,225 | 1,276 | 8.04% | 5.96% | -2.08 pp | [-2.44 pp; -1.72 pp] | 0.72 pp | 0.00% | 25.88% | in the opposite direction |
| R4 | 2% | 9,225 | 1,276 | 8.04% | 4.90% | -3.14 pp | [-3.62 pp; -2.67 pp] | 0.95 pp | 0.00% | 39.08% | in the opposite direction |
| R4 | 5% | 9,225 | 1,276 | 8.04% | 3.15% | -4.89 pp | [-5.51 pp; -4.26 pp] | 1.25 pp | 0.00% | 60.78% | in the opposite direction |
| R4 | 10% | 9,225 | 1,276 | 8.04% | 1.91% | -6.14 pp | [-6.84 pp; -5.43 pp] | 1.42 pp | 0.00% | 76.28% | in the opposite direction |

## Margin in the subset G ≤ revenue at t (subset)

Beside the main margin measure, with no cap on G (the book's), the same measures and the same reading in the margin-eligible company-years whose fictitious revenue G is at most the revenue filed at t, judged at each size. It is a subset: it does not replace the main measure.

| Signal | Size | Company-years | Companies | Before | After | Difference | 95% interval | Width | Enter | Leave | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alert) | 1% | 13,304 | 1,574 | 6.46% | 85.81% | +79.35 pp | [+77.81 pp; +80.90 pp] | 3.09 pp | 85.30% | 6.75% | sensitive |
| v1 (alert) | 2% | 12,169 | 1,455 | 6.30% | 96.21% | +89.91 pp | [+88.82 pp; +91.00 pp] | 2.18 pp | 96.41% | 6.78% | sensitive |
| v1 (alert) | 5% | 8,071 | 1,074 | 5.91% | 98.04% | +92.13 pp | [+90.97 pp; +93.29 pp] | 2.32 pp | 98.34% | 6.71% | sensitive |
| v1 (alert) | 10% | 3,083 | 535 | 6.33% | 97.63% | +91.31 pp | [+89.26 pp; +93.36 pp] | 4.10 pp | 98.06% | 8.72% | sensitive |
| M-score (part of v1) | 1% | 5,327 | 748 | 4.28% | 70.00% | +65.72 pp | [+62.91 pp; +68.53 pp] | 5.62 pp | 68.66% | 0.00% | sensitive |
| M-score (part of v1) | 2% | 4,912 | 699 | 4.09% | 93.16% | +89.07 pp | [+87.58 pp; +90.55 pp] | 2.97 pp | 92.87% | 0.00% | sensitive |
| M-score (part of v1) | 5% | 3,240 | 518 | 4.14% | 99.57% | +95.43 pp | [+94.51 pp; +96.36 pp] | 1.85 pp | 99.55% | 0.00% | sensitive |
| M-score (part of v1) | 10% | 1,013 | 213 | 5.53% | 99.80% | +94.27 pp | [+92.41 pp; +96.14 pp] | 3.73 pp | 99.79% | 0.00% | sensitive |
| DPO jump (part of v1) | 1% | 13,290 | 1,572 | 2.98% | 82.98% | +80.00 pp | [+78.37 pp; +81.63 pp] | 3.25 pp | 82.95% | 16.16% | sensitive |
| DPO jump (part of v1) | 2% | 12,158 | 1,454 | 2.96% | 95.25% | +92.28 pp | [+91.21 pp; +93.36 pp] | 2.15 pp | 95.61% | 16.67% | sensitive |
| DPO jump (part of v1) | 5% | 8,064 | 1,073 | 2.60% | 97.71% | +95.10 pp | [+94.01 pp; +96.19 pp] | 2.18 pp | 98.12% | 17.62% | sensitive |
| DPO jump (part of v1) | 10% | 3,080 | 535 | 2.92% | 97.27% | +94.35 pp | [+92.42 pp; +96.28 pp] | 3.86 pp | 97.79% | 20.00% | sensitive |
| implied interest rate (part of v1) | 1% | 4,179 | 743 | 6.68% | 6.68% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 2% | 3,806 | 686 | 6.44% | 6.44% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 5% | 2,472 | 485 | 6.35% | 6.35% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| implied interest rate (part of v1) | 10% | 705 | 196 | 7.66% | 7.66% | +0.00 pp | [+0.00 pp; +0.00 pp] | 0.00 pp | 0.00% | 0.00% | no distinguishable difference |
| C1 (top decile) | 1% | 13,304 | 1,574 | 3.93% | 50.76% | +46.83 pp | [+44.65 pp; +49.01 pp] | 4.36 pp | 48.95% | 4.97% | sensitive |
| C1 (top decile) | 2% | 12,169 | 1,455 | 3.86% | 73.63% | +69.77 pp | [+67.82 pp; +71.71 pp] | 3.89 pp | 72.67% | 2.55% | sensitive |
| C1 (top decile) | 5% | 8,071 | 1,074 | 3.59% | 92.86% | +89.27 pp | [+87.99 pp; +90.55 pp] | 2.55 pp | 92.67% | 2.07% | sensitive |
| C1 (top decile) | 10% | 3,083 | 535 | 4.48% | 97.47% | +92.99 pp | [+91.62 pp; +94.37 pp] | 2.74 pp | 97.42% | 1.45% | sensitive |
| R2a | 1% | 13,291 | 1,572 | 5.23% | 83.14% | +77.91 pp | [+76.42 pp; +79.40 pp] | 2.98 pp | 82.34% | 2.30% | sensitive |
| R2a | 2% | 12,159 | 1,454 | 5.08% | 92.11% | +87.03 pp | [+85.91 pp; +88.15 pp] | 2.23 pp | 91.82% | 2.43% | sensitive |
| R2a | 5% | 8,064 | 1,073 | 4.79% | 96.02% | +91.23 pp | [+90.15 pp; +92.31 pp] | 2.16 pp | 95.92% | 2.07% | sensitive |
| R2a | 10% | 3,080 | 535 | 4.77% | 96.20% | +91.43 pp | [+89.62 pp; +93.24 pp] | 3.62 pp | 96.18% | 3.40% | sensitive |
| R2b | 1% | 13,281 | 1,572 | 7.70% | 0.58% | -7.12 pp | [-7.66 pp; -6.58 pp] | 1.08 pp | 0.02% | 92.67% | in the opposite direction |
| R2b | 2% | 12,151 | 1,453 | 7.53% | 0.39% | -7.14 pp | [-7.73 pp; -6.55 pp] | 1.18 pp | 0.05% | 95.52% | in the opposite direction |
| R2b | 5% | 8,061 | 1,072 | 7.63% | 0.21% | -7.42 pp | [-8.15 pp; -6.69 pp] | 1.46 pp | 0.04% | 97.72% | in the opposite direction |
| R2b | 10% | 3,077 | 533 | 7.86% | 0.23% | -7.64 pp | [-8.86 pp; -6.42 pp] | 2.44 pp | 0.00% | 97.11% | in the opposite direction |
| R4 | 1% | 8,715 | 1,208 | 7.75% | 6.04% | -1.71 pp | [-2.01 pp; -1.41 pp] | 0.61 pp | 0.00% | 22.07% | in the opposite direction |
| R4 | 2% | 8,035 | 1,118 | 7.38% | 5.07% | -2.31 pp | [-2.68 pp; -1.95 pp] | 0.74 pp | 0.00% | 31.37% | in the opposite direction |
| R4 | 5% | 5,436 | 839 | 6.90% | 3.77% | -3.13 pp | [-3.67 pp; -2.58 pp] | 1.09 pp | 0.00% | 45.33% | in the opposite direction |
| R4 | 10% | 2,112 | 409 | 5.92% | 2.37% | -3.55 pp | [-4.66 pp; -2.44 pp] | 2.21 pp | 0.00% | 60.00% | in the opposite direction |

How many margin-eligible company-years fall in the subset, by fiscal year (in the subset / eligible):

| Fiscal year | 1% | 2% | 5% | 10% |
| --- | --- | --- | --- | --- |
| 2011 | 801 / 856 | 748 / 856 | 554 / 856 | 246 / 856 |
| 2012 | 981 / 1,048 | 918 / 1,048 | 666 / 1,048 | 285 / 1,048 |
| 2013 | 1,022 / 1,100 | 952 / 1,100 | 669 / 1,100 | 279 / 1,100 |
| 2014 | 1,059 / 1,126 | 967 / 1,126 | 683 / 1,126 | 276 / 1,126 |
| 2015 | 1,045 / 1,119 | 954 / 1,119 | 658 / 1,119 | 243 / 1,119 |
| 2016 | 984 / 1,054 | 898 / 1,054 | 593 / 1,054 | 230 / 1,054 |
| 2017 | 1,000 / 1,073 | 906 / 1,073 | 607 / 1,073 | 241 / 1,073 |
| 2018 | 1,008 / 1,073 | 921 / 1,073 | 610 / 1,073 | 237 / 1,073 |
| 2019 | 970 / 1,046 | 891 / 1,046 | 573 / 1,046 | 212 / 1,046 |
| 2020 | 959 / 1,027 | 852 / 1,027 | 521 / 1,027 | 183 / 1,027 |
| 2021 | 930 / 993 | 847 / 993 | 518 / 993 | 193 / 993 |
| 2022 | 879 / 943 | 800 / 943 | 501 / 943 | 170 / 943 |
| 2023 | 849 / 901 | 778 / 901 | 478 / 901 | 154 / 901 |
| 2024 | 818 / 862 | 738 / 862 | 440 / 862 | 134 / 862 |

## The three mechanics on the same company-years (intersection)

The company-years eligible for the three mechanics: 12,061 company-years of 1,544 companies. For each signal and size, only those measured in all three; the difference (after − before) and the 95% interval of each mechanic.

| Signal | Size | expense through current liabilities | revenue through receivables | margin |
| --- | --- | --- | --- | --- |
| v1 (alert) | 1% | -0.02 pp [-0.13 pp; +0.09 pp] | +0.71 pp [+0.47 pp; +0.96 pp] | +79.72 pp [+78.17 pp; +81.27 pp] |
| v1 (alert) | 2% | +0.02 pp [-0.13 pp; +0.18 pp] | +1.97 pp [+1.49 pp; +2.44 pp] | +89.88 pp [+88.86 pp; +90.90 pp] |
| v1 (alert) | 5% | +0.69 pp [+0.44 pp; +0.93 pp] | +8.56 pp [+7.53 pp; +9.59 pp] | +91.47 pp [+90.55 pp; +92.38 pp] |
| v1 (alert) | 10% | +4.11 pp [+3.62 pp; +4.60 pp] | +26.78 pp [+24.88 pp; +28.68 pp] | +91.60 pp [+90.69 pp; +92.51 pp] |
| M-score (part of v1) | 1% | +0.34 pp [+0.18 pp; +0.50 pp] | +1.89 pp [+1.27 pp; +2.50 pp] | +66.23 pp [+63.37 pp; +69.09 pp] |
| M-score (part of v1) | 2% | +0.68 pp [+0.44 pp; +0.91 pp] | +4.98 pp [+3.85 pp; +6.11 pp] | +89.06 pp [+87.61 pp; +90.51 pp] |
| M-score (part of v1) | 5% | +2.64 pp [+2.19 pp; +3.10 pp] | +21.42 pp [+19.15 pp; +23.69 pp] | +95.08 pp [+94.33 pp; +95.82 pp] |
| M-score (part of v1) | 10% | +11.24 pp [+10.30 pp; +12.17 pp] | +66.37 pp [+64.04 pp; +68.69 pp] | +95.39 pp [+94.70 pp; +96.09 pp] |
| DPO jump (part of v1) | 1% | -0.15 pp [-0.23 pp; -0.06 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +80.77 pp [+79.12 pp; +82.41 pp] |
| DPO jump (part of v1) | 2% | -0.24 pp [-0.36 pp; -0.12 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +92.91 pp [+91.90 pp; +93.92 pp] |
| DPO jump (part of v1) | 5% | -0.37 pp [-0.52 pp; -0.21 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +95.04 pp [+94.22 pp; +95.87 pp] |
| DPO jump (part of v1) | 10% | -0.42 pp [-0.58 pp; -0.25 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +95.26 pp [+94.46 pp; +96.06 pp] |
| implied interest rate (part of v1) | 1% | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] |
| implied interest rate (part of v1) | 2% | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] |
| implied interest rate (part of v1) | 5% | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] |
| implied interest rate (part of v1) | 10% | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] | +0.00 pp [+0.00 pp; +0.00 pp] |
| C1 (top decile) | 1% | +0.26 pp [+0.16 pp; +0.35 pp] | +2.06 pp [+1.56 pp; +2.55 pp] | +48.62 pp [+46.30 pp; +50.94 pp] |
| C1 (top decile) | 2% | +0.66 pp [+0.50 pp; +0.81 pp] | +4.80 pp [+3.99 pp; +5.61 pp] | +72.65 pp [+70.78 pp; +74.51 pp] |
| C1 (top decile) | 5% | +2.26 pp [+1.95 pp; +2.58 pp] | +13.56 pp [+12.13 pp; +15.00 pp] | +91.58 pp [+90.65 pp; +92.51 pp] |
| C1 (top decile) | 10% | +12.40 pp [+11.59 pp; +13.20 pp] | +31.03 pp [+29.26 pp; +32.81 pp] | +95.00 pp [+94.40 pp; +95.60 pp] |
| R2a | 1% | -0.27 pp [-0.38 pp; -0.15 pp] | -0.06 pp [-0.11 pp; -0.01 pp] | +79.56 pp [+78.15 pp; +80.96 pp] |
| R2a | 2% | -0.37 pp [-0.50 pp; -0.23 pp] | -0.10 pp [-0.16 pp; -0.04 pp] | +87.59 pp [+86.58 pp; +88.60 pp] |
| R2a | 5% | -0.63 pp [-0.82 pp; -0.45 pp] | -0.23 pp [-0.32 pp; -0.14 pp] | +91.00 pp [+90.19 pp; +91.82 pp] |
| R2a | 10% | -0.76 pp [-0.96 pp; -0.55 pp] | -0.41 pp [-0.52 pp; -0.29 pp] | +91.60 pp [+90.82 pp; +92.38 pp] |
| R2b | 1% | +0.00 pp [+0.00 pp; +0.00 pp] | -2.57 pp [-2.89 pp; -2.26 pp] | -7.57 pp [-8.15 pp; -6.98 pp] |
| R2b | 2% | +0.00 pp [+0.00 pp; +0.00 pp] | -4.09 pp [-4.48 pp; -3.71 pp] | -7.76 pp [-8.36 pp; -7.16 pp] |
| R2b | 5% | +0.00 pp [+0.00 pp; +0.00 pp] | -5.97 pp [-6.45 pp; -5.49 pp] | -7.93 pp [-8.54 pp; -7.32 pp] |
| R2b | 10% | +0.00 pp [+0.00 pp; +0.00 pp] | -7.14 pp [-7.69 pp; -6.59 pp] | -7.93 pp [-8.54 pp; -7.32 pp] |
| R4 | 1% | +0.00 pp [+0.00 pp; +0.00 pp] | -0.05 pp [-0.10 pp; -0.00 pp] | -2.14 pp [-2.53 pp; -1.75 pp] |
| R4 | 2% | +0.00 pp [+0.00 pp; +0.00 pp] | -0.14 pp [-0.22 pp; -0.06 pp] | -3.08 pp [-3.57 pp; -2.58 pp] |
| R4 | 5% | +0.00 pp [+0.00 pp; +0.00 pp] | -0.38 pp [-0.51 pp; -0.24 pp] | -4.89 pp [-5.54 pp; -4.25 pp] |
| R4 | 10% | +0.00 pp [+0.00 pp; +0.00 pp] | -0.81 pp [-1.02 pp; -0.61 pp] | -6.16 pp [-6.89 pp; -5.43 pp] |

## v1's difference by fiscal year

Description only: the smallest and the largest difference in v1's alert across fiscal years, for each mechanic and size (fiscal years with at least 5 companies).

| Mechanic | Size | Smallest | Largest |
| --- | --- | --- | --- |
| expense through current liabilities | 1% | -0.29 pp (2018) | +0.25 pp (2011) |
| expense through current liabilities | 2% | -0.38 pp (2018) | +0.40 pp (2011) |
| expense through current liabilities | 5% | -0.48 pp (2024) | +1.31 pp (2011) |
| expense through current liabilities | 10% | +0.00 pp (2024) | +4.47 pp (2022) |
| revenue through receivables | 1% | +0.29 pp (2019) | +0.97 pp (2016) |
| revenue through receivables | 2% | +1.03 pp (2015) | +2.27 pp (2022) |
| revenue through receivables | 5% | +4.76 pp (2015) | +7.96 pp (2022) |
| revenue through receivables | 10% | +13.50 pp (2020) | +19.99 pp (2017) |
| margin | 1% | +76.29 pp (2014) | +83.87 pp (2024) |
| margin | 2% | +87.98 pp (2012) | +92.11 pp (2024) |
| margin | 5% | +89.60 pp (2012) | +93.34 pp (2023) |
| margin | 10% | +89.73 pp (2013) | +93.34 pp (2023) |

## Out of the measure

For each signal, the eligible company-years without the signal before the injection and those that leave the measure because the signal (or, for v1 and C1, one of its parts) goes from computable to not computable, or the reverse, after it.

| Mechanic | Signal | No signal before | Leave after (1%) | Leave after (2%) | Leave after (5%) | Leave after (10%) |
| --- | --- | --- | --- | --- | --- | --- |
| expense through current liabilities | v1 (alert) | 0 | 0 | 0 | 0 | 0 |
| expense through current liabilities | M-score (part of v1) | 21,666 | 0 | 0 | 0 | 0 |
| expense through current liabilities | DPO jump (part of v1) | 3,517 | 0 | 0 | 0 | 0 |
| expense through current liabilities | implied interest rate (part of v1) | 20,102 | 0 | 0 | 0 | 0 |
| expense through current liabilities | C1 (top decile) | 10 | 0 | 0 | 0 | 0 |
| expense through current liabilities | R2a | 3,516 | 0 | 0 | 0 | 0 |
| expense through current liabilities | R2b | 3,603 | 0 | 0 | 0 | 0 |
| expense through current liabilities | R4 | 12,389 | 0 | 0 | 0 | 0 |
| revenue through receivables | v1 (alert) | 0 | 0 | 0 | 0 | 0 |
| revenue through receivables | M-score (part of v1) | 22,416 | 0 | 0 | 0 | 0 |
| revenue through receivables | DPO jump (part of v1) | 4,222 | 0 | 0 | 0 | 0 |
| revenue through receivables | implied interest rate (part of v1) | 20,839 | 0 | 0 | 0 | 0 |
| revenue through receivables | C1 (top decile) | 6 | fewer than 5 | fewer than 5 | fewer than 5 | fewer than 5 |
| revenue through receivables | R2a | 4,220 | 0 | 0 | 0 | 0 |
| revenue through receivables | R2b | 237 | 0 | 0 | 0 | 0 |
| revenue through receivables | R4 | 12,437 | 0 | 0 | 0 | 0 |
| margin | v1 (alert) | 0 | fewer than 5 | fewer than 5 | fewer than 5 | fewer than 5 |
| margin | M-score (part of v1) | 8,595 | 0 | 0 | 0 | 0 |
| margin | DPO jump (part of v1) | 19 | 0 | 0 | 0 | 0 |
| margin | implied interest rate (part of v1) | 9,744 | 0 | 0 | 0 | 0 |
| margin | C1 (top decile) | 0 | fewer than 5 | fewer than 5 | fewer than 5 | fewer than 5 |
| margin | R2a | 18 | 0 | 0 | 0 | 0 |
| margin | R2b | 29 | 0 | 0 | 0 | 0 |
| margin | R4 | 4,996 | 0 | 0 | 0 | 0 |

## The size of the change in each signal

The median and the 10th and 90th percentiles of the change in the value (after − before), in each signal's unit; for C1, the change in the percentile (0 to 100).

| Mechanic | Size | Value | Company-years | Median | P10 | P90 |
| --- | --- | --- | --- | --- | --- | --- |
| expense through current liabilities | 1% | M-score | 7,472 | 0.0521 | 0.0411 | 0.0618 |
| expense through current liabilities | 1% | DPO jump (days) | 25,621 | 0.0000 | -0.8198 | 0.0000 |
| expense through current liabilities | 1% | C1 percentile | 29,128 | 0.0000 | 0.0000 | 5.9338 |
| expense through current liabilities | 1% | R2a | 25,622 | 0.0000 | -0.0029 | 0.0000 |
| expense through current liabilities | 1% | R2b | 25,535 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 1% | R4 | 16,749 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 2% | M-score | 7,472 | 0.1043 | 0.0821 | 0.1237 |
| expense through current liabilities | 2% | DPO jump (days) | 25,621 | 0.0000 | -1.6396 | 0.0000 |
| expense through current liabilities | 2% | C1 percentile | 29,128 | 0.0000 | 0.0000 | 11.5253 |
| expense through current liabilities | 2% | R2a | 25,622 | 0.0000 | -0.0057 | 0.0000 |
| expense through current liabilities | 2% | R2b | 25,535 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 2% | R4 | 16,749 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 5% | M-score | 7,472 | 0.2607 | 0.2054 | 0.3092 |
| expense through current liabilities | 5% | DPO jump (days) | 25,621 | 0.0000 | -4.0989 | 0.0000 |
| expense through current liabilities | 5% | C1 percentile | 29,128 | 2.8148 | 0.0000 | 25.0016 |
| expense through current liabilities | 5% | R2a | 25,622 | 0.0000 | -0.0144 | 0.0000 |
| expense through current liabilities | 5% | R2b | 25,535 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 5% | R4 | 16,749 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 10% | M-score | 7,472 | 0.5215 | 0.4107 | 0.6184 |
| expense through current liabilities | 10% | DPO jump (days) | 25,621 | 0.0000 | -8.1978 | 0.0000 |
| expense through current liabilities | 10% | C1 percentile | 29,128 | 9.2496 | 0.0000 | 38.8553 |
| expense through current liabilities | 10% | R2a | 25,622 | 0.0000 | -0.0287 | 0.0000 |
| expense through current liabilities | 10% | R2b | 25,535 | 0.0000 | 0.0000 | 0.0000 |
| expense through current liabilities | 10% | R4 | 16,749 | 0.0000 | 0.0000 | 0.0000 |
| revenue through receivables | 1% | M-score | 8,406 | 0.1101 | 0.0631 | 0.2976 |
| revenue through receivables | 1% | DPO jump (days) | 26,600 | 0.0000 | 0.0000 | 0.0000 |
| revenue through receivables | 1% | C1 percentile | 30,814 | 3.2680 | 0.0000 | 17.6547 |
| revenue through receivables | 1% | R2a | 26,602 | 0.0000 | -0.0002 | 0.0002 |
| revenue through receivables | 1% | R2b | 30,585 | -0.0084 | -0.0099 | -0.0062 |
| revenue through receivables | 1% | R4 | 18,385 | -0.0001 | -0.0011 | 0.0000 |
| revenue through receivables | 2% | M-score | 8,406 | 0.2191 | 0.1264 | 0.5897 |
| revenue through receivables | 2% | DPO jump (days) | 26,600 | 0.0000 | 0.0000 | 0.0000 |
| revenue through receivables | 2% | C1 percentile | 30,814 | 6.6216 | 0.0000 | 27.8065 |
| revenue through receivables | 2% | R2a | 26,602 | 0.0000 | -0.0003 | 0.0004 |
| revenue through receivables | 2% | R2b | 30,585 | -0.0167 | -0.0196 | -0.0123 |
| revenue through receivables | 2% | R4 | 18,385 | -0.0003 | -0.0022 | 0.0000 |
| revenue through receivables | 5% | M-score | 8,406 | 0.5397 | 0.3197 | 1.4342 |
| revenue through receivables | 5% | DPO jump (days) | 26,600 | 0.0000 | 0.0000 | 0.0000 |
| revenue through receivables | 5% | C1 percentile | 30,814 | 13.1505 | 0.2217 | 41.1280 |
| revenue through receivables | 5% | R2a | 26,602 | 0.0000 | -0.0008 | 0.0009 |
| revenue through receivables | 5% | R2b | 30,585 | -0.0411 | -0.0483 | -0.0303 |
| revenue through receivables | 5% | R4 | 18,385 | -0.0006 | -0.0053 | 0.0000 |
| revenue through receivables | 10% | M-score | 8,406 | 1.0449 | 0.6345 | 2.6922 |
| revenue through receivables | 10% | DPO jump (days) | 26,600 | 0.0000 | 0.0000 | 0.0000 |
| revenue through receivables | 10% | C1 percentile | 30,814 | 17.6604 | 1.1261 | 50.1746 |
| revenue through receivables | 10% | R2a | 26,602 | 0.0000 | -0.0015 | 0.0018 |
| revenue through receivables | 10% | R2b | 30,585 | -0.0803 | -0.0941 | -0.0594 |
| revenue through receivables | 10% | R4 | 18,385 | -0.0012 | -0.0101 | 0.0000 |
| margin | 1% | M-score | 5,626 | 1.1926 | 0.5258 | 5.5372 |
| margin | 1% | DPO jump (days) | 14,202 | 66.9142 | 29.2481 | 168.4298 |
| margin | 1% | C1 percentile | 14,220 | 20.4512 | 3.4963 | 48.3788 |
| margin | 1% | R2a | 14,203 | 0.1232 | 0.0349 | 0.4284 |
| margin | 1% | R2b | 14,192 | -0.1317 | -0.4492 | -0.0467 |
| margin | 1% | R4 | 9,225 | -0.0013 | -0.0170 | 0.0000 |
| margin | 2% | M-score | 5,626 | 2.1419 | 0.9862 | 9.0273 |
| margin | 2% | DPO jump (days) | 14,202 | 110.1613 | 53.2024 | 218.6222 |
| margin | 2% | C1 percentile | 14,220 | 22.1164 | 4.9192 | 50.1665 |
| margin | 2% | R2a | 14,203 | 0.2289 | 0.0679 | 0.6847 |
| margin | 2% | R2b | 14,192 | -0.2446 | -0.7154 | -0.0908 |
| margin | 2% | R4 | 9,225 | -0.0023 | -0.0264 | 0.0000 |
| margin | 5% | M-score | 5,626 | 4.2053 | 2.1106 | 15.3509 |
| margin | 5% | DPO jump (days) | 14,202 | 180.1592 | 104.2080 | 269.6579 |
| margin | 5% | C1 percentile | 14,220 | 23.2652 | 5.9578 | 51.4097 |
| margin | 5% | R2a | 14,203 | 0.4722 | 0.1570 | 1.0730 |
| margin | 5% | R2b | 14,192 | -0.5044 | -1.1052 | -0.2098 |
| margin | 5% | R4 | 9,225 | -0.0042 | -0.0419 | 0.0000 |
| margin | 10% | M-score | 5,626 | 6.4977 | 3.4850 | 22.4948 |
| margin | 10% | DPO jump (days) | 14,202 | 228.6818 | 153.6881 | 294.8578 |
| margin | 10% | C1 percentile | 14,220 | 23.7028 | 6.3004 | 51.8847 |
| margin | 10% | R2a | 14,203 | 0.7336 | 0.2805 | 1.3329 |
| margin | 10% | R2b | 14,192 | -0.7799 | -1.3605 | -0.3734 |
| margin | 10% | R4 | 9,225 | -0.0059 | -0.0532 | 0.0000 |

## The size of the fictitious revenue G under margin

G = X ÷ m, with X = size × total assets at t−1 and m the company's median margin in its other fiscal years; no cap in the main measure.

| Size | Company-years | G ÷ assets at t−1: Median | G ÷ assets at t−1: P90 | G ÷ assets at t−1: P99 | G ÷ revenue at t: Median | G ÷ revenue at t: P90 | G ÷ revenue at t: P99 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1% | 14,221 | 0.17 | 0.71 | 4.91 | 0.18 | 0.68 | 4.13 |
| 2% | 14,221 | 0.35 | 1.42 | 9.82 | 0.35 | 1.36 | 8.25 |
| 5% | 14,221 | 0.87 | 3.54 | 24.55 | 0.88 | 3.40 | 20.63 |
| 10% | 14,221 | 1.74 | 7.08 | 49.11 | 1.76 | 6.81 | 41.25 |

Sensitivity, not effectiveness: accruals only, with the cash flow statement closed and cash untouched; one at a time, with the clean thresholds; only fiscal year t, no tax and no reversal in t+1; the expense lines and the margin's cost lines are our choices; many measures with no correction for multiple comparisons (the intervals are description); US companies, not automatically valid for Brazil.
