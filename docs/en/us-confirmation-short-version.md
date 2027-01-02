# What changed in the short version of the US confirmation

> Roberto asked, on 2027-01-01, for a version of the [draft of the confirmation](us-confirmation-preregistration-draft.md) close to half its size, with the list of what was moved and what was cut. **No rule, number, date, cutoff or decision changed.** The long version remains in [Git's history](https://github.com/robertochiocca/chiocca/blob/d9cf38a3230d01e8c266e354820b908d0181c5a9/docs/en/us-confirmation-preregistration-draft.md). The section numbers below are its own, except in the "It is now in" column, which has those of the short version.

A test compares the two versions, in PT and EN. Each number, date and code name of the long version must be in the short text, in the [checklist](us-confirmation-freeze-checklist.md) or in this list. And the short text cannot carry any that the long one did not have, except the dates of Roberto's two requests and the new links.

The test checks numbers and names, and not sentences. For that reason, whoever reviews should read the tables below with the long version at hand.

## 1. What is new

- **The first section,** "What Roberto approves by signing". It only repeats, in ten lines, rules of the other sections.
- **Two short names in section 1.3:** "simple RD" and "with an interval", so as not to repeat the same sentence in each description.
- **The rest** is the old text in shorter sentences or in a table.
- **Two sentences came back on 2027-01-02, at Roberto's request:** in explanation (i) of section 1.1, the remainder that may not even be in the simulation; and, in 1.3, US-EXP-009, which already measured the secondary questions within ROA and growth deciles. Their rows in section 4 say only what stayed out.

## 2. What was moved

The checklist is neither registered nor frozen. No rule of the calculation went there: only what describes the code and what is done before the registration.

| What | From | It is now in | Reason |
| --- | --- | --- | --- |
| Who decided what and when: the notice at the start, each "(Roberto's decision of …)", section 10 and the 2027-02-26 row of the calendar | every section | annex B | it is the history, which Roberto asked to have at the end |
| The corrected sentence on the error of the secondary questions, with the original | 1.2 | annex B | it is history; the rule that holds is in the table of 1.2 |
| The table of the files cited, with the commit and the SHA-256 | 4 | annex A | it is for checking, and not for reading |
| Which are the three files cited by the current commit | 4 | annex A | same |
| The difference of those three files and the test that compares them | annex A | checklist, section 6 | detail of the code |
| What each of the ten files of the laboratory that enter and of the eight that stay out does, their test, how the reserve stays protected and what this costs | 4.1 | checklist, section 6; the names of the ten are also in annex A | detail of the code |
| The rehearsal: the fiscal years of each analysis, the dates, the planned company-years, the comparison, the outputs and the coverage reference | 9.3 | checklist, section 7 | it is done before the registration and is not evidence |
| The jackknife is not in the stored rehearsal | 1.3 | checklist, section 7 | same |
| The list of the hand-built cases of CI | 9.3 | checklist, section 7 | detail of the code |
| The table of the cutoffs and of the windows | 2 | section 8, together with the calendar | there were two tables with the same dates |
| The deviations record created empty at the freeze | 6 | it was already in the checklist, sections 1 and 4 | it was in both |
| The reasons for the three versioned files, the registry module, the freeze test, the fake client and the exception of the package barrier | 9.2 | they were already in the checklist, sections 1 to 3; the text keeps what each file is for | they were in both |
| The references | 11 | section 10 | the old section 10 became annex B |

## 3. What was repeated and is now said once

| What | It is now in |
| --- | --- |
| The functions are called without changing any line | section 4 |
| Description only: it decides nothing and does not change the boundaries | start of section 1.3 |
| The rehearsal of the commit to be frozen covers the changes | section 9.3 |
| The scale correction divides the interim's z and the final's | section 1.1 |
| The 10,000 resamples | section 1.1 |
| The secondary questions have no factor | section 1.2 |
| The mask from 1 to 4 | section 0 |
| No limitation is tested or changes the questions | start of section 7 |
| No tag comes in the place of another | sections 4 and 5 |
| The jackknife shows whether a single fiscal year carries the result (it was also a second reason for having no year-by-year table) | section 1.3 |
| If the main question has already stopped, at the final it is only described | section 1.1 |
| The secondary questions are tested only at the final, and the annual readings only describe | sections 1.2 and 1.3 |

## 4. What was cut

| What | From | Reason |
| --- | --- | --- |
| The letters (a) to (g) of the titles | titles | they were confused with items (a) to (j) of the limitations |
| The "Basis" paragraph, with the addresses of sections 4, 6, 8 and 10 of the laboratory and of the folder `docs/laboratorio/resultados/` | start | the documents and the study's commit are in section 0 |
| The examples of what is already public: the fiscal-year 2025 10-Ks already filed and the 8-Ks after 2026-04-30 | 0 | the rule does not depend on them |
| "The mask protects small cells" | 0 | it is what the mask rule does |
| How the simulation draws: the companies with replacement and, then, the outcome within each fiscal year and decile, keeping the number of positives of each fiscal year | 1.1 | it is the detail of explanation (i); its conclusion is in the text |
| The scale correction is used "for the same reason as the paper's" | 1.1 | the reason stays: not to produce a false positive |
| "The effect from 2025 on may differ" | 1.1 | the text already says "with no predictive value" |
| The reason for the jackknife: the scale correction may not measure the dependence between companies | 1.3 | it is in explanation (i) of section 1.1 |
| One part of the reason for the secondary questions within ROA and growth deciles: if one of them passes in 2031, the first question of whoever reads it will be whether the link is only performance | 1.3 | the short version stays: "to see whether the link is only performance"; the rest of the reason is in the text |
| The note that the change in the sample may be in neither exclusion (4) nor (5), because one of the versions may be evaluated only by Benford | 1.3 | it explains the count, and does not change what is counted |
| "The two variables the abnormal-accruals literature controls for" | 1.3 | the two citations stay |
| "This description replaces the assumption with a measure" | 1.3 | item (b) of section 7 points to the measure |
| The internal names `alerta_mscore`, `alerta_dpo`, `alerta_juro` and `calculo.teste_c1` | 1.3 | they are in the code |
| The general formula of the dates: the cutoffs of fiscal year t run from t-05-31 to (t+1)-04-30, the last window closes on (t+2)-04-30, and the quarters go up to the second of the year after the last fiscal year | 2 | the table in section 8 has each date |
| The addresses of sections 3.2 and 3.3 and of rule (iii) of the study | 2 and 7 | section 0 points to sections 3 to 5 of the study |
| The comparison with Pocock's boundary | 3 | it is in section 10 of the laboratory; the text says that it is not used |
| "Coverage well above plan" | 3 | it explained the 0.95, which stays |
| The comparison of the format check with the study's, and the word "metadata" | 5, items 3 and 4 | the text says what is read |
| The reason for testing with the fraction below 0.30: the boundary is high and spends little alpha | 5, item 6 | the rule stays |
| Where the 0.0565 limit came from: the rehearsal's synthetic test | 5, item 6 | it is history; the limit and the rule stay |
| How the count of item (a) is made: by the source of total liabilities that the map returns | 7 | detail of the code; the count stays |
| The deviation of item (d) does not touch the episode of the 8-K with item 4.02 | 7 | the text says where the deviation was |
| In item (e): the 8-K is "a public document", and the restatements without an 8-K are left out | 7 | the last one is in section 5 of the study, which section 0 points to |
| "A company-year without the outcome is not a company-year without a problem" | 7, item (f) | the item's title already says so |
| Where the TATA formula comes from: Beneish, Lee and Nichols (2013), by section 4.1 of the study 1 pre-registration | 7, item (h) | the formula, the file and the function stay |
| "The same mechanism the article describes for accruals" | 7, item (h) | it still says that the reading is ours |
| The reading of "with account numbers" as some account, and not all | 7, item (i) | it is in the [findings register](audit/findings-register.md), EUA-19; the text carries the rule in its own words |
| The day of the week of 2027-02-26, the deadline to choose the secondary questions | 8 | the choice was made earlier, on 2026-12-07 (annex B) |
| The list of the reused functions: `estudo.le_trimestre`, `estudo.versoes`, `estudo.empresa_anos`, `estudo.episodios` and `estudo.desfecho`, and the modules `us_exp_005`, `poder_r2a`, `poder_alerta`, `us_exp_006_v2`, `us_exp_008`, `poder_sequencial`, `procedencia` and `reserva` | 9.1 | the code already exists, and the files are in annex A |
| The constant `fsds.TRIMESTRES` and the check of the new reading on the `submissions.zip` of the single calculation, outside CI | 9.2 | detail of the code; the test stays |
| The comparison of Le et al. (2026) with this confirmation, which is written before opening the data | 11 | what matters stays: their fiscal years had already happened |
