# Draft pre-registration: the two arms of Brazil, from fiscal year 2026 on

> **Draft, not registered: nothing here is frozen or timestamped.** No file of financial statements from 2024 on was opened to write it, and no correction was measured again. This is the short version: [what was moved and what was cut](two-arms-short-version.md) is in a separate list. [Português](../pre-registro-dois-bracos-rascunho.md)

## What Roberto approves by signing

1. **Two questions per arm:** do the companies on the list correct a number downward more often than the others with similar debt? And does the list hit more than two simple rules?
2. **The two arms:** version 1 of the index, the frozen one, and the delay in filing.
3. **Five lists,** of fiscal years 2026 to 2030, with the 10% of highest value. Roberto keeps the file of each one without opening it until the second reading.
4. **The event** is the downward correction of the year or of a quarter. One that is only a new standard does not count.
5. **The dates:** the first list, from 2027-05-03 to 2027-05-07; the readings, after 2030-04-30 and after 2032-04-30.
6. **The yardstick:** up to about a 5% chance of saying there is a link when there is none. "A link appeared" counts as a reading, under that name, and never as "it won".
7. **The seal** opens for the two programs, and only for them.
8. **The result** comes out as it is, only with aggregates.
9. **What locks at the registration:** this text, the two programs and the files they use. If one changes before the second reading, the programs refuse to run.
10. **What can no longer change:** after the timestamp, the text only changes by an amendment approved by Roberto, before the data it affects are opened. These no longer change: the index's formula, a list already written and the name the first reading gives, except for a better one at the second.

## 1. The questions

The same two for each arm, separately:

1. Among companies with similar leverage, do those on the list have more downward corrections than the others?
2. Does the list hit more than two simple rules: that of who owes the most and that of who has corrected before?

Being on a list is not an accusation, and correcting a number does not prove an irregularity.

## 2. The companies and the fiscal years

- **Who enters:** the non-financial companies that engine v1 evaluates, under the rule of study 1. They have the DFP (the annual statements) filed by the cutoff and at least one of v1's three signals with a value.
- **The cutoff:** the last day of the fourth month after the end of the fiscal year. For those that close in December, it is the end of April.
- **The fiscal years:** 2026 to 2030. Those of 2024 and 2025 stay out.

## 3. The two arms

Each has its own list and its own reading, and is merged neither with the other nor with any other signal.

- **The equal-weights index, version 1:** the [file frozen](../laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json) by BR-EXP-008, with Brazil's constants and no adjustment (SHA-256 `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`). The numbers of the year and those of the year before come from the same DFP. If an account is missing, the ingredient counts zero. Without assets, profit or operating cash flow, the company has no score.
- **The delay in filing:** the days between the end of the fiscal year and the first filing of the DFP. A new version of the same DFP does not change the count.

## 4. Each year's list

- **The size:** the 10% with the highest value among all the evaluated companies of the fiscal year, rounded up. On a tie, the highest leverage and then the lowest CVM code. Without a value, the company never enters.
- **When:** in the first five business days after the end of April, with a copy of the DFP that the CVM rebuilt after the cutoff. The first one comes out from 2027-05-03 to 2027-05-07. The first ITRs (the quarterly statements) of 2027, which already show corrections, are due later, on 2027-05-15.
- **What the program reads:** the DFP, in the version that was public at the cutoff, the registration form (FCA), the CVM register and the CDI rate. It opens no ITR and compares nothing. The numbers of the year before only enter the index's calculation: the 2026 DFP also shows the corrections of 2025, which study 2 only measures from 2027-05-31 on.
- **The list's file,** in a fixed format, has all the evaluated companies, the value of each arm, the leverage and who is on each list. It leaves the environment in the same session. Only Roberto keeps it, without opening it until the second reading. At that reading, it may be opened and compared with the list made again.
- **What comes out in public,** in the repository: its SHA-256 and that of the files read, with an OpenTimestamps stamp, and only counts: how many evaluated, how many on each list, how many without an index score and how many without the cutoff's version.

**The cutoff-day storage.** The CVM only keeps the last version of each document, and whoever files again between the cutoff and the day of the list erases the one that counts. So, on April 30, from 2027 to 2032, the DFP and the ITR of the fiscal year that ended are stored with date and SHA-256, without opening them. A [scheduled task](how-to-reproduce.md) does this and repeats it on May 7, after the CVM rebuilds the files.

- **If no copy has the cutoff's version of a DFP,** it is looked for by the document number on ENET, the CVM's filing system. If it does not come, the company leaves that fiscal year in both arms, before the list is made, and only the count is published. No other version takes its place.
- **If the missing one only serves the reading:** without that of an ITR, that quarter is not compared. Without that of the following DFP, not even on ENET, the correction of the year cannot be seen. The rest still counts.
- **What no copy covers:** whoever files after the last Sunday before the cutoff and again between the cutoff and the following Sunday. And whoever closes the fiscal year in another month depends on the copies of every two weeks. In both cases, what is left is ENET.

## 5. The event

The downward correction of the year or of a quarter, as in BR-EXP-008 and in [new-data.md](new-data.md):

- **Of the year:** the DFP of the following fiscal year shows, for this year, a profit or an equity different from what was public at the cutoff.
- **Of a quarter:** the ITR of the same quarter of the following year shows the same thing, in at least one of the three quarters.
- **The size:** the difference is above R$ 1,000 and above 1% of total assets, and the profit or the equity falls. A correction that only increases does not count, and neither does the scale error, in which the numbers change exactly a thousand times.
- **A new standard does not count:** the correction made only because of a new accounting standard or policy leaves, by the [reasons rule](reasons-rule.md). Whoever has that of the year and that of a quarter only leaves if both are like that.
- **The reasons:** the agent reads them in the notes to the statements, only at the two readings and only for this. They are registered in public, by their SHA-256, before crossing anything with the lists. If fewer than 80% of the cases can be read, among the corrections of the year or among those of a quarter, none leaves. What the first reading classified does not change in the second.
- **Until when:** what was public at the cutoff of the following fiscal year counts. For the 2026 list, that is 2028-04-30.
- **Who cannot be seen:** without the DFP and without any ITR of the following year, the company leaves the count, and its place on the list stays spent.

## 6. The two readings

- **The first,** after 2030-04-30, with the lists of 2026 to 2028.
- **The second,** after 2032-04-30, with those of 2026 to 2030.

Each one has three steps, in this order: find the corrections, without looking at who is on each list; read the notes and register the reasons; and cross with the lists, only once. In 2028, 2029 and 2031, nothing is counted or described.

At each reading, each arm gets one of these names:

- **"A link appeared":** among companies with similar leverage, those on the list have more corrections than the others, and the difference is at least 2.16 times the calculation's error. It comes out under that name, never as a victory, and changes nothing in the product.
- **"It won":** that, and the list hits more than the naive rule and more than the restatement history. In both comparisons, the 1.5 percentile of the difference is above zero. Only this name makes the agent propose a new signal, which would still have to go through the [signal policy](signal-policy.md).
- **"No link appeared":** in any other case.

The second reading does not undo the name of the first, but it can give a better one. Neither changes v1, v2 or study 2.

## 7. The calculations

- **The difference:** in each fiscal year, the companies are divided into ten groups by leverage. With the fiscal years together, each group gives the correction rate of those on the list minus that of the others. The difference is the average of the ten, by the number of companies. Whoever has no leverage stays out.
- **The calculation's error:** the standard deviation of that difference in 10,000 draws of the companies, with replacement, each one with all its fiscal years (bootstrap by company). The groups are redone in each draw. The seed is 20300430.
- **The naive rule:** the 10% with the highest leverage, (total assets − equity) ÷ total assets.
- **The restatement history:** first, whoever had already corrected an earlier fiscal year or quarter, upward or downward, by what was visible at the cutoff; then, the highest leverage. Any correction since 2010 counts, or since 2011 in the quarters, even from a year in which the company was not evaluated. For the quarters before 2026, there is only the last version. It is only built at the reading, with the copies of the time: in May 2027, it would show the corrections of 2025 before their time.
- **The comparison:** for each list, how many companies had the correction ÷ how many can be seen. The difference between the arm and each rule is redone in the same draws.
- **Where 2.16 comes from:** with two arms and a single reading, the cut is 1.96. With two readings, and three fifths of the lists in the first, 2.16 keeps the same error (Pocock, 1977). The percentile goes from 2.5 down to 1.5 for the same reason. Adding up the two arms and the two readings, the chance of saying there is a link when there is none stays at up to about 5%.
- **The functions** are those of BR-EXP-003 and BR-EXP-006, with no line changed.

**Without the financial sector, only as a description.** At both readings, the same calculation is redone without its companies that are in as non-financial, with new lists of 10% of those that stay. This decides nothing: the companies of the two arms and the names of section 6 stay the same.

- **The sectors:** banks, financial intermediation, leasing, insurers and brokers, real-estate credit, securitization of receivables, factoring, and stock, commodity and futures exchanges, with the holdings of each one. The sector is the one in the FCA in force at the cutoff or, without it, in the CVM register.
- **The mask:** if the difference from the main calculation would let someone find a number from 1 to 4, only whether each condition passed is shown.

## 8. The chance of each reading

The chances are those of the simulation in the [proposal](lab/brazil/own-arms-proposal.md). It assumes 4.72% of corrections and the same strength seen in the quarters of 2018 to 2022: 2.4 times the others' chance on the delay's list and 1.8 times on the index's.

| Reading | After | Expected corrections | Delay: a link appeared | Delay: it won | Index: a link appeared | Index: it won |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| The first, with 3 lists | 2030-04-30 | 80 | 64% | 3% to 7% | 21% to 25% | 0% to 1% |
| Either of the two, with 5 lists | 2032-04-30 | 122 | 88% to 89% | 7% to 18% | 42% to 45% | 0% to 3% |

- **If there is no link,** each arm would say there is one 0% to 1% of the time.
- **"It won" is rare even for a good arm.** Not winning does not prove that it does not work.
- **If by 2032 no link appears for the delay,** the most likely explanation is that it is weaker than 2018 to 2022 made it seem.

## 9. What was already known before the registration

The rules were written on 2026-12-28, already knowing this:

- **In Brazil, from 2018 to 2022** ([BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md)): the delay hit 13 of the 71 corrections of quarters in 195 alerts, and the index, 11 in 214. A draw would hit 6.0 and 6.6. Neither passed, and both came to this test after that. So those fiscal years do not count as proof.
- **In the US, from 2018 to 2024** ([US-EXP-011](lab/reports/US-EXP-011-v1.md)): the index hit 68 of the 309 positives, leverage hit 56, and the reading was "does not add".
- **From 2024 on, in Brazil:** the agent stores the CVM copies without opening them. Only the scripts of study 2's lists opened the DFPs of 2024 and of 2025.
- **A new standard, from 2010 to 2016:** 32 of the 171 corrections were only a new standard. At that proportion, the agent reads about 100 cases at the first reading and 150 by the second.
- **The quarters, from 2010 to 2022:** there was only the last version of each one. Now the one that was public at each cutoff counts, and whoever corrects a quarter by filing the same ITR again also appears.

Then came two calculations, without reading any correction. Nothing changed in the lists or in the reading that decides:

- **The rehearsal:** on 2026-12-29, the list's program ran on fiscal years 2018 to 2022. The lists came out equal to those of BR-EXP-006, company by company: 2,640 company-years and 266 places on each list ([result](../dois_bracos_ensaio.json)). Finding the cutoff's version among the copies, which only exist from 2027 on, was tested only with made-up files.
- **The financial sector:** part of it is in as non-financial, with the ordinary chart of accounts. Most of them are securitization companies. From 2010 to 2023, they are 503 of the 6,710 non-financial company-years assessed, with 52 in 2020 and 22 in 2023. The [count of 2018 to 2022](../dois_bracos_setor_financeiro.json), of 2027-01-01, shows that they weigh more on the lists of the two arms. At the median, their leverage is 71.0%, against 66.1% for the others.

| Where | Of the financial sector | Share |
| --- | ---: | ---: |
| Among those evaluated | 216 of 2,640 | 8.2% |
| On the naive rule's list | 13 of 266 | 4.9% |
| On the index's list | 42 of 266 | 15.8% |
| On the delay's list | 61 of 266 | 22.9% |

## 10. Problems that can be foreseen

- **The income statement changes format.** [CVM Resolution 237](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf) made CPC 51 (IFRS 18) mandatory in fiscal years that begin on or after 2027-01-01, and the index's accounts of interest and of finance income may change place. The 2026 list still comes out in the old format; the other four and the two readings, in the new one. On 2026-12-28, the agent did not find the new form published. Before the year's list is written, a format amendment, approved by Roberto, says which new account corresponds to each old one, by the CVM's chart of accounts and without opening any company's values. The formula does not change, and an account with no counterpart is missing.
- **A new standard changes the numbers of 2028.** [IFRS 20](https://www.ifrs.org/content/dam/ifrs/project/rate-regulated-activities/standard/iasb-ifrs20-projectsummary.pdf), on regulatory assets and liabilities, applies from 2029 on and asks for the year before to be redone. If Brazil adopts it on the same date, electricity companies, for example, may change the numbers of 2028 without having made a mistake. The reasons rule takes this out of the count.
- **Some companies may stop filing the ITR.** Under [CVM Resolution 232](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol232.pdf), [in force since 2026-03-16](https://www.gov.br/cvm/pt-br/assuntos/noticias/2025/cvm-edita-norma-que-promove-ajustes-pontuais-no-regime-facil-e-adia-sua-entrada-em-vigor), those with revenue below R$ 500 million may replace the ITRs with a half-year report. For them, only the correction of the year can be seen. The reading says how many they are.
- **The correction may already be public when the list is written,** for those that file the ITR early or close the fiscal year in another month. The program does not open the ITR, and the formula is already frozen. The reading says how many were in a document filed by the day of the list and shows the same calculation without them, only as a description.
- **The CVM postpones everyone's deadlines,** as in 2020. The cutoff and the calculation do not change, and whoever files after the cutoff stays out.
- **The list is late.** It is written as soon as possible, with the same program and only with the CVM files stored by the fifth business day, and the delay is stated whenever it appears. Without those files, that fiscal year leaves both arms.
- **Part of the financial sector is in as non-financial** (section 9), and owing is part of their business. If they correct less than the others, the arms lose hits. If they correct more, part of what the arms find comes only from this group. Which of the two is not known, because it was not looked at. The strength used in section 8 was measured on lists that already had these companies. The description in section 7 shows how much the result depends on them.

## 11. The seal and what the registry locks

Today, only the scripts of study 2 open the statements from 2024 on. After the approval, the seal also opens for two programs, and only for them:

- **[The list's](../../chiocca/dois_bracos/lista.py),** once a year: the DFP and the FCA of that fiscal year.
- **[The reading's](../../chiocca/dois_bracos/leitura.py),** only after 2030-04-30 and after 2032-04-30: the DFPs and the ITRs from 2026 on, and those of 2024 and 2025 only to build the restatement history. No arm is measured against the corrections of 2024 and of 2025.

Both were tested only with made-up companies. Until the registration, they refuse to open any statements from 2024 on.

**At the reading,** the lists are made again with the stored files, and the first one does not ask for Roberto's file. If the SHA-256 is not the registered one, nothing is crossed. The DFP of each fiscal year with a list is read from the same copies the list used, even if the CVM later changes a filing date. The per-company table it writes to the private repository does not say who is on each list.

**The registry locks,** with SHA-256 and a timestamp, this text, the two programs and the files they use (annex A):

- **Eight of the laboratory,** which do the calculation. In them, nothing changes, not even a comment, from the registration day to the second reading, after 2032-04-30. The recipe of the ingredients, the size of the list, the groups, the draws, the mask and the names of the readings stand still. If one needs a change, it goes into a new file, and the two arms stay with the old one.
- **Another 12 of the project,** which are in no other registry. They also stop until then.
- **The Python version.** With another one, the programs refuse to run.

## 12. Amendments, publication and calendar

- After the timestamp, this text only changes by a dated amendment approved by Roberto, before the data it affects are opened.
- Whatever comes out different from what is written is a deviation, and the reading's report says which.
- The result is published however it comes out, in PT and EN, only with aggregates. A count from 1 to 4 appears as "fewer than 5", and no company is named.

| When | What |
| --- | --- |
| by 2027-02-28 | Roberto reads and approves this text together with the two programs |
| by 2027-03-31 | the text and the two programs are frozen and timestamped |
| on April 7, from 2027 to 2032 | the storage task checks that the two repositories are attached, storing nothing |
| on April 30, from 2027 to 2032 | the storage of the DFP and of the ITR on the day of the cutoff, without opening them |
| on May 7, in the same years | the same storage, after the CVM rebuilds the files |
| from 2027-05-03 to 2027-05-07 | the 2026 list |
| in May of 2028, 2029, 2030 and 2031 | the lists of 2027 to 2030 |
| after 2030-04-30 | the first reading |
| after 2032-04-30 | the second reading |

## 13. What is missing before the registration

- **The approval of the text and of the two programs,** with or without changes.
- **Attaching the two repositories to the task,** on its page. Only Roberto can do that, and without them the task stores nothing.
- **The seal's sentence,** which only enters CLAUDE.md on the day of the registration: "After the registration of the two arms of Brazil, the seal also opens for its two programs: the list's reads, once a year, the DFP and the FCA of the fiscal year; the reading's reads the DFPs and the ITRs, only after 2030-04-30 and after 2032-04-30."

## 14. Registration

Blank until the approval: the date, the commit, the SHA-256 of this text and of the two programs, and the timestamp.

## Annex A. The files the registry locks

**The eight of the laboratory.** The first four run in the list and in the reading; the others, only in the reading.

| File | What it does in the calculation |
| --- | --- |
| [`brasil/indice_de_pesos.py`](../../chiocca/laboratorio/brasil/indice_de_pesos.py) | puts the six ingredients together and gives the index's score |
| [`brasil/medida_unica.py`](../../chiocca/laboratorio/brasil/medida_unica.py) | chooses who enters each list and makes the measurement, only once |
| [`brasil/br_exp_003.py`](../../chiocca/laboratorio/brasil/br_exp_003.py) | three of the six ingredients, the size of the list, the hit rate and the reading's name |
| [`eua/us_exp_006_v2.py`](../../chiocca/laboratorio/eua/us_exp_006_v2.py) | the average assets and the growth of sales and of cost |
| [`brasil/br_exp_002.py`](../../chiocca/laboratorio/brasil/br_exp_002.py) | the difference within the leverage groups, redone in each draw |
| [`brasil/br_exp_001.py`](../../chiocca/laboratorio/brasil/br_exp_001.py) | replaces the counts from 1 to 4 with "fewer than 5" |
| [`eua/us_exp_005.py`](../../chiocca/laboratorio/eua/us_exp_005.py) | checks the ten groups by another path and calculates the difference in each one |
| [`eua/poder_alerta.py`](../../chiocca/laboratorio/eua/poder_alerta.py) | separates the ten groups, draws the companies and calculates the error of the calculation |

They import 17 more files of the laboratory, such as the queue, the cards and the reserve, which do not do the calculation and stay free. The calculation only takes from them the 5 of the mask, which the registry stores and the program checks before opening any file. A test fails if another file of the laboratory enters the calculation.

**The 12 of the project:** `enet_guardado.py`, `formato.py`, `sem_nomes.py` and, in the `v2` folder, `acontecimentos.py`, `contexto.py`, `dados_novos.py`, `dados_novos_notas.py`, `estudo2_numeros.py`, `motivos.py`, `republicacoes.py`, `saldos_do_itr.py` and `tabelas_cvm.py`.

## Annex B. Who decided what, and when

The agent wrote this draft on 2026-12-28, at Roberto's request, with the rules the laboratory already used. What is not below is the agent's proposal. The long version, with each decision next to the rule, is in [Git's history](https://github.com/robertochiocca/chiocca/blob/131521b686151a1851e1022722ed7c7707d70f70/docs/en/two-arms-preregistration-draft.md).

| When | What |
| --- | --- |
| 2026-12-26 | Roberto leaves out fiscal years 2024 and 2025 and decides to download no more notes to the statements |
| 2026-12-28 | Roberto chooses the two arms, from fiscal year 2026 on, the two readings and the event, without the wider one. "A link appeared" counts as a reading, never as "it won" |
| 2026-12-28, at night | Roberto gives the seven answers below and asks for the DFP and the ITR to be stored on the day of the cutoff and for each list's file to stay closed |
| 2026-12-29 | Roberto accepts the rehearsal, asks for the scheduled task and approves the laboratory's exception, only for the files that do the calculation |
| 2026-12-31 | the agent creates the task, and Roberto asks for the check of April 7 |
| 2027-01-01 | Roberto asks for the calculation without the financial sector, only as a description, and keeps the companies of the two arms |
| 2027-01-02 | Roberto asks for this short version |

The seven answers:

1. The text stays a draft until the approval.
2. The notes may be read at the two readings, only to take out what is a new standard. It is an exception to the decision of 2026-12-26.
3. Nothing is counted in 2028, 2029 and 2031.
4. The two programs are written now. If the text changes, the agent adjusts them before freezing.
5. The format amendment stays as in section 10, and each one still goes through Roberto.
6. The seal's sentence is accepted.
7. Engine v2's list still stands, in a separate [draft](engine-v2-2026-preregistration-draft.md). On 2026-12-29, Roberto decided to wait for study 2's evaluation, and nothing of it is registered before that.
