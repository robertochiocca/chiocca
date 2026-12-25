# Amendment 7 to the study 2 pre-registration (draft)

**Status: draft, not registered.** Written on 2026-12-25 at Roberto's request (Roberto's decision of 2026-12-25, item 8b). Nothing has changed: neither the [study 2 pre-registration](study-2-preregistration.md), nor the frozen code, nor the sealed lists, nor the timestamps. The amendment only takes effect if Roberto approves it; once registered, it enters section 13 of the pre-registration, like the others. The main test (section 7.2) and the exit rule of the [signal policy](signal-policy.md) do not change.

## The problem

Section 4.2 says that 4.7% of the company-years had a relevant restatement from 2013 to 2022, and section 7.2 computes the test's power with that rate. It was counted in all companies and with the last version of each DFP. The test uses another calculation: only the non-financial companies evaluated by v1, and only the version that was public at the cutoff date. Counted this way, the rate is lower, and the test is weaker than written.

| | Written in the pre-registration | Counted as the test counts |
| --- | --- | --- |
| Restatements and compared company-years, from 2013 to 2022 | — | 169 in 4,487 |
| Rate | 4.7% | 3.8% |
| Rate without the scale error | — | 3.2% |
| Rate of the falls only | — | 2.3% |
| Power, if the chance of restating is 1.5 times higher in alert (section 7.2's calculation) | 45% | 39% |
| Power, if it is 2 times higher (the same calculation) | 82% | 74% |

Section 7.2's calculation is approximate. The simulation of the test itself, with the company-years of 2021 and 2022 and the alerts they had, adds something. If the chance of restating is 2 times higher in alert, "positive association" comes out 71% of the time, and the two conclusions that the signal policy requires together, 24%. If it is 1.5 times higher, 37% and 11%. The numbers come from `docs/republicacoes_numeros.json` (`python -m chiocca.v2.republicacoes`), which crosses no alert with restatements.

## Proposed text

1. **The corrected rate and power.** The expected rate of section 4.2, counted as the test counts, is 3.8% (169 restatements in 4,487 company-years, from 2013 to 2022), not 4.7%. The power of section 7.2, by the same calculation, is 0.39 for a rate ratio of 1.5 and 0.74 for 2.0, not 0.45 and 0.82. By the simulation of the test itself, with the ratio of 2.0, the chance that "positive association" comes out is 71%, and the chance that "the engine separates better than the naive rule" comes out with it is 24%. So "no evidence of association" does not prove that there is no link between the alert and the restatements.
2. **What was already public.** The 2024 restatements are in the 2025 DFPs public at the cutoff of 2026-04-30. They were already public when the pre-registration was registered (2026-11-15), when v1's list was sealed (2026-11-21) and when v2's was sealed (2026-11-23). Those of 2025 only appear in the 2026 DFPs, at the cutoff of 2027-04-30.
3. **Who on the project has already looked at the 2024 restatements.** Section 4.3 says that nobody computes or looks at them before the list is sealed.
   - (a) **In the search for part 1 of the ground truth, some were seen.** From 2026-11-15 to 2026-11-19, before v1's list was sealed, Roberto and Claude (claude.ai) read public documents on refilings and restatements, as section 5 requires. The [search log](study-2-ground-truth-part-1-search.md) shows two companies that restated 2024 numbers. Neither became a ground truth case. Engine v1 was already fixed, and the list came from the frozen code, without this information.
   - (b) **In the agent's environment, none was computed.** By the repository's code and records, up to 2026-12-25 no comparison between the 2024 version used and the 2024 comparative column of the 2025 DFP was computed, recorded or shown, and the counting code refuses fiscal years beyond the seal. The known times when the 2024 and 2025 DFP files were processed are already written down: when the base was assembled on 2026-11-07 (amendment 3, item 1) and on 2026-11-23 (finding BR-01 of the [findings register](audit/findings-register.md)); when the two lists were computed, which reads the 2025 DFP only as engine input (section 4.3); and when the column names of the 2024 DFP zip were read, without any value (finding BR-17).
   - (c) **Outside the agent's environment:** [Roberto fills this in. Apart from the two in item (a), nobody looked at any 2024 restatement; or someone did: who, by their role in the project, when and at what. The external review of 2026-12-25 goes here.]
4. **Three descriptive-only readings.** They come out beside the test of section 7.2, without a result criterion and without the expression "positive association":
   - **without the scale error:** the same DR, counting as no restatement the company-year in which equity and net income change exactly a thousand times;
   - **falls only:** the same DR, only with the restatements that reduce equity or net income;
   - **within the deciles:** the DR of the relevant restatement within the leverage deciles of each fiscal year, by the calculation of [BR-EXP-002](lab/brazil/BR-EXP-002-v1.md).

   Each one comes out with the DR and the one-sided 95% interval, with the seed and the 10,000 company resamples of section 7.2. In the first two, the naive rule comes out beside it; in the third it does not, because it is itself the most indebted decile. In v2's arm (amendment 5), the same three come out.
5. **The code of the three readings.** A script of its own, outside the frozen code, written, tested with synthetic data and registered by its SHA-256 before 2027-05-31. It only runs after the result of the section 7.2 test is recorded in a commit.
6. **What does not change.** The main test, the measure, the seed, the criteria, the dates and the predictions of section 7; the exit rule of the signal policy; the sealed lists, their SHA-256, the frozen code, the manifest, the timestamps and amendments 1 to 6. None of the three readings changes the test's conclusion or serves to reopen it.

## Points for Roberto to decide before registering

- **Item 3(c).** Only Roberto can fill it in. If someone looked, the amendment holds all the same, and the evaluation report says so beside the 2024 result.
- **The sentence on the "State of Chiocca" page and in the signal policy.** Both say that, "under the pre-registration's rule, no one on the project computes or looks at them before the evaluation". That is the rule, but item 3(a) shows that two had already been seen. The agent recommends adding this to the sentence when the amendment is registered. The site only changes with Roberto's approval.
- **The scale error.** The text uses "exactly a thousand times". With a tolerance of up to 0.5%, the scale errors of 2010 to 2022 go from 35 to 40. The agent recommends the exact calculation, which does not require choosing a tolerance.
