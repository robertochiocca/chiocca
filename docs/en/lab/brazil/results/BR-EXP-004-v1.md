# Result of BR-EXP-004: hidden debt and delay to suppliers, injected by us

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-004-v1.json` ([card BR-EXP-004, version 1](../BR-EXP-004-v1.md), with the design approved by Roberto on 2026-12-25). The question: how much debt does a company have to hide, or how long does it have to delay suppliers, for each of v1's signals to fire? The injections are ours, on the numbers delivered from 2010 to 2023, within the product seal. No case and no restatement is read, and an alert is not an accusation. The result does not choose, discard or change any signal.

## The hypothesis

**The hypothesis depends on what is called reacting.** At some marks, the implied interest only responds with 40% of the declared debt hidden or more; at others, it responds with less.

The design does not say what reacting is or what a large part is. So there are three marks: 1 in 10, 1 in 4 and half of the company-years that did not fire the implied interest start to fire it. Large, here, is 40% of the declared debt or more. The table gives the smallest hidden part, among the five tested, that reaches each mark.

| Start to fire | Hiding for one year | For two years in a row |
| --- | --- | --- |
| 1 in 10 | 20% | 20% |
| 1 in 4 | 60% | 40% |
| half | 80% | 40% |

## Hidden debt and the implied interest

A part of the declared debt moves from the borrowings lines to another liability, and the financial expense stays the same. For one year, only at t. For two years in a row, at t−1 and at t, and the alert is that of the second year. They are 5,955 company-years with debt in both years; 3,583 of them did not fire the implied interest.

| Hidden part | 1 year: start to fire | 1 year: of those that did not | 1 year: 95% interval | 2 years: start to fire | 2 years: of those that did not | 2 years: 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| 10% | 177 | 4.94% | [4.14%; 5.79%] | 347 | 9.68% | [8.45%; 10.97%] |
| 20% | 384 | 10.72% | [9.40%; 12.11%] | 803 | 22.41% | [20.34%; 24.54%] |
| 40% | 847 | 23.64% | [21.50%; 25.81%] | 1,902 | 53.08% | [49.84%; 56.24%] |
| 60% | 1,414 | 39.46% | [36.60%; 42.30%] | 2,847 | 79.46% | [76.55%; 82.24%] |
| 80% | 2,028 | 56.60% | [53.37%; 59.73%] | 3,218 | 89.81% | [87.65%; 91.85%] |

## Hidden debt and the other signals

The design says "another liability" without saying which, and this changes the other signals. So the three destinations come out. The implied interest is the same in all three. The DPO only changes when the debt goes to payables, as in supply chain financing. The M-score only changes when it goes to the non-current liabilities, because then it leaves its leverage calculation (the LVGI, which only has the current liabilities and the long-term borrowings). The DPO and the M-score compare t with t−1: for two years in a row, both sides have the injection, and the signal may even fall.

| Other liability | Years | Hidden part | DPO: start | DPO: stop | M-score: start | M-score: stop | v1: start | v1: of those that did not | v1: stop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| non-current | 1 | 10% | 0 | 0 | 23 | 0 | 157 | 5.42% | 0 |
| non-current | 1 | 20% | 0 | 0 | 38 | 0 | 336 | 11.59% | 0 |
| non-current | 1 | 40% | 0 | 0 | 84 | 0 | 742 | 25.60% | 0 |
| non-current | 1 | 60% | 0 | 0 | 131 | 0 | 1,224 | 42.24% | 0 |
| non-current | 1 | 80% | 0 | 0 | 181 | 0 | 1,707 | 58.90% | 0 |
| non-current | 2 | 10% | 0 | 0 | fewer than 5 | fewer than 5 | 286 | 9.87% | fewer than 5 |
| non-current | 2 | 20% | 0 | 0 | 7 | fewer than 5 | 672 | 23.19% | fewer than 5 |
| non-current | 2 | 40% | 0 | 0 | 11 | fewer than 5 | 1,578 | 54.45% | fewer than 5 |
| non-current | 2 | 60% | 0 | 0 | 15 | 5 | 2,349 | 81.06% | 0 |
| non-current | 2 | 80% | 0 | 0 | 22 | 17 | 2,622 | 90.48% | 0 |
| current | 1 | 10% | 0 | 0 | 0 | 0 | 142 | 4.90% | 0 |
| current | 1 | 20% | 0 | 0 | 0 | 0 | 310 | 10.70% | 0 |
| current | 1 | 40% | 0 | 0 | 0 | 0 | 694 | 23.95% | 0 |
| current | 1 | 60% | 0 | 0 | 0 | 0 | 1,164 | 40.17% | 0 |
| current | 1 | 80% | 0 | 0 | 0 | 0 | 1,657 | 57.18% | 0 |
| current | 2 | 10% | 0 | 0 | 0 | 0 | 283 | 9.77% | 0 |
| current | 2 | 20% | 0 | 0 | 0 | 0 | 667 | 23.02% | 0 |
| current | 2 | 40% | 0 | 0 | 0 | 0 | 1,572 | 54.24% | 0 |
| current | 2 | 60% | 0 | 0 | 0 | 0 | 2,345 | 80.92% | 0 |
| current | 2 | 80% | 0 | 0 | 0 | 0 | 2,618 | 90.34% | 0 |
| payables | 1 | 10% | 2,680 | 0 | 0 | 0 | 1,876 | 64.73% | 0 |
| payables | 1 | 20% | 3,725 | 0 | 0 | 0 | 2,427 | 83.75% | 0 |
| payables | 1 | 40% | 4,430 | 0 | 0 | 0 | 2,685 | 92.65% | 0 |
| payables | 1 | 60% | 4,670 | 0 | 0 | 0 | 2,751 | 94.93% | 0 |
| payables | 1 | 80% | 4,782 | 0 | 0 | 0 | 2,779 | 95.89% | 0 |
| payables | 2 | 10% | 403 | 68 | 0 | 0 | 531 | 18.32% | 36 |
| payables | 2 | 20% | 651 | 90 | 0 | 0 | 1,002 | 34.58% | 38 |
| payables | 2 | 40% | 987 | 109 | 0 | 0 | 1,897 | 65.46% | 27 |
| payables | 2 | 60% | 1,231 | 121 | 0 | 0 | 2,510 | 86.61% | 15 |
| payables | 2 | 80% | 1,389 | 130 | 0 | 0 | 2,704 | 93.31% | 7 |

## The delay to suppliers

Payables rise by the equivalent of some days of the cost of t, and cash rises by the same amount. Operating cash flow also rises, because paying suppliers is an operating outflow. The DPO jump rises by exactly the days injected and fires when it reaches the 90th percentile of the fiscal year. The implied interest does not change. The M-score tends to fall, because the profit has more cash behind it, and those that fired may stop firing. They are 6,442 company-years with payables and cost.

| Days | DPO: start | DPO: of those that did not | DPO: 95% interval | M-score: start | M-score: stop | v1: start | v1: of those that did not | v1: stop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 124 | 2.18% | [1.80%; 2.57%] | 0 | 28 | 65 | 2.02% | 11 |
| 10 | 293 | 5.14% | [4.54%; 5.76%] | 0 | 55 | 152 | 4.74% | 18 |
| 20 | 1,046 | 18.35% | [17.36%; 19.36%] | 0 | 94 | 589 | 18.35% | 30 |
| 30 | 2,663 | 46.72% | [45.51%; 47.93%] | 0 | 143 | 1,553 | 48.38% | 33 |
| 60 | 5,028 | 88.21% | [86.91%; 89.44%] | 0 | 231 | 2,850 | 88.79% | 17 |

Counts of 1 to 4 appear as "fewer than 5", and — marks the fraction that would reveal them. The interval is that of 10,000 company resamples (seed `20261225`).

## Who received the injections

The universe is that of BR-EXP-001: 6,710 non-financial company-years evaluated by v1, from 908 companies. Before the injections, 3,347 fired v1, 2,528 the implied interest, 810 the M-score and 641 the DPO. The hidden debt applies to 5,955 company-years, from 841 companies, and the delay to 6,442, from 873. Left out:

- From the hidden debt: 0 without one of the borrowings lines at t or at t−1; 6 with a negative borrowing; 582 without debt at t; 167 without debt at t−1; 0 with a balance that would become negative.
- From the delay: 0 without payables or cost at t; 268 with zero cost at t; 0 with negative payables at t.

## Checks before measuring

- The inputs have the card's SHA-256.
- The clean run is that of study 1, in each fiscal year and company-year by company-year, on the 6,938 non-financial ones: each signal and each alert.
- The injection of zero gives back each signal and each alert, exactly.
- What could not change did not change: in the hidden debt, the DPO and the M-score in the destinations where they do not enter, and the implied interest across the three destinations; in the delay, the implied interest.

## What this result does not say

It shows what each signal sees in these injections, not how many real manipulations it finds. The financial expense stays the same by design; whoever also hides the interest does not appear here. The injections go in one at a time, with the limits of the population without injection. The other limits are in the card.

## Run

Commit `05d0d70fe3cc1217b3bd441380be842d092d1506`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-25 07:22 UTC to 2026-12-25 07:25 UTC. The inputs and their SHA-256 are in the JSON.
