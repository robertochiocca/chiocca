# Proposal: two arms of their own in the new fiscal years

> **exploratory, not registered.** The agent's proposal, requested by Roberto on 2026-12-26 and decided on 2026-12-28: the decision is at the end of the page. The rules moved to the [draft pre-registration](../../two-arms-preregistration-draft.md), and this page stays as the record of the calculations. Nothing runs because of it. No file of financial statements from 2024 on was opened to write it, and nothing was crossed with corrections. [Português](../../../laboratorio/brasil/proposta-dos-bracos.md)

## Why

No candidate passed in fiscal years 2018 to 2022, and those are spent. In [BR-EXP-006](reports/BR-EXP-006-v2.md), these two hit more than a draw, in a test with little power: "the delay" hit 13 of the 71 corrections of quarters in 195 alerts, and the equal-weights index, 11 in 214. A draw would hit 6.0 and 6.6. Only fiscal years nobody has looked at can say whether it was luck.

The sealed list of fiscal year 2026 is already in the plan, for engine v2 (Roberto's decision of 2026-11-22). The two would enter beside it.

## The two arms

Each has its own list and its own reading, and is not merged with any other.

- **The equal-weights index:** the [file frozen](../../../laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json) by BR-EXP-008 (SHA-256 `a694fe23d599…`), with no adjustment.
- **The delay:** the days between the end of the fiscal year and the first filing of the DFP, the annual statements. Whoever has not filed by the cutoff stays out, as in BR-EXP-006.
- **The list:** in each fiscal year, the 10% with the highest value among the non-financial companies. On a tie, the highest leverage and then the lowest CVM code.

## The first list: fiscal year 2026

1. **By 2027-03-31:** a short pre-registration, approved by Roberto, and the code tested only with invented data, both frozen with SHA-256 and a timestamp.
2. **From 2027-05-03 to 2027-05-07:** a program made only for this reads the 2026 DFPs filed by 2027-04-30 and writes the two lists. The SHA-256 goes to the repository, and the lists stay only with Roberto. It has to be before mid-May, when the first ITRs of 2027 (the quarterly statements) are due, which already show corrections.
3. **After 2028-04-30:** the first count. The event is that of BR-EXP-008: the downward correction of the year or of a quarter, which the 2027 statements show. A correction made only because of a new accounting standard does not count.

After that, one list per year, with the same rules.

**A caution:** the 2026 DFP also shows the corrections of 2025, which study 2 only measures from 2027-05-31 on. The lists' program uses the 2025 numbers only in the index's calculation and compares nothing.

## The reading, written beforehand

- **"A link appeared":** among companies with similar leverage, those on the list have more corrections than the others, with the 1.96 cut, because there are two arms.
- **"It won":** that, and the list hits more than the naive rule and more than the restatement history. These are the three conditions of BR-EXP-006, with none changed, and only this reading would make the agent propose a new signal.
- **In any other case:** no link appeared.

## How long until it says something

The calculation uses the companies evaluated in the most recent fiscal years up to 2022 (597 company-years with one list, 1,739 with three and 2,640 with five), 10% of them on each year's list and 4.72% of corrections, as in 2010 to 2016 (139 in 2,947 company-years). In 2018 to 2022, in the quarters alone, the companies on the delay's list had 2.4 times the others' chance, and those on the index's list, 1.8 times. If that repeats, the chance of each reading is this:

| Lists | Reading after | Expected corrections | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2028-04-30 | 28 | 20% to 21% | 2% to 5% | 6% to 7% | 1% |
| 3 | 2030-04-30 | 80 | 73% to 75% | 4% to 12% | 28% to 33% | 1% to 2% |
| 5 | 2032-04-30 | 122 | 91% to 92% | 5% to 17% | 52% to 55% | 0% to 4% |

- **A single list says almost nothing.** The first version of this proposal asked for a single reading that counts, that of the first five lists, in 2032. The option of two readings is below. In both options, the other years come out only as a description.
- **"It won" hardly ever appears, not even with five lists.** The calculation assumes that whoever has already corrected has 2.7 to 4 times the others' chance, and that is what the arm would have to beat.
- **If there is no link,** the test would say there is one about 1% of the time.
- **An error on this page, corrected on 2026-12-26:** it said 84 and 141 expected corrections with three and with five lists, as if every fiscal year had the 597 companies of 2022. The calculation of the chances always used the companies of each fiscal year, which are fewer. The chances did not change.

## Two readings, in 2030 and in 2032

An option Roberto asked for on 2026-12-26. The first reading uses the first three lists, and the second, the five. Whoever looks twice has two chances of finding a link by luck. So the cut gets harder in both: it goes from 1.96 up to 2.16, and in the comparisons with the naive rule and with the history the percentile goes from 2.5 down to 1.5. That way, the two together are wrong as often as a single reading. If the first gives an answer, it stands, and the second does not undo it.

| Reading | After | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| --- | --- | ---: | ---: | ---: | ---: |
| The first, with 3 lists | 2030-04-30 | 64% | 3% to 7% | 21% to 25% | 0% to 1% |
| Either of the two, with 5 lists | 2032-04-30 | 88% to 89% | 7% to 18% | 42% to 45% | 0% to 3% |

- **What is gained:** a 64% chance of seeing the delay's link two years earlier.
- **What is lost:** by 2032, the chance of a link appearing is a little lower than that of the single reading: 88% to 89%, against 91% to 92%, for the delay, and 42% to 45%, against 52% to 55%, for the index.
- **If there is no link,** the two together would say there is one 0% to 1% of the time.
- **I recommend the two readings,** in place of the single one I had proposed: little is lost, and the answer may come two years earlier.

## A wider event

Also asked for by Roberto on 2026-12-26: counting any one of three things. They are the fall of the year, the quarter restated downward and the problem in the filing that is not form only. The problem in the filing is the DFP filed again, the next DFP or an ITR filed late, a notice of a restatement or a notice of a postponement ([new-data.md](../../new-data.md)).

Nothing new was counted: the rate comes from counts already published. They are the 4.72% of the corrections, plus the 5.44% of the problem in the filing in 2018 to 2022 (128 in 2,352, in [reasons.md](../../reasons.md)), minus the part in common: 16 of the 141 quarters restated downward also had the problem in the filing. That gives 9.62%, twice today's.

Nobody has measured whether these two lists find the problem in the filing. So the table does the calculation in two ways: they find it with the same strength with which they find the corrections, or they do not find it.

| Do they find the problem in the filing? | Reading | After | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| With the same strength | Single, with 1 list | 2028-04-30 | 57% to 59% | 9% to 14% | 23% to 24% | 2% |
| With the same strength | Single, with 3 lists | 2030-04-30 | 98% to 99% | 15% to 36% | 68% to 70% | 1% to 5% |
| With the same strength | Single, with 5 lists | 2032-04-30 | 100% | 20% to 55% | 86% to 87% | 2% to 7% |
| With the same strength | The first of two | 2030-04-30 | 98% | 11% to 28% | 59% to 65% | 0% to 4% |
| With the same strength | Either of the two | 2032-04-30 | 100% | 27% to 55% | 84% to 87% | 2% to 9% |
| They do not | Single, with 1 list | 2028-04-30 | 15% to 17% | 0% to 2% | 6% | 0% to 1% |
| They do not | Single, with 3 lists | 2030-04-30 | 51% to 53% | 0% to 2% | 21% to 22% | 0% to 1% |
| They do not | Single, with 5 lists | 2032-04-30 | 75% to 78% | 1% to 4% | 32% to 39% | 0% |
| They do not | The first of two | 2030-04-30 | 45% to 46% | 0% to 2% | 15% to 20% | 0% |
| They do not | Either of the two | 2032-04-30 | 69% to 74% | 1% to 5% | 30% to 34% | 0% to 1% |

- **If they do,** the answer comes earlier: with three lists, the delay's is already almost certain.
- **If they do not,** the wider event gets in the way: with five lists, the delay's chance falls from 91% to 92% down to 75% to 78%.
- **I do not recommend it.** Three of the five things in the problem in the filing are lateness or a notice of a postponement. If whoever takes long in one year also takes long in the next, the delay's list hits these three without saying anything about the numbers in the balance sheet. And telling apart what is form only depends on reading the reason of each case.

**Without 2024 and 2025.** That was the agent's recommendation, and Roberto accepted it on 2026-12-26. The seal still closes these two fiscal years. With them, the single reading would come out in 2030, two years earlier. But the corrections of 2024 and those of the quarters of 2025 are already public, and an outside reader would have to rely only on our word. They are also the only closed fiscal years left for another signal, such as the auditor's report.

## What Roberto decided, on 2026-12-28

1. Both arms enter, from fiscal year 2026 on: version 1 of the index, the frozen one, and the delay in filing.
2. The event is the downward correction of the year or of a quarter. The wider one does not enter.
3. "A link appeared" counts as a reading, under that name, and never as "it won".
4. There are two readings: after 2030-04-30 and after 2032-04-30.
5. The agent writes the [draft pre-registration](../../two-arms-preregistration-draft.md), in PT and EN, without freezing it. Roberto reads it by 2027-02-28 and approves it together with the two programs, and the seal only opens for them after that approval.

The deadline for the reading was 2027-03-31 and changed on the night of the same day, when Roberto answered the draft's seven questions and asked for two additions. The answers are in its section 13, and the additions, in section 4.
