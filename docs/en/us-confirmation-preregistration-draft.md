# Draft of the US confirmation pre-registration

> **Draft, not registered: nothing here is frozen or stamped.** The text and the code are registered and stamped only with Roberto's approval, by 2027-03-31. Until then, this file may change. This is the short version: [what was moved and what was cut](us-confirmation-short-version.md) is in a separate list.

## What Roberto approves by signing

1. **One main question:** among companies with similar debt, do the ones that v1 puts in alert state more often that a published balance sheet is no longer valid?
2. **Two secondary questions,** C1 and R2a, tested only at the final.
3. **The data:** fiscal years 2025 to 2029, not yet read.
4. **The dates:** the interim after 2029-04-30 and the final after 2031-04-30. The annual readings only describe.
5. **The yardstick:** at most a 5% chance of a false positive on the main question, and 5% on the two secondary ones together.
6. **Publication:** every result comes out, positive or null, within 30 days.
7. **What the registration locks:** this text, the confirmation code and the files it uses, ten of them from the laboratory. If a file in the registry changes, the program refuses to run.
8. **Until the first reading, on 2027-05-03,** an approved and stamped amendment may change any rule.
9. **After it, these no longer change:** the questions, the statistics, the boundaries, the factors, the seed and the definitions. Only the reading of an SEC file that changes its format or its numbering is adapted.
10. **If another change is unavoidable,** the result comes out under both rules, and the registered one is the primary.

## 0. Label and scope

- **Label:** confirmatory, on reserved data. Part of these data is already public, but none has been read. The laboratory's reserve refuses every 10-K or 10-Q of fiscal year 2025 onward and every 8-K after 2026-04-30. None is read before this text and the code are registered and stamped.
- **Sample:** non-financial companies only. The rules for the sample, the exclusions, the public version at the cutoff and the outcome are those of sections 3 to 5 of the [US study](us-preregistration.md), registered on 2026-11-24 (commit `a527b9eca9ab0f087b04f1c97ed737bc63188456`). This text does not replace or change the study or [its registered draft](us-preregistration-draft.md).
- **What comes out:** aggregates only, outside the README and the product. No ranking or list of companies by alert comes out, no cell with fewer than 5 companies and no investment advice.
- **An alert, not an accusation:** an 8-K with item 4.02 states that published financial statements should no longer be relied on. No alert by company is published.
- **The mask,** in every report and JSON: a count from 1 to 4 is shown as "fewer than 5". Zero is shown as 0 ("none" in the text), because it identifies no company. A rate is left out only when its numerator is from 1 to 4; with a numerator of 0, it is 0.
- **The numbers** come from the [registered result](us-results.md) and from the [US laboratory](us-lab.md), which is exploratory. Those that come from versioned files have a test (`tests/test_pre_registro_confirmacao_eua.py`).

## 1. The questions

### 1.1 The main question

**"The frozen v1 alert is linked to restatements within the leverage deciles."** It is a single question, with no correction for several questions.

| Piece | Rule |
| --- | --- |
| Population | the non-financial company-years evaluated by v1, with the public version at the cutoff, in the fiscal years of the analysis |
| v1 alert | at least one of three signals: M-score above −1.78; DPO jump in the top decile of the fiscal year; implied interest rate above the year's average reference rate plus 10 pp |
| Leverage | total liabilities ÷ total assets (`estudo.alavancagem`) |
| Deciles | from 1 to 10, within each fiscal year, by a 10-way `qcut` over the rank with the "first" method; without leverage, the company-year stays out and is counted |
| RD (risk difference) | in each decile, pooling the fiscal years, the outcome rate in alert minus the rate out of alert; then the mean of the deciles, weighted by the company-years of each one (`us_exp_005.dr_nos_decis`) |
| Incomplete decile | with none in alert, or none out of alert, it leaves the mean and is counted |
| Error | the standard deviation (with ddof = 1) of the RD over 10,000 resamples, with seed 20270430; each company is drawn with replacement, with all its company-years, and the deciles are recomputed (`poder_alerta.erro_bootstrap`) |
| z | RD ÷ error |
| Scale correction | z is divided by **1.08** at the interim and by **1.06** at the final |
| Decision | the null hypothesis (RD ≤ 0) is rejected if the corrected z is at or above the boundary (section 3), for efficacy only |
| If it rejects at the interim | the result is settled there; at the final, the RD is only described |
| Reference, with no predictive value | +1.45 pp from 2011 to 2024, with a lower bound of +0.98 pp (US-EXP-005) |

**The factors** are the standard deviations of z without an effect, 1.0784 and 1.0615, rounded to two decimals ([`PODER-CALIBRACAO-v1.json`](../laboratorio/resultados/PODER-CALIBRACAO-v1.json)). They came from simulations with 2011 to 2024 and with this same error, and they are not estimated again.

**What the error covers (Gow, Ormazabal and Taylor, 2010).** The draw by company covers the dependence of the same company over time. It does not cover that of several companies in the same fiscal year, such as a wave of restatements. The standard deviation above 1 is compatible with that remainder. The paper also clusters by fiscal year, but 3 fiscal years at the interim and 5 at the final are too few groups. The scale correction stands in for that, so that an underestimated error does not produce a false positive.

**The deviation may have other explanations,** and one does not exclude the other:

- **(i)** The error comes from few positives in alert per decile (676 positives in 34,984 company-years), and the tails of z become wider. The simulation does not keep the link between companies of the same fiscal year, and so that remainder may not even be in it. In that case, the correction does not measure the dependence that 2025 to 2029 may have.
- **(ii)** It is the noise of the simulation: each standard deviation came from 500 replicates without an effect, with an error of about 0.034. The diagnosis was "anti-conservative", at the limit.

### 1.2 The secondary questions: C1 and R2a

Both are tested only at the final, with fiscal years 2025 to 2029, even if the main question stops at the interim. Neither, alone, is conclusive. Neither has a scale factor: the factors belong to the main question's statistic, and without an effect the two together already stay below 5% (last table of this section).

| Piece | C1 | R2a |
| --- | --- | --- |
| Question | "C1 beats leverage" | "the R2a alert is linked to restatements within the leverage deciles" |
| Measure | the largest percentile, within the fiscal year, among TATA, DSRI and the DPO jump (US-EXP-005) | [(payables in t − payables in t−1) − payables in t−1 × (cost in t − cost in t−1) ÷ cost in t−1] ÷ average assets |
| Alert | not used | the top decile within fiscal year × sector, in the direction of the larger value, among those evaluated by v1 that have R2a |
| Sector | not used | 2-digit SIC; those with fewer than 5 companies with R2a go together into "other" within the fiscal year |
| Statistic | the coefficient of the percentile (÷ 100) in a logistic regression with the leverage decile dummies | the RD within the leverage deciles |
| Error | by linearization (sandwich, clustered by company) | the same bootstrap as the main question's |
| z | coefficient ÷ error | RD ÷ error |
| p, one-sided | 1 − Φ(z) | 1 − Φ(z) |

- **Holm at 5%:** the one with the smaller p is rejected if it is at most 0.025. Only then is the other tested, and it is rejected if its p is at most 0.05.
- **If a p cannot be calculated** (for example, a non-finite z), the other is tested at 0.025 (Bonferroni for the family of 2), and the missing one is reported as not calculated. If both are missing, neither is tested, and both are reported that way.

The chance that either of the two rejects, with 5 fiscal years, in the simulation (the caveats of section 10 of the laboratory apply):

| | 2011 to 2024 frame | 2018 to 2024 frame |
| --- | ---: | ---: |
| With the effect | 75% | 92% |
| Without an effect | 3.0% | 3.2% |

### 1.3 The descriptions

None has a test, decides anything or changes the design, the boundaries, the number of fiscal years or the questions. "Simple RD" is the main question's RD, by the same function, but without resamples. It uses the decile of each fiscal year and pools the fiscal years, with no year-by-year table, because the cells become small. "With an interval" means ± 1.96 × the main question's bootstrap error.

| Description | When | What it is |
| --- | --- | --- |
| Annual reading | every year (section 8) | the sample and exclusion counts, the v1 alert rate, the outcome rate and the v1 RD in the fiscal year, with an interval |
| Jackknife by fiscal year | interim (3 values: without 2025, without 2026 and without 2027) and final (5 values) | the main question's RD without one fiscal year at a time, with the same deciles, to see whether a single one carries the result (`calculo.jackknife_por_exercicio`) |
| v1 within the deciles of Altman's Z'' | interim and final | simple RD among companies with similar financial health, by the product formula (US-EXP-006 v2); in US-EXP-007, the logit's RD did not hold within these deciles |
| v1 within ROA deciles and, separately, within sales-growth deciles | interim and final | simple RD among companies with similar performance (Kothari, Leone and Wasley, 2005) and among those with similar growth (Collins, Pungaliya and Vijh, 2017) |
| Each part of v1 | interim and final | simple RD of the alert of the M-score, of the DPO and of the implied interest rate, each by the frozen cutoff (`calculo.partes_do_v1`); the M-score's only where it is computable, with the deciles recomputed there and the count beside it |
| The secondary questions within ROA deciles and, separately, within growth deciles | final, outside Holm | R2a by the simple RD and C1 by the coefficient ± 1.96 × error, with no z (`calculo.secundarias_nos_decis_de_desempenho`), to see whether the link is only performance. US-EXP-009 already measured this from 2011 to 2024, and so the answer has to come from fiscal years not yet seen |
| Variant (d) of the M-score (US-EXP-008) | final | the RD of the alert (M > −1.78) within the leverage deciles, with an interval |
| Partial amendment and items (a) and (b) of section 7 | every analysis, by fiscal year; the partial amendment, also in total | counts only |

- **ROA** = net income in t ÷ [(total assets in t + total assets in t−1) ÷ 2] (`calculo.roa`).
- **Sales growth** = (revenue in t − revenue in t−1) ÷ revenue in t−1 (`calculo.crescimento_das_vendas`).
- **The accounts of both** are those of the frozen map, in t and t−1 of the same 10-K: `lucro_liquido` (`NetIncomeLoss`, else `ProfitLoss`) and `receita_liquida`. Without the account, with average assets ≤ 0 or with revenue in t−1 ≤ 0, the company-year is out of that description and is counted (`calculo.nos_decis_de_desempenho`).
- **The counts of the partial amendment** do not use the outcome (`chiocca/eua/emenda_parcial.py`). The original version is the last 10-K filed by the cutoff. Among the company-years that use a 10-K/A, the report counts:
  - those that lack some map account that the original had on the reference date, account by account;
  - those that would leave and those that would enter, under the original, exclusions (4), no revenue, and (5), no computable signal;
  - those that would leave and those that would enter the sample of the three questions, that of the company-years evaluated by v1;
  - those whose original 10-K was filed after the cutoff.
- **Out, also as descriptions,** are v2 and the simple rule. The frozen function `estudo.motores` computes them, but no output carries them, with a test.

## 2. The data and the outcome

- **The reserved data:** the 10-Ks and 10-K/As with a reference date in fiscal years 2025 to 2029; the 8-Ks and 8-K/As filed after 2026-04-30; and the 10-Qs of the same fiscal years. The fiscal year is the year of the reference date.
- **The 10-Qs** enter no question, and their content stays reserved. Only their filing dates count (section 5, item 4).
- **The sources:** the quarters of the Financial Statement Data Sets; EDGAR's `submissions.zip`, with the items of the 8-Ks; and FRED's DFF series up to the end of the last fiscal year, for the reference rate. The SHA-256 of each one goes into `data/confirmacao_eua_manifesto.csv`.
- **The quarters after 2025q4** are downloaded once, on the day of the first analysis that reads them, and reused by their SHA-256.
- **`submissions.zip` and DFF** are downloaded on the day of each calculation, into `data/eua/confirmacao/<analysis>/`, and serve only on that day. A file from another day, or without the SHA-256 in the manifest, is refused, and the refusal goes into the deviations. In Git there are only the manifest and DFF (`dff.csv`).
- **The 68 quarters up to 2025q4** are not downloaded again, and nothing overwrites the study's files. Before each analysis, the rehearsal included, the SHA-256 of each one is checked against `data/eua_manifesto.csv`, whether or not the analysis reads that quarter. If any is missing or does not match, the calculation stops, and this goes into the deviations.
- **The outcome:** the company's first 8-K 4.02 opens an episode, and its 8-K and 8-K/A 4.02 filings in the following 365 days belong to it. Each episode counts once. Company-year t is positive if an episode opens after the cutoff of t and up to 12 months after it.
- **The cutoff** is the last day of the fourth month after the end of the fiscal year (`chiocca.corte.data_corte`). **The window** runs to the last day of the same month of the following year (`estudo.fim_da_janela`). The dates are in section 8.

## 3. The two analyses of the main question

- **When:** the interim with fiscal years 2025 to 2027, after 2029-04-30, and the final with 2025 to 2029, after 2031-04-30.
- **The boundaries** are O'Brien-Fleming's by the Lan-DeMets alpha spending, α(t) = 2 − 2Φ(z₀.₉₇₅ ÷ √t). The test is one-sided, at 5%, for efficacy only, with no futility boundary. Pocock's is not used.
- **The information fraction** is t = observed company-years ÷ planned ones, measured before any count with the outcome. The observed ones are those evaluated by v1, with the public version at the cutoff. The planned ones are **12,084**, the mean per fiscal year from 2020 to 2024 times 5, from the registered result ([`eua_resultado.json`](../eua_resultado.json), `por_exercicio`, `avaliadas_v1`). This number was fixed without looking at any reserved data.
- **At the interim,** c₁ = Φ⁻¹(1 − α(t₁)), with t₁ = observed in 2025 to 2027 ÷ planned.
- **At the final,** the interim's fraction is recomputed: t₁′ = observed in 2025 to 2027 ÷ observed in 2025 to 2029. The boundary c₂ spends all the remaining alpha: P(Z₁ < c₁ and Z₂ ≥ c₂) = 0.05 − α(t₁), with (Z₁, Z₂) bivariate normal and correlation √t₁′ (`poder_sequencial.fronteiras` and `continua_e_rejeita`).
- **If t₁ is 0.95 or above,** the interim does not test, it only describes, and the final uses 1.645, which is Φ⁻¹(0.95) = 1.64485, unrounded. The low fraction is in section 5, item 6.

In the simulation, with the scale correction (the caveats of section 10 of the laboratory apply):

| What | Value |
| --- | ---: |
| Planned t₁ | 0.607 |
| c₁ | 2.262 |
| c₂ | 1.681 |
| Chance of rejecting, with the reference effect | 80.6% |
| Chance of stopping at the interim, with the same effect | 38.8% |
| Chance of rejecting without an effect | 4.0% |

## 4. The frozen definitions

- **The rule:** each definition is called without changing any line. Annex A has each file, with its commit and SHA-256.
- **The tags** are those of the frozen map for v1 (sections 3.1 to 3.1.3 of the study) and those of `us_exp_006_v2.py` for R2a. No new tag enters.
- **The seed** is 20270430, in every draw.
- **The registry:** the confirmation code and the files of annex A go into a SHA-256 registry of their own, before the stamp. From then on, any change to them makes the confirmation refuse to run. New laboratory work goes into new files.

### 4.1 The laboratory files in the registry

- **Only what does the calculation enters.** The calculation imports 18 files of the laboratory: 10 enter, and 8 stay out. What each one does is in the [checklist](us-confirmation-freeze-checklist.md), section 6.
- **Nine do the calculation. The tenth, `reserva.py`, protects the reserve:** it is the only file of the laboratory that opens the US data. Without it in the registry, the reserve would be less protected.
- **The lock of the confirmation itself** (`chiocca/confirmacao_eua/reserva.py`) enters too. It opens those data only after the registration, the stamp and the date of section 8.
- **The stored value:** the calculation takes a single value from a file that stays out, the 5 of `saida.py`, of R2a's "other" sector. The registry stores that 5, and the confirmation also refuses to run if it changes.

## 5. Rules for foreseeable data problems

| Item | If it happens | What is done |
| --- | --- | --- |
| 1 | The XBRL taxonomy changes | The tags of the map and of R2a do not change. An account reported only with a tag outside the map is missing, and the signal that depends on it is not computable. The report shows the coverage of each account, by fiscal year, next to the 2020 to 2024 mean. A drop is a stated limit, and not a reason to change the tag |
| 2 | A tag disappears | The same, with no substitute. If an account of the v1 alert falls below half of that mean in a fiscal year, the report's summary says so next to the result |
| 3 | The SEC files change format | Before each calculation, a check reads only the file names and the headers of the new quarters and of `submissions.zip`, with no data row. If the format changed, an amendment adapts only how the columns are read, never the tags, the rules or the statistics. It is stamped before any number is read |
| 4 | The company delists or stops filing | The company-year enters if it has the public version at the cutoff. Delisting, a merger or the end of filings in the window neither removes it from the sample nor becomes an outcome. The report counts, by fiscal year, those that filed no 10-K, 10-Q or 8-K after the cutoff, only by the form and the date |
| 5 | Some data do not come out on the date | The calculation never comes before the date in section 8. If a quarter or `submissions.zip` is missing, it waits, the files already downloaded stay in the manifest, and the actual date goes into the report. The windows do not change. If the final cannot be calculated by 2032-04-30, it is reported as not done: the interim result, if any, stands alone, and the secondary questions stay untested |
| 6 | The coverage is lower than expected | The design does not change, and the boundaries are recomputed with the observed fraction. The expected one is 0.607 at the interim and 1 at the final. The report shows the observed one and, below the expected one, says that a null with lower coverage says less. Below 0.30, the interim tests all the same. With t₁ below about 0.0565, the alpha spent rounds to zero and c₁ is infinite: the interim tests but cannot stop, and the final spends the whole 5% (c₂ = 1.64485) |
| 7 | FRED stops publishing DFF | The same series from the Federal Reserve's H.15 release comes in, and the switch is recorded as a deviation |
| 8 | The SEC renumbers or changes the 8-K items | A format amendment links the new item to 4.02, by the text of the SEC rule, before any reading of the analysis's 8-Ks |

## 6. Deviations, amendments and publication

- **A deviation** is any difference between what was done and the registered text: a date, a piece of data, a line of code, a rule. Each one goes into the "Deviations" section of the analysis's report, with what, why, when and the expected effect on the result. It also goes, with the commit, into `docs/confirmacao-eua/desvios.json`.
- **Before the first reading of the reserved data,** the 2025 annual one, an amendment may change any rule. It is written in PT and EN, with the reason, approved by Roberto, in a commit of its own, and stamped with OpenTimestamps before the reading.
- **After the first reading,** only a format amendment (section 5, items 3 and 8), stamped before reading the data it affects. None changes the questions, the statistics, the boundaries, the factors, the seed or the definitions of section 4. If such a change is unavoidable, the result is reported under both rules, the registered one as the primary.
- **Publication:** the interim, the final and the annual readings come out in PT and EN, positive or null, within 30 days after each calculation. They stay out of the README and the product until Roberto decides.
- **The files of each analysis** have aggregates only: a complete JSON (`docs/confirmacao-eua/<analysis>.json`) and the report in PT (`docs/confirmacao-eua/<analysis>.md`) and in EN (`docs/en/us-confirmation/<analysis>.md`). Without the registry and the stamp, the code refuses to write into these folders. The rehearsal never writes into them.

## 7. Limitations

The confirmation calls the study's frozen code. For that reason, the [caveats recorded next to the result](../eua-depois-do-resultado.md) (Portuguese) carry over here without correction. The counts are description only, without the outcome. No limitation is tested or changes the questions, the definitions, the boundaries or the code.

**Inherited from the study**

- **(a) Minority interests in leverage (EUA-06e).** Total liabilities is `Liabilities`. If missing, it is liabilities plus equity minus equity including minority interests. If that is missing too, equity without minority interests (`StockholdersEquity`) comes in, and leverage may be larger than under the registered text.
- **(b) The v1 alert is mostly DPO and implied interest rate (EUA-03),** and that is what the main question's RD measures. Section 1.3 measures each part alone.
- **(c) Interest paid (EUA-02).** Operating cash flow is as presented, with interest paid inside, as under US GAAP. The Brazilian v1 moves it to financing. This changes the M-score's TATA: the confirmation does not measure exactly the same v1 as Brazil, and nothing is adjusted.
- **(d) The AAERs (EUA-01).** Does not apply: the deviation was in the universe of v2 and the simple rule, which the confirmation does not have.

The counts of (a) and (b), which each report redoes by fiscal year:

| In the study, from 2011 to 2024 | How many |
| --- | ---: |
| (a) non-financial company-years | 50,255 |
| (a) those that used equity without minority interests | 6,961 |
| (a) of these, those that reported minority interests in another tag | at most 132 |
| (b) non-financial ones with a computable M-score | 16.7% |
| (b) v1 alerts | 4,798 |
| (b) only from DPO | 2,867 |
| (b) only from the implied interest rate | 1,268 |
| (b) only from the M-score | 429 |
| (b) from more than one signal | 234 |

**Of the outcome and of the measures**

- **(e) The outcome is a statement, and not misconduct.** Karpoff, Koester, Lee and Martin (2017) compared the four databases most used in financial misconduct research, among them the Audit Analytics restatement database, with 1,243 cases penalized by the SEC and the DOJ (table below). The outcome's date is that of the 8-K, and not that of a database, but the first revelation may come before it. Many statements come with no charge, and serious cases may never go through an 8-K 4.02.
- **(f) There are undiscovered cases among the negatives.** Dyck, Morse and Zingales (2024, in section 11 of the laboratory) estimate that only about one third of the cases are discovered. The measured precision (the fraction of those in alert with the outcome) is a floor. If the chance of discovery is the same with and without an alert, the measured RD is closer to zero than the true one. If it depends on the alert, the direction of the error is not known.
- **(g) Discovery and financial distress (an interpretation caveat, not a test).** If discovery is higher among companies in distress, part of the link between leverage and the outcome may be about discovery, and not occurrence. The leverage deciles do not separate the two.
- **(h) TATA and the balance-sheet balances (Hribar and Collins, 2002).** Accruals measured from the balance sheet err with acquisitions, discontinued operations and currency translation. TATA does not, because it comes from the cash flow statement: (income from continuing operations − operating cash flow) ÷ total assets (`chiocca/sinais/mscore.py`, function `tata`). Two limitations remain:
  - the operating cash flow used first is the total (`NetCashProvidedByUsedInOperatingActivities`), with the discontinued operations, which income does not have;
  - DSRI, the DPO jump and R2a compare balances with flows, and an acquisition, a sale or the exchange rate changes the balance without the flow. This is our reading: the article does not deal with these signals.

| In the four databases of (e) | From | To |
| --- | ---: | ---: |
| Days between the first public revelation and the record in the database, on average | 109 | 1,008 |
| Events of the database linked to a regulators' charge | 2.6% | 42.6% |
| Events that the database seeks to capture and omits | 13% | 61% |

**Of the version rule**

- **(i) The partial 10-K/A as the version used (EUA-19).** The candidates are the original 10-K and the 10-K/As with "at least one value of a map tag" on the reference date. The last one filed by the cutoff holds, and the values of t and t−1 come only from it. A 10-K/A that carries only part of the statements leaves the other accounts missing, even if the original has them. The error is only toward less data, never toward swapped values. It is not a deviation: it is a limitation of the rule, of medium severity.

**Of what the signals see**

- **(j) The synthetic injection in 2011 to 2024 (US-EXP-010, exploratory, not registered).** A link between v1 and the outcome does not show that v1 detects accrual manipulation in general. This is interpretation only, written before seeing the reserved data:

| Signal | Fictitious revenue through receivables | Expense omitted through current liabilities |
| --- | --- | --- |
| v1 | responded from 1% of assets (+0.62 pp at 1%) | responded only at 10% (+1.83 pp) |
| C1 | responded from 1% (+3.40 pp at 1%) | responded from 1% (+0.28 pp at 1%) |
| R2a | did not respond in the alert's direction | did not respond in the alert's direction: it measures the payables period |

v1 barely sees the omitted expense for two reasons. The M-score is computable in only about a quarter of the company-years (7,472 of the 29,138 eligible). And the DPO jump goes in the opposite direction when the payables tag includes accrued expenses (2,860 of the eligible). The numbers are from [US-EXP-010](lab/results/US-EXP-010-v1.md) ([JSON](../laboratorio/resultados/US-EXP-010-v1.json)). The margin ones do not go in, because they measure the mechanics, and not the signals' sensitivity.

## 8. Calendar

- **By 2027-03-15:** the code ready, tested on synthetic data and in the rehearsal, and this text reviewed by Roberto.
- **By 2027-03-31 (Wednesday):** the text registered, the code frozen and both stamped with OpenTimestamps.
- **After that,** each calculation is done on the first business day after April 30, with the files downloaded on that day:

| Fiscal year | Cutoffs, first to last | The last window closes on | Quarters up to | Calculation date | What is done |
| --- | --- | --- | --- | --- | --- |
| 2025 | 2025-05-31 to 2026-04-30 | 2027-04-30 | 2026q2 | 2027-05-03 (Monday) | 2025 annual reading |
| 2026 | 2026-05-31 to 2027-04-30 | 2028-04-30 | 2027q2 | 2028-05-01 (Monday) | 2026 annual reading |
| 2027 | 2027-05-31 to 2028-04-30 | 2029-04-30 | 2028q2 | 2029-05-01 (Tuesday) | interim (2025 to 2027) and 2027 annual reading |
| 2028 | 2028-05-31 to 2029-04-30 | 2030-04-30 | 2029q2 | 2030-05-01 (Wednesday) | 2028 annual reading |
| 2029 | 2029-05-31 to 2030-04-30 | 2031-04-30 | 2030q2 | 2031-05-01 (Thursday) | final (2025 to 2029), with the secondary questions, and 2029 annual reading |

Until the final, the laboratory's reserve stays in force: no laboratory experiment reads the reserved data.

## 9. The code

### 9.1 The rule

The code is in a package of its own, outside the laboratory (`chiocca/confirmacao_eua/`). It calls the frozen definitions and adds only what is missing. In CI, the tests use only synthetic data, with a hand-built case for each rule. The details are in the [checklist](us-confirmation-freeze-checklist.md).

### 9.2 The parts

1. **The analyses,** with the dates of section 8.
2. **The filings after 2026-04-30,** where the frozen function `itens.entregas` stops: the same reading, with the cutoff date as a parameter. Up to 2026-04-30, both give the same output, with a test.
3. **A reserve per analysis,** which opens only its own fiscal years and dates, and checks again after the reading. At the interim, the fiscal years up to 2027 and the 8-Ks up to 2029-04-30.
4. **The downloads,** only from the date in section 8 on, with the SHA-256 in the manifest.
5. **The calculation and the report** in PT and EN, generated from the JSON, with a test.
6. **The SHA-256 registry,** with a test that fails if anything changes. It also stores the 5 of section 4.1 and three files that the calculation uses: `docs/eua_resultado.json` (the planned ones), `docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json` (the expected fraction) and `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` (the factors 1.08 and 1.06).
7. **The command of each analysis** (`python -m chiocca.confirmacao_eua.comando <analysis>`), one at a time. It refuses to run before the registration, the stamp and the date, without requesting anything from the SEC, and never overwrites a result. It has never run for real.

### 9.3 The rehearsal

The rehearsal, outside CI, runs the whole path with fiscal years 2018 to 2022 in place of 2025 to 2029. They have already been seen: the rehearsal is not evidence, it only checks the code. No reserved data is read. The counts and the RDs of each fiscal year must match those of the registered result and of US-EXP-005, and a difference is explained before the freeze. The rehearsal runs again on the commit to be frozen. The details are in the [checklist](us-confirmation-freeze-checklist.md), section 7.

## 10. References

Citations only: no code or data from these sources enters the repository. The others are in section 11 of the [US laboratory](us-lab.md).

- Hribar, P. and Collins, D. W. (2002). Errors in estimating accruals: implications for empirical research. *Journal of Accounting Research* 40(1):105-134.
- Gow, I. D., Ormazabal, G. and Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.
- Karpoff, J. M., Koester, A., Lee, D. S. and Martin, G. S. (2017). Proxies and Databases in Financial Misconduct Research. *The Accounting Review* 92(6):129-163. DOI `10.2308/accr-51766`.
- Kothari, S. P., Leone, A. J. and Wasley, C. E. (2005). Performance matched discretionary accrual measures. *Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.
- Collins, D. W., Pungaliya, R. S. and Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI `10.2308/accr-51551`.
- Le, O., Macalister, H., Marshall, B. R., Nguyen, N. H., Truong, C., Zhao, Q. and Visaltanachoti, N. (2026). Detecting Accounting Fraud with AI. Working paper, version of 2026-09-15; under peer review, according to Transparently.AI's page. [PDF](https://www.transparently.ai/papers/detecting-accounting-fraud-with-ai.pdf). A similar question: whether a risk score anticipates restatements and SEC proceedings, in 49,267 US firm-years from 2007 to 2024 (p. 1), fiscal years that had already happened. The company does not publish the score's calculation, and one of the authors is affiliated with it (p. 29). Nothing from it changes this plan.

## Annex A. The frozen files

| What | File | Commit | SHA-256 of the file at that commit |
| --- | --- | --- | --- |
| Registry of the US study code | `docs/eua_codigo_congelado.json` | `dd9b662` | `90144581d635f8c9a30529a5e7f4565e534567fc334fbc48ce6b80d525e3d355` |
| The frozen map of the accounts to the us-gaap tags | `chiocca/eua/mapa.py` | `dd9b662` | `978ac768d29f1b0a44c7b7bd9fb20c16b1cd201045a8a7bd8516dac42fe8c374` |
| The sample, the public version at the cutoff, leverage, the signals, the episode and the window | `chiocca/eua/estudo.py` | `dd9b662` | `6440c49a6ede796e51f2b6c3d7e1c2b63201bd939afe1507feb87c652b0f4ffa` |
| The filings and the 8-K items | `chiocca/eua/itens.py` | `dd9b662` | `33e827bf1a7739ca9d680616bdbda5b159daff80be004016d2bb3c4b46a6ee53` |
| v1 (registry of Brazil's study 2) | `docs/estudo_2_codigo_congelado.json` | `dd9b662` | `e2cc43d657370351821c8820218d6e1bb4e6fcbd105888dcbc6e998b0a8f20bf` |
| The bootstrap by company and the RD | `chiocca/v2/estudo2/secundaria.py` | `dd9b662` | `78dc24103da04f150112750d2e965371441baa2698334e33f40f876646531329` |
| The RD within the deciles, the deciles and C1 | `chiocca/laboratorio/eua/us_exp_005.py` | `771813d` | `08eddf85c501b0b4b98875af9fc03554dd53def97a4d02b3e3d11d3c34920c72` |
| C1's logistic regression, with the linearization error (measure (iii) of POWER v2) | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| The bootstrap error that recomputes the deciles | `chiocca/laboratorio/eua/poder_alerta.py` | `a8e47d2` | `94eb5911d14ccdefcf753ad9ffe1625a8f87526404a7d13614b062efeee0fb25` |
| R2a, its tags, the fiscal year × sector alert and Z'' | `chiocca/laboratorio/eua/us_exp_006_v2.py` | `3b52f57` | `527b7f2c449028a5d1ba5f6bb4eccd9a595df3f9967010fe4eea42fc14506a1c` |
| Variant (d) of the M-score | `chiocca/laboratorio/eua/us_exp_008.py` | `0dd7115` | `5a87c5c3acfe63fdf440703329fc78ef6e263d773fbfd920bce9b827592b4de4` |
| The Lan-DeMets boundaries | `chiocca/laboratorio/eua/poder_sequencial.py` | `49c1211` | `fb1e54f2d8eeefe7696230b6df70d16323c360bc561ff8b3cee5e75cbf40dd68` |
| The Holm correction | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| The scale factors | `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` | `1d521d5` | `61ee64a991aa447d5e31c409278795bbe16495ed09b1e4aaec0faf3df3340e84` |

- **The study's** are in its own SHA-256 registry.
- **The laboratory's** are cited by the commit of the result that used them. Three are cited by the current commit: `us_exp_005.py`, `us_exp_006_v2.py` and `us_exp_008.py`. Since the result, only report text changed in them (the difference, definition by definition, is in the [checklist](us-confirmation-freeze-checklist.md), section 6).
- **Ten of the laboratory's enter the registry:** the six of the table plus `us_exp_006.py`, `eua_03.py`, `procedencia.py` and `reserva.py`. What each one does is in the same section.

## Annex B. Who decided what, and when

Claude proposed the draft on 2026-12-08, at Roberto's request (2026-12-07), from section 10 of the laboratory. The decisions below are Roberto's. The long version, with each decision next to its rule, is in [Git's history](https://github.com/robertochiocca/chiocca/blob/d9cf38a3230d01e8c266e354820b908d0181c5a9/docs/en/us-confirmation-preregistration-draft.md).

| When | What was decided |
| --- | --- |
| 2026-12-07 | The two analyses of the main question, with the dates. C1 and R2a as the secondary questions, with Holm at 5%, only at the final, even if the main question stops earlier (the deadline to choose was 2027-02-26). The scale correction, option (a), on the main question only |
| 2026-12-08 | Claude's 12 recommendations, accepted: the name of this file, without the "-draft" at registration; the error of each secondary question; the resamples and the seed; z by the bootstrap's standard deviation, and not by the percentile; the planned company-years; the edge rule; v2 and the simple rule out (on 2026-11-30, they were candidates); the deadline of 2032-04-30; the fiscal years of the rehearsal; publication within 30 days; the package outside the laboratory; and the dates of 2027-03-15 and 2027-03-31 |
| 2026-12-08 | On the same day, Roberto asked for section 7 and for the code, and decided: the mask; the dependence and the other explanations; Holm with a missing p; the interval of the descriptions; the jackknife; the downloads and the lock of the 68 quarters; items 4, 5 and 6 of section 5; the paths of the files; limitations (a) to (d); the three files cited by the current commit; the registry; the command; and the comparison, the outputs and the reference of the rehearsal |
| 2026-12-09 | Limitations (e) to (h) and the descriptions within ROA and sales-growth deciles |
| 2026-12-13 | The version rule stays (EUA-19), with medium severity and the count as description only. The ROA and growth descriptions, with no year-by-year table |
| 2026-12-14 | The v1 evaluation in the count of the partial amendment; the secondary questions within ROA and growth deciles; each part of v1; and item (j), without the margin numbers |
| 2026-12-25 | The reference to Le et al. (2026) |
| 2026-12-31 | The registry freezes, of the laboratory, only what does the calculation, in place of the rule of 2026-12-08, which froze everything the calculation imports. The reserve enters, because without it the data would be less protected |
| 2027-01-01 | The reserve inside the registry, accepted. This short version, requested |
| 2027-01-02 | Two sentences of the long version come back to the text: the one on the remainder that may not even be in the simulation (1.1) and the one on US-EXP-009, which already measured the secondary questions within ROA and growth deciles (1.3) |

**A sentence corrected on 2026-12-08.** The decision of 2026-12-07 said (in Portuguese): "Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do bootstrap sem fator." (In English: "Decision: the scale correction applies only to the main question. The two secondary questions use the bootstrap error with no factor.") The part about "the bootstrap error" was wrong for C1. Each test's own error applies, as in the power simulations: for C1, by linearization; for R2a, by the bootstrap. The rest of the sentence still applies.
