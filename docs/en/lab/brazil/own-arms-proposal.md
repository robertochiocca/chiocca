# Proposal: two arms of their own in the new fiscal years

> **exploratory, not registered.** The agent's proposal, requested by Roberto on 2026-12-26. Nothing here is decided, and nothing runs because of it. No file of financial statements from 2024 on was opened to write it, and nothing was crossed with corrections. [Português](../../../laboratorio/brasil/proposta-dos-bracos.md)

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

The calculation assumes 597 evaluated companies and 60 on each year's list, as in 2022, and 4.72% of corrections, as in 2010 to 2016 (139 in 2,947 company-years). In 2018 to 2022, in the quarters alone, the companies on the delay's list had 2.4 times the others' chance, and those on the index's list, 1.8 times. If that repeats, the chance of each reading is this:

| Lists | Reading after | Expected corrections | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2028-04-30 | 28 | 20% to 21% | 2% to 5% | 6% to 7% | 1% |
| 3 | 2030-04-30 | 84 | 73% to 75% | 4% to 12% | 28% to 33% | 1% to 2% |
| 5 | 2032-04-30 | 141 | 91% to 92% | 5% to 17% | 52% to 55% | 0% to 4% |

- **A single list says almost nothing.** I propose a single reading that counts, that of the first five lists, in 2032. Before it, each year comes out only as a description.
- **"It won" hardly ever appears, not even with five lists.** The calculation assumes that whoever has already corrected has 2.7 to 4 times the others' chance, and that is what the arm would have to beat.
- **If there is no link,** the test would say there is one about 1% of the time.

**A shortcut, which I do not recommend:** adding fiscal years 2024 and 2025, which the seal still closes. The reading would come out in 2030, two years earlier. But the corrections of 2024 and those of the quarters of 2025 are already public, and an outside reader would have to rely only on our word. They are also the only closed fiscal years left for another signal, such as the auditor's report.

## What Roberto still has to decide

1. Whether the two arms enter, beside v2, starting with fiscal year 2026.
2. Whether the event is the downward correction of the year or of a quarter. That of the year alone is rarer.
3. Whether "a link appeared" counts as a reading. In BR-EXP-006, meeting only that condition was not enough for any reading.
4. How many lists before the reading that counts: I propose five, without 2024 and 2025.
5. Whether the seal opens for two programs: the lists' one, which reads only the DFP of the fiscal year, and the reading's one, which only runs after the date. Today it only opens for the script of study 2.
