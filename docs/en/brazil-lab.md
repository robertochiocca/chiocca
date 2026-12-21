# Brazil lab: the queue

> **exploratory, not registered.** The queue of the Brazil lab, separate from the queue of the [US lab](us-lab.md); the one-experiment-at-a-time rule applies to both together. Created on 2026-12-14.

## Rules

- What the lab produces is exploratory and not registered: it does not change study 1, study 2, the product or any registered file.
- Data: Brazilian fiscal years up to 2023 and versions delivered by 2024-12-31, always through the versioned readers, also in explorations (finding BR-17 in the [findings register](audit/findings-register.md)). No reserved data is read.
- No cell with fewer than 5 companies, and no list or ordering of companies by alert.
- Each experiment has a card, in `docs/laboratorio/brasil/` (PT) and `docs/en/lab/brazil/` (EN), generated from a JSON by `python -m chiocca.laboratorio.ficha_br --documentos`. Nothing runs before Roberto's approval.

## In the queue

- **BR-EXP-001 · Synthetic injection of known manipulation in Brazil** ([card v1](lab/brazil/BR-EXP-001-v1.md)): written on 2026-12-14; the approval, the adjustments and the amendment of 2026-12-15 (the five inputs replaced by the copies of 2026-11-23, already kept in the `dados-brutos` branch) are recorded in the card itself. It ran on 2026-12-20, in the third run, after amendment 3: the [result](lab/brazil/results/BR-EXP-001-v1.md) and the [short report](lab/brazil/reports/BR-EXP-001-v1.md); the decision on it is Roberto's.

## Parked, without a card

### Revenue against the number of employees

- **The idea:** compare revenue growth with growth in a non-financial measure, the number of employees (Brazel, Jones and Zimbelman, 2009, Journal of Accounting Research, 47(5)).
- **Roberto's decision of 2026-12-14:** the signal is parked, without a card, because of what the [check of the CVM data](employees-in-cvm-data.md) found:
  - the number only exists from fiscal year 2022;
  - under the data rule, only 65 companies have the number in two consecutive fiscal years;
  - the date of the count is not known.
- **When it is considered again:** only when the data rule allows at least three consecutive fiscal years with the number and the date of the count has been checked in the forms themselves.
