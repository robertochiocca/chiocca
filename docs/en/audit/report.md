# Phase 0 forensic audit: report

> A read-only audit of the code, the data and the results, requested by Roberto on 2026-11-29, in two passes: pass 1 (the US study) and pass 2 (v1, v2, reader, Brazilian pipeline, design, tests, historical decisions and production; the literature map has its own document). The EUA-nn IDs are from pass 1 and the BR-nn ones from pass 2. Findings have an ID (EUA-nn), a classification and a severity, with the full evidence in the [findings register](findings-register.md). A flag, not an accusation; no company is named.

## One-page summary (pass 1, US)

**The question.** Did the registered result of the US study (single computation of 2026-11-29, commit `9be6a97`) come from code that does what the registered text says?

**The short answer.** Almost entirely, yes. The signal formulas, the account map, the public version at the cutoff, the cutoff, the 8-K window, the episodes, the exclusions, the measures and the marking of the predictions were checked against the registered text and match; an independent check, made by a subagent that saw only the registered text and the input numbers, reached the same values as the code to the 15th decimal place. All the SHA-256 registries match the files, the timestamp of the US registration is confirmed on Bitcoin, and the PT and EN reports match the result JSON.

**Two high-severity points.**
1. **AAERs (EUA-01):** the AAER description only counted the v2 alert and the naive-rule alert in the company-years evaluated by v1, a restriction that section 8 does not have. Roberto decided for the literal reading; the corrected count, done separately, came out equal to the registered one (the deviation changed no number). It is documented in [`docs/en/us-after-the-result.md`](../us-after-the-result.md).
2. **Interest paid (EUA-02):** Brazil's v1 takes interest paid out of operating cash flow (study 1 pre-registration, section 4.1); the US map uses cash as presented, and the US text mentions interest paid once, in section 3.1.3, only to take it out of the interest expense candidates (correction of 2026-11-29: the first version of this report said the text did not address the subject). This touches TATA, the M-score and earnings not backed by cash. **Roberto's decision (2026-11-29):** the map in section 3.1 is the US rule; DOCUMENTATION GAP, HIGH for interpretation, without changing the result. Nothing was recomputed.

**What the v1 result in the US means (EUA-03).** The M-score can only be computed in 16.7% of US non-financial companies (77.7% in Brazil), because long-term debt and SG&A are missing, and the text says to treat a missing account as "not computable". So the US v1 is almost all DPO jump and implied interest rate: of 4,798 company-years in alert, 2,867 from DPO alone, 1,268 from the interest rate alone, 429 from the M-score alone and 234 from more than one. This explains the alert rate of 11.7% to 16.0% (the predicted one was 25% to 45%), with no implementation error, and changes what the US v1 RD means: it mostly measures DPO and the implied interest rate.

**Other points.** A reading of the ranking metrics "each fiscal year separately" (EUA-04, later no deviation); the copy of the computation-day `submissions.zip`, which only existed in this ephemeral environment (EUA-05, later resolved); and implementation restrictions that are only in the code or implicit (EUA-06), besides minor documentation and engineering points.

**What stands.** The registered result does not change. After Roberto's review (section "Roberto's review of pass 1", at the end of pass 1), it carries three documented reservations, with no number changed: the AAER deviation with no numerical effect (EUA-01), operating cash flow as presented (EUA-02) and the total liabilities fallback without equity noncontrolling interests, with an unknown effect on the naive rule (EUA-06e).

## Coverage map (pass 1)

| File | Reading | Reason |
| --- | --- | --- |
| `chiocca/eua/estudo.py` | whole | the study code; reread in this pass in the sample, signal, engine, outcome, measure, AAER and single-computation functions |
| `chiocca/eua/mapa.py` | whole | the account map and Benford |
| `chiocca/eua/relatorio.py` | whole | the report generator and the prediction criteria (4f2b1aa) |
| `chiocca/eua/registro.py`, `taxa.py`, `notas.py`, `depois_do_resultado.py` | whole | the freeze, the DFF, the notes and the corrected count |
| `chiocca/eua/itens.py` | partly | `entregas` and `tem_item` (the 8-Ks); `contagens` is from Phase 0 |
| `chiocca/eua/fsds.py` | partly | `exige`, `ano_compustat` and the candidate lists; the rest is from Phase 0 |
| `chiocca/eua/rotulos.py` | partly | `tabelas` and `ciks_ligados` (the AAERs) |
| `chiocca/eua/sec.py` | partly | the client, the User-Agent and the manifest |
| `chiocca/eua/fase0.py`, `pre_registro.py` | not read | Phase 0 and the text generation, outside the computation |
| `chiocca/sinais/mscore.py`, `dpo.py`, `juro_implicito.py`, `lucro_sem_caixa.py`, `resultado.py`, `chiocca/cdi.py`, `chiocca/corte.py` | whole | the frozen v1 functions that the study calls |
| `chiocca/sinais_amostra.py` | partly | `alertas` and `decil_superior` |
| `chiocca/v2/motor_v2/motor.py`, `benford.py`, `escore.py` | whole | the frozen v2 that the study calls |
| `chiocca/v2/estudo2/secundaria.py` | partly | the measure functions used (rates, rd, bootstrap, bound, ranking, orders) |
| `chiocca/variaveis.py` | partly | v1's interest paid and leverage (for EUA-02) |
| `tests/test_eua_*.py` | whole | the US study tests |
| `tests/test_eua_fase0.py` | partly | the registration, timestamp and manifest tests |
| `docs/pre-registro-eua.md` | whole | the registered text |
| `docs/eua-notas-de-procedimento.md`, `docs/eua-resultado.md`, `docs/en/us-results.md` | whole | the notes and the result |
| `docs/eua_resultado.json`, `docs/eua_codigo_congelado.json` | whole | the result and the registry |
| `docs/eua_fase0_numeros.json`, `docs/eua-fase-0.md` | partly | the account coverage and the numbers of the 11/28 review |
| `data/exemplo_eua.json` | whole | the hand-worked example |
| `resultados/eua/empresa_anos.csv.gz` | partly | only the computability and alert columns, never the outcome column; no new relation between signal and 8-K was computed |
| `data/eua/` (SEC files) | not read | only file names and SHA-256; the study was not run again |

## 1. Repository and tests (US)

- **Confirmed:** the whole suite passes (see section 7). The US study tests check the hand-worked example byte by byte, the reproduction of the example by the code (tolerance of 1e-9), the sample, map, episode, window, measure and AAER rules on synthetic data, the freeze registry, the timestamp, the equality between the reports and the JSON, and the refusal of a second run.
- **Suspicions and gaps:** the tests that depend on the result skip (do not fail) if the JSON disappears; only the timestamp test would fail (EUA-10). The tests check the code against the example written by the agent itself; this pass's independent check covers that point (EUA-13).

## 2. Formulas → code (US)

For each rule: the definition in the registered text, the code and the comparison.

| Rule | Registered text | Code | Result |
| --- | --- | --- | --- |
| M-score (eight components, TATA from the cash flow statement) | v2 pre-registration, 3.1; study 1, 4.1 | `chiocca/sinais/mscore.py` (frozen) | matches; redone by the subagent |
| DPO jump, fiscal-year decile | v2, 3.2; study 1, 4 | `dpo.py`; `sinais_amostra.alertas` | matches |
| Implied interest rate > rate + 10 p.p. | US, 2 and 3.2; v2, 3.2 | `juro_implicito.py`; `cdi.medio` on the DFF | matches; 12-month window without the first day |
| Naive rule (total liabilities ÷ total assets) | US, 6; study 1, 7 | `estudo.alavancagem`; `alertas` | matches |
| Standardized Benford | v2, 3.3; US, 3.1 | `mapa.numeros_do_benford`; `benford.py` (frozen) | matches; counts and deviation redone by the subagent |
| v2 score and alert | v2, 4 | `escore.py` (frozen), DEPI from the DVA off | matches; the DVA does not exist in the US (US, 3.1) |
| Account map, fallbacks and flags | US, 3.1, 3.1.1 and 3.1.3 | `mapa.py` | matches, except interest paid (EUA-02) |
| Tags chosen only by coverage | US, 3.1.1 and 3.1.3 | `fsds.RECEITA_CANDIDATAS`, `AMPLIACOES` | lists written before the count; no tag outside the candidates; no relation with the outcome |
| t-1 from the same 10-K | US, 3.1 | `mapa.datas_anteriores` | matches; t-1 found in 50,253 of 50,255 non-financial company-years, at 365 or 366 days in 99.9% |
| Public version at the cutoff | US, 3.3 | `estudo.versoes` | matches; an amendment used in 1.08% of non-financial company-years |
| Cutoff (last day of the 4th month) | US, 3.3 | `chiocca.corte.data_corte` (frozen) | matches |
| 8-K 4.02 episode and 12-month window | US, 5; notes (vii) and (x) | `estudo.episodios`, `desfecho`, `datas_dos_8k` | matches |
| Exclusions in order | US, 4; notes (ix) | `estudo.versoes`, `empresa_anos`, `calcula` | matches |
| Measures, bootstrap and comparisons | US, 6 | `estudo.medidas` with `secundaria` (frozen) | matches; RD, RR and differences redone by hand from the counts |
| AAER description | US, 8 | `estudo.aaers` | confirmed deviation, with no numerical effect (EUA-01) |
| Marking of the predictions | US, 9 | `relatorio.previsoes` (written before the computation) | matches the literal text; the rounding rule decided no marking (EUA-14) |

- **Confirmed:** EUA-01 (deviation, with no numerical effect).
- **Suspicions:** EUA-02 (interest paid), EUA-04 (ranking by fiscal year).
- **Limitations:** EUA-03 (M-score coverage).
- **Open:** Roberto's decision on EUA-02 and the reading of EUA-04.

### 2.1 The v1 alert rate in the US

From the company-year table only, without the outcome, in the 50,255 non-financial company-years from 2011 to 2024:

| v1 signal | Computable | Fires among the computable |
| --- | ---: | ---: |
| M-score > -1.78 | 8,406 (16.7%) | 560 (6.7%) |
| DPO jump in the decile | 30,174 (60.0%) | 3,024 (10.0%, by construction) |
| Implied interest rate > DFF + 10 p.p. | 11,123 (22.1%) | 1,452 (13.1%) |

Of the 4,798 v1 alerts among the 34,984 evaluated (13.7%): 2,867 from DPO alone, 1,268 from the implied interest rate alone, 429 from the M-score alone and 234 from more than one signal; 19,612 evaluated company-years only have DPO computable. The M-score is missing mostly because of LVGI (long-term debt missing in 25,427 company-years) and SGAI (SG&A missing in 26,653). These gaps match the coverage written in the pre-registration (section 3.1.2: long-term debt in 39.9% and SG&A in 39.6% of the sample's 10-Ks), but the joint coverage of the M-score was not written, and prediction 1 said that "M above -1.78 flags a relevant share of US companies". In Brazil, the v1 rate was 49.9%, with 59.8% of the alerts coming from the implied interest rate and the M-score computable in 77.7% of non-financial companies. It is the US distribution combined with the missing-account rule; it is not an implementation error (EUA-03).

## 3. Data pipeline (US)

- **Confirmed:** the reader checks the columns of each file before reading; reading 2016Q1 in two modes gave the same row counts ([procedure notes](../us-procedure-notes.md)); the 68 quarters downloaded on the computation day are identical to those of Phase 0, and only `submissions.zip` changed. Values are only the company's own, in dollars, in the us-gaap taxonomy, with a missing account as "not computable", never zero.
- **Suspicions and limitations:** the 8-K is linked to the company by CIK, and a filing by several companies counts for each CIK (written only in the Phase 0 code; EUA-06). A missing tag does not distinguish "the company does not have the account" from "the company used another tag" (EUA-03).

## 4. Temporal integrity (US)

- **Confirmed:** the version used is the last one filed up to the cutoff; t-1 comes from the same 10-K; the SIC is the filing's; the outcome is an episode that opens after the cutoff; the average rate uses the days of the fiscal year; the AAERs are description only. No data after the cutoff enters the signals.
- **Reservation:** the US TATA and M-score follow the map in section 3.1, not v1's rule 4.1 (EUA-02; Roberto decided that the map is the US rule). This is not temporal leakage, it is a matter of specification.

## 5. Experimental design (US)

- **Confirmed:** the main measure is on the company-years evaluated by v1, with a company bootstrap (5,959 companies) and the same seed for the three arms; the v2 alert comes from all company-years that v2 evaluates; the naive rule is the fiscal-year decile among non-financial companies.
- **Limitations (only pointed out):** the group evaluated by v1 is mostly the group with DPO computable; the M-score only exists for those with the long-term debt and SG&A tags, which may bring it closer to indebtedness, and so to the naive rule (hypothesis, not computed). The label is the non-reliance statement (8-K 4.02), not a confirmed problem, and the absence of an 8-K does not prove the absence of a problem. There are six comparisons (three RDs and three paired differences) and eight predictions, with no multiple-testing correction, as registered.

## 6. Reproducibility (US)

- **Confirmed:** the eight SHA-256 registries match the current files (the two apparent differences in the reader follow the written rules of those registries: the switch line in `secao.py` and the check of `ipe.py` only up to the measure). The timestamp of the US registration has three Bitcoin attestations (blocks 977348, 977351 and 977367), checked against the blocks' Merkle root on a public explorer. The SHA-256 of the result JSON matches the result timestamp, which was still waiting for confirmations for the `ots upgrade`. The PT and EN reports match the JSON (test and check by hand). The code refuses a second run.
- **Fragility, resolved:** the copy of the `submissions.zip` of 2026-11-29, without which the outcome cannot be recomputed, and the company-year table only existed in this ephemeral environment (EUA-05). They are now in a private project repository, checked against the registered SHA-256 on a fresh copy.
- **The numbers of the 11/28 review (US):** 68 of 68 quarters, 5.5 GB of the Financial Statement Data Sets (5,498,729,366 bytes), 1.6 GB of the Phase 0 `submissions.zip` (1,577,451,757 bytes) and 3,308 distinct companies with an 8-K 4.02 from 2009 to 2026-04-30 match `docs/eua_fase0_numeros.json` and `docs/eua-fase-0.md`. The Brazilian numbers of the review are left to pass 2.

## 7. Suite run and CI

The whole suite passes locally in this pass (lint, formatting, types and tests). The CI of each commit of the pass is reported job by job in the end-of-pass-1 message.

## 8. Production

See section 14 (pass 2).

## 9. Pending items of pass 1

- Roberto's decision on interest paid (EUA-02): done (next section).
- The reading of "each fiscal year separately" in the descriptive statistics (EUA-04): done (next section).
- The `ots upgrade` of the result timestamp: done in `a06b1f6`, with three Bitcoin attestations (blocks 978082, 978083 and 978094) checked against the blocks' Merkle root.

## Roberto's review of pass 1 (2026-11-29, gate 2a)

The criterion: the registered text governs; within it, the specific rule prevails over the general one; a correction after the result only enters when the text already fixes the rule, with no new decision.

| Finding | Decision | Final classification | Where it went |
| --- | --- | --- | --- |
| EUA-01 | literal reading of section 8; corrected count | CONFIRMED METHODOLOGICAL DEVIATION + DOCUMENTATION GAP, HIGH; no numerical effect | after the result, section 1 |
| EUA-02 | the map in section 3.1 is the US rule (option 1) | DOCUMENTATION GAP, HIGH for interpretation | after the result, section 3; self-review |
| EUA-03 | record the coverage and the composition, counts only | EMPIRICAL LIMITATION + DOCUMENTATION GAP, MEDIUM | after the result, section 4 ("after the result, not pre-registered") |
| EUA-04 | no deviation (study 2, section 7.2) | NO ISSUE IDENTIFIED | after the result, section 5 |
| EUA-05 | store the two files | resolved | private repository `chiocca-dados-privados`; after the result, section 2 |
| EUA-06 (a to d, f, g) | record in a dedicated, dated section, with counts without the outcome | DOCUMENTATION GAP, LOW | after the result, section 6 |
| EUA-06e | documented deviation, without recomputation; the split by tag found 39 of the 132 with noncontrolling interests inside stockholders' equity | CONFIRMED METHODOLOGICAL DEVIATION + DOCUMENTATION GAP, HIGH | after the result, section 6 (e); the lab as an exploratory candidate |
| EUA-07 and EUA-08 | registry only | ENGINEERING WEAKNESS and DOCUMENTATION GAP, LOW | findings register |
| EUA-09 | registry and note | DOCUMENTATION GAP, LOW | after the result, section 7 |
| EUA-10 | done after the pass 2 delivery, in its own commits (gate 2b) | ENGINEERING WEAKNESS, LOW | `45313f9`, `8d30ebc` and `f81c772`; `docs/eua_protecao_registro.json` |
| EUA-18 | record | DOCUMENTATION GAP, LOW | findings register |

The sweep of the rules imported from study 1 is in annex B of the register: no rule that is not applied and not written changes a registered number (the repeated account of amendment 8 does not occur; the flags do not enter any computation).

---

# Pass 2: the rest

## 10. Summary of pass 2, in plain language

**What was looked at.** The v1 and v2 formulas against the registered text, with a second independent check (the subagent redid the two Brazilian hand-worked examples with only the text and the inputs, and reached the same numbers as the code); the point-in-time base; who reads the data from 2024 on and how the seal protects that reading; the v2 invariant; the numbers of the 11/28 review; the tests; the historical decisions; production.

**What was found.**
- Nothing that changes a registered Brazilian result. All the formulas checked match the registered text or, where it does not go into detail, the catalog and the code docstring, which the hand-worked examples had already fixed.
- The already recorded `montar_base` deviation (BR-01) can still happen again, because the frozen file's default still reads up to 2025; the warning and the test exist, but they do not prevent a manual call.
- The product contract says that no field says "fraud", but the demo has the case type "Admitted fraud" (BR-02).
- Study 1 cannot be redone live in this environment, because the results and the store are missing (BR-03); here, the invariant and the description of v2 in sample are only checked through the recorded registries. The BR-03 manual job redid everything outside this environment, in four runs (2026-11-30, 2026-12-01 and 2026-12-07), with every number reproduced; the 4th (run 17, `903e782`, on main) passed entirely, and BR-03 is closed as resolved (see BR-03 in the corrections table).
- Several computation rules are only in the catalog or in the docstring, not in the pre-registrations (BR-04), and the confirmation of the sentence in section 12 of the v2 pre-registration is not recorded (BR-05).
- Production is a static site and a local API, without authentication, logs or backup (BR-06).
- The sweeps requested at gate 2a (annex C of the register): all filters, universes, exclusions and imported rules of v2 and study 2 are written in the text, except two implementation points with no known effect: the DVA depreciation account chosen column by column (BR-12, which could not be verified here, without the Brazilian base) and the prospective label by date, without the time (BR-13).

## 11. Coverage map (pass 2)

| File | Reading | Reason |
| --- | --- | --- |
| `chiocca/sinais/*.py` | whole | the v1 signals |
| `chiocca/variaveis.py` | partly | the account codes, the cash flow statement (depreciation and interest paid) and leverage |
| `chiocca/sinais_amostra.py` | whole | v1 sample and alerts |
| `chiocca/base.py` | partly | `como_era` and `duas_leituras` (point-in-time version and reading of t+1) |
| `chiocca/montar_base.py`, `chiocca/dados.py` | partly | the default years and the downloads |
| `chiocca/v2/lacre.py` | whole | the seal and the study block |
| `chiocca/v2/comparativo.py` | partly | the reading of t+1 and the seal guard |
| `chiocca/v2/estudo2_numeros.py` | partly | the 2024 and 2025 metadata |
| `chiocca/v2/motor_v2/motor.py`, `benford.py`, `escore.py`, `dva.py` | whole | v2's three changes |
| `chiocca/v2/motor_v2/avaliacao.py` | partly | the v2 arm in study 2 |
| `chiocca/v2/motor_v2/lista.py`, `abertura.py`, `registro.py` | not read line by line | checked through the SHA-256 registry and the tests |
| `chiocca/v2/estudo2/*.py` | partly | `secundaria` (the measures) and the `como_era` calls |
| `chiocca/v2/api.py`, `modelos.py`, `demonstracao.py` | partly | production and the BR-02 label |
| `chiocca/v2/leitor/*`, `chiocca/v2/leitor_f1_2/*`, `chiocca/v2/ipe.py` | not read line by line | checked through the registries, the tests and term searches; the separation between extraction, evidence and interpretation was not checked line by line (a limit of this pass) |
| `chiocca/cvm.py`, `enet.py`, `grupos.py`, `metricas.py`, `americanas.py`, `emenda5.py` | partly or only by search | years read and `como_era` calls |
| `chiocca/v2/investigacao.py`, `na_data.py`, `armazem.py`, `monitor.py` and the text modules | only by search | use of the seal and terms |
| `tests/` | partly | the registry, invariant and seal tests and those that skip without data |
| `data/exemplo_resolvido.json`, `data/exemplo_motor_v2.json` | whole | the independent check |
| `data/brutos/cvm/` | only names, dates and manifest | no file from 2024 on was opened |
| `docs/pre-registro.md`, `docs/pre-registro-motor-v2.md` | sections 4, 4.1, 7, amendments 2, 4, 7 and 10; sections 1 to 4, 10 and 12 | the formulas and the rules |
| PR descriptions | not read | a limit of this pass; the commit history and the deviation log were used |

## 12. Formulas → code (v1, v2 and reader)

| Rule | Registered text | Code | Result |
| --- | --- | --- | --- |
| M-score, eight components, TATA from the cash flow statement, missing account "not computable" | study 1, 4 and 4.1; v2, 3.1 | `mscore.py` | matches; redone by the subagent on the worked example (M = -1.7932, no trigger) |
| Interest paid moved to financing | study 1, 4.1 | `variaveis.le_ordem` (lines 154 to 160) | matches |
| DPO jump, fiscal-year decile | study 1, 4; v2, 3.2 | `dpo.py`; `sinais_amostra.alertas` | matches (jump of 48.3555 in the example) |
| Implied interest rate > CDI + 10 p.p. | study 1, 4; v2, 3.2 | `juro_implicito.py`; `cdi.medio` | matches (9.6667 p.p., no trigger) |
| Earnings not backed by cash (profile only) | study 1, 4 (no formula) | `lucro_sem_caixa.py`: average assets | the text gives no formula; the catalog and the code use average assets (BR-04) |
| Weight of non-recurring gains | study 1, amendments 2, 4, 5 and 7 | `peso_nao_recorrente.financeiras` | matches (parent account, positive part of the total, ambiguous denominator refused) |
| Naive rule: (assets − top-level equity) ÷ assets | study 1, 7 and amendment 7 | `variaveis.alavancagem` | matches |
| DEPI from the DVA: only with v1's DEPI not computable, only in the open data, 7.04.01/7.05.01/7.07.01 | v2, 3.1 | `dva.py`; `motor.aplica_depi_dva` | matches; redone by the subagent (DEPI = 0.8333; M = -1.9403) |
| Benford: numbers, deviation, bands by count, standardization, minimum of 20 | v2, 3.3 | `benford.py` | matches; redone by the subagent (difference of 2e-13); totals and subtotals count together with the child accounts, as the text says ("the non-zero values") |
| Score: highest percentile, `rank(pct=True)`, 90% quantile with linear interpolation | v2, 4 | `escore.py` | matches |
| Reader: literal excerpt with a reference, no accusation | reader pre-registration | `chiocca/v2/leitor*` | only by term search: no "fraude" in the reader, the investigation or the PDF; a line-by-line check is outside this pass |

- **Confirmed:** no deviation in the Brazilian formulas.
- **Gaps:** BR-04 (rules only in the catalog or in the docstring).

## 13. v1 × v2

| Aspect | v1 | v2 |
| --- | --- | --- |
| What it aims at | flagging by fixed rules (M > -1.78, DPO decile, interest rate > CDI + 10 p.p., weight decile) | the same, with three changes tied to documented v1 failures |
| Signals | M-score, DPO, interest rate (non-financial); weight (financial) | the same, plus the standardized Benford deviation in both groups |
| DEPI | only from the cash flow statement | cash flow statement; if not computable and in the open data, from the DVA |
| Alert | some signal fires | score (highest percentile) in the 90% quantile of the fiscal year and the group |
| Missing values | "not computable" | the same; percentiles only among the computable |
| Bridge | — | invariant: with the three changes off, equal to v1 in the 9,474 company-years (`docs/motor_v2_invariante.json`) |

Neither strayed from its own specification in the parts checked. The `chiocca/v2/` folder is the platform's second generation; engine v2 is only `chiocca/v2/motor_v2/`.

## 14. Data pipeline and temporal integrity (Brazil)

- **Point-in-time version:** `base.como_era` picks the most recent version filed up to the cutoff, by `DT_RECEB`; the same version listed twice keeps the latest date (conservative); a version earlier than the open data's comes from ENET, consolidated only; a repeated account with different values becomes "not computable".
- **Data from 2024 on, on disk:** the 2024, 2025 and 2026 DFP (and the 2024 FCA, FRE and IPE) have been in the versioned manifest since Phase 1 (2026-11-07) and were downloaded again on 11/23. That is the original design: the protection is the seal. None of them was opened in this audit.
- **Who reads the DFP without the v2 seal:** the study 1 scripts (which predate the seal) and those of the frozen studies. `comparativo.leitura_seguinte` refuses t+1 above 2023; `estudo2_numeros.entregas_dfp` only reads the 2024 and 2025 filing metadata, as Roberto's decision of 2026-11-07 allows and the study 2 plan declares; `duas_leituras` is not called; `montar_base` has the default of 2010 to 2025 (BR-01).
- **Not checked:** duplicates, entity mapping, accounting reconciliation and coverage by industry in the real data (they would require reading the raw files and the store, absent here).

## 15. Experimental design (Brazil, only pointed out)

- Study 1: 13 hittable cases; v1 hit 7, against 8.56 expected by chance (post-study-1 analyses, section 1): power is low, as the repository itself records.
- Study 2: secondary evaluation of 2024 and 2025 from 2027-05-31, with v2 as an arm (amendment 5); main evaluation from 2030. v2 in sample (3 of 13 against v1's 7 of 13) is description, not a test.
- Dependence between company-years of the same company (company bootstrap in study 2), multiple tests without correction, the naive rule registered and with the same window.

## 16. Reproducibility (Brazil)

- The SHA-256 registries match (EUA-11). The invariant and the description of v2 in sample are only checked through the recorded JSON files; the live recomputation skips in this environment (BR-03), and the manual job redid it in all four runs, with the invariant and the 2023 list equal to the recorded ones.
- The numbers of the 11/28 review match: 49.9% (3,345 of 6,704) and 10.1% of non-financial companies in alert; 7 of 13 and 3 of 13 cases; 108.3 and 121 false alarms per hit.

## 17. Tests

See the [findings register](findings-register.md), tests section, with the proposals.

## 18. Production

The API is local-only FastAPI (uvicorn on 127.0.0.1), with GET routes, the seal and the demo mode, without authentication or rate limiting; the deployment is only the static demo on GitHub Pages (the API deployment is postponed by a recorded decision); CI covers lint, formatting, types, tests on two Python versions, dependency audit, screen tests with axe and the demo; there is almost no logging (four `logging` calls in the package); there is no backup besides the SHA-256 manifests of the downloaded data (BR-06).

## 19. Roberto's review of pass 2 (2026-11-30, gate 2b)

**Final state of the audit.** The US result stays as it is, with three documented reservations beside it: EUA-01 (no numerical effect), EUA-02 (interpretation) and EUA-06e (deviation without recomputation, unknown effect). The Brazilian studies stay with no confirmed finding. No registered file changed.

| Finding | Roberto's decision | Status |
| --- | --- | --- |
| EUA-10 | protection of the result | done: tests that fail with the timestamp (`45313f9`), refusal by the timestamp (`8d30ebc`) and SHA-256 registry (`f81c772`) |
| BR-01 | entry point for 2010 to 2023 and warning at the top of how-to-reproduce | done (`431b76e`) |
| BR-02 | neutral text: "Irregularity admitted by the company" | done (`ba53d91`); `fraude_confirmada` stays as an internal code inherited from the study 1 ground truth |
| BR-03 | manual job for 2010 to 2023, without artifacts and with an aggregate log | run four times (2026-11-30, 2026-12-01 and 2026-12-07), with every number reproduced: the study 1 base, signals and sample (6,938 non-financial company-years and 517 financial), the v2 invariant, the 2023 list and the BR-12 count. In the 3rd, 819 tests passed and 1 failed, because the published demo PDFs predated the approved change to the BR-02 PDF (`038fd2d`), with no difference in any number; after the official republication (gh-pages `00231b9`), the 4th run (run 17, `903e782`, on main, 2026-12-07) passed entirely, with 821 tests passed, 6 skipped for the same reasons and no failure: **closed, resolved** |
| BR-04 | practice for the next pre-registrations | nothing changes now |
| BR-05 | one line in the v2 plan | done (`50d73ab`) |
| BR-06 | only when deployment is decided | postponed |
| BR-12 | the count in the manual job | no reading before its result |
| BR-13 | by-day reading, in a dated note | done (`bdbb839`); not an amendment |

The English versions of the six audit documents are in `docs/en/audit/`, with the pairs in the parity test.
