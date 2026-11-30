# Phase 0 forensic audit: self-review (red team)

> A review of the agents' work as if it were someone else's, with no interest in defending it. Pass 1: the decisions of the US study, almost all by the agent of this session. Pass 2 adds v1, v2, the reader, the Brazilian pipeline and the historical decisions. The IDs refer to the [findings register](findings-register.md). Updated on 2026-11-29 with Roberto's decisions in the review of pass 1.

## Answers, one by one (US)

- **Assumptions without enough evidence:** that a missing tag in XBRL means "not computable", as in Brazil, without measuring what that did to the M-score (EUA-03); that US operating cash flow could enter as presented (EUA-02).
- **Decisions with incomplete understanding:** the map without interest paid, written by the agent without noticing that section 2 imported v1's rule 4.1 (EUA-02): the interest paid tags of the Phase 0 proposal (`InterestPaidNet` and `InterestPaid`, `docs/eua-fase-0.md`, line 100) left the map without a line saying why. Roberto decided that the map in section 3.1 is the US rule, but the choice was the agent's, unrecorded, and it changes the definition of TATA and of earnings not backed by cash between the countries. The restriction of the AAERs to the company-years evaluated by v1, copied from the logic of the measures without being in the text (EUA-01). The total liabilities fallback with equity without noncontrolling interests, written as a list of tags without checking whether the fallback companies had noncontrolling interests in another tag (EUA-06e: 39 had noncontrolling interests inside stockholders' equity).
- **Error of this audit:** pass 1 said that "juros pagos" (interest paid) did not appear in the US text ("no occurrence"). It appears once, in section 3.1.3, to take interest paid out of the interest expense candidates. The search was badly done and the statement was not checked before publishing; Roberto decided with that wrong information, and the decision does not change (the mention reinforces reading the map as the US rule). Corrected in the register and in the report.
- **Text or paper misread:** section 8 (EUA-01, decided by Roberto); "stockholders' equity including noncontrolling interests" in section 3.1, read by the code as a list of tags with a fallback (EUA-06e, documented deviation). "Each fiscal year separately" was not misread (EUA-04, no deviation). No paper was used in the implementation besides the Beneish (1999) formula, already frozen in v1.
- **Approximation presented as exact:** not found in the code. The phrase "changes a registered number" in the after-the-result document template was imprecise (the definition is "can change") and was corrected before publishing (`a32a1a4`).
- **Formula, cutoff, variable or transformation changed without authorization:** no frozen formula changed. Two implementation choices were left unrecorded: the AAER restriction and cash without the interest adjustment (EUA-01 and EUA-02); the others are in the sweep (annex A of the register).
- **Undocumented changes:** those of EUA-06 were only in the code or implicit; they now are, with the counts, in a dedicated section of the after-the-result document.
- **Unnecessary complexity:** the study code has a single module, with the frozen functions imported; the report generator and the corrected-count script stay outside the registry. I saw no unused complexity.
- **Untested edge cases:** operating cash flow with interest paid (there was no rule to test); the liabilities fallback in a company with noncontrolling interests in another tag (EUA-06e); the missing copy of the day (EUA-05, resolved). The hand-worked example has an inconsistent data point, which changes nothing (EUA-07).
- **Correct code confused with scientific validity (or the reverse):** the risk exists in reading the US v1 result: v1's positive RD comes mostly from DPO and the implied interest rate, not from the M-score (EUA-03). Correct code does not say that v1 "works" in the US as it does in Brazil.
- **Inadequate baselines:** the naive rule is the registered one. Since the US M-score only exists in companies with long-term debt, it may come close to indebtedness (hypothesis, not computed).
- **Unsupported claim or ignored uncertainty:** the report gives the lower bounds and does not interpret. Prediction 1 had a reason ("the M-score flags a relevant share") that the data did not support, and it was marked as not confirmed.
- **Unlabeled treated as negative:** yes, by registered design: a company-year without an 8-K 4.02 in the window counts as negative in the RD. The report does not say it has no problem.
- **Development and validation contaminated:** no; the rules came frozen from Brazil, and the US map was chosen only by coverage, before any signal (lists written before the count).
- **Temporal integrity broken:** not found (EUA-15).
- **Frozen artifacts or dependencies touched:** no; the registries match (EUA-11). Two tests were adjusted after the computation, described in the commit (EUA-17).
- **Roberto's instructions not followed:** two extra commits in earlier rounds (9f20965 and c019249), reported at the time; an environment hook asked for a commit during the computation, and the agent waited for the end so as not to change the commit recorded in the run. No standing rule was broken.
- **v2 misdescribed:** not in the US documents; the result report calls both v2 and v1 engines, without calling v2 an "evolution".
- **Retrospective optimization recommendation:** none; nothing in this pass proposes changing a signal or a cutoff because of the result.

## A. Decisions reviewed (US)

| Decision | Who asked | Documented | Review |
| --- | --- | --- | --- |
| Account map (section 3.1) | Roberto, coverage rules | yes (registered) | interest paid was left out without a record (EUA-02: gap, HIGH for interpretation; the map is the US rule by Roberto's decision) |
| Liabilities fallback with equity without noncontrolling interests | the agent | no | deviation (EUA-06e), without recomputation; unknown effect on the naive rule |
| Rules (i) to (vi) | the agent, in the hand-worked example | yes (before the code) | (i) gained in the code the non-numeric value rule (EUA-06c) |
| Rules (vii) to (x) | the agent | yes (procedure notes, before the computation) | consistent with the text |
| Restriction of the AAERs to those evaluated by v1 | nobody | no | deviation (EUA-01), with no numerical effect |
| Prediction criteria | the agent, before the computation | yes (generator, `4f2b1aa`) | decided no marking (EUA-14) |
| Adjustments of two tests after the computation | the agent | yes (commit `9be6a97`) | consistent (EUA-17) |
| Default urllib User-Agent for FRED | the agent | yes (`taxa.py`) | FRED refuses others; no personal data |

## B. Possible deviations

EUA-01 and EUA-06e are confirmed and documented deviations: the first with no numerical effect (the corrected count came out equal); the second with an unknown effect on the naive rule, without recomputation (Roberto's decision). EUA-02 is a gap, by Roberto's decision; EUA-04 is not a deviation.

## C. Possible failures

Linking the 8-K to the company by CIK (EUA-06d: 51 filings by more than one CIK); alternative non-candidate tags that leave accounts "missing" when they exist (EUA-03). Losing the copy of the day (EUA-05) is no longer a possible failure: both files are in the private repository, checked.

## D. Verified findings, separated from hypotheses

- **Verified:** EUA-01 (the code restricts; the correction changed no numbers), EUA-03 (coverage counts, redone in a JSON), EUA-06 (counts for each item), EUA-06e (39 of the 6,961 fallback cases with noncontrolling interests in stockholders' equity), EUA-07, EUA-08, EUA-09, EUA-10, EUA-18, the repeated account (none) and the checks with no finding (EUA-04 and EUA-11 to EUA-17).
- **Hypotheses:** that the US M-score comes close to indebtedness; that tags outside the candidates cover part of the missing accounts; that the interest adjustment changes the RD (unknown direction); that the fallback without noncontrolling interests changes the naive rule (unknown size).

## E. Uncertainties and the evidence that would resolve each one

| Uncertainty | Evidence |
| --- | --- |
| Effect of interest paid (EUA-02) | decided that the map is the rule; the effect only through an exploratory lab experiment (gate 3), with the decisions written beforehand and the label "exploratory, not registered" |
| Effect of the fallback without noncontrolling interests on the naive rule (EUA-06e) | the lab's sensitivity analysis (gate 3), with the tags written before running and the same label |
| Missing account or a different tag (EUA-03) | a count, by account, of us-gaap tags outside the candidates in the company-years without the account (lab diagnosis, gate 3) |
| Closeness between the M-score and indebtedness | the diagnosis by leverage quintile (lab, gate 3) |

## F. Impact

- **Engine outputs:** no registered number changes. EUA-02 changes what the US M-score measures (cash with interest paid inside); EUA-06e may change the naive rule, not the engines.
- **Historical experiments:** no Brazilian study is affected.
- **Metrics:** the RD, the comparisons and the prediction markings do not change with EUA-01. With EUA-02 and EUA-06e, only a recomputation would tell, and none was done: the first would touch the engines, the second the naive rule and the comparisons with it.
- **Reproducibility:** the copy of the day is stored and checked (EUA-05).
- **Interpretation:** the US v1 result is mostly DPO and the implied interest rate (EUA-03).
- **Future development:** the US lab (gate 3) starts from these diagnoses, without changing the registered result.

## G. Recommended corrections (not implemented)

See [proposed corrections](proposed-corrections.md).

## Pre-mortem: if the US result is wrong, why

| Likely cause | What the audit did |
| --- | --- |
| 1. The map translates a v1 account badly (such as interest paid) | comparison of each account with v1 and the text; found EUA-02 (gap, decided) and EUA-06e (deviation in the liabilities fallback, which only the naive rule uses) |
| 2. Wrong public version or t-1 in the real XBRL | rules redone by the subagent on the example; in the table, t-1 found in 99.996% of non-financial companies, at 365 or 366 days in 99.9%, and an amendment used in 1.08% |
| 3. Wrong link between the 8-K and the company-year | episode and window rules checked; CIK keys equal in both files; the per-CIK count of filings by several companies remained (EUA-06d) |
| 4. Error in the measures (alignment, bootstrap, orders) | RD, RR and differences redone by hand from the JSON counts; frozen study 2 measure functions, with the same seed |
| 5. Wrong reading of the SEC files | columns checked before reading; row counts in two modes; coverage of each account consistent with what the pre-registration wrote |

Also ruled out: an effect of the AAER restriction (the corrected count came out equal).

---

# Pass 2: v1, v2, reader, pipeline and historical decisions

## Answers, one by one (Brazil and historical decisions)

- **Assumptions without enough evidence:** that a warning and a test are enough to prevent the `montar_base` deviation from happening again (BR-01); that the "Admitted fraud" label of the public cases fit the rule (BR-02).
- **Decisions with incomplete understanding:** the build with the default years on 11/23 (recorded).
- **Text or paper misread:** none in the formulas checked; the subagent, with only the text, reached the same numbers.
- **Approximation presented as exact:** not found.
- **Formula, cutoff or transformation changed without authorization:** not found in v1 or v2.
- **Undocumented changes:** the reverted manifest update is only in the commit messages; the confirmation of v2's section 12 is not recorded (BR-05).
- **Unnecessary complexity:** the v2 platform has many text and document-generation modules; they do not affect the studies.
- **Untested edge cases:** a group with one company-year in Benford (handled in the code, not in the text); reading DFP above 2023 by the study 1 readers outside the study scripts (no test).
- **Correct code confused with scientific validity:** v2 in sample (3 of 13) is description, and the documents say so.
- **Baselines:** the naive rule is the registered one.
- **Unsupported claim:** not found in the documents read.
- **Unlabeled as negative:** by registered design, in study 1 and study 2.
- **Development and validation contaminated:** not found; the `montar_base` deviation happened after both lists were sealed.
- **Temporal integrity:** BR-01 (historical, documented).
- **Frozen artifacts:** the registries match.
- **Roberto's instructions not followed:** the build with the default years (recorded); the BR-02 label against the rule written in the contract.
- **v2 misdescribed:** not in the documents read.
- **Retrospective optimization:** no recommendation of this audit changes a signal or a cutoff.

## Parts A to G (pass 2)

- **A. Decisions reviewed:** see the table of historical decisions in the [findings register](findings-register.md).
- **B. Possible deviations:** BR-02.
- **C. Possible failures:** a new call of `montar_base` without years (BR-01); study 1 data lost without reproduction (BR-03).
- **D. Verified × hypotheses:** verified: BR-01, BR-02, BR-03, BR-04, BR-07 to BR-11; hypothesis: none with a numerical effect.
- **E. Uncertainties:** the separation between extraction, evidence and interpretation in the reader was not checked line by line; a reading of the reader with the stored cases would resolve it.
- **F. Impact:** no registered Brazilian result changes; the reproducibility of study 1 depends on the data outside Git.
- **G. Corrections:** see the [proposed corrections](proposed-corrections.md).

## Pre-mortem: if the 2027 evaluation goes wrong because of code or data

| Likely cause | What the audit did |
| --- | --- |
| 1. Reading 2024 on outside the study script | mapped who reads the DFP; found only the already recorded `montar_base` deviation (BR-01) |
| 2. Wrong point-in-time version | checked `como_era` (last `DT_RECEB` up to the cutoff; latest date on a repeated version) |
| 3. v2 formula different from the text | independent check of Benford and of DEPI from the DVA |
| 4. Sealed list different from the one recomputed in 2027 | checked the SHA-256 registries and the timestamps; the list was not opened |
| 5. Data lost before 2027 | pointed to BR-03 and EUA-05 |
