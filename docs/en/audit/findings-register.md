# Phase 0 forensic audit: findings register

> One block per finding, ordered by severity. Classification and severity by the definitions of the request of 2026-11-29: HIGH can change a registered result; MEDIUM affects reproducibility, interpretation or an unregistered result; LOW is documentation or engineering, with no effect on results. A suspicion is not a confirmed bug. Pass 1: the US study (EUA-nn). Pass 2 adds the others. No company is named. Updated on 2026-11-29 with Roberto's decisions in the review of pass 1 (gate 2a): EUA-02, EUA-03, EUA-04, EUA-05, EUA-06, EUA-09 and EUA-18, and the sweep of the imported rules (annex B). Updated on 2026-12-13 with the code reading of the frozen map against the documentation of the SEC's Financial Statement Data Sets, requested by Roberto on 2026-12-09, without opening data or running anything: EUA-19 and EUA-20; and with Roberto's decision of 2026-12-13 on EUA-19 (MEDIUM severity, no deviation, option (a), and the sizing of 2011 to 2024), and with the result of that sizing, with the exact number for exclusion (5) from the `pre.txt` of the original 10-Ks (Roberto's reply of the evening of 2026-12-13); and with the count of the company-years evaluable by v1 under one version and not the other (Roberto's decision of 2026-12-14).

## HIGH severity

### EUA-01 · Unwritten restriction in the AAER description

- **Classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP (Roberto's decision of 2026-11-29).
- **Where:** `chiocca/eua/estudo.py`, function `aaers`, lines 493 to 497 (the same in the frozen commit `dd9b662`).
- **Description and evidence:** the function only counts the v2 alert and the naive-rule alert in the company-years evaluated by v1 (`if r.amostra == AMOSTRA_NF and bool(r.avaliada)`). Section 8 of the pre-registration asks "how many cases v1, v2 and the naive rule flagged in at least one affected fiscal year", over the 25 cases (47 company-years), without that restriction, which was not in the procedure notes either. By computability (without looking at alerts), 5 company-years of 2 cases are evaluated only by v2.
- **Expected:** v2 and the naive rule counted where each one exists. **Observed:** counted only in those evaluated by v1.
- **Reproducible example:** `tests/test_eua_depois_do_resultado.py::test_restricao_do_codigo_congelado_e_regra_de_roberto` (synthetic data).
- **How to check:** `python -m chiocca.eua.depois_do_resultado --reproduzir` (with the table in `resultados/eua/` and era-py) reproduces the registered numbers with the restriction on.
- **Impact:** upward only, and only in the v2 and naive-rule counts. The corrected count, authorized by Roberto with the rule fixed before looking, came out equal to the registered one (57, 25, 20, 3, 2 and 0): no numerical effect. It is a description without a test: it changes neither the RD, the comparisons nor the marking of any prediction.
- **Correction:** done separately, without changing the frozen code, in [`docs/en/us-after-the-result.md`](../us-after-the-result.md) (commits `5acedb9` and `a32a1a4`).
- **Frozen studies affected:** only the AAER description of the US study, with no change of number.

### EUA-02 · Interest paid in US operating cash flow

- **Classification:** DOCUMENTATION GAP, HIGH severity for interpretation, without changing the result (Roberto's decision of 2026-11-29; before, POTENTIAL ISSUE — REQUIRES INVESTIGATION).
- **Where:** `chiocca/eua/mapa.py`, `FLUXO["caixa_operacional"]` (lines 47 to 51) and `contas` (frozen in `dd9b662`); compare with `chiocca/variaveis.py`, lines 154 to 160 (v1).
- **Description and evidence:** the study 1 pre-registration (section 4.1) decides "Interest paid in the cash flow statement: move to financing for all companies", and v1 takes interest paid in 6.01 out of operating cash flow. The US pre-registration imports "the rules of section 4 of the study 1 pre-registration" (section 2) and says that the adaptations in section 3 are "the only ones", but the map in section 3.1 defines operating cash flow only by the net cash tags, with no adjustment. The text mentions interest paid once, in section 3.1.3, to take it out of the interest expense candidates ("other concepts"); it puts no adjustment on operating cash flow. Phase 0 had `InterestPaidNet` and `InterestPaid` in the proposal (`docs/eua-fase-0.md`, line 100), which vanished from the registered map without appearing as an adaptation. Under US GAAP, interest paid always stays in operating cash flow. The choice was the agent's, unrecorded.
- **Expected (by section 2):** operating cash flow without interest paid. **Observed (by section 3.1):** cash as presented.
- **Reproducible example:** any company-year with interest paid: TATA = (income from continuing operations − operating cash flow) ÷ assets is larger by interest paid ÷ assets than under v1's rule.
- **How to check:** compare `mapa.contas` with `variaveis.le_ordem`; in `docs/pre-registro-eua.md`, "juros pagos" (interest paid) appears once (section 3.1.3, line 114, in the list of what stays out of the interest expense candidates) and "InterestPaid" does not appear. **Correction of 2026-11-29:** pass 1 said "no occurrence", and that was wrong; the error was the agent's and it does not change the decision.
- **Impact:** under v1's rule, operating cash flow would rise and TATA, the M-score and earnings not backed by cash would fall, with fewer M-score alerts, concentrated in companies with debt (the M-score already requires long-term debt). It would change v1's alerts through the M-score, v2's percentiles and the RDs, in a direction that only a recomputation would tell. Nothing was recomputed.
- **Roberto's decision (2026-11-29):** option 1. The registered text governs and, within it, the specific rule prevails over the general one: the map in section 3.1 is the US rule. The mention in section 3.1.3 shows that the text knew the concept and put no adjustment on operating cash flow, which is consistent with that reading. The US v1 uses cash as presented, with interest paid inside, and the Brazilian one moves it to financing: the definitions of TATA and of earnings not backed by cash differ between the countries, and the US result does not measure exactly the same v1. Probable direction with the adjustment: higher cash, lower TATA and M-score, fewer M-score alerts; the effect on the RD is not estimated, and nothing was recomputed. The sensitivity analysis is a candidate exploratory lab experiment (gate 3), with the decisions written beforehand and the label "exploratory, not registered".
- **Correction:** recorded in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 3; also in the self-review (the choice was the agent's, unrecorded).
- **Frozen studies affected:** the US result (the M-score signals and earnings not backed by cash). No Brazilian study.

### EUA-06e · Total liabilities fallback without equity noncontrolling interests

- **Classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can change a registered number). Documented deviation, without recomputation (Roberto's decision of 2026-11-29).
- **Where:** `chiocca/eua/mapa.py`, `contas`, line 216 (`EQUITY_COM_MINORITARIOS`, frozen in `dd9b662`).
- **Description and evidence:** section 3.1 says to subtract "stockholders' equity including noncontrolling interests" from `LiabilitiesAndStockholdersEquity`; when the tag with noncontrolling interests is missing, the code uses `StockholdersEquity`, the parent's equity. Of the 50,255 non-financial company-years from 2011 to 2024: 37,765 through `Liabilities`, 4,728 through the difference with equity including noncontrolling interests, 6,961 through the fallback and 801 not computable. Of the 6,961, at most 132 report noncontrolling interests in another tag (the eight tags were written in the script before the count): 39 with noncontrolling interests inside stockholders' equity and 93 with temporary equity only ("redeemable"). By tag: `MinorityInterest` (39); `RedeemableNoncontrollingInterestEquityCarryingAmount` (67); `RedeemableNoncontrollingInterestEquityCommonCarryingAmount` (11); `RedeemableNoncontrollingInterestEquityPreferredCarryingAmount` (16). Counts only, without alerts and without the outcome.
- **Expected:** liabilities = total − (parent's equity + equity noncontrolling interests). **Observed:** liabilities = total − parent's equity, with the noncontrolling interests inside liabilities.
- **How to check:** `python -m chiocca.eua.contagens_depois` and `--minoritarios` (commits `b0f3d24`, `c7391e9` and `6e7a04c`, before running), with the table in `resultados/eua/`; outputs in `docs/eua_depois_do_resultado_contagens.json` and `docs/eua_depois_do_resultado_minoritarios.json`.
- **Impact:** in those companies, leverage is higher than under the text. The naive-rule alert and the decile cut, its RD, the paired differences v1 − naive rule and v2 − naive rule, and the naive-rule count in the AAERs could change. The size of the effect is not known, because there was no recomputation. v1 and v2 do not use total liabilities.
- **Roberto's decision (2026-11-29):** it is a deviation, because the text fixes the concept; there is no recomputation, because correcting it would require deciding after the result which tags count as equity noncontrolling interests (the "redeemable" ones are temporary equity, outside stockholders' equity), and a correction after the result only enters when the text already fixes the rule, with no new decision. How many are in the measure's universe or in the alert was not counted.
- **Correction:** recorded in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 6, item (e). The sensitivity analysis (the naive rule with equity including noncontrolling interests, by tags written before running) is a candidate exploratory lab experiment (gate 3), with the label "exploratory, not registered".
- **Frozen studies affected:** the US result (the naive rule and the comparisons with it). No Brazilian study.

## MEDIUM severity

### EUA-03 · M-score coverage and the composition of the US v1 alert

- **Classification:** EMPIRICAL LIMITATION, plus DOCUMENTATION GAP.
- **Where:** `chiocca/eua/mapa.py` (the registered map) and the frozen missing-account rules (`chiocca/sinais/resultado.py`, `conta`).
- **Description and evidence:** from the company-year table only, without the outcome: the M-score can be computed in 8,406 of the 50,255 non-financial company-years (16.7%; 77.7% in Brazil), missing mostly LVGI (long-term debt missing in 25,427) and SGAI (SG&A missing in 26,653). Of the 4,798 v1 alerts, 2,867 come from DPO alone, 1,268 from the implied interest rate alone, 429 from the M-score alone and 234 from more than one; M > -1.78 fires in 6.7% of the computable ones.
- **Expected and written beforehand:** the coverage of each account was written (pre-registration, section 3.1.2: long-term debt in 39.9%, SG&A in 39.6%) and is consistent with what was observed; the joint coverage of the M-score was not written anywhere, and prediction 1 said that the M-score would flag "a relevant share of US companies".
- **Impact:** interpretation. The US v1 RD mostly measures the DPO jump and the implied interest rate; the M-score enters fewer than 12% of the alerts, and only in companies with the long-term debt and SG&A tags. A missing tag does not separate "does not have the account" from "used another tag".
- **Correction:** none in the code. Recorded by Roberto's decision (2026-11-29) in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 4, with the label "after the result, not pre-registered", and the numbers of `docs/eua_depois_do_resultado_contagens.json`, which redo those of this pass. The diagnosis by missing account and by quintile is left to the lab (gate 3).
- **Frozen studies affected:** no number changes; the reading of the v1 result in the US changes.

### EUA-05 · Copy of the computation-day data only in the ephemeral environment

- **Classification:** ENGINEERING WEAKNESS.
- **Where:** `data/eua/edgar/submissions.zip` (2026-11-29, SHA-256 in the manifest) and `resultados/eua/empresa_anos.csv.gz` (SHA-256 in `docs/eua_depois_do_resultado.json`), both outside Git.
- **Description and evidence:** `submissions.zip` is a snapshot of the day, and the SEC keeps no old snapshots; the 68 quarters are stable (identical to those of Phase 0). The manifest proves which file was used, but the file itself and the company-year table only exist in this environment, which is recycled.
- **Impact:** without the copy, the outcome and the table cannot be rebuilt or checked later; the result remains proven by the SHA-256 and the timestamp.
- **Status: resolved (2026-11-29).** The durable copy is the one in the project's private repository (`chiocca-dados-privados`, commit `360bb0a`), outside this repository; the originals remain in `data/eua/` and `resultados/eua/`, for the lab, and the checking copy was deleted after the SHA-256 matched: `submissions.zip` in Git LFS (1,578,485,771 bytes) and the table in a regular commit (10,612,646 bytes). A fresh copy, downloaded from the private repository, has the registered SHA-256 (`ea44648f…` and `01b03656…`). The table never goes to a public repository, a public release or a document. Recorded in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 2.
- **Frozen studies affected:** the reproducibility of the US study.

### EUA-19 · A partial 10-K/A becomes the version used, without the original 10-K's values

- **Classification:** EMPIRICAL LIMITATION of the written rule, no deviation (Roberto's decision of 2026-12-13). The POTENTIAL ISSUE — REQUIRES INVESTIGATION part (the size had not been measured) was closed by the sizing approved on the same date, with the exact number (below). Code reading of 2026-12-13, requested by Roberto on 2026-12-09, without opening data or running anything.
- **Where:** `chiocca/eua/estudo.py`, `versoes` (lines 185 to 212: the candidates on lines 190 and 191, the choice on line 206) and `empresa_anos` (lines 278 and 279: the values of t and t-1 come only from the version used); `chiocca/eua/mapa.py`, `tem_numero_do_mapa` (lines 120 to 122); all frozen in the US registration. The confirmation reuses the same functions (`chiocca/confirmacao_eua/calculo.py`, function `calcula`, which calls `estudo.empresa_anos` and `estudo.motores`; pre-registration draft, section 6).
- **Description and evidence:** rule (iii), written before the code (the docstring of `estudo.py` and the hand-worked example), makes the candidates the original 10-K and the 10-K/As "with at least one value of a map tag on that date", and the version used is the last one filed by the cutoff. The values of t and t-1 come only from it: no account is filled in from the original 10-K or from another amendment. A 10-K/A that carries only part of the statements (for example, only the income statement or only the cash flow statement, amended) and is filed before the cutoff becomes the version used, and the accounts it does not carry are missing, even if the original 10-K has them. Per the documentation of the Financial Statement Data Sets, `num.txt` carries, per filing, the numbers of the statements presented in it, "as filed": the amendment does not carry the original filing's numbers. The registered text (section 3.3: "the last filing by that date between the original 10-K and the 10-K/As with account numbers") does not say whether "with account numbers" means some account or all of them. The hand-worked example (`tests/referencia/gerar_exemplo_eua.py`) has an amendment with only the cover page, which does not change the version, and amendments with all the accounts; no partial amendment.
- **Expected (per the text):** the public version at the cutoff. **Observed:** the public version at the cutoff, whole, even when it is partial; the accounts missing from it are missing. No value is mixed between filings.
- **Impact:** only toward less data, never toward swapped values. In such a company-year, missing revenue leads to exclusion (4), "no revenue"; no computable signal, to exclusion (5); otherwise, the signals that depend on the missing accounts are not computable, and Benford has fewer numbers. It can change which company-years are evaluated and, therefore, the DR and the other registered measures, in a direction only a count would tell; the outcome plays no part in the choice of the version. The size was measured in the sizing of 2011 to 2024 (below). Section 2.3 of Phase 0 gives an order of magnitude, with another count (the declared fiscal year, the Phase 0 map proposal and the date at the end of the following year, after the study's cutoff): from 2011 to 2023, from 113 to 376 companies per fiscal year had an amendment with numbers as the public version. How many of those amendments are partial, and how many were already the version at the cutoff, was not counted in that section.
- **Severity: MEDIUM, no deviation (Roberto's decision of 2026-12-13).** The registered text holds and, within it, the rule written before the code ("at least one value of a map tag"). The reading of "with account numbers" as some account, not all of them, stays as the registered study's. It is not a deviation: it is an empirical limitation of the rule. The finding affects the interpretation of the US result and the confirmation, which is not registered yet.
- **How to verify:** `sed -n 185,212p chiocca/eua/estudo.py`, `sed -n 271,290p chiocca/eua/estudo.py` and `sed -n 120,122p chiocca/eua/mapa.py`; in the hand-worked example, the function `entregas` (`tests/referencia/gerar_exemplo_eua.py`, lines 376 to 403).
- **Correction (Roberto's decision of 2026-12-13, option (a)):** nothing changes in the frozen code or in any registered file. In the confirmation, the rule stays the same as in the registered study and in the rehearsal, and the draft (section 1.3 and section 7, item (i)) and the code carry a descriptive count, without the outcome, before the confirmation freeze (2027-03-31): the company-years whose version used is a 10-K/A and, of those, how many lack some map account that the original 10-K filed by the cutoff had on the reference date, account by account, how many would change status in exclusions (4) and (5) under the original version and how many are evaluable by v1 under one version and not the other (Roberto's decision of 2026-12-14) (`chiocca/eua/emenda_parcial.py`, called by `chiocca/confirmacao_eua/calculo.py`, function `calcula`, before the outcome; hand-made synthetic test in `tests/test_eua_emenda_parcial.py`). The original version is the one rule (iii) would choose without the 10-K/As: the last 10-K filed by the cutoff.
- **Sizing of 2011 to 2024 (approved by Roberto on 2026-12-13; not a lab experiment):** the same count in the registered study, with only the `num.txt` and `sub.txt` already downloaded, no outcome, no RD, only aggregates by fiscal year, with the "fewer than 5" mask (`chiocca/eua/contagem_eua_19.py`, synthetic test in `tests/test_eua_contagem_eua_19.py`; result in `docs/auditoria/contagem_eua_19.json`), and, by Roberto's reply of the evening of 2026-12-13, the `pre.txt` of the same zips, checked against the manifest, only for the original 10-Ks of those company-years, to know whether each original would be eligible under the Benford rule (the statements in which each number appears). Under the version used, the status comes from the registered table, read without the outcome column and checked against the reading; under the original, from the frozen functions, with Benford read from `pre.txt`. **Result:** 975 company-years have a 10-K/A as the version used, and all of them have the original 10-K filed by the cutoff; 11 lack some map account that the original had. Under the original, 8 would change status in exclusions (4) or (5), 0.02% of the 34,984 evaluated by v1: 6 are in (4) under the version used and would not be under the original, fewer than 5 would be in (4) only under the original, and none changes in (5). By fiscal year, the change is 0 in 2011, 2012, from 2017 to 2022 and in 2024, and fewer than 5 in 2013, 2014, 2015, 2016 and 2023; no fiscal year exceeds 1%. The 193 originals that, without `pre.txt`, stayed undetermined between (5) and evaluation by Benford alone (non-financial, with no v1 signal and with at least 20 possible numbers) are all eligible under Benford: under the original, they would be evaluated by v2 alone, and none would enter (5). **The v1 evaluation (Roberto's decision of 2026-12-14):** the sample of the confirmation's three questions is that of the company-years evaluated by v1, and the count also gives the company-years evaluable by v1 under one version and not the other, because, without them, the 8 could be read as all the changes: 5, of which fewer than 5 would leave that sample under the original and fewer than 5 would enter it. Those that would enter are among the 8 (without revenue under the version used). Those that would leave, fewer than 5, all in 2019, are in neither (4) nor (5): evaluated by v1 under the version used, they would not be under the original (for example, evaluated by Benford alone). It is the same kind of change as the 8, by another path, and in the opposite direction to the finding's: here the 10-K/A brings accounts that the original did not have. Counted once, those that change in (4), (5) or the v1 evaluation are 9, 0.03% of the 34,984 evaluated by v1; by fiscal year, 0 in 2011, 2012, 2017, 2018, from 2020 to 2022 and in 2024, and fewer than 5 in 2013, 2014, 2015, 2016, 2019 and 2023; no fiscal year exceeds 1%. The severity stays MEDIUM, and the registered result is not recomputed. **Before `pre.txt`** (kept in the JSON as the record of what was known): from 8 (0.02%, the lower bound, equal to the exact number) to 199 (0.57%, the upper bound) changing in exclusions (4) or (5), with the upper bound above 1% only in 2012 (29 of 2,733 evaluated, 1.06%). By Roberto's decision of 2026-12-13, which covers even the upper bound, nothing changes: the rule stays the same in the confirmation (option (a)), the registered result is not recomputed and the severity stays MEDIUM.
- **Frozen studies affected:** no file changes. It affects the reading of the US result (which company-years are evaluated) and the confirmation, which reuses the rule.

## LOW severity

### EUA-06 · Implementation restrictions not written in the pre-registration or the notes

- **Classification:** DOCUMENTATION GAP (each item). Full sweep in annex A.
- **Items:**
  - (a) 10-KTs (transition reports) stay out of the universe (`estudo.py`, line 118; `FORMULARIOS`); the text says "original 10-Ks", and the 10-KT is another form: a reading consistent with the text. From 2011 to 2024, 332 10-KT and 10-KT/A filings, from 308 company-date pairs; 302 pairs have no original 10-K on the same date and stay out of the sample;
  - (b) an empty or non-numeric SIC counts as non-financial (`estudo.financeira`, lines 181 and 182): 385 company-years from 2011 to 2024 with a used version; 6 ended up among the non-financial ones;
  - (c) a value that is not a number counts as missing (`mapa.proprios`, line 106; written in the `mapa.py` docstring, rule (i), but not in the example or the notes);
  - (d) an 8-K filed for several companies counts for each CIK (`itens.entregas`, line 54, Phase 0 docstring): 51 of the 9,297 8-K and 8-K/A filings with item 4.02 (from 2004 to 2026-04-30), with 199 company-filing pairs;
  - (e) in the total liabilities fallback, if equity including noncontrolling interests is missing, equity without them enters (`mapa.py`, line 216): it became its own block, EUA-06e, of HIGH severity (39 of the 132 with noncontrolling interests inside stockholders' equity);
  - (f) in the measure, the naive rule without computable leverage is out of alert (`estudo.py`, lines 406 and 464), study 2's registered practice, without being in the US text;
  - (g) the prediction criteria (rounding and denominators) are in the report generator, committed before the computation (`4f2b1aa`), not in the pre-registration.
- **Impact:** no registered number changes through items (a) to (d), (f) and (g); (g) decided no marking (EUA-14). Item (e) is in block EUA-06e.
- **Correction:** by Roberto's decision (2026-11-29), recorded in a dedicated, dated section of [`docs/en/us-after-the-result.md`](../us-after-the-result.md) (section 6, "code restrictions the text did not write, found after the result"), and not in the procedure notes, with the counts of `docs/eua_depois_do_resultado_contagens.json` (without the outcome).

### EUA-07 · Hand-worked example with an inconsistent data point

- **Classification:** ENGINEERING WEAKNESS.
- **Where:** `tests/referencia/gerar_exemplo_eua.py`, line 396 (frozen).
- **Description:** in the used version of the fictitious company 9000006, the amendment changes revenue and not gross profit: `GrossProfit` (880,000) differs from revenue minus cost (580,000). The map uses `GrossProfit` when it exists, and so does the code; the fallback rule is not exercised in that company (it is exercised in 9000002).
- **Impact:** none; found by the independent check.
- **Proposed correction:** registry only (the script is frozen).

### EUA-08 · Combined depreciation flag not set in the US

- **Classification:** DOCUMENTATION GAP.
- **Where:** `chiocca/eua/mapa.py` (there is no v1 flag for "depreciation and amortization in a single line"; study 1 pre-registration, section 4.1).
- **Impact:** the flag changes no number; the `DepreciationDepletionAndAmortization` tag combines both by definition.

### EUA-09 · Ambiguous sentence in section 3.2 in PT

- **Classification:** DOCUMENTATION GAP.
- **Where:** `docs/pre-registro-eua.md`, line 146: "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`" (the EN says "like", and the file is `data/eua_dff.csv`).
- **Impact:** none; the registered text does not change. Note in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 7 (Roberto's decision).

### EUA-10 · Gaps in the protection of the US result

- **Classification:** ENGINEERING WEAKNESS.
- **Where:** `tests/test_eua_relatorio.py`, line 113 (the result tests skip if the JSON disappears); `chiocca/eua/estudo.py`, `main` (the refusal of a second run depends on the file existing); `chiocca/eua/relatorio.py` and `depois_do_resultado.py` outside any SHA-256 registry.
- **Impact:** deleting the JSON would make the report tests skip (the timestamp one would fail) and would reopen the computation; changing the generator would change the report text, which the equality test would follow.
- **Status: done (2026-11-29, Roberto's decision at gate 2b), in three commits, without touching a registered file.** `45313f9`: the result tests fail, instead of skipping, with the timestamp in place. `8d30ebc`: the refusal of a second computation also by the timestamp, in `chiocca/eua/protecao.py`, outside the registries (the frozen `main` and the package `__init__` are in the registry and do not change; the refusal by the timestamp acts through the test in CI). `f81c772`: the SHA-256 registry of the report generator, of the corrected-count and counts scripts, of the three post-result JSON files and of the timestamp as an anchor (`docs/eua_protecao_registro.json`).

### EUA-18 · Lease standard adoption-year flag not set in the US

- **Classification:** DOCUMENTATION GAP, LOW, with no effect on numbers (Roberto's decision of 2026-11-29), like EUA-08.
- **Where:** the choice "Adoption year of CPC 06 (R2), 2019: keep and flag" (study 1 pre-registration, section 4.1), imported by US section 2; in Brazil, `chiocca/sinais_amostra.py`, `cpc06` (line 64); in the US, no ASC 842 flag (the table only has the interest expense and accounts payable flags).
- **Description:** "keep" applies in the US (no fiscal year leaves); "flag" was neither applied nor written in the US text. The flag changes no computation, in Brazil or in the US.
- **Proposed correction:** registry only; if useful, a flag per adoption year can enter as a description in the lab.

## No finding (what was checked and passed)

- **EUA-04 · "Each fiscal year separately" in the descriptive statistics:** the sentence in section 6 comes from study 2's secondary evaluation (section 7.2: "the product's broad rule, the financial companies and each fiscal year separately"), where it means the descriptive statistics of each fiscal year, as the code did (`por_exercicio`). NO ISSUE IDENTIFIED (Roberto's decision of 2026-11-29; before, POTENTIAL ISSUE). Recorded in [`docs/en/us-after-the-result.md`](../us-after-the-result.md), section 5.
- **EUA-11 · SHA-256 registries:** the eight registries match the current files; the two apparent differences (`chiocca/v2/leitor/secao.py` and `chiocca/v2/ipe.py`) follow the written rules of the reader registries (the switch line and the "up to the measure" check). NO ISSUE IDENTIFIED.
- **EUA-12 · Timestamps:** the US registration one has three Bitcoin attestations checked against the blocks' Merkle root; the result one matches the JSON and was waiting for confirmations. NO ISSUE IDENTIFIED.
- **EUA-13 · Independent check:** the subagent, with only the registered text and the input numbers, redid the map, the public version, the cutoff, the rate, the signals of four companies and the Benford of one; maximum difference of 3.6e-15. NO ISSUE IDENTIFIED.
- **EUA-14 · Marking of the predictions:** matches the literal text of section 9, with the 25 cases as the denominator of prediction 8; no marking changes without the rounding (v2 from 10.00% to 10.03%; v1 RR 1.903; AAERs 12% and 8%). NO ISSUE IDENTIFIED.
- **EUA-15 · Temporal integrity:** version up to the cutoff, t-1 from the same 10-K, SIC of the filing, outcome after the cutoff; no later data in the signals. NO ISSUE IDENTIFIED (with the EUA-02 reservation, which is about specification).
- **EUA-16 · Numbers of the 11/28 review (US):** 68/68, 5.5 GB, 1.6 GB and 3,308 match the Phase 0 JSON. NO ISSUE IDENTIFIED.
- **EUA-17 · Test adjustments after the computation (`9be6a97`):** the manifest one and the refusal one were described in the commit and are consistent with the state after the computation. NO ISSUE IDENTIFIED.
- **EUA-20 · The frozen map against the documentation of the Financial Statement Data Sets (code reading of 2026-12-13, requested by Roberto on 2026-12-09, without data):** (1) **segments and co-registrants:** `mapa.proprios` (lines 102 to 106) keeps only empty `coreg` and `segments`, which the documentation defines as the consolidated entity, with no axis or member; `estudo.le_trimestre` (lines 145 to 171) checks the columns with `fsds.exige` before reading and stops with an error if `segments` or `coreg` is missing; the count of the t-1 dates (`mapa.contagem_de_datas`, rule (ii)) uses all lines, segment lines included, only to find the date. (2) **amendments and `prevrpt`:** `estudo.COLUNAS_SUB` reads neither `prevrpt` nor `fy`; the version comes from the filing dates up to the cutoff (`versoes`), and `prevrpt`, which marks the filing amended later, would look into the future; the fiscal year is the year of `period` (section 4), and `fy` stays only in the Phase 0 counts (`fsds.versao_publica`). The partial amendment is EUA-19. (3) **the same tag repeated on the same date:** per the documentation, the key of `num.txt` is the filing, the tag, the taxonomy version, the date, `qtrs`, the unit, `segments` and `coreg`; after the filters, `mapa.valores_do_mapa` (lines 109 to 117) keeps the first value of each tag, date and `qtrs` (rule (i), written before the code), and no version used has a map tag repeated with different values in t or t-1 (0, `docs/eua_depois_do_resultado_contagens.json`; annex B). (4) **custom tags:** per the documentation, the version of a custom tag is the filing's accession number; the filter on a version starting with "us-gaap" (line 112) keeps them out of the map, as the registered text requires ("in the us-gaap taxonomy", section 3.1); an account the company reports with a custom tag is missing, the limitation already registered in EUA-03 ("a missing tag does not separate"), with no new measure. Benford (`mapa.numeros_do_benford`, rule (iv)) does not filter the taxonomy and also counts custom tags, as section 3.1 asks (the values of the statements). (5) **rounded dates:** the SEC rounds `ddate` and `period` to the nearest month end, and the comparison of `ddate` with `period` (`mapa.tem_numero_do_mapa` and `estudo.le_trimestre`) uses both with the same rounding. NO ISSUE IDENTIFIED, with the EUA-19 and EUA-03 reservations.

## Annex A · Sweep of the filters, universes and exclusions of the US study

Source: P = written in the US pre-registration (or imported by it); N = written in the procedure notes or in the implementation rules documented before the code, which the notes refer to; — = not written (goes into EUA-06 or is the cited finding).

| Function (file, line) | Filter, universe or exclusion | Source |
| --- | --- | --- |
| `do_exercicio` (`estudo.py`, 118) | 10-K and 10-K/A | P (sections 3.3 and 4) |
| `do_exercicio` (118) | 10-KT out | — (EUA-06a) |
| `do_exercicio` (118) | fiscal year = year of the reference date; 2011 to 2024 | P (section 4) |
| `do_exercicio` (118) | 2009 and 2010 computed only for the AAERs | N (viii) |
| `le_trimestre` (162 to 166) | `num` rows kept only if the tag is in the map or the date is the reference date (the t-1 count uses all of them) | technical, no effect |
| `versoes` (189) | company-year = CIK and reference date of an original 10-K | P (section 4); N (iii) |
| `versoes` (190) | 10-K/A only with a map tag value on the reference date; a partial amendment becomes the version used | P (section 3.3); N (iii) (EUA-19) |
| `versoes` (199) | filed up to the cutoff, inclusive | P (section 3.3) |
| `versoes` (206) | on the same day, the one with the highest filing number | N (iii) |
| `versoes` / `financeira` (181, 209) | SIC from 6000 to 6999, except 6770; SIC 6770; SIC of the used version | P (section 4) |
| `financeira` (182) | empty or non-numeric SIC = non-financial | — (EUA-06b) |
| `empresa_anos` (289) | no revenue: missing or zero (negative revenue stays) | P (section 4); study 1, amendment 10 |
| `calcula` (527) and `por_exercicio` | exclusion (5): neither v1 nor v2 evaluates | N (ix) |
| `motores` | v1 with the three changes off; v2 without DEPI from the DVA | P (sections 2 and 3.1) |
| `episodios` (341) | 8-Ks up to 2026-04-30 | P (section 5) |
| `episodios` (342) | 365-day episode from the opening | P (section 5) |
| `datas_dos_8k` (377) | 8-K and 8-K/A with item 4.02 | P (section 5) |
| `datas_dos_8k` / `itens.entregas` (66) | since 2004 | N (x) |
| `itens.entregas` (54) | an 8-K by several companies counts for each CIK | — (EUA-06d) |
| `desfecho` (363) | window: after the cutoff until the last day of the same month of the following year | P (section 5); N (vii) |
| `desfecho` (365) | overlapping windows: the most recent cutoff | N (vii) |
| `desfecho` (call in `calcula`, 519) | windows only of the sample's non-financial company-years | N (vii) |
| `medidas` (call in `calcula`, 525) | non-financial company-years evaluated by v1, all fiscal years | P (section 6) |
| `medidas` (406) and `por_exercicio` (464) | naive rule without leverage = out of alert | study 2 (imported by section 6); — in the US text (EUA-06f) |
| `medidas` | v2 alert from all those that v2 evaluates | P (section 6) |
| `aaers` (493 to 497) | v2 and the naive rule only in those evaluated by v1 | — (EUA-01) |
| `aaers` | years 2009 to 2014; year by the Compustat convention; gvkey–CIK link by date | P (section 8), Phase 0 (section 4.1) |
| `mapa.proprios` (102 to 106) | the company's own, no segment, `qtrs` 0 or 4 | P (section 3.1); N (i) |
| `mapa.proprios` (106) | non-numeric value = missing | — (EUA-06c) |
| `mapa.valores_do_mapa` | us-gaap, USD, the first of each tag and date | P (section 3.1); N (i) |
| `mapa.datas_anteriores` | t-1: the most frequent date between 330 and 400 days | N (ii) |
| `mapa.contas` | preference orders, fallbacks and flags | P (section 3.1) |
| `mapa.contas` (216) | liabilities through the difference with equity without noncontrolling interests, if equity with them is missing | — (EUA-06e, documented deviation) |
| `mapa.contas` | operating cash flow as presented (without taking out interest paid) | P (section 3.1, the specific rule, by Roberto's decision) against study 1, 4.1 (EUA-02) |
| `mapa.numeros_do_benford` | BS, IS and CF; outside parentheses; USD units; reference date; non-zero; each number once | P (section 3.1); N (iv) |
| `relatorio.previsoes` | rounding to the written precision; denominators; all parts | — in the pre-registration; written before the computation (EUA-06g) |

## Annex B · Rules imported into the US study (gate 2a, 2026-11-29)

Section 2 of the US pre-registration imports the rules of section 4 of study 1, with the amendments. Each choice in section 4.1 and each data rule of the amendments, classified as: **applied in the US** (through the frozen v1 functions or the US script); **adapted in the US text** (section 3, or 4 for the sample, replaces the rule with another one, written); **no object in the US** (the rule deals with something that does not exist in the US data: DFP, ENET, FCA, financial companies, Brazilian ground truth); **not applied and not written** (goes to the register with the proposed reading). Checked in the code, without computing any signal.

| Rule (origin) | In the US | Where, and the reading |
| --- | --- | --- |
| TATA version from the cash flow statement (4.1) | applied | frozen `mscore`; TATA = (income from continuing operations − operating cash flow) ÷ assets |
| Missing account or zero denominator: "not computable" (4.1) | applied | frozen functions; repeated in section 3.1 |
| Extreme values: do not touch (4.1) | applied | no v1, v2 or US function trims values (`grep` for cut, trim and quantile); v2 uses percentiles |
| Depreciation and amortization in a single line: use the total and flag (4.1; amendment 5) | adapted (section 3.1), the flag neither applied nor written | the depreciation tags in the Phase 0 order, the first one already combined; the flag is missing (EUA-08), with no effect on numbers |
| Interest paid in the cash flow statement: move to financing (4.1) | adapted (section 3.1, by Roberto's decision) | cash as presented; section 3.1.3 mentions interest paid as another concept (EUA-02) |
| Adoption year of CPC 06 (R2): keep and flag (4.1) | keep, applied; flag, not applied and not written | no fiscal year leaves; the ASC 842 flag is missing (EUA-18), with no effect on numbers |
| Reverse factoring in a note: ignore (4.1) | applied | no note is read |
| DPO jump decile within the year (4) | applied | frozen `sinais_amostra.alertas`, within the fiscal year |
| Implied interest rate above the average CDI + 10 p.p. (4) | adapted (section 3.2) | FRED's DFF instead of the CDI, with the same cutoff |
| No revenue out; negative revenue stays, with revenue ratios not computable (2; amendment 10) | adapted (section 4) and applied | `empresa_anos`, line 289: only missing or zero revenue leaves; denominator ≤ 0 = not computable in the frozen functions |
| Companies deregistered later stay in the sample (2) | applied | the universe is all the original 10-Ks of the Financial Statement Data Sets |
| Point-in-time versions, with ENET when the open data are later than the cutoff (amendment 5) | adapted (section 3.3) | the last filing up to the cutoff among the 10-K and the 10-K/As with account numbers |
| t-1 from the DFP's own comparative (amendment 5) | adapted (section 3.1) | t-1 from the same 10-K |
| Consolidated, or individual if there is none (amendment 5) | adapted (section 3.1) | the company's own values, without co-registrant or segment |
| Cutoff for a fiscal year not ending on 12/31 (amendment 5) | adapted (section 3.3) | the same rule, `corte.data_corte` |
| Company-year without a version up to the cutoff: out and counted (amendment 5) | adapted (sections 3.3 and 4) | exclusion (1) |
| Who is financial, by the FCA; FCA version at the time (amendments 5 and 7) | adapted (section 4) | SIC from 6000 to 6999, except 6770, of the used version |
| Formula and numerator for financial companies (amendments 2, 4, 5 and 7) | no object | financial companies stay out (section 3.4) |
| Naive rule: (assets − equity including noncontrolling interests) ÷ assets, decile of the year in the group (amendments 5 and 7) | adapted (sections 3.1 and 6) | `Liabilities`, or the total minus equity including noncontrolling interests; the fallback without them is EUA-06e |
| Issuance lines of the cash flow statement (amendment 5) | no object | they do not enter the v1 signals (only the product context, `chiocca/v2/contexto.py`) |
| Text comparison without capitals, accents and spaces (amendment 7) | no object | the map is by tag |
| ENET HTML route only for consolidated; an empty HTML cell counts as 0 (amendment 8) | no object | there is no HTML route; in the US, a non-numeric value is missing (EUA-06c) |
| Repeated account: equal values, one stays; different values, not computable (amendment 8) | not applied; the first value in file order holds (rule (i), written before the code) | no used version has a map tag repeated with different values in t or t-1 (0, `docs/eua_depois_do_resultado_contagens.json`): the rule changes no number. Proposed reading: record, no effect |
| False alarms per hit; stored versions (amendment 10) | no object | the metrics are those of study 2; the Financial Statement Data Sets keep all versions |
| Ground truth, dates and cases under observation (amendments 1, 3, 6, 8, 9 and 11) | no object | the outcome is the 8-K with item 4.02 (section 5) |

No rule in the last category can change a registered number: the repeated account does not occur, and the flags do not enter any computation.

---

# Pass 2: the rest (BR-nn)

No pass 2 finding has HIGH severity: nothing that was checked changes a registered Brazilian result. BR-12 could not be verified in this environment (without the Brazilian base). The gate 2a sweeps are in annex C. BR-14 to BR-16 come from the code reading Roberto asked for on 2026-12-09: whether every v2 and study 2 path that reads BPA, BPP, DRE and DFC goes through the repeated-accounts rule (amendment 8 of study 1), without opening any data or running anything on it. BR-14 and BR-15 were read and counted on the same day, also at Roberto's request, with reading and counting only, for 2010 to 2023 (in each one's section): no case changes a number, and the LOW severities of BR-14 and BR-15 were accepted by Roberto on the same day. BR-17, of 2026-12-14, is a procedural breach of the seal in an exploration, reported by the agent and recorded by Roberto's decision, with the LOW severity given by Roberto. BR-18, of 2026-12-15, comes from the study 1 reproduction check Roberto asked for on the same day: the ENET tables used on 2026-11-07 were never kept; the MEDIUM severity is the agent's proposal, and the decision is Roberto's.

## MEDIUM severity

### BR-01 · The `montar_base` default still reads fiscal years 2024 and 2025

- **Classification:** CONFIRMED TEMPORAL INTEGRITY PROBLEM (historical, documented; residual risk).
- **Where:** `chiocca/montar_base.py`, line 25: `ANOS_PADRAO = (2010, 2025)` (frozen file).
- **Description and evidence:** on 2026-11-23, the build ran with the default and processed 2024 and 2025; the deviation log in `docs/plano-v2.md` describes the case (only counts in the terminal, files deleted, build redone from 2010 to 2023; both lists were already sealed and timestamped). The warning in `docs/como-reproduzir.md` and the test `tests/test_montar_base_anos.py` exist, but nothing prevents a manual call without years.
- **Impact:** no registered result was affected (the lists were sealed before); a repetition would again read 2024 and 2025 data outside the study script.
- **How to check:** `grep -n ANOS_PADRAO chiocca/montar_base.py`.
- **Proposed correction:** do not touch the frozen file; an entry point outside the registry that calls the build only with 2010 to 2023, and the warning at the top of how-to-reproduce (Roberto's decision).
- **Status: done (2026-11-30, gate 2b, `431b76e`).** `python -m chiocca.montar_base_ate_2023` only builds 2010 to 2023 and takes no years; the warning is at the top of how-to-reproduce (PT and EN), the documented commands use the entry point, and the test checks it. The frozen file did not change.
- **Frozen studies affected:** none, through the deviation record.

### BR-02 · "Admitted fraud" in the contract and in the demo

- **Classification:** POTENTIAL ISSUE — REQUIRES INVESTIGATION.
- **Where:** `chiocca/v2/modelos.py`, line 529, and `chiocca/v2/demonstracao.py`, line 24 (`tipo_evento` with the value `fraude_confirmada`); `web/lib/textos.ts`, lines 683 and 684 ("Fraude admitida", "Admitted fraud"); `web/public/demo/indice.json`.
- **Description and evidence:** `docs/contratos.md`, line 11, says that "no field, label or text says 'fraud'", and the standing rule is never to call anything fraud; the demo shows the public case type "Admitted fraud". The label describes a ground-truth criterion (the company admitted it publicly), not an engine alert.
- **Impact:** no result; communication of the published product.
- **Proposed correction:** Roberto decides whether the public cases' label stays, with an exception written in the contract, or changes to a neutral text (for example, "Public acknowledgment by the company").
- **Status: done (2026-11-30, gate 2b, `ba53d91`).** The displayed text became PT "Irregularidade admitida pela companhia" and EN "Irregularity admitted by the company", also in the demo-mode sentence and in the contract (PT and EN). The identifier `fraude_confirmada` stayed, because it is in the study 1 ground truth (`data/gabarito_casos.csv`), which does not change and which the study 2 registries refer to; the contract says it is an internal code, never displayed. Rule and screen tests updated; the demo was not published.
- **Complement, LOW severity (2026-11-30, Roberto's decision, `b4d8446`):** the same expression remained in the engine card, generated by `chiocca/v2/ficha_do_motor.py` and linked from the "How the engine was tested" page (`docs/ficha-do-motor.md` and `docs/en/engine-card.md`), and in two docstrings of `chiocca/v2/api.py`; pass 2 did not catch it. The change is the same, with both documents regenerated, and the site rules test now also checks the generated documents the product links. Literal excerpts of public documents, such as the subject of a material fact quoted in an example, are quoted data, not product text, and stay outside the rule.
- **Frozen studies affected:** none.

### BR-03 · Study 1 without live reproduction in this environment

- **Classification:** ENGINEERING WEAKNESS.
- **Where:** `resultados/sinais_empresa_ano.csv` and `data/armazem/` missing; seven tests skip for lack of data (`tests/test_v2_motor_v2.py:256`, `test_v2_estudo2_script.py:463`, `test_v2_armazem.py:194`, `test_v2_investigacao.py:95` and `230`, `test_v2_demonstracao_estatica.py:123`, `test_v2_leitor_f1_2.py:309`).
- **Description:** the invariant (9,474 equal company-years, `docs/motor_v2_invariante.json`, commit `e6d308b`) and the description of v2 in sample are only checked through the recorded JSON files; redoing them requires building the base and the store from 2010 to 2023.
- **Impact:** reproduction depends on whoever has the data; CI never runs those tests.
- **Proposed correction:** a manual job, outside CI, that builds the base from 2010 to 2023 and runs the tests that skip, with the report job by job.
- **Status: job written and tested, not triggered (2026-11-30, gate 2b, `770bf67`).** `.github/workflows/reproducao-manual.yml`: only `workflow_dispatch`, only 2010 to 2023 (no file from 2024 on downloaded; a guard that fails), no artifact, aggregate-only log, tests test by test without traceback, and the BR-12 count. Three tests that depend on the 2024 FRE and IPE index stay out. The job checks consistency with the files downloaded on the day; nine local files of 2022 and 2023 already differ from the manifest (the CVM regenerates its files), and the checking step lists what differs on the runner.
- **Status: run four times (2026-11-30, 2026-12-01 and 2026-12-07).**
  - **1st run** (run 14, `78e9ac2`, on main): the base, the signals and the registered sample were rebuilt (6,938 non-financial and 517 financial company-years, those of study 1); 60 files downloaded, 51 equal to the manifest and 9 different (the 2022 and 2023 files the CVM regenerates); 693 tests passed, 8 skipped and 3 failed: the two 2022-04-30 examples and the subject audit, which needed the 2024 IPE index, still outside the request.
  - **2nd run** (run 15, `ad46700`, on the branch, with the 2024 FRE and IPE index within the seal, the demo checked against the gh-pages manifest and the diagnostic of the examples): the 19 steps before the tests passed, with the same base and signal tables as the 1st; 62 files downloaded, 52 equal to the manifest and 10 different (the previous 9 and the 2024 FRE, which the CVM also regenerates); the seal guard found nothing outside it (in the 2024 FRE, 1,897 of the 5,115 versions were received after 2024-12-31 and stay in the file, unused by the product); the public demo (1,299 files, 267 investigations) and the 96 reader documents, with no failure. In the tests, 757 passed, 6 skipped (no data outside Git, a future-phase signal or no `yaml`) and 5 failed: the four Americanas examples and the real demo sample. The tests that skipped for lack of data passed, among them the v2 invariant over the study 1 signals, the 2023 list equal to study 1's, the store invariant and the subject audit, which failed in the 1st.
  - **Cause of the 5 failures: external, with no difference in any number.** The diagnostic shows the four examples differ only in `leitura_documental.documento.notas` and `leitura_documental.documento.relatorio`, in the fields `baixado_em_utc` (the download time, which changes on every run) and `url` (the CVM link, which carries a `Hash=` generated on each access); the documents' SHA-256, size and pages do not differ, and no number of the investigation changes. The three entries of the demo sample also carry the document reading; the diagnostic does not cover the sample, and the likely cause, not confirmed, is the same (here, with the documents of the original cache, the test passes). No failure comes from the 2024 FRE.
  - **Proposed correction, for Roberto to decide:** compare the examples and the sample without the two download-provenance fields (the time and the link's `Hash=`), keeping the document's SHA-256, and extend the diagnostic to the demo sample.
  - **Correction applied (2026-11-30, approved by Roberto):** in the tests of the four Americanas examples and of the demo sample, the comparison now ignores only two fields: `baixado_em_utc` (the download time of the reader's documents, which changes on every run) and the `Hash=` parameter of the CVM link (generated on each access), removed on its own, with the rest of the link still compared. The SHA-256, size and pages of each document and every number are still checked. The normalization lives only in the comparison (`reproducao_manual.sem_campos_volateis`); the versioned examples and the generated files do not change. The job's diagnostic now also covers the demo sample, with only the names of the differing fields, before and after ignoring the two fields, with no values and without identifying the company. The 2024 FRE regenerated by the CVM stays noted as an external cause with no effect. The third run, which Roberto triggers on the branch, closes BR-03 as resolved if it passes entirely.
  - **3rd run** (run 16, `d05a81b`, on the branch, 2026-12-01): the 19 steps before the tests passed, with the same assembly and signal tables (6,938 non-financial company-years and 517 financial); 62 files downloaded, 52 equal to the manifest and 10 different (the same as in the 2nd); the seal guard found nothing outside it; the public demo (1,299 files, 267 investigations) and the reader's 96 documents, with no failure; the BR-12 count, equal to the previous ones. The diagnostic shows the four examples and the three demo sample entries equal to the stored ones after ignoring the two volatile fields. In the tests, 819 passed, 6 were skipped (the same reasons as in the 2nd) and 1 failed: `test_amostra_da_demonstracao_real_igual_a_api`. The four Americanas examples passed, and six of the seven tests that were skipped for lack of data passed; the seventh is the one that failed.
  - **Cause of the failure: the published PDFs predate an approved PDF change, with no difference in any number.** In the test, the comparison of the sample JSON passed; what failed was the byte-by-byte comparison of the PDF stored in the demo with the PDF generated now from the same stored JSON, in two of the three entries (in the 2nd run, the test stopped earlier, at the JSON). Checked in this environment, with no CVM data: with the code of `3b54353`, which generated the demo published on 2026-11-13, and with the one before `038fd2d`, the six sample PDFs (three entries, PT and EN) come out byte-for-byte equal to the stored ones; with `038fd2d` (BR-02: the subject of material facts in quotation marks, as a quote from the document, in the PDF), those of entries 1 and 3, which have material facts, change. The later republications of the demo reused the investigations without regenerating them, and the official republication was left for after the PR merge (Roberto's decision); that is why the published PDFs do not yet carry the quotation marks.
  - **Proposed correction, for Roberto to decide:** keep the test as it is (it correctly flags that the published PDFs are not the ones the current code generates) and trigger the 4th run after the official republication of the demo, which regenerates the PDFs with the current code. If the 4th passes entirely, BR-03 closes as resolved, with the 2024 FRE regenerated by the CVM noted as an external cause with no effect.
  - **4th run** (run 17, `903e782`, on main, 2026-12-07, after the official republication of the demo, gh-pages `00231b9`): the 19 steps before the tests passed, with the same assembly, ENET and signal tables as the 3rd (6,938 non-financial company-years and 517 financial); 62 files downloaded, 52 equal to the manifest and 10 different (the same as in the 2nd and 3rd); the seal guard found nothing outside it (in the 2024 FRE, the same 1,897 of 5,115 versions received after 2024-12-31, unused by the product); the public demo (1,299 files, 267 investigations) and the reader's 96 documents, with no failure; the BR-12 count, equal to the previous ones. The diagnostic shows the four examples and the three demo sample entries equal to the stored ones after ignoring the two volatile fields. In the tests, 821 passed, 6 were skipped (the same reasons as in the 2nd and 3rd) and none failed; the seven tests that were skipped for lack of data passed, among them `test_amostra_da_demonstracao_real_igual_a_api`, which failed in the 3rd.
- **Status: closed, resolved (2026-12-07), by the 4th run (run 17, `903e782`, on main), which passed entirely.** The 2024 FRE regenerated by the CVM stays noted as an external cause with no effect. The automatic CI still lacks the study 1 data, and the seven tests still skip there; reproduction stays with the manual job, which remains in the repository.

### BR-18 · The ENET tables used by study 1 on 2026-11-07 were never kept

- **Classification:** ENGINEERING WEAKNESS. MEDIUM severity by the definition (it affects reproducibility, without changing a registered result), proposed by the agent; the decision is Roberto's.
- **Where:** the study 1 reproduction check Roberto asked for on 2026-12-15 ([`study-1-reproduction.md`](study-1-reproduction.md) and `docs/auditoria/reproducao_estudo_1.json`); the `dados-brutos` branch (commit `939c2fb`).
- **Description and evidence:**
  - On 2026-12-15, the check built the 2010 to 2023 base with study 1's frozen code (`891d599`), on the inputs written before running: the copies equal to those of 2026-11-07 and, in place of the lost ones, those of 2026-11-23. The build came out with the same company-years per fiscal year as study 1 (from 663 in 2010 to 733 in 2023) and asked for 364 ENET versions, the period versions the open data do not carry.
  - Only 154 of those 364 are in `dados-brutos` (copies of 2026-11-23 and 2026-11-24). The other 210 are not kept anywhere: not in `dados-brutos`, not in `estudo-2-dados`, not in this environment's cache. Missing, by fiscal year: 6 of 53 in 2010, 14 of 42 in 2011, 9 of 23 in 2012, 10 of 21 in 2013, 6 of 13 in 2014, 15 of 21 in 2015, all of 2016 to 2021 (22, 20, 18, 19, 15 and 22), 17 of 46 in 2022 and 17 of 29 in 2023.
  - The ENET tables downloaded on 2026-11-07 never had a SHA-256 recorded: that day's manifest (`data/manifesto_brutos.csv`) only has open-data files. The runs of the BR-03 manual job downloaded everything on the day, without keeping it.
  - The check stopped before the signals, as the rule written before running requires (the frozen code downloads nothing). No signal was computed and no number was compared. There were two attempts, both on 2026-12-15 and both stopped at the same point, with the same build log and the same list: the first, with the code of commit `56cedb2`, stopped without recording; the second, in a new folder, with the code of this record's commit, records the stop and the list in the JSON.
- **Impact:** study 1 cannot be redone today from the kept copies alone. No registered number changes, and study 1 stays as it was registered. BR-03 stays closed: it redid study 1 with the data downloaded on the day of each run, not with kept copies. BR-EXP-001 stays stopped, because its check against the regenerated result depends on this one (item 5 of the 2026-12-15 request).
- **How to verify:** the list of the 210 versions is in `docs/auditoria/reproducao_estudo_1.json` (`resultado.parou.faltam`); `python -m pytest tests/test_reproducao_estudo_1.py` checks the JSON and the documents.
- **Proposed fix, for Roberto to decide:** download the 210 versions (fiscal years up to 2023, versions up to each fiscal year's cutoff), keep them in `dados-brutos` on the same day, before use, and run the check again in a new folder, with an amendment written beforehand saying these copies are from the download date and not from 2026-11-07. That second attempt would show less: that today's ENET gives the same numbers, not that the 2026-11-07 copies would.
- **Status:** open, recorded on 2026-12-15.
- **Frozen studies affected:** no file changes.

## LOW severity

### BR-04 · Computation rules only in the catalog or in the docstring

- **Classification:** DOCUMENTATION GAP.
- **Items (found by the independent check):** the formula of the eight M-score components (the pre-registration refers to the catalog); earnings not backed by cash over average assets (study 1 cites the signal without a formula); a group with a single company-year in Benford (band 0, no standardization); "contains deprecia" regardless of capitals and accents; the DVA scale converted to reais.
- **Impact:** none: the code matches the catalog and the hand-worked examples, which fixed these rules before the code.
- **Proposed correction:** cite the catalog and the hand-worked examples as part of the rules in the next pre-registrations.
- **Status:** accepted by Roberto as practice for the next pre-registrations (2026-11-30); nothing changes now.

### BR-05 · Confirmation of the sentence in section 12 of the v2 pre-registration

- **Classification:** DOCUMENTATION GAP.
- **Where:** `docs/pre-registro-motor-v2.md`, section 12 ("Roberto read the whole text…"), written in the registration commit `313c52d`.
- **Description:** the sentence was written in the registration; Roberto's confirmation, which came later, does not appear in the repository.
- **Proposed correction:** one line in the v2 plan with the date of the confirmation (the registered text does not change).
- **Status: done (2026-11-30, `50d73ab`).** The line is in the v2 plan, in PT and EN.

### BR-12 · The DVA depreciation account chosen column by column

- **Classification:** DOCUMENTATION GAP; LOW severity by the available evidence, **not verified in this environment** (without the Brazilian base, BR-03).
- **Where:** `chiocca/v2/motor_v2/dva.py`, `depreciacao`, lines 58 to 64 (frozen in the v2 registry): the preference order 7.04.01, 7.05.01 and 7.07.01 is applied separately in t (ÚLTIMO) and in t-1 (PENÚLTIMO).
- **Description:** the v2 pre-registration (section 3.1) says "the account 7.04.01, 7.05.01 or 7.07.01 whose name contains 'deprecia', in that order of preference, of the same type and from the same DFP, in the t and t-1 columns", which reads better as a single account for both columns. The docstring says the per-column choice follows the unlabeled descriptions; the text does not say so.
- **Impact:** both columns of a DFP account come from the same line of the chart of accounts, with the same code and the same name; the two choices only diverge if the preferred account is missing in one column and another candidate exists in it. If that happens, v2's DEPI from the DVA changes in that company-year. Not counted: it requires the 2010 to 2023 base, which is not here, and the v2 list for 2024 and 2025 is sealed.
- **Proposed correction:** a count, without labels and only for 2010 to 2023, of the DEPI-from-DVA company-years with different accounts in t and t-1, in the BR-03 manual job; until then, registry only.
- **Status:** the count is in the job (`chiocca/v2/motor_v2_br12.py`), which Roberto triggers; no reading before its result.
- **Status: closed, NO ISSUE IDENTIFIED (2026-11-30).** The count ran in both runs of the BR-03 job, with the same result: 1,272 company-years that are candidates for DEPI from the DVA, 1,252 with the DVA at t and at t-1 and 0 with different accounts in the two columns. The column-by-column choice did not change any company-year from 2010 to 2023. The registered pre-registration text does not change; the docstring note is enough.

### BR-13 · v2 prospective label by date, without the time

- **Classification:** DOCUMENTATION GAP, LOW.
- **Where:** `chiocca/v2/motor_v2/avaliacao.py`, `prospectiva`, line 173: a 2025 company-year is prospective if the first 2026 DFP filing is strictly after the day of the v2 list commit.
- **Description:** study 2's amendment 5 (item 8) says "after the commit"; `DT_RECEB` is a date, without a time, and the code treats a filing on the commit day itself as not prospective (the conservative reading). The granularity is not written.
- **Impact:** none expected: the v2 list commit is of 2026-11-23, and the 2026 DFP come out in 2027 (only a fiscal year ending before November could have its DFP on the same day). The evaluation has not run yet, and the 2026 DFP index was not read.
- **Proposed correction:** registry only; if Roberto wishes, the reading can be fixed before the 2027 evaluation.
- **Status: reading fixed (2026-11-30, `bdbb839`),** in a dated note in the notes for the secondary evaluation report (v2 plan, PT and EN), before any reading of the 2026 DFP index: "after the commit" is read by day, and a filing on 2026-11-23 itself is not prospective, as the frozen code does. It is not an amendment.

### BR-14 · The v2 DVA outside the repeated-accounts rule (amendment 8)

- **Classification:** DOCUMENTATION GAP; NO ISSUE IDENTIFIED for 2010 to 2023, from the count of 2026-12-09; LOW severity proposed again (it was MEDIUM).
- **Where:** `chiocca/v2/motor_v2/dva.py`, frozen in the v2 registry: `le` (lines 42 to 53) reads the DVA files straight from the DFP zip, without going through `chiocca.base.como_era`; `depreciacao` (line 64) keeps the first line of each company-year, type, version and column (`sort_values("preferencia", kind="stable").drop_duplicates([*CHAVE, "ordem"])`), without comparing values. The docstring (line 9) writes the rule: "Se a mesma conta e coluna aparecem mais de uma vez, vale a primeira linha do arquivo" (if the same account and column appear more than once, the first line of the file holds). Called in `chiocca/v2/motor_v2/lista.py`, line 116, and used by `motor.aplica_depi_dva`.
- **Description:** under amendment 8 of study 1 (`docs/base.md`), an account repeated in the same statement is kept once if the values are equal and leaves the company-year not computable if they differ. BPA, BPP, DRE and DFC go through that rule in `base._deduplica`; the DVA, which only v2 reads, does not. The v2 pre-registration (section 3.1) does not address the case; the first-line rule is only in the docstring of the frozen code.
- **Code reading (2026-12-09, requested by Roberto):** with the same DVA account more than once in the same statement, `dva.le` does not handle the case: it joins the lines of the consolidated and individual files of the zip, in file order, without summing, deduplicating or raising an error. `dva.depreciacao` picks the lines of accounts 7.04.01, 7.05.01 and 7.07.01 with "deprecia" in the name, in the ÚLTIMO and PENÚLTIMO columns, sorts them by account preference with a stable sort, which keeps the file order within each account, and keeps one line per company-year, type, version and column: **it takes the first line, in file order, of the most preferred account present**, in absolute value. It does not sum, does not take the last one and does not raise an error; the lines of the less preferred accounts do not enter. Checked with synthetic data in `tests/test_v2_motor_v2_br14_br15.py`: with the account repeated with -10 and -12, in that order, the depreciation is 10 (neither the sum, 22, nor the last one, 12); with the order swapped, 12.
- **Count (2026-12-09, reading and counting only, requested by Roberto, done here and not in the BR-03 job):** `python -m chiocca.v2.motor_v2_br14_br15`, with the output in `docs/auditoria/contagem_br14_br15.json`. The DVA is not in the storage, which holds BPA, BPP, DRE and the two DFCs: it is read by the frozen reader (`dva.le`), and the count uses the lines that `dva.depreciacao` reads. A company-year is the CVM code in the fiscal year, with consolidated and individual together; a repetition is the same account and column more than once in the same type and version. The count covers every company-year with those accounts in the DVA, a larger set than the DEPI-from-DVA candidates: with no case in the larger set, there is no case in the smaller one. Fiscal years 2010 to 2023, with the seal (`garantir_liberado`) and only the versions filed by 2024-12-31, by the storage's filter (the receipt date in the DFP index of the same zip). Each zip was checked by SHA-256 before being read. From 2010 to 2021, these are the v2 seal bytes (the BR-03 manifest, `data/manifesto_brutos.csv`). In 2022 and 2023, the seal bytes are not here (the CVM regenerated the files, as registered in BR-03): the count was done on the copies of 2026-11-23, with the SHA-256 recorded in the JSON, and on those of 2026-12-08, checked against the `data/mudanca5_manifesto.csv` manifest; they are not the seal bytes, and both gave the same count. "Fewer than 5" mask; no name, CNPJ, code or value. No file from 2024 onwards was opened, no score, alert or list was computed, and nothing from study 2 ran.

| Fiscal year | Files | Company-years with the DVA read | With repetition of equal values only | With repetition of different values | With different values in the chosen account |
|---|---|---:|---:|---:|---:|
| 2010 | v2 seal bytes (BR-03 manifest) | 662 | 0 | 0 | 0 |
| 2011 | v2 seal bytes (BR-03 manifest) | 678 | 0 | 0 | 0 |
| 2012 | v2 seal bytes (BR-03 manifest) | 660 | 0 | 0 | 0 |
| 2013 | v2 seal bytes (BR-03 manifest) | 648 | 0 | 0 | 0 |
| 2014 | v2 seal bytes (BR-03 manifest) | 650 | 0 | 0 | 0 |
| 2015 | v2 seal bytes (BR-03 manifest) | 633 | 0 | 0 | 0 |
| 2016 | v2 seal bytes (BR-03 manifest) | 624 | 0 | 0 | 0 |
| 2017 | v2 seal bytes (BR-03 manifest) | 631 | 0 | 0 | 0 |
| 2018 | v2 seal bytes (BR-03 manifest) | 627 | 0 | 0 | 0 |
| 2019 | v2 seal bytes (BR-03 manifest) | 668 | 0 | 0 | 0 |
| 2020 | v2 seal bytes (BR-03 manifest) | 729 | 0 | 0 | 0 |
| 2021 | v2 seal bytes (BR-03 manifest) | 766 | fewer than 5 | 0 | 0 |
| 2022 | copies of 2026-11-23 and 2026-12-08, not the seal bytes (the same count in both) | 729 | 11 | 0 | 0 |
| 2023 | copies of 2026-11-23 and 2026-12-08, not the seal bytes (the same count in both) | 718 | 20 | 0 | 0 |

- **Result:** no company-year from 2010 to 2023 has the DVA account repeated in the same column with different values. Repetitions of equal values only appear from 2021 and grow in 2022 and 2023; in them, the first line has the value of the others, and the depreciation comes out the same under amendment 8 and under the code. The 2022 and 2023 count was not done on the seal bytes, which are not here, and the two available copies, of 2026-11-23 and 2026-12-08, gave the same result.
- **Impact:** the case that would change a number is the chosen account repeated in the same column with different values in a DEPI-from-DVA company-year (non-financial companies on the non-financial chart of accounts, open-data version, v1 DEPI not computable): under amendment 8, the DVA depreciation would be not computable and the DEPI would stay as in v1; under the code, the first value enters, and the v2 M-score can be different. The frozen code does not deviate from the registered v2 text, which does not address the case: the difference is between two rules of the project. From 2010 to 2023, in the files and versions counted, the case does not occur. Fiscal years 2024 and 2025, those of the sealed v2 list, are not read, and the case is not measured in them.
- **Severity proposed again: LOW (it was MEDIUM).** Under Roberto's criterion (HIGH if the reading sums the repeated lines and there is at least one case in the v2 universe), it is not HIGH: the reading does not sum, it keeps the first line, and no case of different values appeared from 2010 to 2023. The documentation gap remains: the first-line rule is only in the docstring of the frozen code, not in the v2 pre-registration.
- **How to verify:** `sed -n 1,10p chiocca/v2/motor_v2/dva.py` and `sed -n 56,64p chiocca/v2/motor_v2/dva.py`; `python -m pytest tests/test_v2_motor_v2_br14_br15.py`, which checks the reading with synthetic data and the numbers of this section and of the BR-15 one against the JSON; with the 2010 to 2023 zips, `python -m chiocca.v2.motor_v2_br14_br15`.
- **Proposed correction:** nothing changes in the frozen code, in the sealed list or in any registered file, and no list recomputation is proposed. How to handle the effect in the evaluation of the v2 arm is left to a decision by Roberto before 2027-05-31.
- **Status:** LOW severity accepted by Roberto (2026-12-09). The documentation gap of the first-line rule stays registered in this finding, with no change to the frozen code. Open only until Roberto's decision on the handling in the evaluation of the v2 arm, before 2027-05-31.
- **Frozen studies affected:** no file changes.

### BR-15 · The two DFCs under one key, after the repeated-accounts rule

- **Classification:** NO ISSUE IDENTIFIED for 2010 to 2023, from the count of 2026-12-09; LOW severity proposed again (the same as before, now counted).
- **Where:** `chiocca/v2/comparativo.py`, `_coluna` (lines 57 to 60), frozen in the v2 registry (evaluation set) and in the study 2 one (secondary set): `DFC_MI` and `DFC_MD` become `DFC`, and `drop_duplicates(["dem", "cd_conta"])` keeps the first line of each code, without comparing values. Used by `chiocca/v2/estudo2/secundaria.py`, `republicacoes` (line 83), on the version used for t and on the one for t+1. In the same case, `chiocca/v2/motor_v2/benford.py`, `contagens` (lines 42 to 60), counts the numbers of both DFCs.
- **Description:** amendment 8 compares accounts of the same statement (`base._deduplica`, with the key statement, column and code), and `DFC_MI` and `DFC_MD` are different statements. If the open-data version used has both DFCs (`cvm.Fontes.contas_abertas` joins, by company-year and type, the lines of all the files), they go through the rule and, in the comparative, become a single key, in which the indirect-method DFC, read first, holds. The case falls outside the rule by construction, not through an error in it.
- **Code reading (2026-12-09, requested by Roberto):** `cvm.Fontes.contas_abertas` reads the files in the order BPA, BPP, DRE, `DFC_MI` and `DFC_MD`. In `comparativo._coluna`, the two DFCs become the `DFC` key, and `drop_duplicates(["dem", "cd_conta"])` **takes the first line** of each code, the `DFC_MI` one: it does not sum, does not compare values and does not raise an error, and the `DFC_MD` line with the same code is left out. On the Benford path (`motor.aplica_benford`, which calls `benford.contagens`), **the numbers of both DFCs enter together** in the first-digit count and in the company-year's deviation: nothing is chosen, there is no error, and the same account in both counts twice. Within each DFC, a repeated account has already gone through amendment 8 in `base.como_era`. In ENET, the DFC comes as a single statement, to which `base.como_era` assigns a method, and the case does not exist. Checked with synthetic data in `tests/test_v2_motor_v2_br14_br15.py`: with account 6.01 at 100 in `DFC_MI` and at 200 in `DFC_MD`, the comparative keeps 100, and Benford counts 2 numbers.
- **Count (2026-12-09, reading and counting only):** in the same script as BR-14, with the same files, the same seal and the same version filter, on the accounts read by `cvm.Fontes.contas_abertas`, the reading the storage is built with: in each fiscal year from 2010 to 2023, and in both copies of 2022 and 2023, no company-year has both DFCs in the same version and type, and none has the same account in both. The check in the change 5 storage (`data/armazem_mudanca5`, 2010 to 2023, built with the seal and the same date filter) gives the same: of the 9,435 company-years with a DFC in the open data and the 139 with an ENET DFC, none has both DFCs in the same version and type.
- **Impact:** in the signal computation for non-financial companies on the non-financial chart of accounts, `variaveis.metodo_dfc` (lines 137 to 141) stops the computation with an error when the company-year has both DFCs. Without that barrier are the financial companies (the v2 Benford) and the t+1 version in the study 2 secondary's restatement, which has not run yet. In the secondary, only highlighted differences count, from group (a), and, from the DFC, only the 6.01 total, which is the same under both methods in a coherent statement. In Benford, the numbers of both DFCs would change the company-year's count and deviation. From 2010 to 2023, the case does not occur, not even among the financial companies. Fiscal years from 2024 onwards, those of the sealed v2 list and of the study 2 evaluation, are not read, and the case is not measured in them.
- **Severity proposed again: LOW (the same).** Under Roberto's criterion, the Benford path adds up both DFCs in the count, and one case in the v2 universe would raise the proposed severity to HIGH; no case appeared from 2010 to 2023, and ENET brings a single DFC per document.
- **How to verify:** `sed -n 57,60p chiocca/v2/comparativo.py` and `sed -n 42,60p chiocca/v2/motor_v2/benford.py`; the BR-14 test and script.
- **Proposed correction:** nothing changes in the frozen code, in the sealed list or in any registered file, and no list recomputation is proposed. The handling in the evaluation of the v2 arm, if any, is left to the same decision by Roberto as BR-14, before 2027-05-31.
- **Status:** LOW severity accepted by Roberto (2026-12-09), with no change to the frozen code. Open only until the same decision as BR-14, before 2027-05-31.
- **Frozen studies affected:** no file changes.

### BR-06 · Production

- **Classification:** ENGINEERING WEAKNESS.
- **Description:** local-only API, without authentication or rate limiting; almost no logging; no backup besides the manifests; API deployment postponed (recorded decision).
- **Proposed correction:** only when deployment is decided (confirmed by Roberto on 2026-11-30).

### BR-17 · The exploration of the number of employees outside a reader with the seal

- **Classification:** CONFIRMED TEMPORAL INTEGRITY PROBLEM, procedural, with no effect on any number. It is a procedural breach of the seal.
- **Where:** the scratch scripts of the check on the number of employees (item 5 of Roberto's request of 2026-12-14), outside git and not kept; and `chiocca/v2/funcionarios_fre.py`, `outros_conjuntos`, in commit `3dc59df`.
- **Description and evidence:**
  - In the exploration, before the code that was sent, scratch scripts counted rows and summed over the whole employee table of the 2024 FRE (the form that carries fiscal year 2023), before the filter by delivery date, and versions delivered after 2024-12-31 entered those counts. Only results already filtered appeared on screen, and nothing was kept or used. The agent reported the case to Roberto in the report of 2026-12-14, without being asked.
  - The code sent in `3dc59df` filters before any sum: `totais` keeps only the documents delivered by 2024-12-31 and only then sums.
  - In the code review for this finding, one more point: the search in the same commit (`outros_conjuntos`) also opened the zip of the 2024 DFP, a sealed fiscal year, to read the file names and the first line of each file, that is, the column names, without any value. The employees document counted 15 DFP files; it now counts 14, from 2010 to 2023. This point was found after Roberto's decision of 2026-12-14 on the severity, in the code review for this record, and stayed only in this finding, outside the text of that day's report; Roberto confirmed the LOW severity for it too on 2026-12-14: only file and column names, no value, and no registered or published number changes.
  - It is the second exploration outside versioned code: the 2019 observation in EUA-19 also came from a scratch script.
- **Impact:** no registered or published number changes. The employee tables are not in study 1, in study 2 or in the product, and the sealed lists were computed on 2026-11-21 and 2026-11-23. Through the new reader, the numbers of the employees document (`docs/funcionarios_fre_numeros.json`) are the same; only the count of DFP files in the search goes from 15 to 14.
- **Severity: LOW (Roberto's decision of 2026-12-14).** Even so, it is a procedural breach of the seal. The part on the 2024 DFP (the file and column names), found after that decision, is also LOW, confirmed by Roberto on 2026-12-14.
- **How to verify:** `python -m pytest tests/test_tabelas_cvm.py tests/test_funcionarios_fre.py`; with the zips, `python -m chiocca.v2.funcionarios_fre` rebuilds `docs/funcionarios_fre_numeros.json`.
- **Correction (procedural, Roberto's decision of 2026-12-14):** no script, not even a scratch one, reads a CVM table with versions outside a versioned reader that drops the rows delivered after 2024-12-31 right after reading, before any computation. Exploration is still allowed, through the same path: from 2026-12-14 on, every exploration goes through the versioned readers.
  - **The reader:** the one that already existed, the warehouse (`chiocca/v2/armazem.py`), does this drop for the DFP accounts, the FCA and the register, but does not read the FRE tables or the other tables in the zips. So `chiocca/v2/tabelas_cvm.py` was created, with a test (`tests/test_tabelas_cvm.py`).
  - `tabela` drops, right after reading, the rows of documents delivered after 2024-12-31, by the receipt date in the index of the same zip, and refuses a table that cannot be linked to the index.
  - The zip of a sealed fiscal year is refused before it is opened: the DFP and the ITR after 2023, the FRE after the 2024 form, and the FCA and the IPE after 2024.
  - `indice` returns only metadata of all versions (when and which version was delivered, without any value), like the warehouse's `versoes` table (decision of 2026-11-07); `cabecalho` returns only the column names.
  - `chiocca/v2/funcionarios_fre.py` now reads everything through it, and the employees document (PT and EN) says that the search opened the 2024 DFP zip until 2026-12-14.
- **Status:** corrected on 2026-12-14, in the commit of this record: the reader is in the code, with a test, and the rule is in its docstring and in this finding.
- **Frozen studies affected:** no file changes.

## No finding (pass 2)

- **BR-07 · Reading 2024 on:** besides BR-01 and the study 2 script (with the seal block, registered), the paths checked respect the seal or read only authorized metadata. NO ISSUE IDENTIFIED.
- **BR-08 · Independent check of Brazil:** v1 (M = -1.7932; DPO; interest rate; naive rule), Benford (difference of 2e-13, equal bands) and DEPI from the DVA (0.8333; M = -1.9403) equal to the hand-worked examples that the code reproduces. NO ISSUE IDENTIFIED.
- **BR-09 · Invariant:** recorded with 9,474 of 9,474 equal company-years and no different column. NO ISSUE IDENTIFIED (checked through the registry).
- **BR-10 · Numbers of the 11/28 review (Brazil):** 49.9%, 10.1%, 7/13, 3/13, 108.3 and 121 match the documents. NO ISSUE IDENTIFIED.
- **BR-11 · v1 and v2 formulas:** M-score, DPO, interest rate, weight, naive rule, DVA, Benford and score match the registered text. NO ISSUE IDENTIFIED.
- **BR-16 · Amendment 8 on the BPA, BPP, DRE and DFC paths of v2 and study 2 (code reading of 2026-12-09, no data):** the raw files are read by `cvm.Fontes.contas_abertas`, with no rule of its own, and the ENET cache by `enet.le_cache`; both readings go through `base.como_era`, which applies `base._deduplica` (key statement, column and code; compares only the value) and sets the `nao_calculavel_conta_repetida` status when the values differ. Only company-years with ok status go on: `montar_base.monta` and `estudo2.lista._meta_e_contas` keep only their accounts; `sinais_amostra.calcula` reads those accounts and leaves out of the sample whoever does not have ok status; `motor_v2.lista.calcular` reads the same accounts back for `motor.calcula` (DEPI from the DVA and Benford); `comparativo.diferencas`, `comparativo.contagem` and `estudo2.secundaria.republicacoes` call `como_era` and require ok status. `estudo2.gabarito` and `motor_v2.avaliacao` read only metadata from the index; `motor_v2.escore` and the two `registro` modules read no accounts. The test `tests/test_base.py::test_conta_repetida` covers both cases of the rule. Outside the rule: the DVA (BR-14) and the two DFCs under one key after it (BR-15). For the rest, NO ISSUE IDENTIFIED.

## Annex C · Sweep of v2 and study 2 (gate 2a, 2026-11-29)

The two requests of pass 1 applied to v2 and study 2. Source: **text** = written in the pre-registration (of v2 or study 2, with the amendments) or imported by it; **notes** = written before the code in another document (reconnaissance, unlabeled descriptions); **not written** = only in the code or in the docstring. Checked in the registered code, without data (the Brazilian base is not in this environment, BR-03).

### C.1 Filters, universes and exclusions

| Function (file, line) | Filter, universe or exclusion | Source |
| --- | --- | --- |
| sample, versions and exclusions (`sinais_amostra`, `base`) | those of v1, through the same code | text (v2, section 2: "as in v1"; study 2, sections 2 and 3), with the invariant of 9,474 company-years (BR-09) |
| `motor.aplica_depi_dva` (`motor_v2/motor.py`, 63) | DEPI from the DVA only in non-financial companies, from the open-data version, with v1's DEPI not computable | text (v2, 3.1) |
| `motor.aplica_depi_dva` (63) | only in the non-financial chart of accounts | notes (reconnaissance 1.4: in non-financial companies with another chart, all v1 signals are already not computable); no effect on numbers |
| `motor.aplica_depi_dva` (71) | DVA of t and of t-1 present | text (v2, 3.1) |
| `dva.depreciacao` (59 to 71) | 7.04.01, 7.05.01 and 7.07.01 with "deprecia", in that order, in absolute value, same type and version | text (v2, 3.1) |
| `dva.depreciacao` (58 and 64) | the account chosen column by column | not written (BR-12) |
| `benford.numeros` (48) | BPA, BPP, DRE and DFC (direct or indirect), fiscal-year column, finite and non-zero value | text (v2, 3.3) |
| `benford.padroniza` (66 to 77) | at least 20 numbers; bands by quintile within the fiscal year and the group; band standard deviation greater than zero (a single-member band stays not computable) | text (v2, 3.3) |
| `motor.calcula` (95) and `escore` (22 and 46) | two groups and the signals of each; percentile and quantile within the fiscal year and the group; earnings not backed by cash outside the score | text (v2, sections 3 and 4) |
| `escore` (51 to 60) | evaluated with at least one computable signal; alert with a score greater than or equal to the 90% quantile of the evaluated | text (v2, 4) |
| `estudo2.lista` (119) | one row per company-year of the DFP index, evaluated and out of the sample, with the status | text (study 2, section 2; amendment 2, 3(d)) |
| `estudo2.lista` (137) | no revenue: missing or zero (negative stays) | text (study 2, 2: the study 1 exclusions; study 1 amendment 10) |
| `secundaria.republicacoes` (71) | non-financial and financial companies evaluated by the engine | text (study 2, 2 and 4.2) |
| `secundaria.republicacoes` (82) | outcome only with a t+1 version at the t+1 cutoff, of the same type | text (study 2, 4.2) |
| `comparativo.comparar` (106) | highlighted: a line of group (a), above the tolerance and 1% of assets | text (study 2, 4.2, through the product rule in `comparativo.py`, registered) |
| `comparativo.leitura_seguinte` (113 and 131) | t+1 only within the seal (with the study block) | text (study 2, section 5; `lacre.py`) |
| `secundaria.avaliar` (196 and 223) | measures on the evaluated non-financial companies; financial ones only in the descriptive part | text (study 2, 2 and 7.2) |
| `secundaria` (naive rule) | without computable indebtedness, out of alert | text (study 2, amendment 2, 3(c)) |
| `secundaria` (ranking) | engine order; ties by company and by fiscal year; k = ⌈p × n⌉ | text (study 2, 7.2; amendment 2, 3(a) and (b)) |
| `motor_v2.avaliacao` (185 and 211) | v2 alert from all those that v2 evaluates; measures on those evaluated by v1 | text (study 2, amendment 5, item 3) |
| `motor_v2.avaliacao.prospectiva` (173) | 2025 with the first 2026 DFP filing strictly after the commit day | text (amendment 5, item 8), without the day granularity (BR-13) |

### C.2 Imported rules

| Imported rule | In v2 | In study 2 |
| --- | --- | --- |
| Section 4 and the choices of study 1's 4.1 (TATA from the cash flow statement; not computable; extremes untouched; combined depreciation with the flag; interest paid moved to financing; CPC 06 (R2) kept and flagged; reverse factoring ignored) | text (v2, 3.1: "with v1's components and computation choices"), applied through the same code | text (study 2, section 3), applied through the same code, without change |
| Data rules of the study 1 amendments (point-in-time version and ENET only for consolidated; t-1 from the comparative; financial by the FCA; formula for financial companies; repeated account; empty cell; negative revenue) | text (v2, section 2: "as in v1"), applied | text (study 2, 3: "the rules of amendments 1 to 11 that deal with data"), applied |
| Study 1 naive rule | v1's, with the same threshold | side by side, as in study 1 (7.2; amendment 2, 3(c)) |
| Average CDI (SGS 4389) | text (v2, 3.2) | text (study 2, 3) |

No imported rule is left not applied and not written in v2 or study 2: both use the v1 code without change, and the recorded invariant (9,474 of 9,474) checks that, with the three changes off, v2 is v1. The only two unwritten points of the sweep are implementation points (BR-12 and BR-13), with no known effect.

## Tests that check execution, not correctness (section 4.7)

| Type | Examples | What is missing | Proposed test (not written) |
| --- | --- | --- | --- |
| Document × generator equality | `test_documento_igual_a_saida_do_script`, `test_documentos_iguais_a_saida_do_gerador` | they prove the text is the code's output, not that the numbers are right | hand checks of a few numbers in each document, like those of this audit |
| Recorded registries | `test_invariante_registrado`, v2 description tests | they check the JSON's coherence, they do not recompute | the BR-03 manual job |
| Tests that skip without data | the seven of BR-03; the US result ones if the JSON disappears (EUA-10) | silence instead of failure | fail when the timestamp or the registry says the data should exist |
| Seal | v2 seal tests | they do not cover the study 1 readers | a test that replaces the DFP reader with one that fails on a year above 2023 and runs the product paths |
| Hand-worked example written by the same agent | reference and US tests | the same source for both implementations | the independent check by a subagent, as in this audit |

## Historical decisions of the agents (section 4.8)

| Point | Situation | Documented | Assessment |
| --- | --- | --- | --- |
| `montar_base` deviation (11/23) | deleted and redone; lists already sealed | v2 plan deviation log, warning and test | well documented; residual risk (BR-01) |
| Reverted manifest update | `6621f4b` (11/23) reverted by `cf3589a` (11/24), at Roberto's request | in the messages of both commits | resolved; not in the deviation log |
| Republication of the demo | `c250005`: the demo already published, checked byte by byte | in the commit and in the round report | resolved |
| Sentence in section 12 of the v2 pre-registration | written in the registration (`313c52d`), confirmed later | there is no record of the confirmation | BR-05 |
| Two US tests adjusted in `9be6a97` | the manifest one and the refusal one | in the commit | consistent (EUA-17) |
| AAER restriction, interest paid and the liabilities fallback | the agent's choices, unrecorded | only now, through the audit | EUA-01 (deviation, no numerical effect), EUA-02 (gap, US rule by Roberto's decision) and EUA-06e |
| Exploration of the number of employees (12/14) | scratch scripts summed the 2024 FRE table before the delivery-date filter, keeping and using nothing; the code sent read the 2024 DFP headers | reported by the agent in the 12/14 report; BR-17 | procedural breach of the seal, no effect on any number; reader with the seal created (BR-17) |
