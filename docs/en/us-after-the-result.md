# After the US study result

> This document sits beside the [registered result](us-results.md), which does not change: the JSON, the reports and the timestamp stay as they are, and the study is not run again. What comes here is later than the result and is not registered. A flag, not an accusation; aggregate counts only, no list of companies.

## 1. The AAER description (section 8 of the pre-registration)

- **The deviation:** section 8 asks "how many cases v1, v2 and the naive rule flagged in at least one affected fiscal year", over the 25 Bao et al. cases (47 company-years). The frozen code (function `aaers` in `chiocca/eua/estudo.py`, commit `dd9b662e1f2d52355722b6fe102d7e5515782115`) counts the v2 alert and the naive-rule alert only in company-years evaluated by v1, a restriction the text does not have and that was not written in the procedure notes. Finding of the Phase 0 audit, pass 1.
- **The classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can change a registered number). It is a description without a test: it changes neither the RD, the paired comparisons nor the marking of any prediction (prediction 8 stays not confirmed, because the v1 part is not affected).
- **Roberto's decision (2026-11-29):** the literal reading of section 8, with a corrected count and the rule fixed before any look: v1 counts a v1 alert in an affected company-year evaluated by v1 (as registered); v2, a v2 alert in an affected company-year that v2 evaluates; the naive rule, its alert in an affected company-year where the frozen code defines it, without widening its universe.
- **How it was done:** a separate script, outside the registered files (`chiocca/eua/depois_do_resultado.py`, commit `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`), reads the company-year table in `resultados/eua/` (outside Git, SHA-256 `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64`) and links the cases as the `aaers` function does. With the restriction on, it reproduces the registered numbers exactly (the test checks); the corrected count ran once, with the restriction off, at 2026-11-29T15:15:59 (UTC).

| Count | Registered (official) | Correction after the result, not registered |
| --- | ---: | ---: |
| Bao et al. cases with affected years from 2009 to 2014 | 57 | 57 |
| With a computed company-year | 25 | 25 |
| With a non-financial company-year evaluated by v1 | 20 | 20 |
| Flagged by v1 in at least one affected fiscal year | 3 | 3 |
| Flagged by v2 in at least one affected fiscal year | 2 | 2 |
| Flagged by the naive rule in at least one affected fiscal year | 0 | 0 |

The corrected count came out equal to the registered one in every row: the deviation changed no number. The registered number stays the official one; the corrected one sits beside it, never in its place.

## 2. Where the computation-day data are kept (EUA-05)

- The `submissions.zip` downloaded on the day of the single computation (the SEC keeps no old snapshots, and without it the outcome cannot be rebuilt) and the company-year table written by the computation are kept in a private project repository (`chiocca-dados-privados`, commit `360bb0aa9fde7ec5ae86ff76927cd98f76cd1388`), outside this repository: `eua/2026-11-29/submissions.zip`, in Git LFS, with SHA-256 `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd`, the same as in the manifest and in the result run; and `eua/2026-11-29/empresa_anos.csv.gz`, in a regular commit, with SHA-256 `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64`, the same as in section 1. Both SHA-256 values were checked on a fresh copy of the private repository. Roberto's decision in the review of pass 1 of the audit.
- The table has alerts by company: it never goes to a public repository, a public release or a document, and this document has no link to it.

## 3. Interest paid in operating cash flow (EUA-02)

- **What the text says:** section 2 of the US pre-registration imports the rules of section 4 of the study 1 pre-registration, whose section 4.1 moves interest paid in the cash flow statement to financing for all companies. Section 3.1, the account's specific rule, defines operating cash flow only by the net cash from operating activities tags, with no adjustment; section 3.1.3 mentions interest paid once, to leave it out of the interest expense candidates, as another concept. The mention shows that the text knew the concept and put no adjustment on operating cash flow, which is consistent with reading the map as the US rule.
- **Roberto's decision (2026-11-29):** the registered text governs and, within it, the specific rule prevails over the general one: the map in section 3.1 is the US rule. Classification: DOCUMENTATION GAP, HIGH severity for interpretation, without changing the result. No registered number changes.
- **What this means:** the US v1 uses operating cash flow as presented, with interest paid inside (under US GAAP it is always operating), while the Brazilian v1 moves it to financing. Between the two countries, this changes the definition of TATA, which enters the M-score, and of earnings not backed by cash, which appears on the profile and triggers no alert. The US result does not measure exactly the same v1 as Brazil.
- **The probable direction with the adjustment:** higher operating cash flow, lower TATA and M-score, and fewer M-score alerts. The effect on the RD is not estimated, and nothing was recomputed.
- **Lab:** the sensitivity analysis is a candidate exploratory lab experiment (gate 3), with its decisions, including what to do when the interest paid tags are missing, written before running, and the label "exploratory, not registered".

## 4. M-score coverage and the composition of the v1 alert (EUA-03)

> After the result, not pre-registered. Counts of the signals in the company-year table only, without the outcome.

- **Coverage:** the M-score can be computed in 8,406 of the 50,255 non-financial company-years from 2011 to 2024 (16.7%); in Brazil, in 5,390 of 6,938 (77.7%, in the [engine v2 descriptions](engine-v2-descriptions.md)). The two accounts missing most often: long-term debt, in LVGI (25,427 company-years), and SG&A, in SGAI (26,653).
- **M above -1.78:** in 560 of the 8,406 computable ones (6.7%).
- **The composition of the 4,798 v1 alerts:** 2,867 from DPO alone, 1,268 from the implied interest rate alone, 429 from the M-score alone and 234 from more than one signal.
- **The reading:** the v1 RD in the US mostly measures DPO and the implied interest rate, and says little about the M-score.
- **Prediction 1:** its reason ("M above -1.78 flags a relevant share of US companies") assumed a coverage the M-score did not have. The registered marking does not change.
- The diagnosis by missing account and by quintile is left to the lab.

## 5. "Each fiscal year separately" in the descriptive statistics (EUA-04)

No deviation (NO ISSUE IDENTIFIED, Roberto's decision of 2026-11-29): the phrase in section 6 comes from study 2's secondary evaluation (section 7.2 of the study 2 pre-registration: "the product's broad rule, the financial companies and each fiscal year separately"), where "each fiscal year separately" means the descriptive statistics of each fiscal year, as the code did.

## 6. Code restrictions the text did not write, found after the result (2026-11-29)

> Found by the Phase 0 audit, after the result. No registered number was changed, and nothing was recomputed. Item (e) is a documented deviation, without recomputation; the others are documentation gaps. The counts are of implementation, without the outcome, made by a script outside the registered files (`chiocca/eua/contagens_depois.py`, commits `b0f3d24f5586f6815bbb4b66a5e3392c0248badf` and `c7391e92a9bad608db0ee0c741401953963b09e5`, both before running), at 2026-11-29T19:34:40+00:00 (UTC).

- **(a) 10-KTs are left out of the universe.** The text says "original 10-Ks", without mentioning the transition report. With a reference date from 2011 to 2024, there are 332 10-KT and 10-KT/A filings, from 308 company-date pairs; 302 of those pairs have no original 10-K on the same date and are left out of the sample. The 10-KT is another form: the reading is consistent with the text, with a DOCUMENTATION GAP.
- **(b) An empty or non-numeric SIC counts as non-financial.** 385 company-years from 2011 to 2024 with a used version have such a SIC; 6 of them ended up among the sample's non-financial companies.
- **(c) A value that is not a number counts as missing.** It is in rule (i) of the docstring of `chiocca/eua/mapa.py`, not in the worked example or the procedure notes. No count.
- **(d) An 8-K filed for several companies counts for each of them.** Of the 9,297 8-K and 8-K/A filings with item 4.02, from 2004 to 2026-04-30, 51 were filed on behalf of more than one CIK (199 company-filing pairs).
- **(e) In the fallback for total liabilities, the code uses equity without noncontrolling interests when equity with them is missing.** Of the 50,255 non-financial company-years from 2011 to 2024, total liabilities came from `Liabilities` in 37,765, from the difference with equity including noncontrolling interests in 4,728, from the fallback (the difference with `StockholdersEquity`, equity without noncontrolling interests) in 6,961, and was not computable in 801. Of the 6,961 through the fallback, at most 132 report noncontrolling interests in another tag (the eight tags searched were written in the script before the count): 39 with noncontrolling interests inside stockholders' equity and 93 with temporary equity only (the "redeemable" tags, outside stockholders' equity). By tag, and a company-year can have more than one: `MinorityInterest` (39); `RedeemableNoncontrollingInterestEquityCarryingAmount` (67); `RedeemableNoncontrollingInterestEquityCommonCarryingAmount` (11); `RedeemableNoncontrollingInterestEquityPreferredCarryingAmount` (16). The split came from a script committed before running (`6e7a04cc7a5c9cbdba3674cc92e404141920e98d`), at 2026-11-29T20:00:27+00:00 (UTC), with only the tags already in it.
  - **Roberto's decision (2026-11-29):** it is a deviation, because the text fixes the concept ("stockholders' equity including noncontrolling interests") and, in a company with real equity noncontrolling interests, the code subtracted only the parent's equity: the registered text governs. There is no recomputation, because correcting it would require deciding after the result which tags count as equity noncontrolling interests, and the "redeemable" ones are temporary equity, outside stockholders' equity: a correction after the result only enters when the text already fixes the rule, with no new decision.
  - **The classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can change a registered number). Documented deviation, without recomputation.
  - **The direction:** in those companies, leverage is higher than under the text.
  - **What could change:** the naive-rule alert and the decile cut, its RD, the paired differences v1 − naive rule and v2 − naive rule, and the naive-rule count in the AAERs. The size of the effect is not known, because there was no recomputation.
  - **Lab:** the sensitivity analysis (the naive rule with equity including noncontrolling interests, by tags written before running) is a candidate exploratory lab experiment (gate 3), with the label "exploratory, not registered".
- **(f) In the measure, the naive rule without computable leverage is out of alert.** It is study 2's registered practice, imported by section 6, without being written in the US text.
- **(g) The prediction criteria** (rounding to the written precision, the denominators and all parts) are in the report generator, committed before the computation (`4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`), not in the pre-registration. No marking changes without the rounding.

## 7. The phrase in section 3.2 in PT (EUA-09)

Section 3.2 in PT says "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`". The "como" is a comparison (the EN says "like"): the US series file is `data/eua_dff.csv`, with its SHA-256 in the manifest, the same way as the CDI's. The registered text does not change.

## 8. The commits

- Frozen code: `dd9b662e1f2d52355722b6fe102d7e5515782115`; registered result: `9be6a9777f6994826f4aaeb38ae1c55e9d0733e8`; script and reproduction test: `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`; corrected count and section 1: the commit that introduces `docs/eua_depois_do_resultado.json`; script for the counts in sections 4 and 6: `b0f3d24f5586f6815bbb4b66a5e3392c0248badf` and `c7391e92a9bad608db0ee0c741401953963b09e5`; computation-day data: commit `360bb0aa9fde7ec5ae86ff76927cd98f76cd1388` of the private repository; split by tag for item (e): `6e7a04cc7a5c9cbdba3674cc92e404141920e98d`; sections 2 to 7: the commit that introduces `docs/eua_depois_do_resultado_minoritarios.json`.
