# Phase 0 forensic audit: proposed corrections

> Prioritized by severity, with what each one would require: an amendment (changing a registered rule before a computation), a documented deviation (recorded beside a result already published) or neither (documentation or engineering outside the frozen artifacts). No correction changes the frozen code, a registered result or a timestamp without Roberto's written decision. Pass 1: the US study, with the status after Roberto's review of 2026-11-29; no correction changed frozen code, a registered result or a timestamp.

| Priority | Finding | Correction | Status (2026-11-29) |
| --- | --- | --- | --- |
| 1 | EUA-02 · interest paid (HIGH for interpretation) | Roberto's option 1: the map in section 3.1 is the US rule, recorded beside the result; the sensitivity stays as an exploratory lab candidate (gate 3) | done (`docs/en/us-after-the-result.md`, section 3) |
| 2 | EUA-06e · total liabilities fallback without noncontrolling interests (HIGH) | documented deviation, without recomputation, with the split by tag (39 of the 132 with noncontrolling interests in stockholders' equity); the naive-rule sensitivity stays as an exploratory lab candidate (gate 3) | done (section 6, item e) |
| 3 | EUA-01 · AAERs (HIGH) | done separately, with no numerical effect | done (section 1) |
| 4 | EUA-04 · ranking by fiscal year | no deviation (study 2, section 7.2) | NO ISSUE IDENTIFIED (section 5) |
| 5 | EUA-05 · copy of the day (MEDIUM) | the two files in the private repository, checked against the registered SHA-256 | resolved (section 2) |
| 6 | EUA-03 · M-score coverage (MEDIUM) | the composition recorded beside the result, "after the result, not pre-registered"; the diagnosis by missing account and by quintile goes to the lab (gate 3) | done (section 4) |
| 7 | EUA-10 · protection (LOW) | tests that fail, instead of skipping, when the result timestamp exists; refusal of a second run also by the timestamp; a SHA-256 registry of the report generator, the corrected-count script and the post-result JSON files; none of it touches a registered file | done after the pass 2 delivery, in its own commits (`45313f9`, `8d30ebc` and `f81c772`) |
| 8 | EUA-06 (a to d, f, g) · unwritten restrictions (LOW) | in a dedicated, dated section of the after-the-result document, with counts without the outcome (not in the procedure notes) | done (section 6) |
| 9 | EUA-07, EUA-08, EUA-09 and EUA-18 (LOW) | registry only; EUA-09 also as a note | done (registry; section 7) |

## Outside this list

- No correction touches `docs/eua_resultado.json`, the result reports or the timestamp.
- The `ots upgrade` of the result timestamp is the only write in `docs/carimbos/`, in its own commit, once Bitcoin confirms.
- Pass 2 adds the corrections for v1, v2, the reader, the Brazilian pipeline, the tests and production.

---

## Pass 2: the rest

| Priority | Finding | Correction | Status (2026-11-30, gate 2b) |
| --- | --- | --- | --- |
| 1 | BR-01 · `montar_base` default (MEDIUM) | entry point `chiocca/montar_base_ate_2023.py`, outside the registry, and the warning at the top of how-to-reproduce | done (`431b76e`); the frozen file did not change |
| 2 | BR-02 · "Admitted fraud" (MEDIUM) | neutral text: "Irregularity admitted by the company"; the identifier `fraude_confirmada` stays as an internal code inherited from the study 1 ground truth | done (`ba53d91`); demo not published |
| 3 | BR-03 · reproduction of study 1 (MEDIUM) | manual job (`workflow_dispatch`), only 2010 to 2023, no artifact, aggregate log | run four times (2026-11-30, 2026-12-01 and 2026-12-07), with every number reproduced; the 3rd run's failure came from the published PDFs, which predated the BR-02 change (`038fd2d`), and went away with the official republication; the 4th run (run 17, `903e782`, on main) passed entirely: closed, resolved (2026-12-07); the 5th (2026-12-25) stopped through the agent's error in the December changes, fixed and rehearsed; the 6th (2026-12-25) stopped because 47 of the 192 reader documents did not come from the CVM site; the 7th (2026-12-27, run 20, `8ecef48`, on main) passed entirely |
| 4 | BR-04 · rules only in the catalog (LOW) | cite the catalog and the hand-worked examples in the next pre-registrations | accepted as practice; nothing changes now |
| 5 | BR-05 · confirmation of section 12 (LOW) | one line in the v2 plan | done (`50d73ab`) |
| 6 | BR-06 · production (LOW) | only when deployment is decided | postponed |
| 7 | Tests (section 4.7 of the registry) | the tests proposed in the findings register table | after gate 2b |
| 8 | BR-12 · DVA account per column (LOW, not verified) | the count in the manual job (`chiocca/v2/motor_v2_br12.py`) | in the job; no reading before its result |
| 9 | BR-13 · prospective label by date (LOW) | dated note with the by-day reading, before the 2027 evaluation | done (`bdbb839`); not an amendment |
