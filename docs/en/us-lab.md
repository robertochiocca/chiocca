# US laboratory: approved proposal (gate 3)

> Redirected by Roberto on 2026-11-30 to empirical validation (section 9), with the new queue order (section 7) and the confirmation plan (section 10). Approved by Roberto on 2026-11-30, with four additions: the data reserve for a future confirmatory test, small groups, one experiment at a time, and the private repository only in this environment. They go into sections 1, 2, 4 and 7, and the decisions are in section 8. Gate 4 implements only the common structure; no experiment runs before its card is approved. Every experiment here is exploratory and carries the label "exploratory, not registered". None of them changes the registered result of the US study or the three reservations documented next to it (EUA-01, EUA-02 and EUA-06e).

## 1. What the laboratory is, and what it is not

- **Same data as the confirmatory test.** The experiments use the data of the single run of 2026-11-29, so they confirm nothing.
- **Data reserved for a future confirmatory test (addition a).** The laboratory reads only:
  - fiscal years 2011 to 2024 (the fiscal year is the year of the reference date, as in the study); 2009 and 2010 only for the AAERs, as in section 8 of the US pre-registration;
  - the 8-Ks filed up to 2026-04-30, the registered horizon;
  - the 10-Qs and 10-Q/As for fiscal years 2011 to 2024, only for R5 of US-EXP-006 (extension approved by Roberto on 2026-11-30).

  No 10-K, 10-K/A, 10-Q or 10-Q/A for fiscal year 2025 onward and no 8-K filed after 2026-04-30 is read, not even from the `submissions.zip` of 2026-11-29: the filter comes before the reading (section 4). No new quarter of the Financial Statement Data Sets is downloaded. A test checks all of this. Any hypothesis that comes out of the laboratory only becomes a test in a new pre-registration, with these reserved data.
- **The label is a statement, not a confirmed problem.** The outcome is the 8-K with item 4.02: its absence does not prove the absence of a problem, and an alert rate is not a false positive rate without an adequate label. Nothing is called fraud.
- **The US does not automatically carry over to Brazil.** Nothing in the laboratory changes the Brazilian studies, the frozen engines or the product. Nothing new uses Brazilian fiscal years from 2024 onward; Brazilian diagnostics with 2010 to 2023 are outside this document.
- **Outside the product.** The US front stays out of the README, the site and the API; nothing in the laboratory is connected to them, and a test checks this.

## 2. Architecture and limits

- **Where the code lives:** a new package, `chiocca/laboratorio/`. **The lab's files stay outside the registries, except those that the confirmation registry freezes; from the freeze on, they do not change, and new lab work goes into new files** (Roberto's decision of 2026-12-08; since the one of 2026-12-31, the US confirmation's SHA-256 registry includes, of the laboratory, only the files that do the calculation and the reserve; section 4.1 of the [confirmation pre-registration draft](us-confirmation-preregistration-draft.md)). **The second exception** (Roberto's decision of 2026-12-29): on the registration day of the two arms of Brazil, the eight files that do their calculation are frozen too, and no other (section 11 of the [two-arms draft](two-arms-preregistration-draft.md)). The package has:
  - `registro.py`: the experiment cards and their checks;
  - `reserva.py`: the only reading path for the US data, with the reserve filter (section 4);
  - `procedencia.py`: where each input comes from and the checked SHA-256;
  - `saida.py`: writing aggregates only, with the small-groups rule;
  - one module per experiment in `chiocca/laboratorio/eua/`, only after its card is approved.
- **Reuse without touching:** the frozen functions come in only by import, with no copy or change: data reading (`chiocca/eua/estudo.py` and `chiocca/eua/itens.py`), the account map (`chiocca/eua/mapa.py`), the v1 signals (`chiocca/sinais/`), the v2 Benford and score (`chiocca/v2/motor_v2/`) and the study 2 measures (`chiocca/v2/estudo2/secundaria.py`: rates, RD, bootstrap by company, lower bound and ranking). When an experiment needs a variation that the frozen function does not offer (for example, the score without one signal), it is written in the laboratory, with a test that reproduces the frozen function when the variation is switched off.
- **No new dependency:** only what is already in `requirements-lock.txt` (pandas and numpy).
- **Barriers, with tests:**
  - no frozen, product or study code imports the laboratory, and nothing from the laboratory appears in the README, the site or the API;
  - the laboratory does not write to any registered file, to `docs/eua_*`, to `docs/carimbos/` or to `resultados/eua/`, which it only reads;
  - only `reserva.py` opens the US data files, and no laboratory module downloads anything from the SEC (addition a);
  - the private repository is read only in this environment, never in GitHub Actions or CI, and no credential goes into a log (addition d, section 4);
  - the freeze tests and the result protection tests (`tests/test_eua_protecao.py`) keep applying with no exception.
- **Outputs:**
  - intermediate tables stay in `resultados/laboratorio/`, outside Git;
  - in Git, only aggregates, in `docs/laboratorio/`, one JSON per run and a document generated from it, with an equality test;
  - no laboratory JSON has a per-company column or key (CIK, code, version), and a test checks this;
  - no list or ranking of companies by alert, not even in a log.
- **Small groups (addition b):** no published aggregate, in `docs/laboratorio/` or in the log, has fewer than 5 distinct companies (CIK) in a cell: sector, quintile or the cross of the two.
  - A sector cell with fewer than 5 companies goes into "other"; if "other" also has fewer than 5, it is suppressed.
  - A quintile cell, or a sector-by-quintile cell, with fewer than 5 companies is suppressed.
  - Each output says how many cells went into "other" and how many were suppressed.
  - `saida.py` only writes a table in which every cell carries its number of companies, and refuses to write if any published cell has fewer than 5. A test checks this.
- **Running:** one command per experiment (`python -m chiocca.laboratorio.eua EUA-03 --rodar`). It refuses to run if:
  - the experiment card is not committed or does not have Roberto's approval recorded;
  - an earlier card does not yet have its result and short report (addition c);
  - the code has local changes;
  - an input does not have the SHA-256 in the card;
  - the result already exists. A new version of the experiment requires a new card, with another version number.
- **CI:** the laboratory tests run in CI with synthetic data only; real runs are manual, in this environment, which has the data.

## 3. Experiment registry

Each experiment has a card in `docs/laboratorio/experimentos/<ID>-v<version>.json`, with the generated document next to it, committed before running. The fields:

| Field | What it holds |
| --- | --- |
| ID and version | for example, `EUA-03`, version 1 |
| Objective and hypothesis | the question and what is expected, written beforehand |
| Classification | exploratory, development, validation or confirmatory; everything in this queue is exploratory, with the label "exploratory, not registered" |
| Uses the outcome | yes or no; without the outcome, none of its columns is read |
| Code and data versions | the commit of the card and of the code; the SHA-256 of each input (section 4) |
| Universe, period, cutoff and criteria | who is in, the fiscal years (inside the reserve), the public version at the cutoff of the single run, the exclusions; whether it uses 2009 and 2010 for the AAERs |
| Baselines | what it is compared against (the naive rule, v1, v2, a single signal) |
| Metrics | the measures, with the interval and the reading rule |
| Parameters and seeds | quintiles, budgets, number of resamples, seed |
| Environment | Python, the lock and the machine |
| Decisions written before running | those in section 6 for the experiment |
| What the result cannot say | the limits in section 1 and its own |
| Approval | the date and the message from Roberto that approved the card, recorded in a commit of its own, after the approval |
| Results and limitations | filled in only by the run, in a separate JSON (`docs/laboratorio/resultados/<ID>-v<version>.json`), with the commit, Python, the SHA-256 of the lock and of the inputs, the seed and the start and end times, and a short report next to it |

## 4. Data versioning and provenance

| Input | Where it is | Provenance and check |
| --- | --- | --- |
| Company-year table of the single run (78 columns, with per-company alerts and the outcome) | `resultados/eua/empresa_anos.csv.gz`, outside Git; durable copy in the private repository `chiocca-dados-privados` (commit `360bb0a`) | SHA-256 registered in `docs/eua_depois_do_resultado.json`; it never goes into a document, a log, a public repository or a public release |
| `submissions.zip` from the day of the run (8-K) | `data/eua/edgar/`; durable copy in the private repository, in Git LFS | SHA-256 in the manifest (`data/eua_manifesto.csv`) and in the result run; only for an experiment that needs the 8-K dates beyond the outcome column |
| Financial Statement Data Sets (68 quarters, from 2009q1 to 2025q4) | `data/eua/fsds/`, outside Git | public SEC data; SHA-256 in the manifest; those of the day of the run were identical to those of Phase 0. The laboratory downloads none: if one of the 68 is missing, it refuses |
| AAER tables (era-py) | `data/eua/era_py/`, outside Git | SHA-256 in the manifest |
| DFF series | `data/eua_dff.csv`, in Git | SHA-256 in the manifest and in the study registry |

**The reserve, at reading time (addition a).** Every US input goes through `reserva.py`, which filters before reading:
1. **Financial Statement Data Sets:** only the 68 quarters in the manifest. The reading is the frozen one (`estudo.le_trimestre`), with the fiscal years of the window: the `sub.txt` index is filtered by the year of the reference date before `num.txt` and `pre.txt` are opened, and only the numbers of the filings in the window are read. The 10-Ks and 10-K/As for fiscal year 2025 onward drop out in the index; none of their numbers is read. The 10-Qs (`reserva.le_tags_10q`) go through the same index before `num.txt` is opened: only those for fiscal years 2011 to 2024 stay, with `fy` up to 2024, the date up to 2024-12-31 and the fiscal year end within 10 days of the reference date of a company-year of the table for the same company, which leaves out the 52- or 53-week fiscal years ending in January 2025.
2. **`submissions.zip`:** the reading is the frozen one (`itens.entregas`), which drops each filing after 2026-04-30 while going through the file, before returning it.
3. **Table of the single run:** the rows for 2009 and 2010 drop out at reading time, except when the card declares their use for the AAERs; in that case, the result for those years can only be the AAER count.
4. **Check after reading:** no fiscal year outside 2011 to 2024 (or 2009 to 2024, with the AAERs) and no 8-K date after 2026-04-30 in what the reading returns; if one appears, it refuses.

**How the laboratory reads data from the private repository without exposing the per-company table (addition d):**
1. `procedencia.py` looks for the local file and checks the registered SHA-256.
2. If it is missing, it reads from the private repository, in a folder outside Git (`data/privado/`, added to `.gitignore`): it fetches only the requested file (`git lfs pull --include`) and checks the SHA-256. If it does not match, it refuses.
3. **Only in this environment.** With the `CI` or `GITHUB_ACTIONS` variable set, `procedencia.py` refuses to read the private repository and the per-company table; no workflow mentions the private repository; CI tests use synthetic data only.
4. **No credential in a log.** The repository address is fixed and has no credential (access comes from the environment itself), and an address with a credential is refused; git output is not printed, and error messages go through a filter that erases any credential.
5. The table is read in memory. No copy of it goes into `docs/`, a log or a versioned JSON, and the document only names the private repository, with no link to a file.
6. Each result records, per input, the path, the SHA-256 and the origin (local or private repository).

## 5. Reproducing the runs

- **Determinism:** each card fixes the seed, the row order and the number of resamples. The bootstrap uses the frozen study 2 function, by company.
- **Environment:** Python 3.13 and the repository lock. The result keeps the SHA-256 of the lock and of each input, enough to run again and compare byte by byte.
- **Check:** a test runs the code of each experiment on a synthetic base, with the expected result written by hand. A second real run only serves to check reproduction and does not replace the first.

## 6. Queue of candidate experiments

All with the label "exploratory, not registered". Default universe, unless the card chooses otherwise: the non-financial companies evaluated by v1 from 2011 to 2024, in the public version used by the single run (those only v2 evaluates stay apart, as in the registered result). In all of them, sectors and quintiles follow the small-groups rule (section 2). From the US-EXP-006 evaluation and the US-EXP-007 card on, the RD is also reported within the deciles of Altman's Z'', as description written beforehand (section 8); the "adds" criterion is still leverage.

### US-EXP-005 · Beyond leverage

- **Objective:** find out whether any signal carries information about restatement beyond leverage (section 9).
- **Part A:** the RD of each rule (v1, v2) and of each single signal (M-score, TATA, DSRI, DPO jump, implicit interest, Benford) within the leverage deciles of each fiscal year, combined across deciles, with bootstrap by company, next to the unstratified RD.
- **Part B, with a time split:** every choice (signals, combination, tie-break) only with fiscal years 2011 to 2016, with 2017 as a gap (Roberto's adjustment of 2026-11-30: a label only enters a choice if its window closed before the first cutoff of the measurement period), and the direction fixed by the mechanism. Then a single measure in 2018 to 2024, against the ranking by leverage alone, at budgets of 1%, 5% and 10%, with the paired difference and bootstrap by company.
- **Baselines:** leverage; the history of 8-Ks with item 4.02 already known at the cutoff date (only 8-Ks before the cutoff of each company-year); a random draw with the same budget.
- **Models:** rules only and, at most, a logistic regression with the leverage deciles and the signals that already exist, with errors clustered by company; no new variable and no machine learning.
- **In the card, before running:** the criteria for "adds" and "does not add", written out in full.
- **Limit:** 2018 to 2024 already entered the registered result as an aggregate; the split reduces the bias but does not remove it.

### US-EXP-006 · Money trail

- **Objective:** measure cash and earnings whose origin the public data themselves do not explain, through the six components of [`docs/rastro-do-dinheiro.md`](../rastro-do-dinheiro.md), after the visible legitimate explainers are deducted.
- **Order:** coverage first, without the outcome (card US-EXP-006-v1); the evaluation with the outcome only after US-EXP-005, by the same method (choices in 2011 to 2016, 2017 as a gap and one measure in 2018 to 2024). The card was approved with adjustments on 2026-11-30 (section 8); the reserve comes to cover 10-Qs, for R5, in the implementation commit, with the fiscal-year filter and a test that no 10-Q for fiscal year 2025 onward is read. The coverage was accepted on 2026-12-01; the evaluation card (US-EXP-006, version 2) was approved on 2026-12-01 with two corrections: the alert within fiscal year × sector and R3 only with flat revenue.

### US-EXP-008 · M-score with extended coverage

- **Reason:** EUA-03 showed that the M-score exists for only 16.7% of the US non-financial companies; of those without SG&A, 42.2% carry the same concept as the sum of general and administrative and selling expenses; of those without long-term debt, 9,625 also have no interest.
- **Variants, all written before any count with the outcome:**
  - a) the eight-variable M-score with the accounts completed only by the same concept (EUA-03 group 1: SG&A as the sum; long-term debt as total debt minus the current portion);
  - b) variant (a) plus long-term debt equal to zero when the company has no debt tag and no interest tag in t and in t−1, an assumption declared as such;
  - c) Beneish's own five-variable version (1999), only with the article's coefficients and cutoff, checked in the text with the page. The article is not in the environment (checked on 2026-11-30): without it, the variant does not run, the card says so, and Roberto provides the PDF.
- **Order:** first the coverage of each variant, without the outcome; then the evaluation by the US-EXP-005 method (the same time split, within the leverage deciles, against leverage and the 4.02 history).
- **Limit:** the frozen map does not change; the variants are candidates for the confirmatory test. The card comes after the US-EXP-005 result.

### US-EXP-007 · Bao-style baseline

- **Objective:** the upper benchmark, how much an algorithm without theory gets from the same numbers; the naive rule is the lower benchmark.
- **Input:** the same company-years, with 27 raw numbers from the statements in the public version at the cutoff (cash, receivables, inventories, assets, current liabilities, debt, revenue, cost, earnings and others; Bao's 28 without the closing price, Roberto's decision of 2026-12-07), with no hand-built ratios, as in Bao et al. (2020).
- **Model (Roberto's decision of 2026-12-07):** first a logit on the raw items, with no new dependency, trained in 2011 to 2016, with 2017 as a gap and a single measure in 2018 to 2024, with folds by company, hyperparameters in 2011 to 2016 only and no recoding of serial frauds; an ensemble of trees for rare events, like Bao's RUSBoost, only in a separate decision by Roberto, which would bring in the dependency. The card (US-EXP-007-v1), written on 2026-12-07, was approved by Roberto on the same day, with the adjustment to the choice of the penalty (λ by the smallest mean out-of-fold log loss); RUSBoost is left for after the logit's result. After the result, Roberto closed the baseline at the logit, without RUSBoost (below).
- **Walker's lesson (Econ Journal Watch, 2021):** each episode counts once, and a company that had already restated does not inflate the result; the 4.02 history is a baseline.
- **Comparison:** in the same table and at the same budgets, with leverage, R2a, C1, variant (d) of US-EXP-008 and v1, and the 4.02 history as description; the main metric is that of the other cards (precision in the top 5% against leverage and the RD within leverage deciles), and NDCG@k at 1%, 2% and 3% stays as description only.
- **Limits:** it never enters the product (it is a black box), does not touch the engines and is not comparable with the numbers in Bao's article (another outcome, another period, another source).
- **Dependency:** none for the logit (numpy, already in the lock); with the closure below, no new dependency is requested.
- **Closure (Roberto's decision of 2026-12-07, after the result):** the Bao-style baseline ends at the logit, and version 2 of the card, with RUSBoost, will not be written. Reasons:
  - the logit did not add: in the top 5%, 3.20% against 3.31% for leverage (difference of −0.12 pp, lower bound of −1.30 pp); and what it showed beyond leverage, the DR within the leverage deciles (+1.57 pp, lower bound of +0.18 pp), did not hold within the Z'' deciles (+0.25 pp, lower bound of −0.97 pp);
  - by chapter 26 of Gow and Ding (2024) and by Gow's note on Bao et al. (2020) (section 11), RUSBoost does not dominate, and the corrected Bao came out below the logit;
  - it would be a new dependency for a black-box model that does not enter the product;
  - the confirmation candidates are already chosen (C1 and R2a, as secondary questions, on 2026-12-07; section 10).
- **Recorded limit:** the chosen λ (100) sat at the edge of the grid fixed in the card (0.01 to 100), with the mean out-of-fold log loss still falling (0.10010 at λ = 10 and 0.09946 at λ = 100); a larger λ might give a smaller loss. Nothing was run again, and the US-EXP-007 result stays as it is.

### US-EXP-009 · R2a and C1 within ROA and sales-growth deciles

- **Question (Roberto's plan of 2026-12-09, item 5):** do R2a and C1, the confirmation's secondary questions, remain linked to the outcome within ROA and sales-growth deciles? The answer says whether R2a's link is a growth artifact (Kothari, Leone and Wasley, 2005; Collins, Pungaliya and Vijh, 2017; section 11).
- **Method:** description only, in 2011 to 2024, with no choice of candidate; the confirmation's definitions of ROA and sales growth (preregistration draft, section 1.3); the confirmation's R2a alert and C1 measure, changing only the decile variable, with leverage as the comparison in the same sample; the precision in the top 5% and 10%, with the base rate beside it.
- **Card:** [US-EXP-009, version 1](lab/experiments/US-EXP-009-v1.md), written and approved on 2026-12-13, with the adjustments to the artifact reading and to the barrier; it ran on 2026-12-14, with the checks before measuring, with the [result](lab/results/US-EXP-009-v1.md) and the [short report](lab/reports/US-EXP-009-v1.md): by the reading written beforehand, the link of R2a and of C1 with the outcome remains within the ROA and sales-growth deciles (all four readings are "linked"). Roberto accepted the result as it stands on 2026-12-14, with a caveat on the top chosen within the cells (section 8), and the confirmation's secondary questions do not reopen.

### US-EXP-010 · Synthetic injection of known manipulation

- **Question (Roberto's plan of 2026-12-09, item 7):** how much does the alert of v1, C1, R2a, R2b and R4 respond to a known manipulation that we inject, as in Dechow, Sloan and Sweeney (1995), cited by chapter 16 of Gow and Ding (2024), in the book's implementation (section 11; the article was not read)? In section 16.3, in the text of Figure 16.1, the book says: "power is generally well under 50% for earnings management less than 10% of assets". It measures sensitivity, not effectiveness: the mechanics are chosen by us.
- **Method:** expense through current liabilities, revenue through receivables, and margin, of 1%, 2%, 5% and 10% of lagged total assets, only in fiscal year t, in each company-year evaluated by v1 from 2011 to 2024, one at a time, with the thresholds of the clean population; the alert rate after beside the rate before, in the same company-years, with negative controls (the 0% injection and the pairs in which the mechanic does not touch the signal's accounts). It does not use the outcome.
- **Card:** [US-EXP-010, version 1](lab/experiments/US-EXP-010-v1.md), written on 2026-12-14, after Roberto's decision on US-EXP-009, with the hypothesis and the reading written beforehand; approved by Roberto on 2026-12-14, with three adjustments: the run right after the approval, before the confirmation freeze (2027-03-31), without changing the confirmation or the secondary questions (only a check or a negative control that fails goes back to Roberto); under margin, the subset with G ≤ revenue at t beside the book's measure; and the citations. It ran on 2026-12-14, right after the approval, with the checks before measuring, all matching, with the [result](lab/results/US-EXP-010-v1.md) and the [short report](lab/reports/US-EXP-010-v1.md): v1 and C1 respond to fictitious revenue from 1% and more weakly to the omitted expense; under margin, the response is large already at 1%, driven by the choices in the mechanics; R2b and R4 do not respond in the alert's direction. Roberto accepted the result as it stands on 2026-12-14, with the margin and R2b caveats and the four code choices made in the implementation recorded (section 8); none of this chooses, discards or reorders any signal, or changes the confirmation.

### US-EXP-011 · The equal-weights index, measured once in the US

- **Question (Roberto's message of 2026-12-26, item 3):** does the equal-weights index, frozen by BR-EXP-008 in the [Brazil laboratory](brazil-lab.md), find better than leverage the US companies that later say a published balance sheet is no longer reliable?
- **Method:** the index as it is in the frozen file, with the US constants and no adjustment. In each fiscal year from 2018 to 2024, the list has the 10% with the highest score. There are two conditions, with the same lower bound as US-EXP-005 and US-EXP-006 v2: the precision of the list minus that of leverage, and the RD of the list within the leverage deciles. Only with both bounds above zero is the reading "adds".
- **What weakens the measure:** R2a, TATA and DSRI were already measured in these fiscal years, and the index has similar ingredients. The result is exploratory, and only the fiscal years from 2025 on can confirm.
- **Card:** [US-EXP-011, version 1](lab/experiments/US-EXP-011-v1.md), written on 2026-12-27 under the design Roberto approved on 2026-12-26, after the [simulation of the chance of each reading](../laboratorio/simulacoes/US-EXP-011-v1.json), which does not read the outcome. It ran once, on 2026-12-27, after being sent.
- **Result** ([document](lab/results/US-EXP-011-v1.md) and [short report](lab/reports/US-EXP-011-v1.md)): by the reading written beforehand, the index **does not add**. Its list hit 68 of the 309 positives; that of leverage, 56; a random draw would hit 30.9. The advantage over leverage, of +0.71 pp, may be only luck: the lower bound is -0.18 pp. The other condition was met: among companies with similar leverage, the RD is +2.79 pp, with the lower bound at +1.88 pp. Without the payables ingredient, which is almost R2a, the index hit 67. It does not enter the confirmation.
- **From 2011 to 2016, only as a description** (Roberto's message of 2026-12-28, item 4): in [BR-EXP-009](lab/brazil/results/BR-EXP-009-v1.md), which also read these US fiscal years, version 1 of the index hit 68 in 1,566, leverage hit 47 and a random draw would hit 32.7. These fiscal years had already served to choose other signals, and the comparison was not written beforehand as a question. Nothing changes: the reading of US-EXP-011 is still "does not add", and the index does not enter the confirmation.

### In the queue, with no card or code (Roberto's decision of 2026-12-07)

- **Brazilian descriptive, low priority, after the US-EXP-007 card:** by fiscal year, up to 2023 and inside the seal, how many companies file the cash flow statement by the direct method (DFC_MD) and how many by the indirect one (DFC_MI), aggregate count only, with no list of companies. Context, from Gow's note on the direct method: only 254 of 71,390 10-Ks from 2014 to 2025 (0.36%) use it. It serves to decide whether the money map can show "received from customers / paid to suppliers" straight from the source.
- **The R1 pattern, as an idea only:** in the money-trail evaluation, the company-years that restate had more stock issuance in sources and more negative operating cash in uses; the pattern was seen with the outcome in every fiscal year, including 2018 to 2024. If it is ever tested, it can only be on the reserved data.
- **The US-EXP-010 margin by the payables ratio, after the freeze, if Roberto asks (Roberto's decision of 2026-12-14):** a version of the margin mechanics with the part of the cost in payables by the company's own payables ÷ cost ratio, and not with the whole cost. No card or version 2 now.
- **For later, no action now:** the `cal` table (the summation rules the company itself declares) of the DERA Financial Statement and Notes data could help with M-score coverage (EUA-03) and the minority-interest case (EUA-06e). It is about 37 GB and includes the reserve from 2025 on: only with its own card and a filter before reading. Gow calls these data "messy, error-ridden".

### US-EXP-001 · Structural confounding

- **Objective:** see how the alerts of v1, v2, the naive rule and each signal are distributed across structural variables: sales growth, ROA, operating cash flow ÷ assets, gross margin, leverage, size, sector, PP&E intensity and volatility.
- **Hypothesis:** alerts concentrate in the extreme quintiles of growth and leverage (Collins and Young, in the [literature map](audit/literature-engineering-map.md)).
- **Parts:**
  - A, without the outcome: the alert rate by quintile;
  - B, with the outcome, only if Roberto approves part A: the RD within each quintile, with bootstrap by company.
- **Decisions to write before running:**
  - the definition of each variable, from the accounts of the frozen map in the version used;
  - PP&E intensity as PP&E ÷ assets: a declared deviation from Young's definition, which uses market value;
  - the volatility window (for example, the standard deviation of ROA over up to three previous fiscal years), which does not go back before 2011, because of the reserve;
  - quintiles within the fiscal year (`qcut` on `rank(method="first")`), and what to do with a missing variable (outside the quintile, counted);
  - the sector: 2-digit SIC, with the small-groups rule;
  - whether part B runs, and with which seed and how many resamples.
- **Limits:** the same variables are also associated with restatements, and confounding and mechanism cannot be separated with these data; many comparisons, without correction, described as such.
- **False-positive questions (2026-11-30):** does the alert concentrate in the most leveraged companies? Does it penalize high growth, PP&E intensity or size? Aggregates only, with a minimum of 5 companies per cell.

### US-EXP-002 · Stability and alert rate

- **Objective:** measure the alert rate by fiscal year, by number of computable signals and by sector; the persistence of the alert from one fiscal year to the next in the same company; and the overlap between v1, v2 and the naive rule. Without the outcome.
- **Hypothesis:** the US v1 is stable because it depends mostly on DPO and implicit interest (EUA-03); v2 varies less with coverage, because the decile comes from the construction.
- **Decisions to write before running:**
  - the pair of consecutive fiscal years: same CIK, both company-years evaluated;
  - the overlap measure (for example, the fraction in common over the union);
  - the sector granularity, with the small-groups rule;
  - how to treat ties in the v2 quantile.
- **Limits:** stability is not validity; no reading of accuracy.
- **False-positive question (2026-11-30):** how much the alert persists from one year to the next in the same company. Aggregates only, with a minimum of 5 companies per cell.

### US-EXP-003 · Fixed investigation budget

- **Objective:** with a budget to investigate 1%, 5% or 10% of company-years, how many with an 8-K 4.02 each ranking would find. Baselines and candidates:
  - leverage, continuous;
  - the M-score, continuous;
  - the M-score indices on their own;
  - v1, in the order of the study 2 ranking;
  - v2, by its score;
  - single signals: DPO jump, implicit interest and standardized Benford deviation.
- **Hypothesis:** no ranking separates much better than leverage, as the registered result suggests for v1 and the naive rule (difference of +0.07 pp).
- **Metrics:** precision and lift at the top and NDCG@k, with the frozen study 2 functions, with bootstrap by company and paired differences against leverage.
- **Decisions to write before running:**
  - k = ⌈p × n⌉, as in study 2 amendment 2;
  - the whole period as the main measure and each fiscal year only as description;
  - the direction of each index (which value is "more unusual");
  - the tie-break (CIK and fiscal year) and the position of company-years without a value (at the end);
  - the seed and the number of resamples.
- **Limits:** the label is the non-reliance statement; many rankings on the same data, so description only.
- **Time split (2026-11-30):** as in US-EXP-005, every choice only with fiscal years 2011 to 2016, 2017 as a gap and a single measure in 2018 to 2024.

### US-EXP-004 · Diagnosis and ablation by signal

- **Objective:** know how much each signal weighs in the alert and in separation. Three parts:
  1. the composition of the v2 alert by the signal that defines the score, next to that of v1 (EUA-03);
  2. ablation: v1 without each of its three signals and v2 without each of its four, with percentiles and quantile redone, measuring the alert rate, the RD and precision at the top;
  3. v2 with and without Benford.
- **Hypothesis:** the separation of the US v1 comes mostly from DPO and implicit interest; Benford changes v2 little.
- **Decisions to write before running:**
  - how the score without one signal is redone (the largest percentile among those left, with the frozen percentile function) and the test that reproduces the frozen v2 with all signals;
  - whether the 90% quantile is redone in each ablation;
  - the metrics, the seed and the number of resamples.
- **Limits:** ablation on the same data; it does not say which signal "works".
- **Time split (2026-11-30):** as in US-EXP-005, every choice only with fiscal years 2011 to 2016, 2017 as a gap and a single measure in 2018 to 2024.

### EUA-02 · Sensitivity to interest paid

- **Objective:** measure the effect of moving interest paid to financing, v1 rule 4.1, on US operating cash flow, TATA, the M-score, the v1 and v2 alerts and the RDs. It is never called a correction.
- **Hypothesis:** with the adjustment, operating cash flow rises, TATA and the M-score fall and the M-score alerts less; the direction of the effect on the RD is unknown.
- **Decisions to write before running:**
  - the tags (those of the Phase 0 proposal, `InterestPaidNet` and then `InterestPaid`), the annual value at the reference date and the sign;
  - what to do when the tags are missing: cash flow as reported, with a flag, or not computable;
  - the coverage count, without the outcome, before any measure;
  - the measures (the v1 and v2 RDs and the paired differences), side by side with the registered ones, with the study seed.
- **Limits:** under US GAAP interest paid stays in operating activities by standard; missing tags; the same data.

### EUA-06e · Sensitivity to noncontrolling interests in the naive rule

- **Objective:** redo the naive rule with equity including noncontrolling interests in the company-years of the liabilities fallback (6,961, of which 39 with noncontrolling interest inside equity).
- **Hypothesis:** the effect is small, because it touches at most 39 company-years; its size is unknown.
- **Decisions to write before running:**
  - the tags that count as equity noncontrolling interest: the proposal is the same classification written before the split, `MinorityInterest` and the four `MinorityInterestIn…`, with the "redeemable" ones out, as temporary equity;
  - whether there is a variant with the "redeemable" ones in;
  - the value at the reference date, of the company itself, in dollars, us-gaap;
  - the decile redone in each fiscal year;
  - the measures: the RD of the naive rule, the paired differences v1 − naive rule and v2 − naive rule, and the naive rule count in the AAERs, side by side with the registered ones.
- **Limits:** it decides after the result which tags count, so it stays exploratory; the same data.

### EUA-03 · Missing account or another tag in the M-score

- **Objective:** in the company-years without long-term debt (LVGI) or without SG&A (SGAI), find out how many carry another us-gaap tag for the same concept, and how M-score coverage varies by size quintile and by sector. Without the outcome.
- **Hypothesis:** part of the "missing" accounts are in other tags; another part belongs to companies that do not have the account (no debt, or no separate SG&A).
- **Decisions to write before running:**
  - the list of candidate tags for each account, written before any count, as in the extensions of section 3.1.1 of the US pre-registration, with the "same concept" criterion;
  - the value and the date (at the reference date, annual when it is a flow);
  - the quintiles and the sector granularity, with the small-groups rule.
- **Limits:** the presence of a tag does not prove the same concept; the frozen map does not change.

## 7. Order and gates

1. **Gate 4 (isolated implementation of what Roberto approved):** only the common structure: the registry, the reserve, provenance, aggregates-only output, the barriers and the reserve test, with tests and CI reported job by job. Done on 2026-11-30; no experiment runs without an approved card.
2. **One experiment at a time (addition c):** the card, Roberto's approval, the run, a short report and only then the next card. The registry refuses a new card while the previous one does not have its result and report, and the command refuses to run a card without the recorded approval.
3. **Order of the experiments (queue updated by Roberto on 2026-11-30, after EUA-03):**
   1. US-EXP-005 · beyond leverage (card approved with three adjustments);
   2. US-EXP-008 · M-score with extended coverage (card after the US-EXP-005 result);
   3. US-EXP-006 · money trail: coverage and then the evaluation, by the same method;
   4. US-EXP-007 · Bao-style baseline;
   5. US-EXP-003 and US-EXP-004, with the same time split;
   6. US-EXP-001 and US-EXP-002, with the false-positive questions, aggregates only, with a minimum of 5 companies per cell;
   7. EUA-02 and EUA-06e last: they concern the registered result, not effectiveness.

   The first four may produce candidates for the confirmatory test until 2027-02-26; the others stay for after that date. EUA-03 ran on 2026-11-30, and the result was accepted. US-EXP-005 ran on 2026-11-30, with the result and the short report in `docs/en/lab/`; US-EXP-008 ran on 2026-11-30, with the result and the short report; the US-EXP-006 card (the money-trail coverage) was approved with adjustments on 2026-11-30 and ran on 2026-12-01, with the result and the short report; the money-trail evaluation card (US-EXP-006, version 2), with the outcome, was approved with two corrections on 2026-12-01 and ran on 2026-12-06, with the result and the short report (by the criterion written beforehand, the chosen ranking, R2a, does not add); the US-EXP-007 card (a logit on the raw items) was written and approved on 2026-12-07, with the adjustment to the choice of the penalty, and ran the same day, with the result and the short report (by the criterion written beforehand, the logit does not add; by Roberto's decision of the same day, the baseline ends at the logit, without RUSBoost); the US-EXP-009 card (R2a and C1 within ROA and sales-growth deciles, description only) was written on 2026-12-13, under Roberto's plan of 2026-12-09, and approved the same day, with the adjustments to the artifact reading and to the barrier, and ran on 2026-12-14, with the result and the short report (by the reading written beforehand, all four readings, of R2a and C1 within the ROA and sales-growth deciles, are "linked"), and the result was accepted on 2026-12-14, with a caveat (section 8); the synthetic-injection card (US-EXP-010) was written on 2026-12-14, after that decision, and approved the same day, with three adjustments; by Roberto's decision of the same day, it ran right after the approval, on 2026-12-14, before the confirmation freeze, with the result and the short report (the checks and the exact negative controls matched), and the result was accepted on 2026-12-14, with the margin and R2b caveats (section 8); the US-EXP-011 card (the equal-weights index of BR-EXP-008, measured once) was written under the design Roberto approved on 2026-12-26, sent on 2026-12-27 and ran the same day, with the result and the short report (by the reading written beforehand, the index does not add).

4. **Gate 5:** tests, reproduction, data and temporal integrity, formula checks; a failure is documented, not hidden.
5. **Gate 6:** full report: what was done, tested, passed, failed, remained uncertain and was not done, with risks and limitations.

## 8. Roberto's decisions (2026-11-30)

- **Approved as proposed:** the architecture (`chiocca/laboratorio/`, `docs/laboratorio/` and `resultados/laboratorio/`), the barriers with tests, the order in section 7, the label "exploratory, not registered" and nothing from the laboratory in the README, the site or the API.
- **The four additions:**
  - a) the data reserve for a future confirmatory test (sections 1 and 4);
  - b) small groups: no published cell with fewer than 5 companies (section 2);
  - c) one experiment at a time (section 7);
  - d) the private repository only in this environment, never in GitHub Actions or CI, and no credential in a log (section 4).
- **Reading of the small-groups rule, for Roberto to confirm or change:** the cell is the group of companies defined by the sector, the quintile or the cross of the two, and what counts is the number of distinct companies (CIK) in the group. A count of company-years inside a cell with 5 or more companies can be small (for example, a few company-years without an account in a large sector).
- **Decisions of 2026-11-30, in the same review as EUA-03:** the EUA-03 card approved as is, with the reading of the small-groups rule confirmed; the laboratory redirected to empirical validation (section 9), with the new queue order (section 7); the US-EXP-005 card and, after it, the US-EXP-006 card (coverage) for Roberto's approval; the confirmation plan (section 10), as a plan only.
- **Decisions of 2026-11-30, after EUA-03:** the EUA-03 result accepted, with the worst-group-of-the-two-dates reading approved (the conservative one); in the US, the M-score was barely tested, because 83.3% of the non-financial companies do not have it, which calls for US-EXP-008; the US-EXP-005 card approved with three adjustments (the time split in 2011 to 2016, 2017 and 2018 to 2024; the direction fixed by the mechanism; the top decile within the companies evaluated by v1) and v1 and v2 reported in 2018 to 2024 as description; the confirmation plan dates approved (section 10); the queue updated (section 7); the money-trail design approved.
- **Decisions of 2026-11-30, after US-EXP-005:** the result accepted (by the criterion written beforehand, the chosen ranking does not add beyond leverage; the first part of the working hypothesis was not confirmed); the chosen ranking, the largest percentile among TATA, DSRI and the DPO jump, noted as candidate C1 for the confirmatory test, with Roberto's final decision by 2027-02-26; in the next cards, the 4.02 history tie-broken by leverage (from the most to the least indebted), with its RD within the leverage deciles as description; the US-EXP-008 card approved with adjustments (the Beneish variant replaced by the article's own neutral values, with no 5-variable model); the power calculation of the confirmatory test requested, as a plan only (section 10).
- **Decisions of 2026-11-30, after US-EXP-008:**
  - the result accepted, with this description: with the coverage completed, the M-score alert links to restatements within the leverage deciles in all four variants (lower bounds of +0.68 to +1.24 pp), which did not happen with the frozen M-score (-0.44 pp);
  - variants (b) and (d) noted as possible candidates for the confirmatory test, with Roberto's decision on the candidates by 2027-02-26;
  - the question of the confirmatory test changed (section 10, plan only): the principal question becomes the frozen v1 alert within the leverage deciles; the variant (d) alert may enter as a second principal question, with the Holm correction; C1 against leverage stays as a secondary question; the interim readings only describe;
  - the US-EXP-006 card approved with adjustments: the hypothesis recorded as the laboratory's proposal, approved; R5 in this version, with the reserve extended to 10-Qs in the implementation commit; two cash tolerances (the strict one, the larger of US$1 thousand and 0.1% of assets; the wide one, 1% of assets), with the differences explained by restricted cash set apart and the three counts reported; the history of 2 of the 3 previous fiscal years and R6 from 2012;
  - Altman's Z'' as a second control: from the US-EXP-006 evaluation and the US-EXP-007 card on, the RD also within the Z'' deciles, as description written beforehand, by the product's formula (Altman, Hartzell and Peck, 1995) with the frozen map accounts; the "adds" criterion is still leverage.
- **Decisions of 2026-12-01, after US-EXP-006 (coverage) and the power calculation:**
  - the US-EXP-006 coverage accepted; the money-trail evaluation card (US-EXP-006, version 2) requested without running, by the method of US-EXP-005 and US-EXP-008, with signals R2a, R2b, R3, R4 (strict), R5 and R6, R1 only as description and the direction of each fixed by mechanism; the US-EXP-007 card comes after the result of that evaluation;
  - the provisional confirmation design (section 10): a single main question, the v1 alert within the leverage deciles, with no Holm; (d) and C1 as secondary questions, with the power of each; the simulation extended to 4 and 5 fiscal years, with the variation of the effect between fiscal years in each design; the rule for interim readings; Roberto's final choice by 2027-02-26.
- **Decisions of 2026-12-01, after the merge of PR #21:** the group sequential design simulated as an alternative to the fixed one (section 10), with an interim with 3 fiscal years and the final with 5, O'Brien-Fleming and Pocock boundaries from the Lan-DeMets spending, the secondary questions only at the final and the annual readings descriptive only; the choice of design remains Roberto's by 2027-02-26. The money-trail evaluation card approved with two corrections: each signal's alert within fiscal year × sector, as in section 4 of the design, and R3 only with revenue growth below the fiscal year × sector median; Z'', R4 (declared approximation) and R5 approved as they were.
- **Decisions of 2026-12-07, after US-EXP-006 v2 and the sequential design:** the group sequential design chosen for the confirmation (section 10), with O'Brien-Fleming and Pocock only as a comparison; the calibration of the error with 1,000 internal resamples requested before the pre-registration; R2a as a possible secondary question, conditional on its power, its overlap with C1 and the power with Holm in three families; the US-EXP-007 card requested for approval, without running; synthetic injection, the Brazilian direct-method count, the R1 pattern and the `cal` table in the queue, with no card (section 6); Gow and Ding's sources only as citations, with no code or data from them in the repository, and Gassen's (2019) explore_dacc out of use, because it depends on paid data.
- **Decisions of 2026-12-07, after the calibration and the R2a power:** the calibration by option (a): the scale correction of the error fixed now in the pre-registration draft (section 10), with the factors of PODER-CALIBRACAO-v1.json and no more replicates; the generated calibration block now shows the power with the correction as that of the chosen design; the secondary questions chosen, {C1, R2a} with Holm at 5%, tested only at the final, with the 5 fiscal years, even if the main question stops at the interim (premise confirmed); R2a by the definition, tags and direction of US-EXP-006 v2, cited by commit; (d) only as a description at the final; whether the scale correction applies to the secondary questions, proposed in the draft, is left for Roberto to decide; the US-EXP-007 card approved with the adjustment to the choice of the penalty (λ by the smallest mean out-of-fold log loss, summed over the 5 folds by company; a tie goes to the larger λ; the precision in the top 5% by λ as description), with the 27 items without the price, the signed log and the 2017 gap accepted; RUSBoost decided after the logit's result; the queue (synthetic injection and the count of the direct-method cash flow statement) stays without a card until Roberto asks.
- **Decisions of 2026-12-07, evening, after US-EXP-007:** the US-EXP-007 result accepted; the Bao-style baseline closed at the logit, without version 2 of the card and without RUSBoost, with the reasons and the limit of λ at the edge of the grid recorded in section 6; the scale correction only on the main question, and the secondary questions {C1, R2a} with no factor (section 10); the queue (synthetic injection and the count of the direct-method cash flow statement) stays without a card.
- **Decisions of 2026-12-08, after the confirmation pre-registration draft:** the draft's 12 recommendations accepted (its section 10); the 2026-12-07 sentence about the error of the secondary questions corrected, without deleting the original (section 1.2 of the draft): linearization (sandwich, clustered by company) applies for C1 and the bootstrap by company that recomputes the deciles for R2a, as in the power simulations; v2 and the simple rule out, also as descriptions; the limitations inherited from the registered study (EUA-06e, EUA-03, EUA-02 and EUA-01) in section 7 of the draft, with counts that are only descriptive; the confirmation code requested, in `chiocca/confirmacao_eua/`; the queue stays without a card.
- **Decisions of 2026-12-14, after US-EXP-009:**
  - the result accepted as it stands: all four readings are "linked", and the confirmation's secondary questions (C1 and R2a) do not reopen;
  - the caveat, also in the short report, with no number changed: the top chosen within the ROA or growth cells does not compare like for like with the free ranking by leverage. Leverage chooses at will among the low-performance company-years, where the outcome concentrates; the top within the cells is forced to spread across all deciles. The card did not measure leverage within the same cells, and this will not be measured now. Therefore, the result does not show that R2a hits less than leverage;
  - the rise of C1's coefficient within the ROA deciles, relative to the one within the leverage deciles, is recorded as compatible with Kothari, Leone and Wasley (2005): high-ROA companies have high accruals from their own performance, and comparing within ROA removes this noise. It is a compatibility, not the explanation;
  - in the confirmation, the two secondary questions within ROA deciles and, separately, within sales-growth deciles, in the final analysis, alongside the v1 descriptions, as description only, with no test and outside Holm (preregistration draft, section 1.3).
- **Decisions of 2026-12-14, after US-EXP-010:**
  - the result accepted as it stands: by the rule written beforehand, it does not choose, discard or reorder any signal, and does not change the confirmation or the secondary questions;
  - margin: its numbers measure the mechanics, not the signals' sensitivity. The whole cost in payables raises the DPO jump by 66.9 days at the median at 1%, and the fictitious revenue is, at the median, 17.4 times the injected earnings. The subset G ≤ revenue at t did not change the reading because it does not touch this allocation. The margin numbers cannot be cited as the sensitivity of v1, C1 or R2a to margin manipulation. No version 2 now: a margin with the part of the cost in payables by the company's own payables ÷ cost ratio stays in the queue, with no card, for after the freeze, if Roberto asks (section 6);
  - margin and m ≥ 1, counted on 2026-12-21 at Roberto's request of 2026-12-15, in the kept company-year table, without running the experiment again ([count](../laboratorio/resultados/US-EXP-010-v1-margem-m-de-1-ou-mais.json)): of the 14,221 company-years eligible for margin, fewer than 5 had m ≥ 1, the same at each size (1%, 2%, 5% and 10%), because eligibility is judged at the largest. With m ≥ 1, the cost of the fictitious revenue is not positive, and the same problem as in BR-EXP-001 (amendment 3 of its card) may have existed there;
  - R2b: under revenue through receivables, it not only goes in the opposite direction, but takes out of the alert 77.10% of the company-years that were in it at 10%. Any future use of R2b has to say so;
  - the four code choices that were not written in the card are accepted and recorded as choices made in the implementation, after the card was approved: (a) in v1 and C1, the company-year leaves the measure when some part stops being computable after the injection (or starts being); (b) the DPO-jump limit at each fiscal year's clean P90, fixed; (c) the median margin only with the fiscal years with revenue above zero; (d) the bootstrap by company sums, with the same draw as `secundaria.bootstrap_por_companhia`;
  - the margin and R2b points also go in as lines of the short report, with no number changed.
- **Decisions of 2026-12-26, about US-EXP-011:**
  - the design approved: the equal-weights index, frozen by BR-EXP-008, measured once in fiscal years 2018 to 2024, with the two conditions written beforehand;
  - if the reading is "adds", a short proposal says how the index would enter the draft of the confirmation, without changing the draft, and Roberto decides by 2027-02-26; if it is not, it does not enter;
  - in both cases, nothing changes in Brazil, in the README, on the site or in the API;
  - after the result, in the second message of the same evening, Roberto accepted the report and the agent's decisions. The rule written beforehand holds: the index does not enter the US confirmation. The card got a text amendment, which mentions the rehearsal with the real data, without the outcome.
- **Still for Roberto to decide:** in each card, the decisions listed in section 6, before any run.

## 9. Empirical validation: the starting point and the central question (2026-11-30)

The starting point, from the data we already have:
- in study 1, v1 hit 7 of the 13 cases, and the naive rule, 6;
- in Brazil, 59.8% of the company-years in alert come from implicit interest;
- in the US, the v1 RD is +1.55 pp, against +1.48 pp for the naive rule, and the US v1 is almost all DPO and implicit interest.

**Working hypothesis:** v1 measures financial strain more than manipulation. **Central question of the laboratory:** does any signal carry information about restatement beyond leverage? The experiments in the queue (section 7) answer it in that order, one at a time.

## 10. Confirmation plan (dates approved)

A US confirmatory test on the reserved data: fiscal years 2025, with the public version at the cutoff and the 8-K item 4.02 outcome within 12 months, by the rules of the US study.

- **When the last window closes, by the registered rules:** the fiscal year is the year of the reference date; the cutoff is the last day of the fourth month after the fiscal year end (`chiocca.corte.data_corte`); the window runs to the last day of the same month of the following year (`estudo.fim_da_janela`). Fiscal year 2025 ending on 2025-12-31 has its cutoff on 2026-04-30, and the last window closes on 2027-04-30 (a Friday).
- **The earliest date to download the 8-Ks and compute:** 2027-05-01, when the SEC `submissions.zip` already carries the filings up to 2027-04-30. Proposal: compute on the first business day, 2027-05-03, downloading on that day the `submissions.zip` and the Financial Statement Data Sets quarters up to 2026q2, which carry the filings up to the last cutoff (2026-04-30).
- **Candidates:** v1, v2, the naive rule and, at most, two that come out of the laboratory. Noted so far: C1 from US-EXP-005 and, as possible candidates, variants (b) and (d) from US-EXP-008 (Roberto's decisions of 2026-11-30). Chosen by Roberto on 2026-12-07: C1 and R2a from US-EXP-006 v2, as secondary questions; (d) stays only as a description at the final.
- **Before any reading of the 2025 data:** the new pre-registration, the code freeze and the timestamp. Until then, the laboratory reserve (section 4) keeps preventing the reading of any 10-K for fiscal year 2025 and of any 8-K filed after 2026-04-30.
- **Dates approved by Roberto (2026-11-30):** the laboratory candidates chosen by 2027-02-26 (a Friday); the pre-registration, the freeze and the timestamp by 2027-03-31 (a Wednesday); the computation on 2027-05-03, downloading the `submissions.zip` and the Financial Statement Data Sets up to 2026q2 only on that day. Until then, no new quarter is downloaded.
- **Chosen design (Roberto's decision of 2026-12-07, plan only): the group sequential one.** The main question has an interim analysis with fiscal years 2025 to 2027, after 2029-04-30, and the final with 2025 to 2029, after 2031-04-30. The test is one-sided at 5%, with O'Brien-Fleming boundaries from the Lan-DeMets alpha spending, for efficacy only and with no futility boundary; Pocock stays only as a comparison in the text. The secondary questions are only tested at the final, and the annual readings stay descriptive only. The secondary questions, chosen by Roberto on 2026-12-07 after the figures for R2a as a candidate (generated block below), are C1 and R2a, with Holm at 5% (draft below). The fixed design with 1 to 5 fiscal years, below, stays as the description of 2026-12-01.
- **The full pre-registration draft (2026-12-08, nothing frozen or stamped):** in [`us-confirmation-preregistration-draft.md`](us-confirmation-preregistration-draft.md), which brings together this section and the decisions up to 2026-12-07, with the plan for the confirmation code; Roberto's decisions of 2026-12-08 are in its section 10. The items below stay as the history of the draft.
- **Draft for the pre-registration (nothing frozen):**
  - **the information fraction of the interim** is measured as the observed company-years over the planned ones, counted without the outcome: observed, the company-years evaluated by v1 in fiscal years 2025 to 2027, with the public version at the cutoff; planned, the number set in the pre-registration for the 5 fiscal years (proposal: the mean number of company-years evaluated by v1 per fiscal year from 2020 to 2024, times 5), without looking at any reserved data;
  - **the boundaries are recomputed by the spending** with the observed fraction: the interim one spends the Lan-DeMets alpha up to that fraction; at the final, the interim fraction is redone with the company-years observed in the 5 fiscal years, and the final boundary spends all the remaining alpha, through the joint distribution of the two statistics with the correlation equal to the square root of the fraction;
  - **the scale correction of the error (Roberto's decision of 2026-12-07, option (a), fixed now):** before the comparison with the O'Brien-Fleming boundaries, the z statistic of the main question is divided by 1.08 at the interim and by 1.06 at the final. The factors are those of [`PODER-CALIBRACAO-v1.json`](../laboratorio/resultados/PODER-CALIBRACAO-v1.json) (the standard deviations of z without an effect, 1.0784 and 1.0615, rounded to two decimals), with no new estimation afterwards. **Reason:** in the simulation with 1,000 resamples, the standard deviation of the estimates over the mean error was 1.067 (1.0001 to 1.134) at the final without an effect, and the pre-registration prefers to err on the conservative side. **Cost:** the power of O'Brien-Fleming with the correction is 80.6%, against 83.2% without it (generated calibration block, below).
  - **the secondary questions (Roberto's decision of 2026-12-07): the family {C1, R2a}, with Holm at 5%.** Both are only tested at the final analysis, with the 5 fiscal years (2025 to 2029), even if the main question stops at the interim; no earlier reading tests them:
    - **C1:** "C1 beats leverage", by the coefficient of the C1 percentile in a logistic regression with the leverage deciles, with the error clustered by company through linearization, one-sided (the coefficient above zero). C1 is the largest percentile, within the fiscal year, among TATA, DSRI and the DPO jump, as in US-EXP-005 (commit `e664e85`); the measure is measure (iii) of PODER v2 (commit `a8e47d2`);
    - **R2a:** "the R2a alert is linked to restatements within the leverage deciles", by the within-decile RD with the error of the bootstrap by company that redoes the deciles, one-sided. The alert is the top decile of R2a within fiscal year × sector (2-digit SIC; sectors with fewer than 5 companies with R2a pooled into "other" within the fiscal year), among those evaluated by v1 that have R2a. R2a = [(payables at t − payables at t−1) − payables at t−1 × (cost at t − cost at t−1) ÷ cost at t−1] ÷ average assets; the direction, set by the mechanism, is the larger value (more cash coming from suppliers is more unusual). The definition, accounts, tags and direction are those of the [US-EXP-006 v2](../laboratorio/experimentos/US-EXP-006-v2.md) card and of the code `chiocca/laboratorio/eua/us_exp_006_v2.py` at commit `c8e40fe`, that of the US-EXP-006 v2 result;
    - **(d)** from US-EXP-008 leaves the secondary questions and stays only as a description at the final;
    - **the power of the family {C1, R2a}, with 5 fiscal years** (generated R2a block, below): in the 2011 to 2024 frame, R2a rejects in 72% of the replicates with an effect and C1 in 44% (either of the two, 75%); in the 2018 to 2024 one, 89% and 77% (either, 92%); without an effect, either of the two rejects in 3.0% and 3.2%. **Caveats:** the 2011 to 2024 frame includes the fiscal years in which C1 and R2a were chosen, which favors both; the R2a effect was measured within the sample in which it was chosen (part A of US-EXP-006 v2); the 2018 to 2024 frame has only 3 blocks of 5 fiscal years, which overlap; the correlation between the z statistics of C1 and R2a is 0.43, which the Holm correction does not exploit (it holds for any correlation);
    - **the scale correction in the secondary questions (Roberto's decision of 2026-12-07): no factor.** The scale correction applies only to the main question; the secondary questions {C1, R2a} use their own test's error, with no factor: for C1, the error clustered by company by linearization, and for R2a, the bootstrap error by company that recomputes the deciles, as in the definitions above and in the power simulations. Reason: the factors were estimated for the statistic of the main question, and the family {C1, R2a} rejected in 3.0% and 3.2% of the replicates without an effect.
- **Provisional design (Roberto's decision of 2026-12-01, plan only; it replaces the questions of 2026-11-30, which stay in section 8):**
  - **a single main question, with no Holm correction:** "the frozen v1 alert links to restatements within the leverage deciles", by the within-decile RD with the calibrated error (the bootstrap by company that redoes the deciles at each resample). Reference: +1.45 pp, with a lower bound of +0.98 pp, in 2011 to 2024 (US-EXP-005);
  - **two secondary questions, with the power of each written down:** the alert of US-EXP-008's M-score variant (d), by the same measure, and "C1 beats leverage", by C1's coefficient in the logistic regression with the leverage deciles. The pre-registration says that neither of the two, alone, is conclusive;
  - **the rule for interim readings:** one per year, when each fiscal year's window closes (the 2025 one in 05/2027, the 2026 one in 05/2028, and so on up to the last fiscal year of the design); descriptive only, deciding nothing and changing neither the design, the number of fiscal years nor the questions. The pre-registration says so;
  - **the final choice** (the number of fiscal years, from 1 to 5, and the secondary questions) is Roberto's, by 2027-02-26. The pre-registration, the freeze and the timestamp keep their 2027-03-31 deadline;
  - **the sequential alternative (Roberto's request of 2026-12-01, plan only):** the same main question with an interim analysis with 2025 to 2027 and the final with 2025 to 2029, with O'Brien-Fleming boundaries from the Lan-DeMets alpha spending and, for comparison, Pocock boundaries; only the interim can stop the test, and only for efficacy; the secondary questions are only tested at the final; the annual readings stay descriptive only. The calculation is in the third generated block below;
  - the power of each question, from 1 to 5 fiscal years, with the date the last window closes and what a null result would say and would not say in each design, is in the second generated block below; the first one has the detail for C1. The computation date in the item above holds for the 1-fiscal-year design; with more fiscal years, the final computation comes after the last window closes.

<!-- poder: inicio do bloco gerado -->
### The secondary C1 against leverage: power by simulation, from 1 to 5 fiscal years (exploratory, not registered)

> Generated by `python -m chiocca.laboratorio.eua.poder --documentos` from [`PODER-v2.json`](../laboratorio/resultados/PODER-v2.json), at Roberto's request (2026-11-30; extended to 4 and 5 fiscal years on 2026-12-01, with C1 as a secondary question): a plan only, to choose the design before 2027-02-26. No new data: only the 2018 to 2024 measurement of US-EXP-005 (16,894 company-years, 3,924 companies, 309 positives).

- **How it was simulated:** each replicate picks at random a block of consecutive fiscal years from 2018 to 2024 (from 1 to 5, depending on the design) and draws, with replacement, the companies in the block, each with all its company-years in it, which keeps the real persistence of companies from one year to the next; the true effect is thus the one observed in 2018 to 2024. There are 2,000 replicates per design (seed 20270430; the designs with 1 to 3 fiscal years repeat exactly those of version 1), each with the one-sided 5% test (95% lower bound above zero) and the error clustered by company by linearization, instead of the 10,000-resample bootstrap.
- **C1, now secondary, and the effects observed in 2018 to 2024 (against leverage):** (i) the precision difference in the top 5%, +0.71 pp; (ii) the RD within the leverage deciles, with C1's top 5% as the alert, +2.64 pp; (iii) the coefficient of C1's percentile (÷ 100) in a logistic regression with the leverage decile dummies, +0.80 (clustered error 0.33), computed now, for this plan only. The first two are those of US-EXP-005.
- **The linearization against the frozen bootstrap, on the whole measurement:** the lower bound of (i) is -0.75 pp (in the bootstrap, -0.71 pp), and that of (ii) is +1.19 pp (in the bootstrap, +1.24 pp).
- **The first run (commit `ccb5d86`)** showed the deviation of the estimates across replicates well above the mean clustered error; this one adds the rejection rate without an effect, the calibration within a single fiscal year and the effect of each fiscal year.
- **Calibration:** within a single fiscal year (300 replicates per fiscal year, company sampling only), the mean ratio between the deviation of the estimates and the clustered error is 1.03 in (i), 1.31 in (ii) and 1.03 in (iii); above 1, the error is too small when there is an effect, and the lower bound is optimistic. Without an effect (the outcome redrawn within each fiscal year and leverage decile, 1,000 replicates per design), the rejection rate of a 5% test goes from 0.2% to 2.4% in (i), from 1.3% to 2.4% in (ii) and from 4.5% to 6.7% in (iii). Measures with a calibrated test (ratio up to 1.15 and rejection without an effect up to 7% in every design): the precision difference in the top 5% (i) and C1's coefficient in the logistic regression with the deciles (iii).
- **From one fiscal year to the next, the effect varies a lot:** between 2018 and 2024, from -2.59 pp to +4.03 pp in (i), from -0.41 pp to +6.44 pp in (ii) and from -0.27 to +1.51 in (iii). The simulation includes this variation, because the 2025 test will see a single fiscal year.

| Design | the last window closes on | company-years (mean) | positives (mean) | power (i) | power (ii) | power (iii) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2025 | 2027-04-30 | 2,415 | 44 | 14% | 31% | 26% |
| 2025 and 2026 | 2028-04-30 | 4,838 | 93 | 25% | 46% | 47% |
| 2025 to 2027 | 2029-04-30 | 7,288 | 143 | 31% | 67% | 60% |
| 2025 to 2028 | 2030-04-30 | 9,761 | 193 | 35% | 82% | 70% |
| 2025 to 2029 | 2031-04-30 | 12,158 | 239 | 34% | 90% | 79% |

| Design | rejection without an effect (i) | rejection without an effect (ii) | rejection without an effect (iii) |
| --- | ---: | ---: | ---: |
| 2025 | 2.4% | 1.5% | 4.5% |
| 2025 and 2026 | 1.0% | 1.3% | 5.1% |
| 2025 to 2027 | 0.8% | 1.7% | 5.5% |
| 2025 to 2028 | 0.6% | 2.4% | 4.6% |
| 2025 to 2029 | 0.2% | 1.7% | 6.7% |

| Design | minimum effect with 80% power (i) | minimum effect with 80% power (ii) | minimum effect with 80% power (iii) |
| --- | ---: | ---: | ---: |
| effect observed in 2018 to 2024 | +0.71 pp | +2.64 pp | +0.80 |
| 2025 | +7.60 pp | +8.77 pp | +2.98 |
| 2025 and 2026 | +5.97 pp | +6.92 pp | +2.09 |
| 2025 to 2027 | +4.61 pp | +5.44 pp | +1.51 |
| 2025 to 2028 | +3.51 pp | +3.95 pp | +1.28 |
| 2025 to 2029 | +2.76 pp | +3.13 pp | +1.09 |

- **The variation of the effect between fiscal years, in each design (iii):** the coefficient in each block of consecutive fiscal years from 2018 to 2024, on the whole population of the block (no resampling), and the ratio between the deviation of the estimates across replicates and the mean clustered error.

| Design | blocks | (iii) across the blocks | deviation across the blocks (iii) | deviation of the estimates ÷ clustered error (iii) |
| --- | ---: | --- | ---: | ---: |
| 2025 | 7 | -0.27 to +1.51 | 0.70 | 1.31 |
| 2025 and 2026 | 6 | -0.17 to +1.38 | 0.56 | 1.33 |
| 2025 to 2027 | 5 | +0.31 to +1.23 | 0.39 | 1.20 |
| 2025 to 2028 | 4 | +0.50 to +1.25 | 0.32 | 1.19 |
| 2025 to 2029 | 3 | +0.69 to +1.12 | 0.23 | 1.12 |

- **C1 as a secondary question (Roberto's decision of 2026-12-01):** it enters by the coefficient in the logistic regression with the deciles (iii), one of the measures with a calibrated test; its power goes from 26% with 2025 to 79% with 2025 to 2029. The pre-registration says that, alone, it is not conclusive.
- **What the 2025 test alone can still say:** with one fiscal year, the minimum effect detectable with 80% power is +7.60 pp in (i), +8.77 pp in (ii) and +2.98 in (iii); if the true effect is zero, the typical 95% upper bound is close to +5.03 pp, +5.80 pp and +1.97, and the test rules out effects of that size or larger.
- **Dates:** the pre-registration, the freeze and the timestamp can stay by 2027-03-31 in any design, because they come before any reading of the reserved data; with more than one fiscal year, only the computation date (after the last window closes) and how long the laboratory reserve lasts (section 4) change.
- **Limits:** the 2018 to 2024 effect may be inflated, because C1 was noted as a candidate after the measurement was seen (the choice was made in 2011 to 2016); the outcome rate and the number of companies from 2025 on may differ; the linearization approximates the bootstrap by company; and 2018 to 2024 already entered the registered result as an aggregate.
<!-- poder: fim do bloco gerado -->

<!-- poder-alerta: inicio do bloco gerado -->
### Provisional confirmation design: the power of the main question and of the secondary ones, from 1 to 5 fiscal years (simulation; exploratory, not registered)

> Generated by `python -m chiocca.laboratorio.eua.poder_alerta --documentos` from [`PODER-ALERTA-v2.json`](../laboratorio/resultados/PODER-ALERTA-v2.json) and, for C1, from [`PODER-v2.json`](../laboratorio/resultados/PODER-v2.json), at Roberto's request (2026-12-01): a plan only; the final choice of the number of fiscal years and of the secondary questions is his, by 2027-02-26. No new data: only fiscal years 2011 to 2024 (34,984 company-years evaluated by v1, 5,959 companies, 676 positives), the M-score of US-EXP-008's variant (d) and, for C1, the 2018 to 2024 measurement of US-EXP-005.

- **The questions (Roberto's provisional design, 2026-12-01):** a single main question, with no correction for several questions: the frozen v1 alert is associated with restatements within the leverage deciles, by the within-decile RD. Two secondary questions, with the power of each written down: the same measure for the alert of the M-score variant (d) (M > −1.78) and C1's coefficient in the logistic regression with the leverage deciles (measure (iii) of the previous block).
- **How it was simulated:** blocks of consecutive fiscal years from 2011 to 2024 (from 1 to 5, depending on the design) and the companies in the block drawn with replacement, each with all its company-years in it; 2,000 replicates per design, with seed 20270430 (the designs with 1 to 3 fiscal years repeat exactly those of version 1, checked in the run). The error of each replicate is the deviation of a bootstrap by company, with 100 resamples, that redoes the deciles each time; the test is one-sided at 5%.
- **The effects of 2011 to 2024:** the within-decile RD of the v1 alert is +1.45 pp (that of US-EXP-005), and that of (d), +2.09 pp (that of US-EXP-008). From one fiscal year to the next, it goes from -0.35 pp to +5.05 pp for v1 and from -1.02 pp to +7.62 pp for (d).
- **Calibration of the error:** within a single fiscal year (200 replicates per fiscal year), the mean ratio between the deviation of the estimates and the bootstrap error is 1.02 for v1 and 1.07 for (d); close to 1, the error is calibrated. Without an effect (the outcome redrawn within each fiscal year and leverage decile, 1,000 replicates per design), the rejection rate of a 5% test goes from 1.8% to 4.4% for v1 and from 1.0% to 3.3% for (d), depending on the design.

| Design | the last window closes on | company-years (mean) | positives (mean) | power of the main question (v1) | power of the secondary (d) | power of the secondary C1 (iii) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2025 | 2027-04-30 | 2,496 | 49 | 34% | 22% | 26% |
| 2025 and 2026 | 2028-04-30 | 5,015 | 95 | 59% | 41% | 47% |
| 2025 to 2027 | 2029-04-30 | 7,548 | 142 | 71% | 49% | 60% |
| 2025 to 2028 | 2030-04-30 | 10,054 | 184 | 77% | 53% | 70% |
| 2025 to 2029 | 2031-04-30 | 12,520 | 223 | 84% | 54% | 79% |

- **The variation of the effect between fiscal years, in each design:** the within-decile RD in each block of consecutive fiscal years from 2011 to 2024, on the whole population of the block (no resampling), and the ratio between the deviation of the estimates across replicates and the mean bootstrap error. Above 1, the difference is the variation from one block of fiscal years to another, which the error of a test with given fiscal years does not measure and which the simulation puts into the power. For C1, the same table is in the previous block.

| Design | blocks | v1: from block to block | v1: deviation across the blocks | v1: deviation of the estimates ÷ error | (d): from block to block | (d): deviation across the blocks | (d): deviation of the estimates ÷ error |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: |
| 2025 | 14 | -0.35 pp to +5.05 pp | 1.39 pp | 1.63 | -1.02 pp to +7.62 pp | 2.66 pp | 1.84 |
| 2025 and 2026 | 13 | -0.17 pp to +3.07 pp | 0.95 pp | 1.61 | -0.51 pp to +5.71 pp | 2.13 pp | 1.98 |
| 2025 to 2027 | 12 | +0.08 pp to +2.24 pp | 0.70 pp | 1.48 | -0.50 pp to +4.94 pp | 1.83 pp | 2.05 |
| 2025 to 2028 | 11 | +0.28 pp to +2.40 pp | 0.61 pp | 1.48 | -0.46 pp to +3.95 pp | 1.53 pp | 2.03 |
| 2025 to 2029 | 10 | +0.76 pp to +2.07 pp | 0.50 pp | 1.47 | -0.43 pp to +3.80 pp | 1.32 pp | 1.97 |

- **What a null result for the main question would say and would not say, in each design** (null: the 95% lower bound of the v1 within-decile RD at or below zero; the minimum effect uses the deviation of the estimates, which includes the variation between fiscal years, and the upper bound uses the error of the test itself):
  - **2025** (the last window closes on 2027-04-30): it would say that a mean effect of +4.43 pp or more is unlikely, because it would be seen with an 80% chance, and that the RD of those fiscal years is, typically, below +1.79 pp (the 95% upper bound the test would give with the estimate at zero). It would not say that the alert is not associated with restatements: with the reference effect (+1.45 pp), a null appears 66% of the time.
  - **2025 and 2026** (the last window closes on 2028-04-30): it would say that a mean effect of +3.07 pp or more is unlikely, because it would be seen with an 80% chance, and that the RD of those fiscal years is, typically, below +1.26 pp (the 95% upper bound the test would give with the estimate at zero). It would not say that the alert is not associated with restatements: with the reference effect (+1.45 pp), a null appears 41% of the time.
  - **2025 to 2027** (the last window closes on 2029-04-30): it would say that a mean effect of +2.25 pp or more is unlikely, because it would be seen with an 80% chance, and that the RD of those fiscal years is, typically, below +1.00 pp (the 95% upper bound the test would give with the estimate at zero). It would not say that the alert is not associated with restatements: with the reference effect (+1.45 pp), a null appears 29% of the time.
  - **2025 to 2028** (the last window closes on 2030-04-30): it would say that a mean effect of +1.92 pp or more is unlikely, because it would be seen with an 80% chance, and that the RD of those fiscal years is, typically, below +0.86 pp (the 95% upper bound the test would give with the estimate at zero). It would not say that the alert is not associated with restatements: with the reference effect (+1.45 pp), a null appears 23% of the time.
  - **2025 to 2029** (the last window closes on 2031-04-30): it would say that a mean effect of +1.70 pp or more is unlikely, because it would be seen with an 80% chance, and that the RD of those fiscal years is, typically, below +0.76 pp (the 95% upper bound the test would give with the estimate at zero). It would not say that the alert is not associated with restatements: with the reference effect (+1.45 pp), a null appears 16% of the time.
  - **In no design** would a null say anything about manipulation, about other fiscal years or about Brazil, nor would it decide the secondary questions; and a positive result would not prove manipulation either, because the outcome is the declared restatement (8-K, item 4.02), and the alert is not an accusation.
- **For Roberto's choice:** the smallest design with at least 80% power for the main question has fiscal years 2025 to 2029: 84%, with the computation after the last window closes, on 2031-04-30. The interim readings follow the rule written above.
- **Dates:** the pre-registration, the freeze and the timestamp stay by 2027-03-31 in any design, because they come before any reading of the reserved data; the number of fiscal years only sets the computation date (the one in the table) and how long the laboratory reserve lasts (section 4).
- **Limits:** the effect of each fiscal year from 2011 to 2024 may not hold from 2025 on; with 4 and 5 fiscal years, the blocks in 2011 to 2024 are few (11 and 10) and overlap, and those for C1, in 2018 to 2024, are even fewer (4 and 3); (d) was noted after the US-EXP-008 data were seen, and C1 after the 2018 to 2024 measurement was seen; and everything here is a plan, without reading any reserved data.
<!-- poder-alerta: fim do bloco gerado -->

<!-- poder-sequencial: inicio do bloco gerado -->
### Group sequential design for the main question: an interim analysis with 3 fiscal years and the final with 5 (simulation; exploratory, not registered)

> Generated by `python -m chiocca.laboratorio.eua.poder_sequencial --documentos` from [`PODER-SEQUENCIAL-v1.json`](../laboratorio/resultados/PODER-SEQUENCIAL-v1.json), at Roberto's request (2026-12-01): a plan only; the choice of design is his, by 2027-02-26. No new data: only fiscal years 2011 to 2024 (34,984 company-years evaluated by v1, 5,959 companies, 676 positives).

- **The design:** the main question (the v1 alert within the leverage deciles, by the within-decile RD with the calibrated error of the bootstrap by company) with two analyses: the interim with fiscal years 2025 to 2027, after the 2027 window closes (2029-04-30), and the final with 2025 to 2029, after 2031-04-30. A one-sided 5% test, with O'Brien-Fleming boundaries from the Lan-DeMets alpha spending and, for comparison, Pocock boundaries from the same spending; stopping only for efficacy, with no futility boundary. The planned information fraction of the interim is 0.607 (the mean, across the blocks, of the company-years of the first 3 fiscal years over those of the 5); by the variance of the error across replicates, it would be 0.641.
- **How it was simulated:** each replicate picks at random a block of 5 consecutive fiscal years from 2011 to 2024 (10 blocks) and draws, with replacement, the companies in the block; the interim uses the company-years of the same companies in the block's first 3 fiscal years, and the final, those of all 5, each with its own bootstrap by company (100 resamples). There are 2,000 replicates with an effect and 2,000 without (the outcome redrawn within each fiscal year and leverage decile, the same in both analyses), with seed 20270430.

| Boundaries | alpha spent at the interim | interim z boundary | interim nominal p | final z boundary | final nominal p |
| --- | ---: | ---: | ---: | ---: | ---: |
| O'Brien-Fleming (Lan-DeMets) | 1.19% | 2.262 | 1.19% | 1.681 | 4.64% |
| Pocock (Lan-DeMets) | 3.57% | 1.803 | 3.57% | 1.914 | 2.78% |

| Boundaries | total power | stop at the interim (with an effect) | reject only at the final | expected fiscal years | total type I error (no effect) | type I error at the interim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O'Brien-Fleming (Lan-DeMets) | 84% | 47% | 37% | 4.060 | 3.5% | 0.7% |
| Pocock (Lan-DeMets) | 82% | 62% | 20% | 3.760 | 3.4% | 2.4% |
| no interim, 5 fiscal years | 85% | — | 85% | 5.000 | 4.0% | — |

- **Reading, with the reference effect (+1.45 pp, that of 2011 to 2024):** with O'Brien-Fleming, the total power is 84%, and the chance of stopping at the interim, 47%; with Pocock, 82% and 62%. Without the interim, the power would be 85% with 5 fiscal years and 66% with 3 (the same replicates, with the 1.645 boundary). With 3, the power is below the 71% of the fixed 3-fiscal-year design (previous block) because here the 3 fiscal years are the first of each 5-year block (from 2011–2013 to 2020–2022), without the 3-year blocks ending in 2023 and in 2024.
- **The correlation between the two statistics:** across replicates, 0.775 without an effect and 0.680 with an effect; the boundaries assume 0.779 (the square root of the information fraction). The type I error by simulation shows whether the difference matters.
- **The secondary questions** (C1 and variant (d)) are only tested at the final analysis, with 5 fiscal years; at the interim, they only describe. With 5 fiscal years, the power of (d) is 54% (previous block); that of C1 is in the first block of this section.
- **The annual readings** (the 2025, 2026 and 2028 ones) stay descriptive only: they decide nothing and do not change the design. Only the 2025 to 2027 interim can stop the test, and only if it crosses the boundary.
- **Caveat of the few blocks:** from 2011 to 2024 there are only 10 blocks of 5 consecutive fiscal years (from 2011–2015 to 2020–2024), and they overlap; the v1 effect goes from +0.08 pp to +2.05 pp across the blocks in the first 3 fiscal years and from +0.76 pp to +2.07 pp in all 5. The power with 3 and 5 fiscal years rests on few distinct periods, and the effect from 2025 on may differ.
- **The choice** between the fixed design (1 to 5 fiscal years, previous block) and the sequential one is Roberto's, by 2027-02-26; the pre-registration, the freeze and the timestamp stay by 2027-03-31 in any design.
<!-- poder-sequencial: fim do bloco gerado -->

<!-- poder-calibracao: inicio do bloco gerado -->
### Calibration of the error of the sequential design: 500 replicates without an effect with 1,000 internal resamples (simulation; exploratory, not registered)

> Generated by `python -m chiocca.laboratorio.eua.poder_calibracao --documentos` from [`PODER-CALIBRACAO-v1.json`](../laboratorio/resultados/PODER-CALIBRACAO-v1.json), at Roberto's request (2026-12-07): a plan only, before the pre-registration. No new data: only fiscal years 2011 to 2024 (34,984 company-years evaluated by v1, 5,959 companies, 676 positives).

- **How it was simulated:** the sequential design of the previous block (blocks of 5 consecutive fiscal years from 2011 to 2024, the interim with the first 3, O'Brien-Fleming from the Lan-DeMets spending, one-sided 5%), now with 1,000 internal resamples of the bootstrap by company in each analysis of each replicate, in 500 replicates without an effect and 500 with an effect, with seed 20270430. The first 100 resamples of each replicate redo the error of the previous block on the same replicates. In the previous block, with 2,000 replicates without an effect and 100 resamples, the rates without an effect were 4.0% in the fixed 5-fiscal-year design and 3.5% in O'Brien-Fleming.

| No effect | fixed, 5 fiscal years | O'Brien-Fleming, total | O'Brien-Fleming, at the interim | mean of z at the final | standard deviation of z at the final |
| --- | ---: | ---: | ---: | ---: | ---: |
| error with the first 100 resamples | 5.4% | 5.6% | 1.4% | 0.007 | 1.078 |
| error with the 1,000 resamples | 5.8% | 5.0% | 1.6% | 0.005 | 1.062 |

- **Monte Carlo error:** with 500 replicates, a 5% rate has an error of 1.0 pp, and the 95% interval reaches about 1.9 pp on each side; the rates in the table alone do not separate 4% from 5%. That is why the diagnosis rule, written before running, uses the ratios below, which are more precise.
- **The ratios, at the final:** the standard deviation of the estimates within each block over the mean error with 1,000 resamples is 1.067 without an effect (95% interval: 1.000 to 1.134) and 1.047 with an effect (0.982 to 1.113); at the interim, without an effect, 1.055. Near 1, the error is calibrated; below 1, the error is larger than the real variation, and the test becomes conservative. On the same replicates without an effect, the error with the first 100 resamples is, on average, 0.990 times the error with 1,000.
- **Diagnosis by the rule written beforehand: the test is anti-conservative, at the limit.** With more resamples, the ratio without an effect has its whole interval above 1, with the lower bound at 1.0001: the bootstrap error is slightly below the standard deviation of the estimates.
- **The chosen calibration (Roberto's decision of 2026-12-07, option (a)):** before the comparison with the O'Brien-Fleming boundaries, the z statistic is divided by 1.08 at the interim and by 1.06 at the final. The factors are the standard deviations of z without an effect in this simulation (1.078 and 1.062), rounded to two decimals and fixed now in the pre-registration draft, with no new estimation: the pre-registration prefers to err on the conservative side.
- **Power of the chosen design, with the correction:** 80.6% in O'Brien-Fleming (stopping at the interim: 38.8%), on the same 500 replicates with an effect; in the fixed 5-fiscal-year design, 80.8%. Without an effect, the rates with the correction are 4.0% in O'Brien-Fleming and 4.2% in the fixed design, near 5% by construction: the factors came from the same replicates without an effect, which makes this computation optimistic. The power was computed with the unrounded factors.
- **For comparison, without the correction:** 83.2% in O'Brien-Fleming and 83.6% in the fixed 5-fiscal-year design, with 1,000 resamples, against 84.2% and 84.6% in the previous block, with 100 resamples.
- **Caveats:** the null by redrawing within fiscal year × decile is that of the previous block; the interval of the ratios uses the normal approximation of the standard deviation; from 2011 to 2024 there are only 10 blocks of 5 fiscal years, which overlap. Nothing here is a pre-registration: the draft is only frozen and timestamped with Roberto's approval, by 2027-03-31.
<!-- poder-calibracao: fim do bloco gerado -->

<!-- poder-r2a: inicio do bloco gerado -->
### R2a as a candidate secondary question: power with 1 to 5 fiscal years, overlap with C1 and the families with Holm (simulation; exploratory, not registered)

> Generated by `python -m chiocca.laboratorio.eua.poder_r2a --documentos` from [`PODER-R2A-v1.json`](../laboratorio/resultados/PODER-R2A-v1.json), at Roberto's request (2026-12-07): a plan only; the choice of the secondary questions, made by Roberto after these figures, is in the last item. No new data: only fiscal years 2011 to 2024 (34,984 company-years evaluated by v1, 5,959 companies, 676 positives), R2a from US-EXP-006 v2 (30,137 company-years with R2a, 3,242 in the alert) and the M-score of variant (d) from US-EXP-008.

- **The candidate question:** the R2a alert (the top decile within fiscal year × sector, as in US-EXP-006 v2) is linked to restatements within the leverage deciles, by the within-decile RD with the error of the bootstrap by company that redoes the deciles (100 resamples), like (d). The alert is the population's, fixed per company-year: the fiscal year × sector cells are not redone in each replicate. C1 enters by measure (iii) of the first block of this section (the coefficient in the logistic regression with the leverage deciles, with the linearization error), redone in each replicate.
- **How it was simulated:** the rules of the (d) block, in two frames: blocks of consecutive fiscal years from 2011 to 2024 (that of the (d) block and of the sequential design) and from 2018 to 2024 (that of the first block, C1's, without fiscal years 2011 to 2016, in which the three candidates were chosen). There are 2,000 replicates with an effect and 1,000 without per design and frame, with seed 20270430; the three questions use the same companies drawn in each replicate.
- **The true effects of the replicates** (the measures in each frame's population): the RD of the R2a alert is +1.65 pp in 2011 to 2024 (that of part A of US-EXP-006 v2) and +1.93 pp in 2018 to 2024; that of (d), +2.09 pp (that of US-EXP-008) and +2.52 pp; the C1 coefficient, +0.54 and +0.80 (that of the first block). The other three figures were computed now, only for this plan.
- **The overlap, without the outcome:** from 2011 to 2024, 33% of R2a's top 5%, within each fiscal year, is also in C1's top 5%; from one fiscal year to another, from 29% to 37%.

| Design | the last window closes on | C1, 2011 to 2024 | R2a, 2011 to 2024 | (d), 2011 to 2024 | C1, 2018 to 2024 | R2a, 2018 to 2024 | (d), 2018 to 2024 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025 | 2027-04-30 | 21% | 22% | 22% | 26% | 27% | 30% |
| 2025 and 2026 | 2028-04-30 | 35% | 50% | 41% | 46% | 59% | 60% |
| 2025 to 2027 | 2029-04-30 | 42% | 63% | 49% | 59% | 75% | 71% |
| 2025 to 2028 | 2030-04-30 | 46% | 72% | 53% | 69% | 84% | 80% |
| 2025 to 2029 | 2031-04-30 | 47% | 80% | 54% | 79% | 92% | 94% |

- **Without an effect** (the outcome redrawn within each fiscal year and leverage decile), the rejection rate of a 5% test goes from 3.9% to 6.5% for C1, from 1.1% to 3.1% for R2a and from 0.8% to 3.4% for (d), depending on the design and the frame.

| Family (Holm at 5%), with 5 fiscal years | frame | C1 with Holm | R2a with Holm | (d) with Holm | any rejects | any rejects, no effect |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| {C1, R2a} | 2011 to 2024 | 44% | 72% | — | 75% | 3.0% |
| {C1, R2a} | 2018 to 2024 | 77% | 89% | — | 92% | 3.2% |
| {C1, (d)} | 2011 to 2024 | 41% | — | 48% | 58% | 3.7% |
| {C1, (d)} | 2018 to 2024 | 77% | — | 90% | 93% | 3.4% |
| {C1, R2a, (d)} | 2011 to 2024 | 39% | 66% | 46% | 74% | 2.9% |
| {C1, R2a, (d)} | 2018 to 2024 | 75% | 87% | 89% | 95% | 2.6% |

- **The correlation between the questions:** with 5 fiscal years, in the 2011 to 2024 frame, the correlation between the z statistics of the replicates with an effect is 0.43 between C1 and R2a, 0.36 between C1 and (d) and 0.37 between R2a and (d).
- **At the final of the sequential design:** the secondary questions are only tested at the final, with the 5 fiscal years, and the data keep arriving even if the main question stops at the interim; their power at the final is therefore that of the 5-fiscal-year row and of the families table. This reading (the secondary questions tested at the final even after a stop at the interim) was confirmed by Roberto on 2026-12-07 and is in the pre-registration draft.
- **Caveats:** the 2011 to 2024 frame includes the fiscal years in which C1, R2a and (d) were chosen, which favors all three; the 2018 to 2024 one has only 3 blocks of 5 fiscal years, which overlap. The R2a alert fixed per company-year ignores the variation of the sector cells across samples. The effect from 2025 on may differ.
- **The choice (Roberto's decision of 2026-12-07):** the secondary questions are {C1, R2a}, with Holm at 5%, tested only at the final, with the 5 fiscal years; (d) leaves the secondary questions and stays only as a description at the final. Nothing here is a pre-registration: the draft is only frozen and timestamped with Roberto's approval, by 2027-03-31.
<!-- poder-r2a: fim do bloco gerado -->

## 11. Laboratory references

Citations only: no code or data from these sources enters the repository. The project's general references, with Walker (2021), are in [`docs/en/references.md`](references.md).

- Gow, I. D. and Ding, T. (2024). *Empirical Research in Accounting: Tools and Methods*. CRC Press. Online version at iangow.github.io/far_book; the Python Polars edition, the reference one for the laboratory, at iangow.github.io/era_pl_book. Chapters used: 15 (accruals), 16 (earnings management) and 26 (prediction).
- Gow, I. D. "Should Bao et al. (2020) be retracted?" Online note, iangow.github.io/notes/published/bklyz.html.
- Gow, I. D. "How common are direct-method cash flow statements?" Online note, iangow.github.io/notes/cash-flows/index.html.
- Dechow, P. M., Sloan, R. G. and Sweeney, A. P. (1995). Detecting earnings management. *The Accounting Review* 70(2):193-225.
- Dechow, P. M. and Dichev, I. D. (2002). The quality of accruals and earnings: the role of accrual estimation errors. *The Accounting Review* 77(supplement):35-59.
- Hribar, P. and Collins, D. W. (2002). Errors in estimating accruals: implications for empirical research. *Journal of Accounting Research* 40(1):105-134.
- Gow, I. D., Ormazabal, G. and Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.
- Bao, Y., Ke, B., Li, B., Yu, Y. J. and Zhang, J. (2020). Detecting accounting fraud in publicly traded U.S. firms using a machine learning approach. *Journal of Accounting Research* 58(1):199-235; erratum in *Journal of Accounting Research* 60(4):1635-1646, 2022.
- Dyck, A., Morse, A. and Zingales, L. (2024). How pervasive is corporate fraud? *Review of Accounting Studies* 29(1):736-769. DOI `10.1007/s11142-022-09738-5`.
- Kothari, S. P., Leone, A. J. and Wasley, C. E. (2005). Performance matched discretionary accrual measures. *Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.
- Collins, D. W., Pungaliya, R. S. and Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI `10.2308/accr-51551`.

