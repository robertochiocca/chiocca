# Draft pre-registration: the two arms of Brazil, from fiscal year 2026 on

> **Draft, not registered: nothing here is frozen or timestamped.** Written by the agent on 2026-12-28, at the request of Roberto, who reads and approves it by 2027-03-31. The seal only opens for the two programs of this text after that approval. No file of financial statements from 2024 on was opened to write it, and nothing was calculated anew. [Português](../pre-registro-dois-bracos-rascunho.md)

What Roberto has already decided, on 2026-12-28:

- both arms enter, from fiscal year 2026 on: version 1 of the index, the frozen one, and the delay in filing;
- there are two readings: after 2030-04-30 and after 2032-04-30;
- the event is the downward correction of the year or of a quarter, and the wider one does not enter;
- "a link appeared" counts as a reading, under that name, and never as "it won".

The rest is the agent's proposal, with the rules the laboratory already uses. The calculation of the chances is in the [two-arms proposal](lab/brazil/own-arms-proposal.md), and what is still to be decided is in section 13.

## 1. The questions

The same two for each arm, separately:

1. Among companies with similar leverage, do those on the list have more downward corrections than the others?
2. Does the list hit more than two simple rules: that of who owes the most and that of who has corrected before?

Being on a list is not an accusation, and correcting a number does not prove an irregularity.

## 2. The companies and the fiscal years

- **Who enters:** the non-financial companies that engine v1 evaluates, under the rule of study 1. They have the DFP, the annual statements, filed by the cutoff and at least one of v1's three signals with a value.
- **The cutoff:** the last day of the fourth month after the end of the fiscal year. For those that close in December, it is the end of April.
- **The fiscal years:** 2026 to 2030, five lists. Those of 2024 and 2025 stay out (Roberto's decision of 2026-12-26).

## 3. The two arms

Each has its own list and its own reading, and is merged neither with the other nor with any other signal.

- **The equal-weights index, version 1:** the [file frozen](../laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json) by BR-EXP-008, with Brazil's constants and no adjustment. Its SHA-256 is `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`. The numbers of the year and those of the year before come from the same DFP. If an account is missing, the ingredient counts zero. Without assets, profit or operating cash flow, the company has no score.
- **The delay in filing:** the days between the end of the fiscal year and the first filing of the DFP. A new version of the same DFP does not change the count.

## 4. Each year's list

- **The size:** the 10% with the highest value among all the evaluated companies of the fiscal year, rounded up. On a tie, the highest leverage and then the lowest CVM code. Without a value, the company never enters.
- **When:** in the first five business days after the end of April. The first one comes out from 2027-05-03 to 2027-05-07, before 2027-05-15. That is when the first ITRs of 2027, the quarterly statements, are due, and they already show corrections.
- **What the program reads:** the DFP and the registration form (FCA) of that fiscal year, the CVM register and the CDI rate. Of the DFP, the version that was public at the cutoff counts, as in studies 1 and 2.
- **What it does not do:** it opens no ITR and compares nothing. The 2026 DFP also shows the corrections of 2025, which study 2 only measures from 2027-05-31 on. The program uses the numbers of the year before only in the index's calculation.
- **What is stored on the same day:** the files read and, without opening them, the ITRs of the fiscal year. The reading needs them as they were at the cutoff, and the CVM only keeps the last version.
- **The custody of the list, as in study 2:** a file in a fixed format, with all the evaluated companies, the value of each arm, the leverage and who is on each list. Its SHA-256 and that of the files read go to the repository, with an OpenTimestamps stamp. The file goes only to Roberto, and the copy leaves the environment in the same session.
- **What comes out in public:** the SHA-256 and only counts: how many evaluated, how many on each list and how many without an index score.

## 5. The event

The downward correction of the year or of a quarter, as in BR-EXP-008 and in [new-data.md](new-data.md):

- **Of the year:** the DFP of the following fiscal year shows, for this year, a profit or an equity different from what was public at the cutoff.
- **Of a quarter:** the ITR of the same quarter of the following year shows the same thing, in at least one of the three quarters.
- **The size:** the difference is above R$ 1,000 and above 1% of total assets, and the profit or the equity falls. A correction that only increases does not count, and neither does the scale error, in which the numbers change exactly a thousand times.
- **A new standard does not count:** the correction made only because of a new accounting standard or policy leaves, by the [reasons rule](reasons-rule.md). Whoever has that of the year and that of a quarter only leaves if both are like that. The reasons are read before crossing anything with the lists. If fewer than 80% of the cases can be read, none leaves.
- **Until when:** what was public at the cutoff of the following fiscal year counts. For the 2026 list, that is 2028-04-30.
- **Who cannot be seen:** without the DFP and without any ITR of the following year, the company leaves the count, and its place on the list stays spent.

In the calculations of 2010 to 2022, for the quarters there was only the last version the CVM keeps. Now the copies are stored, and the one that was public at each cutoff counts. That way, whoever corrects a quarter by filing the same ITR again also appears.

## 6. The two readings

- **The first,** after 2030-04-30, with the lists of 2026 to 2028.
- **The second,** after 2032-04-30, with those of 2026 to 2030.

In each one, each arm gets one of these names:

- **"A link appeared":** among companies with similar leverage, those on the list have more corrections than the others, and the difference is at least 2.16 times the calculation's error.
- **"It won":** that, and the list hits more than the naive rule and more than the restatement history. In both comparisons, the 1.5 percentile of the difference is above zero.
- **"No link appeared":** in any other case.

What each name does:

- "A link appeared" is published under that name, never as a victory, and changes nothing in the product.
- Only "it won" makes the agent propose a new signal, which would still have to go through the [signal policy](signal-policy.md).
- What the first reading gives stands, and the second does not undo it. The second can still give a better name.
- No reading changes v1, v2 or study 2.

## 7. The calculations

- **The difference:** the companies of each fiscal year are divided into ten groups by leverage. Putting the fiscal years together, each group gives the correction rate of those on the list minus that of the others. Then comes the average of the ten, by the number of companies. Whoever has no leverage stays out of this calculation.
- **The calculation's error:** the standard deviation of that difference in 10,000 draws of the companies, with replacement, each one with all its fiscal years (bootstrap by company). The groups are redone in each draw. The seed is 20300430.
- **The naive rule:** the 10% with the highest leverage, (total assets − equity) ÷ total assets.
- **The restatement history:** first whoever had already corrected an earlier fiscal year or quarter, upward or downward, by what was visible at the cutoff. Then the highest leverage. This list is only built at the reading, with the copies of the time. Building it in May 2027 would show the corrections of 2025 before their time.
- **The comparison:** for each list, how many companies had the correction ÷ how many can be seen. The difference between the arm and each rule is redone in the same draws.
- **Where 2.16 comes from:** with two arms and a single reading, the cut is 1.96. With two readings, 2.16 keeps the same error, with three fifths of the lists in the first (the calculation of Pocock, 1977). The percentile goes from 2.5 down to 1.5 for the same reason. That way, the chance of saying there is a link when there is none stays at up to about 5%, adding up the two arms and the two readings.
- **The functions** are those of BR-EXP-003 and BR-EXP-006, with no line changed.

## 8. The chance of each reading

The chances are those of the proposal's simulation. It assumes 4.72% of corrections and the same strength seen in the quarters of 2018 to 2022: 2.4 times the others' chance on the delay's list and 1.8 times on the index's.

| Reading | After | Expected corrections | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| The first, with 3 lists | 2030-04-30 | 80 | 64% | 3% to 7% | 21% to 25% | 0% to 1% |
| Either of the two, with 5 lists | 2032-04-30 | 122 | 88% to 89% | 7% to 18% | 42% to 45% | 0% to 3% |

- **If there is no link,** each arm would say there is one 0% to 1% of the time.
- **"It won" is rare even for a good arm.** Not winning does not prove that it does not work.
- **If by 2032 no link appears for the delay,** the most likely explanation is that it is weaker than 2018 to 2022 made it seem.

## 9. What was already known on 2026-12-28

- **In Brazil, from 2018 to 2022:** in [BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md), the delay hit 13 of the 71 corrections of quarters in 195 alerts, and the index, 11 in 214. A draw would hit 6.0 and 6.6. Neither passed, and both came to this test after that. So those fiscal years do not count as proof.
- **In the US, from 2018 to 2024:** in [US-EXP-011](lab/reports/US-EXP-011-v1.md), the index hit 68 of the 309 positives, leverage hit 56, and the reading was "does not add".
- **From 2024 on, in Brazil:** the agent stores the CVM copies without opening them. Only the scripts of study 2's lists opened the DFPs of 2024 and of 2025.

## 10. Problems that can be foreseen

- **The income statement changes format.** [CVM Resolution 237](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf) made CPC 51 (IFRS 18) mandatory in fiscal years that begin on or after 2027-01-01. The index's accounts of interest and of finance income may change place. The 2026 list still comes out in the old format; the other four and the two readings, in the new one. On 2026-12-28, the agent did not find the new form published. The rule:
  - before the year's list is written, a format amendment, approved by Roberto, says which new account corresponds to each old one;
  - it is made with the CVM's chart of accounts, without opening any company's values;
  - the formula does not change, and an account with no counterpart is missing.
- **A new standard changes the numbers of 2028.** [IFRS 20](https://www.ifrs.org/content/dam/ifrs/project/rate-regulated-activities/standard/iasb-ifrs20-projectsummary.pdf), on regulatory assets and liabilities, applies from 2029 on and asks for the year before to be redone. If Brazil adopts it on the same date, electricity companies, for example, may change the numbers of 2028 without having made a mistake. That is what the reasons rule takes out of the count.
- **Some companies may stop filing the ITR.** Under [CVM Resolution 232](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol232.pdf), [in force since 2026-03-16](https://www.gov.br/cvm/pt-br/assuntos/noticias/2025/cvm-edita-norma-que-promove-ajustes-pontuais-no-regime-facil-e-adia-sua-entrada-em-vigor), those with revenue below R$ 500 million may replace the ITRs with a half-year report. For them, only the correction of the year can be seen. The reading says how many they are.
- **The correction may already be public when the list is written,** for those that file the ITR early or close the fiscal year in another month. The program does not open the ITR, and the formula is already frozen. The reading says how many they are and shows the same calculation without them, only as a description.
- **The CVM postpones everyone's deadlines,** as in 2020. The cutoff and the calculation do not change, and whoever files after the cutoff stays out.
- **The list is late.** It is written as soon as possible, with the files stored on time and the same program, and the delay is stated whenever it appears. If the files were not stored on time, that fiscal year leaves both arms.

## 11. The seal

Today, only the scripts of study 2 open the statements from 2024 on. After the approval, the seal also opens for two programs, and only for them:

- **The list's,** once a year: the DFP and the FCA of that fiscal year.
- **The reading's,** only after 2030-04-30 and after 2032-04-30: the DFPs and the ITRs from 2026 on, and those of 2024 and 2025 only to build the restatement history. No arm is measured against the corrections of 2024 and of 2025.

Both are written and tested only with invented data, and frozen together with this text, with SHA-256 and a timestamp. At the reading, the list's program runs again with the stored files. If the SHA-256 is not the registered one, nothing is crossed.

In 2028, 2029 and 2031, nothing is counted or described.

## 12. Amendments, publication and calendar

- After the timestamp, this text only changes by a dated amendment approved by Roberto, before the data it affects are opened.
- Whatever comes out different from what is written is a deviation, and the reading's report says which.
- The result is published however it comes out, in PT and EN, only with aggregates. A count from 1 to 4 appears as "fewer than 5", and no company is named.

| When | What |
| --- | --- |
| by 2027-03-31 | Roberto reads and approves; this text and the two programs are frozen and timestamped |
| from 2027-05-03 to 2027-05-07 | the 2026 list |
| in May of 2028, 2029, 2030 and 2031 | the lists of 2027 to 2030 |
| after 2030-04-30 | the first reading |
| after 2032-04-30 | the second reading |

## 13. What Roberto still decides, by 2027-03-31

1. **The text:** whether it is approved, with or without changes.
2. **The reasons for the corrections:** taking out those of a new standard requires reading the notes to the statements of about 100 cases at the first reading and 150 by the second, if the proportion of 2010 to 2016 repeats. On 2026-12-26, Roberto decided to download no more notes. I recommend an exception only for those cases, only at the two readings. From 2010 to 2016, 32 of the 171 corrections were only a new standard, and counting them all weakens the test.
3. **The years in between:** the proposal said they would come out only as a description. I recommend counting nothing in 2028, 2029 and 2031, as section 11 says. Each look along the way is one more chance of finding a link by luck.
4. **The two programs:** they do not exist yet. I recommend writing them after this text is read, by 2027-02-28, to freeze everything together.
5. **The format amendment** of section 10, for the new form of 2027.
6. **The seal's sentence in CLAUDE.md.** I propose this one: "After the registration of the two arms of Brazil, the seal also opens for its two programs: the list's reads, once a year, the DFP and the FCA of the fiscal year; the reading's reads the DFPs and the ITRs, only after 2030-04-30 and after 2032-04-30."
7. **Engine v2's list:** it has been in the plan for fiscal year 2026 since 2026-11-22, with a pre-registration of its own, which does not exist yet. This text does not cover it. If it still stands, its pre-registration has to come out before 2027-05-03.

## 14. Registration

Blank until the approval: the date, the commit, the SHA-256 of this text and of the two programs, and the timestamp.
