# Result of BR-EXP-009: the equal-weights index, version 2 (it only chooses, it proves nothing)

> **Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/BR-EXP-009-v1.json` ([card BR-EXP-009, version 1](../BR-EXP-009-v1.md), approved by Roberto on 2026-12-27, with two additions). The question: do three changes, each one alone and the three together, make the equal-weights index find more corrections? In Brazil, the event is the downward correction of the year or of a quarter; in the US, it is the outcome of the US study. Fiscal years 2010 to 2016 in Brazil and 2011 to 2016 in the US; no fiscal year from 2017 on was read with the event. Correcting a number does not prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the US confirmation, the signal policy or the product.

## The answer

**The chosen one did not pass the gate, and version 2 stops here.** The chosen one is the variant “(a) compared with the sector”, with 1.96 times the draw on the average of the two countries. In Brazil, it did not hit more than version 1. By the rule written beforehand, no other variant takes its place.

## The four variants in the two countries

In each fiscal year, 10% of those evaluated are in the list. The hits are the company-years of the list with the event, among those in which it can be seen. “A draw would hit” is the exact figure for a list of the same size in each fiscal year. The last column is the precision minus that of version 1, with the 95% interval of 10,000 company resamples (seed 20261227); it is only a description and enters neither the choice nor the gate.

### Brazil

| List | Hits | In the list | Precision | A draw would hit | Times the draw | Precision minus that of version 1 |
| --- | --- | --- | --- | --- | --- | --- |
| version 1 | 24 | 295 | 8.14% | 13.9 | 1.72 | — |
| naive rule (the highest leverage) | 14 | 294 | 4.76% | 13.9 | 1.01 | — |
| (a) compared with the sector | 24 | 295 | 8.14% | 13.9 | 1.72 | +0.00 pp (-1.34 pp to +1.39 pp) |
| (b) with leverage in the sum | 24 | 295 | 8.14% | 13.9 | 1.73 | +0.00 pp (-0.42 pp to +0.43 pp) |
| (c) by the place in the queue | 20 | 297 | 6.73% | 14.0 | 1.43 | -1.40 pp (-4.42 pp to +1.61 pp) |
| the three together | 26 | 296 | 8.78% | 13.9 | 1.87 | +0.65 pp (-2.78 pp to +3.96 pp) |

### US

| List | Hits | In the list | Precision | A draw would hit | Times the draw | Precision minus that of version 1 |
| --- | --- | --- | --- | --- | --- | --- |
| version 1 | 68 | 1,566 | 4.34% | 32.7 | 2.08 | — |
| naive rule (the highest leverage) | 47 | 1,566 | 3.00% | 32.7 | 1.44 | — |
| (a) compared with the sector | 72 | 1,566 | 4.60% | 32.7 | 2.21 | +0.26 pp (-0.08 pp to +0.62 pp) |
| (b) with leverage in the sum | 70 | 1,566 | 4.47% | 32.7 | 2.14 | +0.13 pp (-0.17 pp to +0.44 pp) |
| (c) by the place in the queue | 44 | 1,566 | 2.81% | 32.7 | 1.35 | -1.53 pp (-2.57 pp to -0.54 pp) |
| the three together | 45 | 1,566 | 2.87% | 32.7 | 1.38 | -1.47 pp (-2.47 pp to -0.53 pp) |

Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.

## The choice

The highest average of times the draw in the two countries wins. In a tie, the one that changes fewer things and, then, the order (a), (b), (c).

| Variant | Brazil | US | Average |
| --- | --- | --- | --- |
| (a) compared with the sector | 1.72 | 2.21 | 1.96 |
| (b) with leverage in the sum | 1.73 | 2.14 | 1.94 |
| (c) by the place in the queue | 1.43 | 1.35 | 1.39 |
| the three together | 1.87 | 1.38 | 1.62 |

## The gate

The chosen one goes on only with yes in the six answers. It hit…

| Country | more than version 1? | more than the naive rule? | more than the draw? |
| --- | --- | --- | --- |
| Brazil | no | yes | yes |
| US | yes | yes | yes |

## What changes in each variant

- **(a) The sector.** The median of those evaluated in the same sector and fiscal year is taken out of each ingredient, and only then does the negative become zero. With fewer than 10 companies with the ingredient in the group, or without a sector, the comparison is with all those evaluated in the fiscal year in the country.
- **(b) Leverage.** It enters the sum as a seventh item, with the weight of one ingredient.
- **(c) The place in the queue.** The value of each ingredient gives way to its place among those evaluated in the fiscal year in the country, from 0 to 1.
- **The three together.** First the sector, then the place in the queue; leverage enters by its own place.

## Who entered

| Country | Fiscal years | Evaluated | Companies | The event can be seen | With the event | Without a score | Without a sector |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Brazil | 2010 to 2016 | 3,014 | 595 | 2,947 | 139 | 0 | fewer than 5 |
| US | 2011 to 2016 | 15,638 | 4,207 | 15,638 | 326 | 765 | 0 |

| Country | Fiscal year | Evaluated | In each list | The event can be seen |
| --- | --- | --- | --- | --- |
| Brazil | 2010 | 408 | 41 | 361 |
| Brazil | 2011 | 427 | 43 | 421 |
| Brazil | 2012 | 427 | 43 | 420 |
| Brazil | 2013 | 445 | 45 | 444 |
| Brazil | 2014 | 434 | 44 | 432 |
| Brazil | 2015 | 441 | 45 | 437 |
| Brazil | 2016 | 432 | 44 | 432 |
| US | 2011 | 2,354 | 236 | 2,354 |
| US | 2012 | 2,733 | 274 | 2,733 |
| US | 2013 | 2,754 | 276 | 2,754 |
| US | 2014 | 2,730 | 273 | 2,730 |
| US | 2015 | 2,620 | 262 | 2,620 |
| US | 2016 | 2,447 | 245 | 2,447 |

## Checks before measuring

- The inputs have the card's SHA-256, and the frozen index has that of the BR-EXP-008 result.
- Those evaluated in Brazil and their leverage, redone from the accounts read, are those of study 1.
- The events of Brazil are those of the public counts, and the US counts are those already published in each fiscal year.
- The ingredients are those of the BR-EXP-008 check, and percentile 99 and the standard deviation, redone, are the frozen ones.
- In Brazil, version 1 and the naive rule hit what BR-EXP-008 published.

## The formula

No formula was frozen, because the chosen one did not pass.

## What this result does not say

The limits are in the card. The choice is no proof: the fiscal years are the same in which version 1 was chosen. The event is not the same in the two countries, and the average treats them as equal. In Brazil the events are few, and some hits more or less would change the chosen one. Non-financial companies.

## Run

Commit `64624e132625b5f13dc2befa014fd9ed25e228fd`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; from 2026-12-27 16:50 UTC to 2026-12-27 16:55 UTC. The inputs and their SHA-256 are in the JSON.
