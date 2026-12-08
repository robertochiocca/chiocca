# Draft of the US confirmation pre-registration

> **Draft, not registered: nothing here is frozen or stamped.** Proposed by Claude on 2026-12-08, at Roberto's request (2026-12-07), bringing together section 10 of the [US lab](us-lab.md) and Roberto's decisions up to 2026-12-07; updated with Roberto's decisions of 2026-12-08 (section 10), with the limitations inherited from the registered study (section 7) and with Roberto's decisions of 2026-12-08 on the confirmation code (sections 0, 1.1 to 1.3, 2 to 6 and 11 and annex A). The text, the code and the stamp are registered only with Roberto's approval, by 2027-03-31; until then, this file may change. It does not replace or change the [US study pre-registration](us-preregistration.md) (registered on 2026-11-24) or [its registered draft](us-preregistration-draft.md). The numbers quoted come from the lab results (exploratory, not registered) and from the registered US study result, and the test `tests/test_pre_registro_confirmacao_eua.py` checks those that come from versioned files. The US front stays out of the README and the product. An alert, not an accusation: an 8-K with item 4.02 is a statement that published financial statements should no longer be relied on, and no alert by company is published. Portuguese version: [`docs/pre-registro-confirmacao-eua-rascunho.md`](../pre-registro-confirmacao-eua-rascunho.md).

Basis: the [US study](us-preregistration.md) (registration commit `a527b9eca9ab0f087b04f1c97ed737bc63188456`), [its result](us-results.md), sections 4, 6, 8 and 10 of the [US lab](us-lab.md) and the lab results in `docs/laboratorio/resultados/`.

## 0. Label and scope

- **Label: confirmatory, on the reserved data.** Part of these data is already public (the fiscal-year 2025 10-Ks filed so far and the 8-Ks filed after 2026-04-30), but none of it has been read: the lab reserve (section 4 of the lab) blocks reading any 10-K or 10-Q of fiscal year 2025 onward and any 8-K after 2026-04-30; none of them is read before this text and the code are registered and stamped.
- **Non-financial companies only, aggregates only.** The sample, exclusion, public-version-at-the-cutoff and outcome rules are those of the registered US study (its sections 3 to 5), unchanged, applied to fiscal years 2025 to 2029.
- **No ranking or list of companies by alert** in any document; no published cell with fewer than 5 companies; no investment advice.
- **The mask (Roberto's decisions of 2026-12-08):** in every published report and JSON, a count from 1 to 4 is shown as "fewer than 5", and zero is shown as 0 ("none" in the text); a rate is left out only when its numerator is from 1 to 4, and with a numerator of 0 the rate is 0. The mask protects small cells, and a zero identifies no company.

## 1. The questions (a)

### 1.1 The main question (the only one, with no correction for several questions)

**"The frozen v1 alert is linked to restatements within the leverage deciles."**

- **Population:** the non-financial company-years evaluated by v1, with the public version at the cutoff, in the fiscal years of the analysis (section 2).
- **Alert:** that of the frozen v1 (M-score above −1.78; DPO jump in the top decile of the fiscal year; implied interest rate above the year's average reference rate plus 10 pp; alert when at least one signal fires), by the registered functions, without changing any line (section 4).
- **Leverage deciles:** leverage is total liabilities over total assets (`estudo.alavancagem`, frozen); the decile (1 to 10) is computed within each fiscal year, by a 10-way `qcut` over the rank with the "first" method; a company-year without leverage stays out of the statistic and is counted in the report.
- **Statistic:** the RD within the deciles: in each of the 10 deciles (pooling the fiscal years of the analysis), the outcome rate among the company-years in alert minus the rate among those not in alert; the mean of these RDs, weighted by the number of company-years in each decile; a decile with no company-year in alert or none out of alert is left out and counted in the report (`us_exp_005.dr_nos_decis`).
- **Error:** the standard deviation (with ddof = 1) of the RD within the deciles over 10,000 resamples of a bootstrap by company (each company drawn with replacement, with all its company-years in the analysis), which recomputes the leverage deciles within each resample, with seed 20270430 (`poder_alerta.erro_bootstrap`, the same rule as the simulations that gave the scale factors).
- **z statistic:** z = RD within the deciles ÷ error. **Scale correction (Roberto's decision of 2026-12-07, option (a)):** before the comparison with the boundary, z is divided by **1.08** at the interim and by **1.06** at the final. The factors come from [`PODER-CALIBRACAO-v1.json`](../laboratorio/resultados/PODER-CALIBRACAO-v1.json) (the standard deviations of z without an effect, 1.0784 and 1.0615, rounded to two decimals) and are not estimated again.
- **The dependence the error covers and the one it does not (Gow, Ormazabal and Taylor, 2010; Roberto's decision of 2026-12-08):** (a) the bootstrap by company covers the dependence of the same company over time; (b) the dependence between companies in the same fiscal year (common shocks, such as restatement waves) is not covered by the draw by company, and the standard deviation of z without an effect above 1 in the simulations (1.0784 at the interim and 1.0615 at the final) is compatible with that remainder; (c) the paper's classic solution, clustering also by fiscal year, is not used because the interim will have 3 fiscal years and the final 5, too few groups for a reliable error clustered by fiscal year; the scale correction measured by simulation in 2011 to 2024 is the chosen substitute, for the same reason as the paper's: not letting an underestimated error produce a false positive; (d) the secondary questions remain without a factor, by the decision of 2026-12-08 (section 1.2, which kept the one of 2026-12-07). **Other likely explanations for the deviation, not mutually exclusive (Roberto's decision of 2026-12-08):** (i) the simulation's null redraws the outcome within each fiscal year and leverage decile, after drawing the companies with replacement: it keeps the number of positives in each fiscal year, but not the link between companies in the same fiscal year (in the same sector, for example), so the remainder in (b) may not even be in the simulation; the deviation may come from the bootstrap error itself, an estimate made with few positives among those in alert in each decile (676 positives in 34,984 company-years from 2011 to 2024), which gives z wider tails than the normal's; (ii) Monte Carlo noise: each standard deviation was measured on 500 replicates without an effect, with an error of about 0.034 (the calibration's diagnosis was "anti-conservative", at the limit). If (i) is right, the scale correction does not measure the dependence between companies that fiscal years 2025 to 2029 may have.
- **Decision:** the null hypothesis (no link, RD ≤ 0) is rejected, for efficacy only, if the corrected z is at or above the boundary of the analysis (section 3). If the main question rejects at the interim, its result is settled there: at the final, the main question's RD is only described.
- **Reference, with no predictive value:** +1.45 pp in 2011 to 2024, with a lower bound of +0.98 pp (US-EXP-005); the effect from 2025 on may differ.

### 1.2 The secondary questions: the family {C1, R2a}, with Holm at 5% (Roberto's decision of 2026-12-07)

Both are tested only at the final analysis, with fiscal years 2025 to 2029, **even if the main question stops at the interim**; no earlier reading tests them. **No scale factor** (Roberto's decision of 2026-12-07): the factors were estimated for the statistic of the main question, and the family {C1, R2a} rejected in 3.0% and 3.2% of the replicates without an effect. The pre-registration says that neither of the two, alone, is conclusive.

**Correction of a sentence (Roberto's decision of 2026-12-08).** The original sentence of the 2026-12-07 decision was (in Portuguese): "Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do bootstrap sem fator." (in English: "Decision: the scale correction applies only to the main question. The two secondary questions use the bootstrap error with no factor.") The part about "the bootstrap error" was wrong for C1. Each test's own error applies, as in the power simulations that gave the rates above: for C1, the linearization error (sandwich, clustered by company); for R2a, the bootstrap error by company that recomputes the deciles. The original sentence stays recorded here, not deleted; the part about the scale correction on the main question only still applies.

- **C1, "C1 beats leverage":** C1 is the largest percentile, within the fiscal year, among TATA, DSRI and the DPO jump, as in US-EXP-005; the statistic is the coefficient of the C1 percentile (÷ 100) in a logistic regression with the leverage decile dummies, with the error clustered by company by linearization (sandwich); z = coefficient ÷ error; one-sided p = 1 − Φ(z) (measure (iii) of POWER v2).
- **R2a, "the R2a alert is linked to restatements within the leverage deciles":** R2a = [(payables in t − payables in t−1) − payables in t−1 × (cost in t − cost in t−1) ÷ cost in t−1] ÷ average assets; the alert is the top decile of R2a within fiscal year × sector (2-digit SIC; sectors with fewer than 5 companies with R2a pooled into "other" within the fiscal year), among those evaluated by v1 that have R2a; the direction is that of the larger value. The statistic is the RD within the leverage deciles, with the bootstrap error by company that recomputes the deciles (10,000 resamples, seed 20270430); z = RD ÷ error; one-sided p = 1 − Φ(z).
- **Holm at 5%:** with the two p-values ordered, the one with the smaller p is rejected if it is at most 0.025; only then the other, if its p is at most 0.05.
- **With one of the two p-values missing (Roberto's decision of 2026-12-08):** if one of the two p-values cannot be calculated (for example, a non-finite z), the other secondary question is tested at 0.025 (Bonferroni for the family of 2), and the missing one is reported as not calculated. If both are missing, neither is tested, and both are reported as not calculated.
- **Power, with 5 fiscal years (generated R2a block, section 10 of the lab):** either of the two rejects in 75% of the replicates with an effect in the 2011 to 2024 frame and in 92% in the 2018 to 2024 frame; without an effect, in 3.0% and 3.2%. The caveats of the block apply here.

### 1.3 The descriptions (no test, deciding nothing)

- **The interval of the descriptions (Roberto's decision of 2026-12-08):** RD ± 1.96 × the error of the bootstrap by company that recomputes the deciles (10,000 resamples, seed 20270430), the same error as the main question's; description only, with no test.
- **Variant (d) of US-EXP-008:** the variant (d) M-score alert (M > −1.78) within the leverage deciles, by the same RD, at the final, with the bootstrap interval only as description.
- **The annual readings:** when each fiscal year's window closes (section 8), the sample and exclusion counts, the v1 alert rate, the outcome rate and the v1 RD within the deciles for that fiscal year, with the interval as description. They decide nothing and do not change the design, the number of fiscal years or the questions.
- **Out, also as descriptions (Roberto's decision of 2026-12-08):** v2 and the simple rule, which section 10 of the lab listed among the candidates of 2026-11-30. The frozen engines function (`estudo.motores`) also computes them, but no report, JSON or table of any analysis carries them, and a test checks that both are absent from every output.
- **The counts of the inherited limitations (section 7):** the minority interests in leverage and the composition of the v1 alert, by fiscal year.
- **The Z'' deciles:** the RD of the v1 alert within the deciles of Altman's Z'' (the product formula, as in US-EXP-006 v2), at the interim and at the final, to see whether the link with v1 holds within a measure of financial health (US-EXP-007 showed that the logit's RD did not hold within these deciles).

## 2. The reserved data, the outcome and the dates (b)

- **The reserved data:** the 10-Ks and 10-K/As with a reference date in fiscal years 2025 to 2029 (the fiscal year is the year of the reference date); the 8-Ks and 8-K/As filed after 2026-04-30; and the 10-Qs of the same fiscal years. None of the questions uses the 10-Qs: their content stays reserved and is not read; only their filing dates, which are metadata in `submissions.zip`, enter the count of section 5, item 4.
- **The sources, with the SHA-256 in the confirmation manifest (`data/confirmacao_eua_manifesto.csv`):** the Financial Statement Data Sets quarters up to the second quarter of the year after the last fiscal year of the analysis (which carries the filings up to the last cutoff); EDGAR's `submissions.zip`, with the items field of the 8-Ks; and FRED's DFF series up to the end of the last fiscal year (the reference rate of the implied interest, as in section 3.2 of the registered study).
- **The downloads, two rules (Roberto's decision of 2026-12-08):** (1) only the quarters after 2025q4 are downloaded, once, on the calculation day of the first analysis that reads them, and the following analyses reuse them by the SHA-256 in the manifest; the 68 quarters up to 2025q4 are not downloaded again, and nothing overwrites the registered study's files. (2) `submissions.zip` and DFF are downloaded on the day of each calculation, into a folder of the analysis's own, `data/eua/confirmacao/<analysis>/`. Each analysis's DFF is versioned in Git (`data/eua/confirmacao/<analysis>/dff.csv`), like the study's, with the manifest; `submissions.zip` and the quarters stay out of Git, with the manifest only.
- **The 68-quarter lock (Roberto's decision of 2026-12-08):** before each analysis, the rehearsal included, the SHA-256 of each of the 68 quarters up to 2025q4 is checked against the registered study's manifest (`data/eua_manifesto.csv`), whether or not the analysis reads that quarter. If any is missing or does not match, the calculation stops, and this goes into the deviations (section 6).
- **A file from another day:** `submissions.zip` and DFF serve only the calculation of the day they were downloaded; a file downloaded on another day, or already downloaded without the SHA-256 in the manifest, is refused, and the refusal goes into the deviations (section 6).
- **The outcome:** the 8-K item 4.02 episode of section 5 of the registered study (the company's first 8-K 4.02 opens an episode; its 8-K and 8-K/A 4.02 filings in the following 365 days belong to it; each episode counts once). Company-year t is positive if an episode opens after the cutoff of t and up to 12 months after it.
- **The cutoff and the window:** the cutoff is the last day of the fourth month after the end of the fiscal year (`chiocca.corte.data_corte`); the window runs to the last day of the same month of the following year (`estudo.fim_da_janela`). Since the fiscal year is the year of the reference date, the cutoffs of a fiscal year t run from t-05-31 (fiscal year ending in January of t) to (t+1)-04-30 (ending in December), and the last window closes on (t+2)-04-30.

| Fiscal year | cutoffs, first to last | the last window closes on | Financial Statement Data Sets up to | role |
| --- | --- | --- | --- | --- |
| 2025 | 2025-05-31 to 2026-04-30 | 2027-04-30 | 2026q2 | annual reading (description) |
| 2026 | 2026-05-31 to 2027-04-30 | 2028-04-30 | 2027q2 | annual reading (description) |
| 2027 | 2027-05-31 to 2028-04-30 | 2029-04-30 | 2028q2 | interim (2025 to 2027) and annual reading |
| 2028 | 2028-05-31 to 2029-04-30 | 2030-04-30 | 2029q2 | annual reading (description) |
| 2029 | 2029-05-31 to 2030-04-30 | 2031-04-30 | 2030q2 | final (2025 to 2029) and annual reading |

## 3. The sequential design (c)

- **Two analyses of the main question:** the interim with fiscal years 2025 to 2027, after 2029-04-30, and the final with 2025 to 2029, after 2031-04-30 (Roberto's decision of 2026-12-07).
- **Boundaries:** O'Brien-Fleming by the Lan-DeMets alpha spending, α(t) = 2 − 2Φ(z₀.₉₇₅ ÷ √t), one-sided 5%, for efficacy only, with no futility boundary. Pocock stays only as a comparison in the text.
- **The information fraction, measured without the outcome:** t = observed company-years ÷ planned company-years. Observed: the company-years evaluated by v1, with the public version at the cutoff, in fiscal years 2025 to 2027, counted before any count with the outcome. Planned: **12,084**, the mean of company-years evaluated by v1 per fiscal year from 2020 to 2024 times 5, from the registered US study result ([`eua_resultado.json`](../eua_resultado.json), `por_exercicio`, `avaliadas_v1`), fixed now, without looking at any reserved data.
- **The boundaries recomputed with the observed fraction:** at the interim, c₁ = Φ⁻¹(1 − α(t₁)), with t₁ observed. At the final, the interim fraction is recomputed with the company-years observed in the 5 fiscal years, t₁′ = observed in 2025 to 2027 ÷ observed in 2025 to 2029, and the final boundary c₂ spends all the remaining alpha, given that the interim did not stop: P(Z₁ < c₁ and Z₂ ≥ c₂) = 0.05 − α(t₁), with (Z₁, Z₂) bivariate normal with correlation √t₁′ (`poder_sequencial.fronteiras` and `continua_e_rejeita`). With the simulation's planned fraction (0.607), c₁ = 2.262 and c₂ = 1.681.
- **An edge rule (Roberto's decision of 2026-12-08):** if t₁ is 0.95 or above (coverage well above plan), the interim does not test, it only describes, and the final uses the 1.645 boundary, which is Φ⁻¹(0.95) = 1.64485, unrounded.
- **The scale correction, on the main question only:** the interim z is divided by 1.08, and the final z by 1.06, before the comparison with c₁ and c₂ (section 1.1).
- **Power of the design, by simulation (section 10 of the lab):** 80.6% with the correction, with a 38.8% chance of stopping at the interim, at the reference effect; without an effect, 4.0%. The caveats of the calibration block apply here.

## 4. The frozen definitions, cited by commit and SHA-256 (d)

Each definition is called without changing any line. The registered study's files are in its SHA-256 registry; the lab's are cited by the commit of the result that used them, except `us_exp_005.py`, `us_exp_006_v2.py` and `us_exp_008.py`, cited by the current commit (Roberto's decision of 2026-12-08): since the result commit, their diff changed only report text (annex A), and the functions the confirmation calls give the same output at both commits, on synthetic data (`tests/test_confirmacao_eua_equivalencia.py`).

| What | File | Commit | SHA-256 of the file at that commit |
| --- | --- | --- | --- |
| Registry of the US study code | `docs/eua_codigo_congelado.json` | `dd9b662` | `90144581d635f8c9a30529a5e7f4565e534567fc334fbc48ce6b80d525e3d355` |
| The frozen map of the accounts to the us-gaap tags | `chiocca/eua/mapa.py` | `dd9b662` | `978ac768d29f1b0a44c7b7bd9fb20c16b1cd201045a8a7bd8516dac42fe8c374` |
| The sample, the public version at the cutoff, leverage, the signals, the episode and the window | `chiocca/eua/estudo.py` | `dd9b662` | `6440c49a6ede796e51f2b6c3d7e1c2b63201bd939afe1507feb87c652b0f4ffa` |
| The filings and the 8-K items | `chiocca/eua/itens.py` | `dd9b662` | `33e827bf1a7739ca9d680616bdbda5b159daff80be004016d2bb3c4b46a6ee53` |
| v1 (registry of Brazil's study 2) | `docs/estudo_2_codigo_congelado.json` | `dd9b662` | `e2cc43d657370351821c8820218d6e1bb4e6fcbd105888dcbc6e998b0a8f20bf` |
| The bootstrap by company and the RD | `chiocca/v2/estudo2/secundaria.py` | `dd9b662` | `78dc24103da04f150112750d2e965371441baa2698334e33f40f876646531329` |
| The RD within the deciles, the deciles and C1 | `chiocca/laboratorio/eua/us_exp_005.py` | `771813d` | `08eddf85c501b0b4b98875af9fc03554dd53def97a4d02b3e3d11d3c34920c72` |
| Measure (iii) of C1 (logistic regression with the linearization error) | `chiocca/laboratorio/eua/poder.py` | `a8e47d2` | `cf8ac7495bd7c4fa04d3584ac04acf37dc1794099eba7c8353bc29f989503ed4` |
| The bootstrap error that recomputes the deciles | `chiocca/laboratorio/eua/poder_alerta.py` | `a8e47d2` | `94eb5911d14ccdefcf753ad9ffe1625a8f87526404a7d13614b062efeee0fb25` |
| R2a, its tags, the fiscal year × sector alert and Z'' | `chiocca/laboratorio/eua/us_exp_006_v2.py` | `3b52f57` | `527b7f2c449028a5d1ba5f6bb4eccd9a595df3f9967010fe4eea42fc14506a1c` |
| Variant (d) of the M-score | `chiocca/laboratorio/eua/us_exp_008.py` | `0dd7115` | `5a87c5c3acfe63fdf440703329fc78ef6e263d773fbfd920bce9b827592b4de4` |
| The Lan-DeMets boundaries | `chiocca/laboratorio/eua/poder_sequencial.py` | `49c1211` | `fb1e54f2d8eeefe7696230b6df70d16323c360bc561ff8b3cee5e75cbf40dd68` |
| The Holm correction | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| The scale factors | `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` | `1d521d5` | `61ee64a991aa447d5e31c409278795bbe16495ed09b1e4aaec0faf3df3340e84` |

- **The tags:** those of the frozen map for v1 (sections 3.1 to 3.1.3 of the registered study) and those of R2a in `us_exp_006_v2.py` above. No new tag enters, not even to cover a tag that the new taxonomy replaces (section 5).
- **The seed:** 20270430, in every draw.
- **The confirmation code** (section 9) goes into a SHA-256 registry of its own, with these files and with all the lab files that the calculation calls and everything they import (Roberto's decision of 2026-12-08), before the stamp. From the freeze on, those lab files do not change, and new lab work goes into new files (section 2 of the [US lab](us-lab.md)).

## 5. Rules written now for foreseeable data problems (e)

1. **XBRL taxonomy change from 2025 on.** The tags of the map and of R2a do not change. An account that the company starts to report only with a tag outside the map is missing, and the signal that depends on it is not computable, by the frozen rules. The report shows, by fiscal year, the coverage of each map account next to the 2020 to 2024 mean; a drop is a stated limit, never a reason to change the tag.
2. **Tags that disappear.** The same rule: no substitute; the coverage goes into the report. If an account needed for the v1 alert falls below half of its 2020 to 2024 coverage in a fiscal year, the report says so in the summary, next to the result.
3. **Change in the format of the SEC files.** Before each calculation, a format check reads only the file names and the header lines of the new quarters and of `submissions.zip`, with no data row, like the format readings of the registered study. If the format changed, a format amendment (section 6) adapts only how the columns are read, never the tags, the rules or the statistics, and is stamped before any number is read.
4. **Companies that delist or stop filing.** The company-year enters if it has the public version at the cutoff, as in the registered study; delisting, a merger or the end of filings during the window neither removes it from the sample nor becomes an outcome: only an 8-K 4.02 episode in the window makes it positive. The report counts, by fiscal year, the company-years whose company filed no 10-K, 10-Q or 8-K after the cutoff. The count reads from `submissions.zip` only the form and the date of each filing, which are metadata, without opening the content of any of them (Roberto's decision of 2026-12-08).
5. **Windows that do not close on the date.** The calculation never comes before the date in the table (section 8); if the data covering the whole window are not available on the day (a Financial Statement Data Sets quarter not published, `submissions.zip` offline), the calculation waits until they are, and the actual date goes into the report. A quarter not yet published makes the download fail: the files already downloaded stay in the manifest, and the calculation waits until the quarter comes out (Roberto's decision of 2026-12-08). The windows do not change. If the final cannot be calculated by 2032-04-30, it is reported as not done: the interim result, if any, stands alone, and the secondary questions stay untested.
6. **Lower coverage than expected.** The design does not change: the information fraction measures the coverage, and the boundaries are recomputed with it (section 3). The report shows the observed fraction and says, in words, that a null with lower coverage says less. The expected fraction, against which the observed one is compared, is 0.607 at the interim (the simulation's planned fraction) and 1 at the final; the sentence appears when the observed fraction is below the expected one (Roberto's decision of 2026-12-08). If the interim fraction is below 0.30, the interim tests all the same (the O'Brien-Fleming boundary is high and spends little alpha). With a fraction so low that the alpha spent rounds to zero in the calculation (t₁ below about 0.0565), the boundary c1 is infinite: the interim tests but cannot stop, and the final spends the whole 5% (c2 = 1.64485); this reading of the limit came out of the rehearsal's synthetic test (Roberto's decision of 2026-12-08).
7. **The DFF series.** Downloaded from FRED on the day of the calculation; if FRED stops publishing it, the same series from the Federal Reserve's H.15 release, with the switch recorded as a deviation.
8. **Item 4.02.** If the SEC renumbers or changes the 8-K items, a format amendment links the new item to 4.02 by the text of the SEC rule, before any reading of the analysis's 8-Ks.

## 6. Deviations and amendments (f)

- **A deviation** is any difference between what was done and this text, once registered: a date, a data source, a line of code, a rule. Each deviation goes into the "Deviations" section of the report of the analysis where it happened, with what, why, when and the expected effect on the result, and into a versioned JSON record, with the commit.
- **An amendment before any reading of the reserved data** (up to the 2025 annual reading): written in PT and EN, with the reason, approved by Roberto, in a commit of its own and stamped with OpenTimestamps before the reading. It may change any rule.
- **After the first reading of the reserved data:** only format amendments (section 5, items 3 and 8), stamped before reading the data they affect. No amendment changes the questions, the statistics, the boundaries, the factors, the seed or the definitions of section 4. If such a change is unavoidable, the result is reported under both rules, the registered one as primary.
- **Publication of every result:** the interim, the final and the annual readings are published in PT and EN, positive or null, within 30 days after each calculation, outside the README and the product until Roberto decides.
- **The paths (Roberto's decision of 2026-12-08):** a single, complete JSON per analysis, with aggregates only, and its PT report in `docs/confirmacao-eua/` (`<analysis>.json` and `<analysis>.md`), and the EN report in `docs/en/us-confirmation/` (`<analysis>.md`); the deviations record in `docs/confirmacao-eua/desvios.json`, created empty at the freeze. None of these files is created before the freeze: the code refuses to write into these folders before the registry with the stamp, and the rehearsal never writes into them.

## 7. Limitations inherited from the registered study

The US study code is frozen (section 4), and the confirmation calls it without changing any line: the caveats recorded next to the result, in [`eua-depois-do-resultado.md`](../eua-depois-do-resultado.md) (Portuguese), carry over to the confirmation without correction (Roberto's decision of 2026-12-08). The counts below are description only, without the outcome: none is a test, and none changes the questions. A count from 1 to 4 company-years is shown as "fewer than 5", and zero as 0.

- **(a) Minority interests in leverage (EUA-06e).** Leverage, which defines the deciles of the main question and of the secondary questions, uses the frozen map's total liabilities: `Liabilities`; if missing, liabilities plus equity minus equity including minority interests; if that is missing too, the alternative, liabilities plus equity minus equity without minority interests (`StockholdersEquity`), which can put the minority interests into liabilities and make leverage larger than under the registered text. In the registered study, from 2011 to 2024, the alternative was used in 6,961 of the 50,255 non-financial company-years, and at most 132 of them reported minority interests in another tag. In each analysis, the report counts, by fiscal year, the company-years where the alternative was used, by the source of total liabilities that the frozen map returns.
- **(b) The M-score coverage and the composition of the v1 alert (EUA-03).** In the registered study, the M-score was computable in 16.7% of the non-financial company-years from 2011 to 2024, and the US v1 alert came almost entirely from the DPO jump and the implied interest rate: of the 4,798 alerts, 2,867 only from DPO, 1,268 only from the implied interest rate, 429 only from the M-score and 234 from more than one signal. The main question's RD therefore measures mostly DPO and the implied interest rate. In each analysis, the report counts, by fiscal year, the company-years with a computable M-score and how many alerts come from each signal: only the M-score, only DPO, only the implied interest rate and more than one.
- **(c) Interest paid (EUA-02).** The frozen map's interpretation applies: operating cash flow is as presented, with interest paid inside, as under US GAAP, without the Brazilian v1 adjustment, which moves it to financing. This changes TATA, which enters the M-score: the confirmation does not measure exactly the same v1 as Brazil, and nothing is adjusted.
- **(d) The AAER description (EUA-01).** Does not apply: the deviation was in the universe of v2 and the simple rule in the description of the AAER cases, which the confirmation does not have, and it does not touch the 8-K item 4.02 episode or its code.

## 8. Calendar (g)

| Date | Step |
| --- | --- |
| 2027-02-26 (Friday) | The lab candidates chosen (done on 2026-12-07: C1 and R2a as secondary questions). |
| by 2027-03-15 (Roberto's decision of 2026-12-08) | The confirmation code ready, tested on synthetic data and in the rehearsal (section 9), and this text reviewed by Roberto. |
| by 2027-03-31 (Wednesday) | The text registered (the registration commit), the code frozen (the SHA-256 registry) and both stamped with OpenTimestamps. |
| 2027-05-03 (Monday) | 2025 annual reading (description): the first business day after 2027-04-30; download `submissions.zip`, the quarters up to 2026q2 and DFF on that day. |
| 2028-05-01 (Monday) | 2026 annual reading (description); quarters up to 2027q2. |
| 2029-05-01 (Tuesday) | The interim (2025 to 2027) of the main question and the 2027 annual reading; quarters up to 2028q2. |
| 2030-05-01 (Wednesday) | 2028 annual reading (description); quarters up to 2029q2. |
| 2031-05-01 (Thursday) | The final (2025 to 2029): the main question, if it did not stop, the secondary questions with Holm and the descriptions; quarters up to 2030q2. |

Until the final, the lab reserve stays in force: no lab experiment reads the reserved data.

## 9. Plan for the confirmation code

### 9.1 What already exists and can be reused

- **From the registered study (frozen):** reading the quarters with the fiscal-year filter before opening the numbers (`estudo.le_trimestre`, which takes the fiscal years as a parameter), the public version at the cutoff (`estudo.versoes`), the company-years (`estudo.empresa_anos`, with the DFF series as a parameter), the engines (`estudo.motores`), leverage, the episode (`estudo.episodios`, with the last date as a parameter), the window (`estudo.fim_da_janela`) and the outcome (`estudo.desfecho`), and study 2's bootstrap by company.
- **From the lab:** the RD within the deciles, the deciles and C1 (`us_exp_005`), the logistic regression with the linearization error (`poder`), the bootstrap error that recomputes the deciles (`poder_alerta`), R2a and Z'' (`us_exp_006_v2`), variant (d) (`us_exp_008`), the boundaries (`poder_sequencial`), Holm (`poder_r2a`), provenance and the manifest (`procedencia`), and the reserve (`reserva`), which today filters only up to 2024.

### 9.2 What is missing

1. **A package of its own, outside the lab (`chiocca/confirmacao_eua/`, Roberto's decision of 2026-12-08),** which calls the functions above without changing any line of them and adds only what is missing.
2. **Reading the filings after 2026-04-30:** `itens.entregas` (frozen) discards every filing after 2026-04-30 by a constant, and the quarters of `fsds.TRIMESTRES` go up to 2025q4. The confirmation needs a reader with the cutoff date as a parameter, with a test showing output identical to the frozen one with the 2026-04-30 limit (on synthetic data, in CI, and on the local `submissions.zip` of the single calculation, outside CI).
3. **A reserve per analysis:** each analysis opens only its own fiscal years and dates (for example, at the interim, the fiscal years up to 2027 and the 8-Ks up to 2029-04-30) and refuses the rest, with the check after reading, like the lab reserve.
4. **Dated downloads:** `submissions.zip`, the quarters and DFF downloaded only from the date in the table of section 8 (refused before), with the SHA-256 in the manifest.
5. **The information fraction, the boundaries, the scale correction and the decision** of the main question; Holm at the final; the descriptions; the counts of the inherited limitations (section 7); and the PT and EN report generated from the JSON, with a test.
6. **The confirmation's SHA-256 registry** and the test that fails on any change, like `tests/test_eua_congelado.py`.

### 9.3 How to test it with 2011 to 2024 data only

- **In CI:** synthetic data only, with a hand-built case for each rule (the window, the episode, the fraction, the boundaries, the correction, Holm, the reserve's refusal), like the hand-calculated example of the registered study.
- **The rehearsal, outside CI:** the whole pipeline with fiscal years 2018 to 2022 in place of 2025 to 2029, shifting everything by 7 years: the interim with 2018 to 2020 "after 2022-04-30", with only the quarters up to 2021q2 and the 8-Ks up to 2022-04-30; the final with 2018 to 2022 "after 2024-04-30", with the quarters up to 2023q2 and the 8-Ks up to 2024-04-30; the planned company-years by the 2013 to 2017 mean times 5. The 2018 to 2022 data have already been seen in the lab and in the registered result: the rehearsal's numbers are not evidence and only check the code. The rehearsal's company-year counts and RDs by fiscal year must match those of the registered result and of US-EXP-005 in the same fiscal years; any difference is explained before the freeze. By design, each fiscal year's company-years and those without a public version count only the filings within the analysis's quarters and are not comparable with a later reading, which opens more quarters (Roberto's decision of 2026-12-08; in the rehearsal, the differences against the registered result, which opened all quarters up to 2025q4, were explained this way, and the assessed sample did not change).
- **No reserved data is read before the registration and the stamp:** the rehearsal uses only the files already downloaded (the 68 quarters up to 2025q4, with the SHA-256 checked against the study's manifest, the `submissions.zip` of the single calculation and the study's DFF), through the confirmation reserve (`chiocca.confirmacao_eua.reserva`), which refuses the rehearsal any fiscal year from 2025 on, any 8-K after 2026-04-30 and any quarter after 2025q4, like the lab reserve.
- **The rehearsal's outputs (Roberto's decision of 2026-12-08):** aggregates only. Each analysis's full outputs stay outside Git; in Git, only the comparison summary and a short report, in PT and EN, labeled "code rehearsal, not a result" (`python -m chiocca.confirmacao_eua.ensaio`). The coverage reference of section 5 (the 2020 to 2024 mean) is computed before the rehearsal, with real data and fiscal years only up to 2024, and is versioned.
- **Deadline:** the code ready, frozen and stamped together with the text by 2027-03-31.

## 10. Roberto's decisions of 2026-12-08

On 2026-12-08, Roberto accepted Claude's 12 recommendations; below, each decision and what was chosen.

1. **The name of this file:** `docs/pre-registro-confirmacao-eua-rascunho.md`, with the EN at `docs/en/us-confirmation-preregistration-draft.md`; at registration, without the "-rascunho"/"-draft".
2. **The error of the secondary questions:** linearization (sandwich, clustered by company) for C1 and the bootstrap by company that recomputes the deciles for R2a, as in the power simulations. The 2026-12-07 sentence about "the bootstrap error" was wrong for C1; the correction, with the original sentence, is in section 1.2.
3. **The resamples:** 10,000, with seed 20270430, for the main question and R2a.
4. **The main question's z statistic:** by the bootstrap standard deviation, not by the percentile.
5. **The planned company-years:** 12,084, the 2020 to 2024 mean times 5.
6. **The fraction's edge rule:** with t₁ at 0.95 or above, the interim only describes, and the final uses the 1.645 boundary.
7. **v2 and the simple rule:** they stay out, also as descriptions.
8. **The final deadline for late data:** 2032-04-30.
9. **The rehearsal:** with fiscal years 2018 to 2022 and the planned count by the 2013 to 2017 mean times 5 (section 9.3).
10. **Publication:** every result, positive or null, in PT and EN, within 30 days after each calculation.
11. **Where the code lives:** the package `chiocca/confirmacao_eua/`, outside the lab, because the lab is exploratory.
12. **The dates:** the code and the text ready for Roberto's review by 2027-03-15; the registration, the freeze and the stamp by 2027-03-31.

On the same date, Roberto asked for section 7 (the limitations inherited from the registered study) and for the confirmation code, starting with the list in section 9.2.

## 11. References

Citations only: no code or data from these sources enters the repository. The lab references are in section 11 of the [US lab](us-lab.md).

- Gow, I. D., Ormazabal, G. and Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.

## Annex A. The lab files cited by the current commit (section 4)

Roberto's decision of 2026-12-08. For each file, the diff since the result commit, definition by definition at the top level of the file, by the syntax tree: everything that changed only produces the short report or the later note, and nothing the confirmation calls changed, nor what those definitions use inside the file. The test `tests/test_confirmacao_eua_equivalencia.py` rebuilds this table from Git and checks that the functions called by the confirmation give the same output at both commits, on synthetic data.

| File | Result commit | Current commit | Lines | What changed (report text only) | What the confirmation calls (the same at both commits) |
| --- | --- | --- | --- | --- | --- |
| `us_exp_005.py` | `e664e85` | `771813d` | +175 −1 | the module docstring, `__doc__` (the use of the option for the later note); `gera_documentos`, which now writes the short report; the `__main__` block, with the later note; and, new, `RELATORIOS`, `_lista`, `premissas_da_leitura`, `relatorio`, `NOTA_HISTORICO`, `COMANDO_DA_NOTA`, `nota_do_historico` and `le_nota` | `decis` and `dr_nos_decis` |
| `us_exp_006_v2.py` | `c8e40fe` | `3b52f57` | +121 −2 | one line of the text of `documento` (the name of the unit in the note on "other"); `gera_documentos`, which now writes the short report; and, new, `RELATORIOS`, `DR_REGISTRADA_DO_V1`, `ORDEM_DA_PARTE_A`, `premissas_da_leitura` and `relatorio` | `r2a`, `z2`, `RETIDOS`, `EBIT` and `IMPOSTO` |
| `us_exp_008.py` | `7ae0257` | `0dd7115` | +123 −1 | `gera_documentos`, which now writes the short report; and, new, `RELATORIOS`, `_cel`, `premissas_da_leitura` and `relatorio` | `calcula_variantes`, `CANDIDATAS` and `TAGS` |
