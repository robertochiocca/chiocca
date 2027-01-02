# Roadmap: the plan until the end of 2027

The plan is Roberto's, of 2026-12-25, and took the place of what was outdated here. The ideas without a date are in the second part, with no commitment. None of this goes into the product without passing the [signal policy](signal-policy.md), and nothing changes study 1.

## The direction

Chiocca exists to find accounting fraud. From here on: relentless in the search, hard on the proof.

- Every working session must have at least one item that improves the search or the proof.
- The priority since 2026-12-25, by Roberto's decision: v1 showed no link with the falls, and v3 and the new data become the priority.
- The lab cards come in packages: Roberto approves several at once, and they run in a queue, one at a time.
- A new rule only because of an error that has already happened. A new document only if it serves an experiment or an autopsy, or replaces an old one.
- What does not change: no test is loosened to pass, no result is hidden, and no company that only has an alert is called fraudulent. Study 1, v1, v2, the registrations, the stamps and the seal stay as they are.

## The problems and the solutions

| | The problem | The solution | On 2026-12-25 |
| --- | --- | --- | --- |
| 1 | v1 does not separate from chance: 7 of 13 cases, against 7.37 expected. | Test it now on the restatements of 2010 to 2022 and build v3. | Tested: no link between the alert and the falls showed up ([BR-EXP-002](lab/brazil/reports/BR-EXP-002-v1.md)). By the reading written beforehand, v3 needs other signals. |
| 2 | Half of the company-years are in alert, and 59.8% of those alerts come from the implied interest alone. | A fixed budget per year and signals measured in money over assets. | Tested in [BR-EXP-003](lab/brazil/reports/BR-EXP-003-v2.md): the best of three candidates beat neither the naive rule nor the restatement history. The new data gave no candidate for v3 either ([BR-EXP-007](lab/brazil/reports/BR-EXP-007-v2.md) and [BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md), on 2026-12-26). |
| 3 | The 2027 test is weaker than written: the 4.7% rate was counted over all companies and with the last version. | Redo the rate and the power and register them by amendment. | Redone and registered in [amendment 7](study-2-preregistration.md), approved by Roberto on 2026-12-25. The script of its three descriptive readings is registered and only runs after the test. |
| 4 | The outcome is dirty: some restatements are only a scale error, with equity changing exactly a thousand times. | Separate scale errors, falls and increases, and warn in the product. | Done. By Roberto's decision, the scale-error calculation stays exact, with no tolerance. |
| 5 | The site said "CVM conviction" without the final decision checked. | "CVM proceeding" now, and a table checked by Roberto later. | The new label is live. The table is blank, for Roberto to fill in. |
| 6 | There were people's names in the history of `dados-brutos`. | Clean the history. | Clean. GitHub support still has to delete the old commits. |
| 7 | Outsiders could not repeat the tests. | Tests pinned to the inventory's commit. | Done. |
| 8 | The proof of the sealed lists depends on a Python environment that was not stored. | Store the environment and rehearse with study 1. | Stored in the private repository and rehearsed: 3,884 of 3,884 study 1 numbers equal, from these copies alone ([inventory](audit/raw-data-inventory.md)). |
| 9 | There is too much process and nobody outside using it. | Fewer documents, autopsies of public cases and outside readers. | Roberto approved the first autopsy, of Americanas, for a preview and then for the official site, on 2026-12-25. The "How it works" page, for anyone who has never read a balance sheet, was approved by Roberto on 2026-12-26 and became a page of the site. |

The yardstick to beat is the naive rule: 26.8 alarms per hit, against 108.3 for v1.

## The phases

- **Phase 0, until 2027-01-05:** fix what is public. It delivers: the corrected site, the clean history, the README and PR 27.
- **Phase 1, until 2027-01-20:** measure what we already have. It delivers: BR-EXP-002, the corrected power, the naive rule next to chance and amendment 7, registered on 2026-12-25.
- **Phase 2, until 2027-02-28:** hunt for signals. It delivers: BR-EXP-003, 004 and 005. [003](lab/brazil/reports/BR-EXP-003-v2.md) ran on 2026-12-25, and no candidate passed; after it, the annual restatement of 2018 to 2022 is spent, and no other signal is measured against it. [004](lab/brazil/reports/BR-EXP-004-v1.md) ran on 2026-12-25, and 005 was shelved on the same day: it explains v1's alarms, and v3 does not start from it. The [new data](new-data.md) were counted on the same day, and Roberto approved three cards made with them: 007, 008 and 006. They ran in that order, one at a time, each after it was sent. [007](lab/brazil/reports/BR-EXP-007-v2.md) ran on 2026-12-26: the best of three candidates beat neither the naive rule nor the history of problems, and the problem in the filing of 2018 to 2022 is spent. [008](lab/brazil/reports/BR-EXP-008-v1.md) ran on the same day: the learned-weights index passed the gate in the version with equal weights, which in 2010 to 2016 hit more than the draw and than the naive rule. That was not a test: it went to the single measurement of 006. [006](lab/brazil/reports/BR-EXP-006-v2.md) ran last, also on 2026-12-26: neither the company's conduct nor the index passed, and the quarter restated downward of 2018 to 2022 is spent. [009](lab/brazil/reports/BR-EXP-009-v1.md) ran on 2026-12-27: of three changes to the equal-weights index, the best one did not pass the gate, and the index stays at version 1. On 2026-12-28, Roberto decided that no other change to the index's formula is tested in the fiscal years already used, of Brazil and of the US.
- **Phase 3, one per month from January 2027:** autopsies of public cases, starting with Americanas. It is text with what the product already shows, not the forensic metamorphosis.
- **Phase 4:** the US confirmation (the [result of the first study](us-results.md) is of 2026-11-29). Roberto reads until 2027-03-15; freeze and stamp until 2027-03-31.
- **Phase 5, from March to 2027-05-15:** it was the one for engine v3 and the study 3 pre-registration, and it is left without them: no candidate of cards 003, 006 and 007 passed. By Roberto's decision of 2026-12-25, in that case v3 is not written, and no other outcome is sought in 2010 to 2022. What remains is the sealed list of fiscal year 2026 (phase 7) and the new fiscal years. On 2026-12-28, Roberto decided to test two arms in them: version 1 of the index and the delay in filing. The [draft pre-registration](two-arms-preregistration-draft.md) awaits Roberto's reading until 2027-02-28 and the approval together with the two programs, already written and tested only with invented data; the freeze is until 2027-03-31.
- **Phase 6, from 2027-05-31:** the secondary evaluation of study 2, published however it comes out, with the exit rule applied. Engine v2's own test depends on it too (phase 7).
- **Phase 7, from May to December 2027:** the sealed list of fiscal year 2026, written from 2027-05-03 to 2027-05-07, before the first ITRs of 2027, which already show corrections; and, from June to December, the check of gate A of the metamorphosis. Each of the two arms has its own list; engine v2's is left for later: on 2026-12-29, Roberto decided to wait for study 2's evaluation, and nothing of v2 is registered or measured before it. If it shows an association, the [draft](engine-v2-2026-preregistration-draft.md) comes back, with the lists from fiscal year 2027 on. If it does not, v2's own test stops there. (The plan put the list from June on. Roberto asked for the date to be fixed on 2026-12-26.)
- **From 2028 on:** one sealed list per year. The readings of the two arms are only two: after 2030-04-30 and after 2032-04-30 (Roberto's decision of 2026-12-28).
- **Europe, no date:** the [survey of the data](europe-reserve.md) waits for the source's site to come back: the agent tries once at the start of each session (Roberto's decision of 2026-12-28). On 2027-01-01, the site did not open outside the agent's network either, and the rule stands (Roberto's decision of 2027-01-02). The target is to measure, only once, the frozen version 1. When the site opens, the agent reads the terms of use, counts the reports from the ready-made index files, and not through the API, as the site's owners asked on 2026-10-22, reads the sample and [simulates the chances](../../chiocca/laboratorio/europa/chances.py), without reading any correction. The card only comes after Roberto sees whether the data are good enough. Plan B is ESAP, the official portal of the European Union, operated by ESMA, which [should open to the public by July 2027](https://www.esma.europa.eu/esmas-activities/data/european-single-access-point-esap). Nothing is downloaded from it, and it is not yet known whether it will have the old fiscal years: ESMA's page does not say.
- **When the data from Europe are good enough:** if the terms of use allow it and there is at least 80% of the sample with a score, four of the six ingredients with the accounts in half of those with a score, and an 80% chance of a link appearing, with 4% corrections and the index hitting 2 times the draw. The agent wrote this bar before any data, and Roberto accepted it on 2026-12-28.
- **The article, no date:** the [outline](article-outline.md) gathers in one table every test made so far, including the ones that failed. They are only topics: the final text is Roberto's, and so is the decision to submit it (Roberto's request of 2026-12-29).
- **No date:** the presentation to professors waits until Roberto is in college. The test with three people, planned for January 2027, left the plan (Roberto's decisions of 2026-12-25).

## Ideas without a date

On 2026-12-26, Roberto decided to download no more notes to the statements: the ideas below that need more of them are parked.

For the engine, always with a pre-registration:

- Implied interest rate: separate exchange differences and lease interest from finance costs, using the notes to the financial statements, before comparing with the CDI rate.
- Discretionary accruals by sector and year, with the modified Jones model and the margin model, with at least 10 companies per sector-year (Peasnell, Pope and Young 2000, pp. 11 and 15). Paulo's (2007, p. 168) Quadro 03 serves as a checklist.
- Dechow and Dichev (2002) only with a lag, because the model uses cash flows of t+1.
- The Dechow and others (2011) F-score.
- Earnings just above zero or the previous year's earnings (Martinez 2001, pp. 72-80).
- The auditor's report as a signal: only on new fiscal years (BR-21 of the [findings register](audit/findings-register.md)).
- Sector-specific or Brazil-recalibrated cut-offs.
- A 24-month gap between the calibration period and the test period.
- A rule for cases spanning several years, with an automatic test for a missing year of data and for a changed case identifier: this was the error Walker pointed out in 2021 in Bao et al. (2020) and that the 2022 erratum acknowledged.
- Quarterly data (ITR), for cases like IRB.
- Stock-return test, with Calahonda's `data.py`, `metrics.py` and `ratios.py`.
- Supervised learning only as exploration: 13 detectable cases are not enough to train and validate a model, and no project text claims that machine learning beats the logit. Any model (Isolation Forest, XGBoost) only with a reliable labeled base, out-of-sample validation and comparison against engine v1 and the naive rule.

Already moved from here into a pre-registration: v1 unchanged on the sealed fiscal years, the ranking metrics, lift, the paired bootstrap and the alert's lead time (in [study 2's](study-2-preregistration.md)) and DEPI from the DVA (in [engine v2's](engine-v2-preregistration.md)).

For the product, only as context, with no alert:

- Validate Altman Z'' and Piotroski F in Brazil before any use as an alert.
- Accruals ÷ average assets, with a percentile (Sloan 1996, p. 6).
- SMTH1 = −σ(earnings ÷ TA) ÷ σ(CFO ÷ TA) over 5 years, requiring 5 DFPs public on the reference date (Gonçalves et al. 2024, pp. 10-11).
- Comparison of versions of the notes to the financial statements across fiscal years; earlier versions of the Reference Form (only on ENET); text recognition in PDFs without a text layer; ITR explanatory notes.
- Monte Carlo and stress scenarios only as a robustness test of the indicators, never as a detector.
- An LLM in the reader: out, by Roberto's decision. The reader is extractive only. If it comes back, every citation goes through the same literal check.
- Docker and deployment with observability.
- The API tests use `TestClient` with httpx, and Starlette warns that this combination is deprecated. Review it when Starlette changes.

## Do not

- Do not copy the JarFraud/FraudDetection CSV into the repository: it is derived from Compustat.
- Do not use the Z' zones for Z'' or the 1979 coefficients as a yardstick.
