# Brazil lab: the queue

> **exploratory, not registered.** The queue of the Brazil lab, separate from the queue of the [US lab](us-lab.md); the one-experiment-at-a-time rule applies to both together. Created on 2026-12-14.

## Rules

- What the lab produces is exploratory and not registered: it does not change study 1, study 2, the product or any registered file.
- Data: Brazilian fiscal years up to 2023 and versions delivered by 2024-12-31, always through the versioned readers, also in explorations (finding BR-17 in the [findings register](audit/findings-register.md)). No reserved data is read.
- No cell with fewer than 5 companies, and no list or ordering of companies by alert.
- Each experiment has a card, in `docs/laboratorio/brasil/` (PT) and `docs/en/lab/brazil/` (EN), generated from a JSON by `python -m chiocca.laboratorio.ficha_br --documentos`. Nothing runs before Roberto's approval.
- **Cards come in packages** (Roberto's decision of 2026-12-25): several can await approval at the same time. They run one at a time, in queue order: a card only runs after the result and the short report of the approved ones before it.
- **If a choice that could change the result is missing,** the card does not run, and the choice is reported to Roberto before anything is crossed. BR-EXP-002 ran with four open choices; Roberto accepted it and wrote: "Next time, stop." (2026-12-25).
- **The annual restatement of 2018 to 2022 is spent** (Roberto's decision of 2026-12-25): no other signal is measured against it, in any card. v1, v2, the naive rule, the restatement history and R2a already were.

## In the queue

- **BR-EXP-001 · Synthetic injection of known manipulation in Brazil** ([card v1](lab/brazil/BR-EXP-001-v1.md)): written on 2026-12-14; the approval, the adjustments and the amendment of 2026-12-15 (the five inputs replaced by the copies of 2026-11-23, already kept in the `dados-brutos` branch) are recorded in the card itself. It ran on 2026-12-20, in the third run, after amendment 3: the [result](lab/brazil/results/BR-EXP-001-v1.md) and the [short report](lab/brazil/reports/BR-EXP-001-v1.md). Roberto accepted the result as it is on 2026-12-21.
  - **Roberto's decision of 2026-12-21:** the result accepted as it is. Under the rule written beforehand, it neither chooses, discards nor changes any signal, and it does not change study 2, the signal policy or the product.
  - **Brazil and the US, as description only:** in Brazil, the M-score is computable in 2,312 of the 2,866 company-years of the expense mechanic, and v1's alert responds to the three mechanics from 1%, only through the M-score. In the US (US-EXP-010, in the [US lab](us-lab.md)), the M-score was computable in about a quarter of the expense eligibles (7,472 of 29,138), and v1 barely responded to the omitted expense (-0.07 pp, -0.12 pp and +0.08 pp at 1%, 2% and 5%, and +1.83 pp at 10%). The comparison between the two countries is description only: the mechanics are not identical (in Brazil, the expense comes out of current liabilities outside suppliers and loans, and the margin's cost goes to suppliers by the company's own proportion), nor are the samples.
  - **It reacts, but whether it is selective is not known:** with the rate before close to 50% (49.88% in the universe; 58.51%, 49.80% and 45.57% among the expense, revenue and margin eligibles), the result says that the Brazilian v1 alert reacts to manipulation, but not that it is selective. This stays as an observation for the next version, with nothing changed now.
  - **The margin:** the fictitious revenue is 11.9 times the injected profit at the median. The margin's numbers are not comparable with the revenue's at the same size, as the report says.
  - **The universe:** the 6,710 rows, against study 1's 6,704 company-years (6 pairs of company and fiscal year with two reference dates), are recorded as they are in the report.
- **BR-EXP-003 · Three candidates for v3, with 10% of alerts per fiscal year** ([card v2](lab/brazil/BR-EXP-003-v2.md)): [version 1](lab/brazil/BR-EXP-003-v1.md) was written on 2026-12-25, before BR-EXP-002 ran, so that nobody picks a signal after seeing a result. On the same day, Roberto approved the card in a version 2, with two additions: the reading “adds”, for a signal that finds new cases but did not beat the restatement history, and the simulation made before running. The three conditions to win did not change. Version 1 does not run. Version 2 ran on 2026-12-25, once, after being sent: the [result](lab/brazil/results/BR-EXP-003-v2.md) and the [short report](lab/brazil/reports/BR-EXP-003-v2.md). R2a, the one chosen in 2010 to 2016, neither won nor met the intermediate reading: in 2018 to 2022, it put 243 company-years in alert and hit fewer than 5 of the 53 falls. The restatement history, on its own, hit 5 with 254 alerts, less than a draw (1.97% against 2.16%). By the reading written beforehand, v3 does not start from R2a, and waits for the new data.
- **BR-EXP-002 · v1's alert against the restatements of 2010 to 2022** ([card v1](lab/brazil/BR-EXP-002-v1.md)): design approved by Roberto on 2026-12-25, with Roberto's words in the card. What the design does not say is written there: each way of counting is computed, and the reading holds only if it is the same in all of them. It ran on 2026-12-25, twice, with the same seed, because the output of the first let one deduce two counts of 1 to 4: the [result](lab/brazil/results/BR-EXP-002-v1.md) and the [short report](lab/brazil/reports/BR-EXP-002-v1.md). No link appeared: within the leverage deciles, the companies in v1 alert have no more falls than the others, beyond the calculation's error (z of 1.32, against the 1.645 required). By the reading written beforehand, v3 needs other signals.
  - **Roberto's decision of 2026-12-25:** accepted that it ran with four open choices, because the reading was the same in all of them. It is recorded as a deviation from item 6c of the request, which said not to run and to report the missing choice.
- **BR-EXP-004 · Hidden debt and delay to suppliers, injected by us** ([card v1](lab/brazil/BR-EXP-004-v1.md)): design approved by Roberto on 2026-12-25, with Roberto's words in the card. It is synthetic injection only, not crossed with any case or restatement, and it shows what each of v1's signals sees. Run on 2026-12-25, after BR-EXP-002 finished: the [result](lab/brazil/results/BR-EXP-004-v1.md) and the [short report](lab/brazil/reports/BR-EXP-004-v1.md). The implied interest sees little of the debt hidden for one year (with 40% of it hidden, 24% of the company-years that did not fire start to fire) and more of the debt hidden for two years in a row (53%). By Roberto's decision of 2026-12-25, no mark of "reacting" is set: the numbers appear side by side, because choosing the mark after the result does not count.
- **BR-EXP-005 · Strong growth and the repeated alert, against the falls of 2011 to 2016** ([card v1](lab/brazil/BR-EXP-005-v1.md)): written on 2026-12-25, after the result of BR-EXP-002, along the lines of US-EXP-009, to look for where v1's false alarms come from. It measures no BR-EXP-003 candidate and does not use fiscal years 2018 to 2022. It does not run: it is shelved by Roberto's decision of 2026-12-25, because it explains v1's alarms, and v3 does not start from it.

## Parked, without a card

### Revenue against the number of employees

- **The idea:** compare revenue growth with growth in a non-financial measure, the number of employees (Brazel, Jones and Zimbelman, 2009, Journal of Accounting Research, 47(5)).
- **Roberto's decision of 2026-12-14:** the signal is parked, without a card, because of what the [check of the CVM data](employees-in-cvm-data.md) found:
  - the number only exists from fiscal year 2022;
  - under the data rule, only 65 companies have the number in two consecutive fiscal years;
  - the date of the count is not known.
- **When it is considered again:** only when the data rule allows at least three consecutive fiscal years with the number and the date of the count has been checked in the forms themselves.

### The auditor's report

- **The idea:** use the auditor's report (qualified opinion, disclaimer, adverse opinion or emphasis of matter) as a signal.
- **Roberto's decision of 2026-12-25:** the auditor's report can only be tested on new fiscal years. In that day's external review, it was crossed with the restatement without an approved card (finding BR-21 of the [findings register](audit/findings-register.md)).
- **When it is considered again:** with fiscal years the review did not cover, and with a card approved beforehand. The external review covered fiscal years 2010 to 2022, Roberto wrote on 2026-12-25. New fiscal years are those from 2023 on.
