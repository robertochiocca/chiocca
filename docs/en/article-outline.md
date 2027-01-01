# The outline of an article about Chiocca

> **Topics only.** This is not the final text: Roberto writes that later, in their own words. The agent wrote these topics on 2026-12-31, at Roberto's request (message of 2026-12-29); the link to the tables of the sample came in on 2027-01-01. Nothing was computed again: each number is in the file behind the link that comes with it. What comes from the laboratory is **exploratory, not registered**. This document stays out of the README, the site and the API. No company is named. An alert does not prove an irregularity. In Portuguese: [esqueleto do artigo](../artigo-esqueleto.md).

## 1. The question

- **The question:** do simple signals, taken from public financial statements, point out beforehand who will correct the numbers? In Brazil and in the US.
- **“Beforehand”:** only with what was public at the cutoff, the last day of the fourth month after the fiscal year end. In Brazil, for almost all companies, that is April 30 ([study 1's pre-registration, in Portuguese](../pre-registro.md)). The US uses the same rule ([US pre-registration](us-preregistration.md)).
- **“Correcting” is not the same thing in every test,** and the article has to say so early:
  - in the US, the company warns, in an 8-K with item 4.02, that a published statement can no longer be relied on, within the 12 months after the cutoff ([US pre-registration](us-preregistration.md));
  - in study 1 in Brazil, there is a public case: a CVM conviction or an irregularity admitted by the company ([study 1's pre-registration, in Portuguese](../pre-registro.md));
  - in the Brazilian laboratory, the next statement shows a smaller number, or the document is filed again ([Brazilian laboratory](brazil-lab.md)).
- **The two yardsticks:** a draw with a list of the same size, and the **naive rule**, which only looks at debt and marks the 10% most indebted ([study 1's results](results.md)).
- **What the question is not:** it does not prove irregularity, it accuses no one, and it is of no use for recommending an investment.

## 2. The data

- **Brazil:** the CVM's annual statements (DFP), from 2010 to 2023. They are 6,938 company-years of non-financial companies and 517 of financial ones, from 987 companies ([study 1's results](results.md)).
- **Brazil's public cases:** 42, and only 13 could be hit with these data ([study 1's results](results.md)).
- **US:** the annual reports (10-K), from 2011 to 2024. They are 34,984 company-years of 5,959 companies, with 676 followed by the warning ([US result](us-results.md)).
- **Who is in and who is left out,** by fiscal year and by sector, the size, the debt and the missing accounts: [the tables of the sample](article-sample.md).
- **The version used is the one that was public at the cutoff,** not the latest one ([Brazilian base](base.md); [US pre-registration](us-preregistration.md)).
- **What has not been used yet:**
  - in Brazil, the statements from 2024 on: only the programs of study 2's sealed lists opened those of 2024 and 2025 ([draft of the two arms](two-arms-preregistration-draft.md));
  - in the US, the fiscal years from 2025 on ([draft of the confirmation](us-confirmation-preregistration-draft.md));
  - in Europe, everything ([Europe reserve](europe-reserve.md)).

## 3. The method

- **Registration comes first.** The studies' texts were written and registered before computing any signal, and each change is a dated amendment. In study 1, amendment 11 came after the result: it corrects the false-alarm metric and changes no signal, threshold or case ([study 1's results](results.md)).
- **Engine v1** gives an alert when one of three signals fires: the M-score above -1.78, the jump in the days taken to pay suppliers among the year's top 10%, or the implied interest above the CDI rate plus 10 pp. Financial companies have a single signal, the weight of non-recurring gains ([study 1's results](results.md)).
- **Engine v2** fills in the missing depreciation, adds the Benford deviation and gives an alert to the 10% with the highest score of the year and group ([v2's pre-registration](engine-v2-preregistration.md)).
- **The equal-weights index,** from the laboratory, adds up six signals with the same weight: receivables, inventories and payables that grow faster than revenue or cost, profit that did not become cash, cash that earns nothing and interest above the CDI rate ([BR-EXP-008](lab/brazil/reports/BR-EXP-008-v1.md)).
- **In the US, the rules were the ones frozen in Brazil.** The only adaptations were the map of the accounts and the reference interest rate; the rule of the cutoff date is the same ([US pre-registration](us-preregistration.md)).
- **The US criterion:** there is a link if the rate of those in alert minus that of the others stays above zero even at the lower limit of the one-sided 95% interval, with 10,000 draws of the companies ([US pre-registration](us-preregistration.md)). The calculation ran only once, on 2026-11-29 ([US result](us-results.md)).
- **The laboratory:** a card approved by Roberto before running; when there is a choice, its years kept apart from the years of the measurement; and the measurement made only once ([Brazilian laboratory](brazil-lab.md); [US laboratory](us-lab.md)).

## 4. The results

### How to read the table

- **A row is a question asked of the data and answered,** also when the answer was no. The count of one signal, one year or one sector, brought only as description, does not become a row.
- **“Passed?”** compares the result with what was written before the calculation. **“No criterion”:** nothing said beforehand what passing would be, or the text itself said that the calculation was only description. **“Not applicable”:** the calculation does not look at what happened later.
- **“The draw”** is what a random choice would hit. When the result is a rate, it is the rate of all companies in the sample. “Not computed”: nobody made that calculation. “Not applicable”: two rules are compared with each other, or nothing that came later is looked at.
- **The number in parentheses.** After a difference or a “times”, it is the lower limit: above zero (or above one time), the difference is larger than luck usually explains. With the % sign, it is the hit rate.
- **The “z”** (rows 17 and 19 to 21) measures whether the link continues among companies with similar debt: it is the difference divided by its error.
- **Three conditions together** (rows 18 to 21): the z reaching what was asked, hitting more than the naive rule and hitting more than the list of whoever had already corrected (or had the problem) before, both advantages above zero even at the lower limit. Meeting only one or two is not passing ([BR-EXP-003](lab/brazil/BR-EXP-003-v2.md); [BR-EXP-006](lab/brazil/BR-EXP-006-v2.md); [BR-EXP-007](lab/brazil/BR-EXP-007-v2.md)).
- **“False alarms per hit”:** how many companies in alert without a public case for each case hit.
- **The nicknames:** R2a is payables growing faster than cost ([US-EXP-006](lab/experiments/US-EXP-006-v2.md)). C1 is the highest position among three signals: profit that did not become cash, receivables and the days taken to pay suppliers ([BR-EXP-003](lab/brazil/BR-EXP-003-v2.md)).

### The table

| No. | What was tested | Where | Years | Type | Passed? | Result | The draw |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | Does v1 hit the public cases? | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, main | no criterion | [7 of 13 cases](results.md); 108.3 false alarms per hit | [7.37 cases](post-study-1-analyses.md); 69.3% chance of hitting 7 or more |
| 2 | Does the naive rule hit the same cases? | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, main | no criterion | [6 of 13 cases](results.md); 26.8 false alarms per hit | [1.42 cases](post-study-1-analyses.md); 0.1% chance of hitting 6 or more |
| 3 | Do those v1 puts in alert correct more? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | passed | [3.27% against 1.72%](us-results.md): 1.90 times (1.63), or +1.55 pp (+1.11) | [1.93%](us-results.md) |
| 4 | And those v2 puts in alert? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | passed | [2.56% against 1.85%](us-results.md): 1.38 times (1.15), or +0.71 pp (+0.28) | [1.93%](us-results.md) |
| 5 | And those the naive rule marks? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | passed | [3.29% against 1.81%](us-results.md): 1.82 times (1.50), or +1.48 pp (+0.92) | [1.93%](us-results.md) |
| 6 | Does v1 separate better than the naive rule? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | did not pass | [+0.07 pp (-0.57)](us-results.md) | not applicable |
| 7 | Does v2 separate better than the naive rule? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | did not pass | [-0.78 pp (-1.41)](us-results.md) | not applicable |
| 8 | Does v2 separate better than v1? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, main | did not pass | [-0.85 pp (-1.27)](us-results.md) | not applicable |
| 9 | Was v1 already in alert in the last DFP before the case became public? | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, secondary | no criterion | [10 of 16 cases](results.md); the naive rule, 6 | not computed |
| 10 | Does v1 hit the cases left out of the main count, with a public date before the ruling? | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, secondary | no criterion | [2 of 4 cases](results.md); the naive rule, 0 | not computed |
| 11 | And those with only the date of the ruling? The text itself calls this count an optimistic ceiling | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, secondary | no criterion | [7 of 13 cases](results.md); the naive rule, 5 | not computed |
| 12 | v1 with a neutral value in the missing accounts | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, secondary | no criterion | [8 of 13 cases](results.md); 98.6 false alarms per hit | not computed |
| 13 | v1 with the DFPs that only exist in a version filed after the cutoff | Brazil, [study 1](../pre-registro.md) | 2010 to 2023 | registered, secondary | no criterion | [7 of 13 cases](results.md), with 108.7 false alarms per hit; the naive rule, 6, with 27.5 | not computed |
| 14 | v2 in the same years in which it was built. The text itself says it is not a test | Brazil, [v2's registration](engine-v2-preregistration.md) | 2010 to 2023 | registered, secondary | no criterion | [3 of 13 cases](engine-v2-in-sample.md); 121 false alarms per hit | not computed |
| 15 | Do the top 5% in each rule's order correct more? | US, [US study](us-preregistration.md) | 2011 to 2024 | registered, secondary | no criterion | [v1 3.14%, v2 3.03%, naive rule 3.31%](us-results.md) | [1.93%](us-results.md) |
| 16 | Were the cases punished by the SEC in alert? | US, [US study](us-preregistration.md) | 2009 to 2014 | registered, secondary | no criterion | [of 25 cases with data](us-results.md), v1 3, v2 2, naive rule 0 | not computed |
| 17 | Among companies with similar debt, do those v1 puts in alert correct the year downward more? | Brazil, [BR-EXP-002](lab/brazil/BR-EXP-002-v1.md) | 2010 to 2022 | exploratory | did not pass | [33 in 1,000, against 27](lab/brazil/reports/BR-EXP-002-v1.md): +0.58 pp, with z of 1.32, and 1.645 was asked | [169 in 5,623](lab/brazil/reports/BR-EXP-002-v1.md) |
| 18 | Does R2a, the best of three lists, find the downward corrections of the year? | Brazil, [BR-EXP-003](lab/brazil/BR-EXP-003-v2.md) | choice in 2010 to 2016, measured in 2018 to 2022 | exploratory | did not pass | [fewer than 5 of the 53](lab/brazil/reports/BR-EXP-003-v2.md), in 243 alerts; the naive rule, 7, in 245 | [5.2](lab/brazil/reports/BR-EXP-003-v2.md) |
| 19 | Does the delay in filing the DFP, the best of three conducts, find the downward corrections of a quarter? | Brazil, [BR-EXP-006](lab/brazil/BR-EXP-006-v2.md) | choice in 2011 to 2016, measured in 2018 to 2022 | exploratory | did not pass | [13 of the 71, in 195 alerts (6.67%)](lab/brazil/reports/BR-EXP-006-v2.md): [+3.64 pp (+0.14)](lab/brazil/results/BR-EXP-006-v2.md) over the naive rule; z of 1.36, and 1.96 was asked | [6.0 (3.07%)](lab/brazil/reports/BR-EXP-006-v2.md) |
| 20 | Does the equal-weights index find the same corrections? | Brazil, [BR-EXP-006](lab/brazil/BR-EXP-006-v2.md) | built in 2010 to 2016, measured in 2018 to 2022 | exploratory | did not pass | [11 of the 71, in 214 alerts (5.14%)](lab/brazil/reports/BR-EXP-006-v2.md): [+2.11 pp (-0.85)](lab/brazil/results/BR-EXP-006-v2.md) over the naive rule; z of 0.80, and 1.96 was asked | [6.6 (3.07%)](lab/brazil/reports/BR-EXP-006-v2.md) |
| 21 | Does the debt that disappears at year end, the best of three lists, find the problems in the document (DFP filed again, late filing or warning)? | Brazil, [BR-EXP-007](lab/brazil/BR-EXP-007-v2.md) | choice in 2012 to 2016, measured in 2018 to 2022 | exploratory | did not pass | [19 of the 128, in 222 alerts (8.56%)](lab/brazil/reports/BR-EXP-007-v2.md): [+2.98 pp (-0.65)](lab/brazil/results/BR-EXP-007-v2.md) over the naive rule; z of 1.85, and 1.645 was asked | [12.1 (5.44%)](lab/brazil/reports/BR-EXP-007-v2.md) |
| 22 | The index's gate: does the best of two versions find more than the draw and than the naive rule? The card itself says it is not a test | Brazil, [BR-EXP-008](lab/brazil/BR-EXP-008-v1.md); the weights were also learned in the US | 2010 to 2016 | exploratory | passed | [equal weights, 24 of the 139, in 295 alerts (8.14%)](lab/brazil/reports/BR-EXP-008-v1.md); learned weights, 20, in 296; naive rule, 14, in 294 | [13.9 (4.72%)](lab/brazil/reports/BR-EXP-008-v1.md) |
| 23 | The gate of the index's version 2: does the best of four changes find more than version 1 in both countries? | Brazil and US, [BR-EXP-009](lab/brazil/BR-EXP-009-v1.md) | 2010 to 2016 in Brazil, 2011 to 2016 in the US | exploratory | did not pass | [Brazil, 24 of the 139, equal to the previous version; US, 72, in 1,566 alerts, against 68](lab/brazil/reports/BR-EXP-009-v1.md) | [Brazil, 13.9; US, 32.7](lab/brazil/results/BR-EXP-009-v1.md) |
| 24 | Do v1's link and v2's remain among companies with similar debt? | US, [US-EXP-005](lab/experiments/US-EXP-005-v1.md) | 2011 to 2024 | exploratory | no criterion | [v1, +1.45 pp (+0.98), against +1.55 without splitting by debt; v2, +0.52 pp (+0.08)](lab/reports/US-EXP-005-v1.md) | [1.93%](us-results.md) |
| 25 | Does C1, chosen among seven orders, hit more than the order of debt? | US, [US-EXP-005](lab/experiments/US-EXP-005-v1.md) | choice in 2011 to 2016, measured in 2018 to 2024 | exploratory | did not pass | [4.02% against 3.31%](lab/reports/US-EXP-005-v1.md): +0.71 pp (-0.71) | [1.83%](lab/reports/US-EXP-005-v1.md) |
| 26 | Do six parts of the money trail have a link with the correction, among companies with similar debt? | US, [US-EXP-006](lab/experiments/US-EXP-006-v2.md) | 2011 to 2024 | exploratory | no criterion | [four of the six stay above zero at the lower limit; the largest is R2a, +1.65 pp (+1.03)](lab/reports/US-EXP-006-v2.md) | [1.93%](us-results.md) |
| 27 | Does R2a, chosen among the six parts, hit more than the order of debt? | US, [US-EXP-006](lab/experiments/US-EXP-006-v2.md) | choice in 2011 to 2016, measured in 2018 to 2024 | exploratory | did not pass | [4.26% against 3.31%](lab/reports/US-EXP-006-v2.md): +0.95 pp (-0.24) | [1.83%](lab/reports/US-EXP-005-v1.md) |
| 28 | Does a model that learns by itself from the raw numbers hit more than the order of debt? | US, [US-EXP-007](lab/experiments/US-EXP-007-v1.md) | learns in 2011 to 2016, measured in 2018 to 2024 | exploratory | did not pass | [3.20% against 3.31%](lab/reports/US-EXP-007-v1.md): -0.12 pp (-1.30) | [1.83%](lab/reports/US-EXP-005-v1.md) |
| 29 | Does the M-score computed in more companies have a link with the correction, among companies with similar debt? | US, [US-EXP-008](lab/experiments/US-EXP-008-v1.md) | 2011 to 2024 | exploratory | no criterion | [as it was, +0.68 pp (-0.44); the four variants, from +1.89 to +2.09 pp, all above zero at the lower limit](lab/reports/US-EXP-008-v1.md) | [1.93%](us-results.md) |
| 30 | Does the best of those M-score variants (the best of four) hit more than the order of debt? | US, [US-EXP-008](lab/experiments/US-EXP-008-v1.md) | choice in 2011 to 2016, measured in 2018 to 2024 | exploratory | did not pass | [3.55% against 3.31%](lab/reports/US-EXP-008-v1.md): +0.24 pp (-1.31) | [1.83%](lab/reports/US-EXP-005-v1.md) |
| 31 | Do R2a's link and C1's remain among companies with similar profit or growth? The card itself says it is description | US, [US-EXP-009](lab/experiments/US-EXP-009-v1.md) | 2011 to 2024 | exploratory | no criterion | [R2a, +1.25 pp (profit) and +1.24 (growth); C1, coefficients of +0.5635 and +0.4596; the four intervals stay above zero](lab/reports/US-EXP-009-v1.md) | [1.94%](lab/reports/US-EXP-009-v1.md) |
| 32 | Does the equal-weights index, with no adjustment, hit more than the order of debt? | US, [US-EXP-011](lab/experiments/US-EXP-011-v1.md) | 2018 to 2024 | exploratory | did not pass | [68 of the 309, in 1,692 alerts (4.02%), against 56 (3.31%)](lab/reports/US-EXP-011-v1.md): +0.71 pp (-0.18) | [30.9](lab/reports/US-EXP-011-v1.md) |
| 33 | Does v1 react to a manipulation we invented? | Brazil, [BR-EXP-001](lab/brazil/BR-EXP-001-v1.md) | 2010 to 2023 | exploratory | not applicable | [omitted expense: +0.63 pp with 1% of assets and +6.94 with 10%; fictitious revenue: +3.81 and +28.80](lab/brazil/reports/BR-EXP-001-v1.md) | not applicable |
| 34 | Do the signals react to a hidden debt and to a delay to suppliers, both invented by us? | Brazil, [BR-EXP-004](lab/brazil/BR-EXP-004-v1.md) | 2010 to 2023 | exploratory | not applicable | [of those that did not fire: with 40% of the debt hidden for one year, the implied interest fires in 24%; the M-score, in the best case, in 4%; with a 30-day delay, the days taken to pay suppliers, in 47%](lab/brazil/reports/BR-EXP-004-v1.md) | not applicable |
| 35 | In how many company-years can the M-score be computed? | US, [EUA-03](lab/experiments/EUA-03-v1.md) | 2011 to 2024 | exploratory | not applicable | [8,406 of 50,255](lab/reports/EUA-03-v1.md) | not applicable |
| 36 | In how many can each part of the money trail be computed? | US, [US-EXP-006](lab/experiments/US-EXP-006-v1.md) | 2011 to 2024 | exploratory | not applicable | [from 46.86% to 81.08%, depending on the part](lab/reports/US-EXP-006-v1.md) | not applicable |
| 37 | Does v1 react to a manipulation we invented, in the US? | US, [US-EXP-010](lab/experiments/US-EXP-010-v1.md) | 2011 to 2024 | exploratory | not applicable | [omitted expense: -0.07 pp with 1% of assets and +1.83 with 10%; fictitious revenue: +0.62 and +16.62](lab/reports/US-EXP-010-v1.md) | not applicable |

### How many there were

**There were 37 tests in all:** 16 from registered studies (8 main questions and 8 secondary or descriptive ones) and 21 from the laboratory, all exploratory.

**32 look at what later happened to the company, and 5 do not.** Of the 32, 18 had written beforehand what passing would be: 4 passed and 14 did not. The other 14 had not, or were only description.

- **What passed:** the three links of the US study (rows 3, 4 and 5) and the index's gate (row 22), which is not a test.
- **Study 1 has no “passed”:** the pre-registration did not say what winning would be, and the result was shown side by side, with no winner declared ([study 1's results](results.md)).
- **Outside this count,** because they do not ask whether a signal works: the two measurements of the report reader, the predictions written beforehand, the power simulations, the descriptions made after the results, the rehearsals and the checks of the programs. Card BR-EXP-005 was shelved and never ran ([Brazilian laboratory](brazil-lab.md)).

### The strongest

- **The US link.** The rules were frozen in Brazil, and the text was registered before any US signal. The correction rate of those v1 put in alert was 1.90 times that of the others, with a lower limit of 1.63 ([US result](us-results.md)).
- **It is not only debt.** Among companies with similar debt, v1's difference remains: +1.45 pp, with a lower limit of +0.98 ([US-EXP-005](lab/reports/US-EXP-005-v1.md)). This is exploratory, in years already seen.
- **The whole path is open:** the rules beforehand, each amendment with its date, the tests that failed and the numbers of each one ([Brazilian laboratory](brazil-lab.md); [US laboratory](us-lab.md)).

### The weakest, and what did not pass

- **The naive rule does almost the same.** In the US, it separates 1.82 times, against v1's 1.90. The difference between the two, +0.07 pp, fits within luck: the lower limit is -0.57 ([US result](us-results.md)).
- **None of the 11 rows that asked to beat the naive rule by more than luck explains met every condition** (6, 7, 18 to 21, 25, 27, 28, 30 and 32). The delay in filing (row 19) was the only one to stay above the naive rule even at the lower limit, but it failed among companies with similar debt ([BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md)).
- **In Brazil, the engine did not beat the draw.** It hit 7 of 13 cases, and chance would give 7.37 on average. The naive rule hit 6, and chance would give 1.42 ([analyses after study 1](post-study-1-analyses.md)).
- **In Brazil, no signal passed a test.** The five rows measured up to 2022 failed (rows 17 to 21), and the index's version 2 stopped at the gate (row 23) ([Brazilian laboratory](brazil-lab.md)).
- **v2 did not improve on v1:** -0.85 pp, with a lower limit of -1.27 ([US result](us-results.md)).
- **Of the 25 cases punished by the SEC with data,** v1 put 3 in alert, v2, 2, and the naive rule, none ([US result](us-results.md)).

## 5. The limits

- **Correcting does not prove irregularity,** and whoever got it wrong and never corrected counts as a false alarm ([BR-EXP-003](lab/brazil/reports/BR-EXP-003-v2.md)).
- **The US warning does not say which statement stopped being valid,** and corrections made without the warning are left out ([US pre-registration](us-preregistration.md)).
- **The corrections are not the same in the two countries:** a number from one does not hold for the other.
- **In Brazil, part of the financial sector is in as non-financial; in the US, all of it is out.** They are companies with the ordinary chart of accounts, most of them securitization companies: 503 of the 6,710 non-financial company-years assessed. Owing is part of their business, and debt means something else. In 2018 to 2022, of 266 places on each list, they take 13 on the naive rule's, 42 on the index's and 61 on the delay's ([draft of the two arms](two-arms-preregistration-draft.md)).
- **Few cases in Brazil:** 13 could be hit, and none is of a financial company ([study 1's results](results.md)).
- **v1 puts half of Brazil's non-financial companies in alert:** 49.9% of the company-years of non-financial companies evaluated ([study 1's results](results.md)).
- **Part of the corrections comes from a new standard, not from an error.** Of the 40 downward corrections of year 2012, 23 have only that reason ([BR-EXP-003](lab/brazil/reports/BR-EXP-003-v2.md)).
- **The M-score is almost absent in the US:** it can be computed in 16.7% of the company-years, against 77.7% in Brazil. The US link mostly measures the other two signals ([after the US result](us-after-the-result.md)).
- **Everything looks backward.** The years from 2018 to 2022 in Brazil have already been used, and are of no use for another test ([Brazilian laboratory](brazil-lab.md)).
- **There are many calculations, and nothing corrects for the whole set.** Whoever tests a lot ends up finding something by chance. The harder cut-off of BR-EXP-006 only holds for its two candidates ([BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md)).
- **The Brazilian tests have little power.** In BR-EXP-003, a signal with three times the others' chance would win only 16.2% of the time ([BR-EXP-003](lab/brazil/reports/BR-EXP-003-v2.md)). Not passing does not prove that the link does not exist.

## 6. What still has to be proven

- **That v1 finds more than the naive rule.** No test has shown that so far.
- **Study 2, in Brazil,** already has its sealed lists, of fiscal years 2024 and 2025. The evaluation that decides (the secondary one) comes from 2027-05-31 on, and the one of the public cases (the primary one, only descriptive), after 2030-01-01. Even if those in alert correct twice as much as the others, the chance of the two conclusions coming out together is 24%, and about 2% if the naive rule has an equal link ([state of Chiocca](state-of-chiocca-proposal.md)).
- **Brazil's two new arms,** the delay and the index, with fiscal years from 2026 on. It is still a draft, and nothing has been registered. The readings come after 2030-04-30 and after 2032-04-30. If the strength is the same as in 2018 to 2022, the chance of a link showing up in the delay is 64% in the first one and 88% to 89% in one of the two, and that of winning, at most 18%. In the index, that of a link showing up is 42% to 45% in one of the two, and that of winning, at most 3% ([draft of the two arms](two-arms-preregistration-draft.md)).
- **The US confirmation:** whether v1's link among companies with similar debt remains in fiscal years 2025 to 2029. It is also a draft. The analyses come after 2029-04-30 and after 2031-04-30 ([draft of the confirmation](us-confirmation-preregistration-draft.md)).
- **Engine v2:** its own test waits for study 2's evaluation ([v2 draft](engine-v2-2026-preregistration-draft.md)).
- **Europe:** no test, and the data are reserved ([Europe reserve](europe-reserve.md)).

## 7. Similar works, and how Chiocca differs

- Only works already cited in the repository and checked on 2026-12-31 are here: the address, the publication data and the abstract, when one was open. The few numbers in the table come from those abstracts; the others the works bring stay in the documents that already cite each one, such as the [references](references.md).

| Work | What it did | How Chiocca differs |
| --- | --- | --- |
| [Beneish (1999)](https://doi.org/10.2469/faj.v55.n5.2296), *Financial Analysts Journal* | Created the M-score. The model points out about half of the companies that manipulated, before the discovery | Uses the same formula, next to other signals, and compares with debt and with a draw |
| [Beneish, Lee and Nichols (2013)](https://doi.org/10.2469/faj.v69.n2.1), *Financial Analysts Journal* | Shows that companies with a high M-score earn lower returns in the stock market | Does not look at the share price and does not recommend an investment: it looks at the correction |
| [Dechow, Ge, Larson and Sloan (2011)](https://doi.org/10.1111/j.1911-3846.2010.01041.x), *Contemporary Accounting Research* | Gathers the cases punished by the SEC and builds a risk score with them | The engines do not learn from the cases: the rules are set beforehand, and the SEC cases are only a description |
| [Bao, Ke, Li, Yu and Zhang (2020)](https://doi.org/10.1111/1475-679X.12292), with the [2022 correction](https://doi.org/10.1111/1475-679X.12454), *Journal of Accounting Research* | A machine learning model with the raw numbers. The results were corrected later | The rules are simple and open. The closest attempt here, a simpler model with the raw numbers, did not pass (row 28) |
| [Walker (2021)](https://econjwatch.org/articles/critique-of-an-article-on-machine-learning-in-the-detection-of-accounting-fraud), *Econ Journal Watch* | Criticizes the previous one: companies of the same cases were in both the training and the test data | In the US, each episode counts once, and the choice and the measurement are in separate years |
| [Gow (2022)](https://doi.org/10.2139/ssrn.4246151), note on SSRN | Discusses the correction: in the top-of-the-list measure, the model is below the simpler one | Always compares with the simplest rule, and says so when it wins |
| [Chakrabarty, Moulton, Pugachev and Wang (2025)](https://doi.org/10.1007/s11142-024-09854-4), *Review of Accounting Studies* | A risk score built with Benford's law | The Benford deviation is only one of v2's signals, without using the cases to tune it |
| [Le et al. (2026)](references.md), working paper | A commercial risk score, built with artificial intelligence, and what comes after it | The calculation is open, anyone can redo it, and the tests that failed are shown |
| [Karpoff, Koester, Lee and Martin (2017)](https://doi.org/10.2308/accr-51766), *The Accounting Review* | Shows that the result of a test can change with the case database used | Says in each test which correction counts, and shows each country's result separately |
| [Dyck, Morse and Zingales (2024)](https://doi.org/10.1007/s11142-022-09738-5), *Review of Accounting Studies* | Estimates that only one third of the cases is discovered in normal times | Treats that as a limit: whoever was never discovered counts as a false alarm |
| [Gow (2025)](https://doi.org/10.1515/ael-2022-0111), *Accounting, Economics, and Law* | Shows how much searching goes on until a result is found, in accounting research | Writes beforehand, counts every attempt and publishes what failed |
| [Bloomfield, Rennekamp and Steenhoven (2018)](https://doi.org/10.1111/1475-679X.12208), *Journal of Accounting Research* | Studies articles accepted on their proposal, before the data | Follows the same idea outside a journal: the text is registered beforehand, with a date |
| [Dechow, Sloan and Sweeney (1995)](https://doi.org/10.2308/tar-9505096112), *The Accounting Review* | Compares models that measure the profit that did not become cash | Uses that profit only as part of other calculations, not as a model |
| [Peasnell, Pope and Young (2000)](https://doi.org/10.1080/00014788.2000.9728949), *Accounting and Business Research* | Puts invented manipulations into the numbers and sees which models notice | Does the same with its own alerts, in Brazil and in the US (rows 33, 34 and 37) |
| [Kothari, Leone and Wasley (2005)](https://doi.org/10.1016/j.jacceco.2004.11.002), *Journal of Accounting and Economics* | Proposes comparing the profit that did not become cash with that of companies with similar performance | Makes a similar comparison with its own signals, as description (row 31) |
| [Martinez (2001)](https://doi.org/10.11606/T.12.2002.tde-14052002-110538), thesis, FEA-USP | Shows signs of earnings management in Brazilian public companies, from 1995 to 1999 | Asks about the correction that comes later, with the version public at the date |
| [Paulo (2007)](https://doi.org/10.11606/T.12.2007.tde-28012008-113439), thesis, FEA-USP | Examines whether the models that measure earnings management work, in theory and in the data, and proposes another | Proposes no new profit model: it tests simple signals against the correction |

- **How Chiocca differs, in one sentence:** simple rules, written beforehand, with the data as they were at the date, compared with debt and with a draw, in the two countries, with everything that failed in plain sight.
- **What cannot be said yet:** that it is the first to do this. The full literature review is missing.

## 8. What is missing before it is a real article

- **A reading that looks forward,** or the decision to publish only the part that looks back, said so in the title.
- **The full literature review.** Only part of the works already cited in the repository is here: those with a similar question or method. One of them, Brazilian, cited in [study 1's pre-registration](../pre-registro.md), was left out because its address did not open.
- **Reading in full the works in the table,** not only the abstract, before quoting a number from them.
- **The tables describing the sample** that journals ask for already exist ([the tables of the sample](article-sample.md)). What is left is to choose which ones go into the text and to put them in the journal's format.
- **The robustness checks that reviewers will ask for.** A new calculation with what happened later only comes in with a new card, and Brazil's years already used are of no use anymore.
- **An outside person redoing the calculations** with the public files ([how to reproduce](how-to-reproduce.md)).
- **The journal and the format:** the language, the length and the revision of the English by a person.
- **The statements:** money, conflicts, data available and the use of artificial intelligence.
- **Going over the name rules** in the final text: no individual, except the authors cited.

## 9. What only Roberto can write

- Why this question matters, and to whom.
- What the result means, and how far it goes.
- Why each decision was made: the cutoff, the cases, the signals, what stopped and what waited.
- What changes, in the reading, with the fact that the naive rule does almost the same.
- Who signs, who is thanked, the conflicts and how the AI agent was used.
- Whether to submit, when (before or after study 2's evaluation) and where.
- Whether the US part can go to the README, the site and the API: today it stays out of them.
