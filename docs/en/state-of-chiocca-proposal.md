# State of Chiocca: proposal for the page and the badge

> **Written on 2026-12-24 as a draft, at Roberto's request in the reply to the report of 2026-12-23, under the [signal policy](signal-policy.md), sections 4 and 6. The page text and the badge sentences were approved by Roberto on 2026-12-24, with the changes of item 1 of his reply to the report of 2026-12-24, already made here. On 2026-12-25, he approved the publication of the page and the badge on the official site, with the text changes of the same date, also already made here (section f). In the next reply, also of 2026-12-25, he gave three new sentences for the page and approved publishing them (section g). On the evening of 2026-12-25, he gave two more, and the page of the Americanas autopsy (section h). On 2026-12-26, he approved one more sentence and the "How it works" page (section i).** His eight decisions of 2026-12-24 are in section e. He brought forward the badge code, which the policy left for January. The Portuguese text of the page and of the badges is in the matching section of the [Portuguese version](../estado-do-chiocca-proposta.md).

## a) The page text

The page is new, at `/estado-do-chiocca/`, in PT and EN, in the site's black-and-white look. It does not repeat "How the engine was tested": it points to it. On the page, another page's name in quotes is the link to it.

### English text

---

#### State of Chiocca

What is shown, what is not, and what is under test.

#### What Chiocca is

Chiocca is a research project on accounting fraud detection in Brazilian listed companies, using the CVM's open data. It computes signals of manipulation in the financial statements, and each calculation uses only the version that was public on the date. An alert says where to look.

#### The goal

To reach a proven detector that shows, with tested numbers, which companies deserve investigation.

#### What Chiocca is not

- It is not an accusation: an alert does not prove fraud.
- It is not investment advice.
- It is not a ranking: Chiocca publishes no ranking and no list of companies in alert. The demo only shows companies from cases that are already public.

#### What is shown

- **The software computes what the pre-registration requires.** In the run of 2026-11-09, the product's calculation reproduced study 1: 9,474 of 9,474 company-years equal, column by column. Each formula is also checked against hand calculations.
- **Study 1 was redone from the stored copies of the data.** On 2026-12-15, the study's code, without a single line changed, ran again on the stored copies, and the 3,884 compared numbers of the registered result came out equal, including the detections.

This shows that the calculation is right. It does not show that the alerts are right.

#### What is not shown

It is not shown that the alerts do better than chance, nor that they do better than a simple rule. In study 1, with fiscal years 2010 to 2023 and the rules fixed before looking at the data:

- the engine detected 7 of 13 cases it could detect;
- by chance, 7.37 detections would be expected, and the chance of 7 or more would be 69.3% (a descriptive calculation, made after the result);
- 49.9% of the evaluated non-financial company-years were in alert;
- over the whole period, there were 108.3 false alarms per detected case. The naive comparison rule, which flags the 10% most indebted firms each year, within each group, detected 6 cases, with 26.8 false alarms per detected case.

The rules, the cases, the lead time and the limits are in "How the engine was tested".

In an exploratory test of 2026-12-25, with 5,623 company-years from 2010 to 2022, no link appeared between the alert and the restatements that reduce equity or net income. The test would only see a large effect.

In an exploratory test of 2026-12-25, the best of three candidates for a new signal did not pass: from 2018 to 2022, it got fewer right than a random draw would get on average.

In two other exploratory tests, of 2026-12-26, the three candidates measured did not pass either: from 2018 to 2022, they got more right than a random draw would get on average, but did not meet the conditions written beforehand.

#### What is under test

Study 2 tests the same engine (v1), without any change, on fiscal years 2024 and 2025, which were left out of study 1. The list of alerts was sealed on 2026-11-21, and only its SHA-256 is public. The 2024 restatements were already public on that date. Two of them were seen in public documents during the search for cases, before the sealing, and none was computed. Those of 2025 only appear in the 2026 financial statements.

The test that decides what the product shows is study 2's secondary evaluation, from 2027-05-31. It compares companies in alert and out of alert by the chance of restating the year's financial statements with a material difference in equity or in net income, and does the same calculation for the naive rule. The test has a limit known from the start: few restatements are expected, and a small difference may not show up in the result.

- If the result has both conclusions together, "positive association" and "the engine separates better than the naive rule", v1 stays as an alert, with the test's numbers alongside.
- In any other result, v1 stops being an alert when the result is published. The signals stay visible as description, with this sentence: "It was not shown that the engine separates better than a simple leverage rule." There is an edge case: if the result is "the engine separates better than the naive rule" without "positive association", the sentence is different: "It was not shown that the companies in alert restate their financial statements more than the others."

By the simulation made after the pre-registration, even if the companies in alert restate twice as often as the others, the chance that the two conclusions come out together is 24%. If the naive rule also has a link of its own with the restatements, the chance is smaller: about 2% when its link is of the same size. The most likely outcome is that v1 stops being an alert.

The primary evaluation, which is descriptive, comes after 2030-01-01, with the cases public by 2029-12-31, and does not change this rule. Study 2 also tests, separately, a second version of the engine (v2), which is not in the product.

#### The badge on each alert

| Badge | Where it is today | What it means |
| --- | --- | --- |
| Under test | Engine v1's alert for non-financial companies. About half of the evaluated companies are in alert, and the engine did not beat chance in study 1. | It is in study 2, with the criterion written beforehand; the result says whether it stays as an alert |
| Exploratory | The financial companies' rule (weight of non-recurring gains) | No pre-registered test covers it; it shows as description and raises no alert |
| Tested | No alert, today | It passed a test with the criterion written beforehand, on data left out of its development |

#### Next dates

| Date | What happens |
| --- | --- |
| 2027-04-30 | Cut-off date for the 2026 financial statements, which show whether the 2025 numbers changed |
| From 2027-05-31 | Study 2's secondary evaluation, in a single session |
| 2029-12-31 | Last day for a public case to enter study 2 |
| From 2030-01-01 | Second part of study 2's ground truth frozen; after it, the primary evaluation |

An alert, not an accusation. Not investment advice.

---

### Which JSON each number comes from

| Number on the page | Where it comes from |
| --- | --- |
| 9,474 of 9,474 company-years | `docs/invariante_numeros.json`: sum of `exercicios.*.empresa_anos_iguais` and of `exercicios.*.empresa_anos_estudo` |
| 3,884 equal numbers | `docs/auditoria/reproducao_estudo_1.json`: `emenda.resultado.comparacao.comparadas` and `.iguais` |
| 2026-12-15 | `docs/auditoria/reproducao_estudo_1.json`: `emenda.resultado.inicio_utc` |
| 2010 to 2023 | `docs/resultados_numeros.json`: the keys of `taxa.nf` |
| 7 of 13 | `docs/resultados_numeros.json`: `acerto.acertados` and `acerto.acertaveis` |
| 7.37 and 69.3% | Computed by `chiocca.v2.analises_pos_estudo_1` from `docs/resultados_numeros.json` and `docs/analises_pos_estudo_1_numeros.json` (`variante`); the API serves them at `/como-o-motor-foi-testado` (`acaso.esperado_sem_independencia` and `acaso.p_sem_independencia`), and the published site has both in `demo/como-o-motor-foi-testado.json` |
| 49.9% | `docs/resultados_numeros.json`: sum of `taxa.nf.*.em_alerta` divided by the sum of `taxa.nf.*.avaliadas`; the API serves it at `taxa_de_alerta.nao_financeiras` |
| 108.3 | `docs/resultados_numeros.json`: `alarmes.nf.inteiro.alarmes_por_acerto` |
| 6 and 26.8 | `docs/resultados_numeros.json`: `acerto.acertados_boba` and `alarmes.nf_boba.inteiro.alarmes_por_acerto` |
| 2026-11-21 | `docs/estudo_2_lista_lacrada.json`: `calculada_em` |
| 2026-12-25, 5,623 and 2010 to 2022 (the exploratory test) | `docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json`: `execucao.fim`, `universo.empresa_anos` and `exercicios` |
| 2026-12-25, three and 2018 to 2022 (the candidates for a new signal) | `docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json`: `execucao.fim`, `escolha.medidas.celulas` and `medida.exercicios` |
| 2026-12-26, two, three and 2018 to 2022 (the other candidates) | `docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json` (two candidates) and `BR-EXP-007-v2.json` (one): `execucao.fim`, `leitura`, `medida.medidas.celulas` and `medida.exercicios` |
| twice and 24% | `docs/republicacoes_numeros.json`: `poder.simulacao.resultados`, `razao` and `as_duas_juntas`, in the row of the corrected rate of all restatements, with the naive rule without an effect of its own (the same as in item 1 of amendment 7) |
| 2% | The same file, in the same row, with the naive rule with the same effect as the engine |
| Two (2024 restatements seen) | `docs/estado_do_chiocca_datas.json`: `republicacoes_vistas_antes_do_lacre`, with the excerpt from amendment 7 of study 2's pre-registration |

**The dates that were not in JSON** go into a JSON of their own, `docs/estado_do_chiocca_datas.json`, with each one's document, section and literal excerpt (Roberto's decision of 2026-12-24), and a test checks each excerpt in its document:

- 2026-11-09, the date of the invariant run: in the README, section "Software correctness"; the test also checks the constant `DATA_DO_INVARIANTE` in `chiocca/v2/textos_readme.py`, which another test already checks against Git;
- 2027-05-31: in [study 2's pre-registration](study-2-preregistration.md), section 6; the test also checks the constant `DATA_MINIMA` of the secondary evaluation script (the product does not import the script);
- 2027-04-30: in study 2's pre-registration, section 4.2;
- 2029-12-31 and 2030-01-01: in study 2's pre-registration, section 6.

**Those that stay outside JSON**, as constants the tests already check:

- The naive rule's 10%: the constant `PERCENTIL` in `chiocca/sinais_amostra.py` (0.9), checked against study 1's pre-registration;
- 2024 and 2025 (and 2026, the year after 2025): the constant `ESTUDO_2_EXERCICIOS` in `chiocca/v2/lacre.py`, checked against study 2's pre-registration, section 2.

## b) The badge on each of today's alerts

| Rule | Badge | Why |
| --- | --- | --- |
| Engine v1, non-financial: M > −1.78; DPO jump in the year's top decile; implied interest above the year's average CDI plus 10 p.p. | Under test | It is in study 2's secondary evaluation, with the exit criterion of the policy, section 3 |
| Engine v1, financial: weight of non-recurring gains in the year's top decile | Exploratory | No pre-registered test with a criterion covers it (policy, section 4); it becomes description |

The M-score components and earnings that do not turn into cash have no rule of their own and carry no badge. Altman Z'', Piotroski F, the document excerpts and the money map already raise no alert and carry no badge either.

**Where the badge appears:**

1. In the investigation, on the summary's "Possible manipulation" card, next to the current state ("Alert", "No alert", "Not computable").
2. In the investigation, in the signals section, next to the name of each rule (M-score, DPO and implied interest for non-financial companies; non-recurring weight for financial ones).
3. In the investigation's 30-second summary, next to the title of the gauge.
4. On the "State of Chiocca" page, in the badge table.
5. In the API, on the new route `/api/v1/estado-do-chiocca`, with each rule's badge (section c).

The badge does not appear in the rules table of "How the engine was tested", which stays as study 1's record; that page only gets one line with the link to "State of Chiocca": "Each current alert's badge and what is under test are on State of Chiocca." (text approved by Roberto on 2026-12-25). The badge button's name, for screen readers, was also approved on 2026-12-25: "Rule badge: Under test. Open the explanation", with the name of whichever badge it is. In the code, the component is called `SeloDeProva`, so it is not confused with the existing `Selo` (the alert-state one).

**Next to v1's badge** (Roberto's decision of 2026-12-25), in the investigation's two summaries, in the table of the "State of Chiocca" page and, on each rule's badge, in the explanation it opens: "About half of the evaluated companies are in alert, and the engine did not beat chance in study 1."

**The sentence that explains each badge** (on hovering over or tapping the badge, and on the page):

- **Under test:** "Under test: this rule is in study 2, with the criterion written beforehand. The result comes out from 2027-05-31."
- **Exploratory:** "Exploratory: no pre-registered test covers this rule. It shows as description and raises no alert."
- **Tested** (for when there is one): "Tested: this rule passed a test with the criterion written beforehand, on data left out of its development. The numbers are on the State of Chiocca page."

## c) What changes for financial companies

**The count, checked on the published site** (gh-pages `db76bd2`, read only, from the investigations' JSON): the demo has 267 investigations (`demo/manifesto.json`, `investigacoes`), and 6 of them are of financial companies, from 2 companies (CVM codes 21199 and 24180). None of the 6 is in alert: in all 6, the non-recurring weight rule was computed and stayed below the cut-off. Roberto's count is right. Of the others, 212 are of non-financial companies (159 in alert and 53 without alert) and 49 fall outside both study 1 groups (47 with no revenue in the year and 2 without the version of the time).

| Where | What changes | What does not change |
| --- | --- | --- |
| Screens | In the 6 investigations of financial companies, the non-recurring weight rule leaves the "No alert" state and becomes "Description", with the "Exploratory" badge; the summary card says that the financial companies' rule raises no alert. If it ever goes above the cut-off, the screen says "above the exploratory rule's cut-off", never "Alert". For non-financial companies, only the "Under test" badge comes in. | Each signal's value, rule, percentile, history, confidence and lineage; the rules table of "How the engine was tested" |
| Contract (`docs/en/contracts.md`, section 3) | The "Raises an alert?" column of the "possible manipulation" family starts to separate the groups: non-financial, yes, by study 1's rule, with the "under test" badge; financial, no, description, with the "exploratory" badge. Sections 6 (API) and 7 (interface) get the new route and page. | The other families, the calculation rules and the fixed notice |
| API | New route `/api/v1/estado-do-chiocca`, with the page's numbers and each rule's badge | The investigation model: `alerta_v1` still says whether study 1's rule fired, as a record; no field is removed or changes meaning |
| Demo JSON | One new file, `demo/estado-do-chiocca.json`, and `demo/manifesto.json` (one more file and the byte total) | The 534 investigation JSON files, `demo/indice.json` and `demo/como-o-motor-foi-testado.json` |
| PDF | Depends on the option (below) | The registered generator (`chiocca/v2/pdf_simples.py`), in every option |

**Whether any published PDF would change.** Today, each investigation's PDF has the "Possible manipulation (engine v1, study 1)" section and, for each rule, the line "Alert by study 1's rule: yes" or "no". In the 12 PDFs of financial companies (6 investigations, PT and EN), the line says "no". No published PDF shows an alert for a financial company. The PDF text is produced by `chiocca/v2/pdf_investigacao.py`, which is not registered; the registered generator only draws the text.

| Option | Published PDFs that change | Pros | Cons |
| --- | --- | --- | --- |
| A. The badge only on the screens, in the API and on the page; `pdf_investigacao.py` does not change | None of the 534 | The PDFs do not change, as CLAUDE.md asks | A PDF made on the fly by the API for a financial company above the cut-off would say "Alert by study 1's rule: yes" |
| A'. Like A, and `pdf_investigacao.py` changes only for the financial companies' rule above the cut-off, which then says "above the exploratory rule's cut-off (raises no alert)" | None of the 534, because none of the 6 is above the cut-off; the route that regenerates the PDFs from the published JSON checks this (changed: 0) | The published PDFs do not change, and future PDFs follow the policy | The 12 PDFs of financial companies still lack the "exploratory" badge |
| B. The "exploratory" badge in the financial companies' PDF | The 12 PDFs of financial companies; the other 522 come out equal | The financial companies' PDF matches the screen | Changes published PDFs; needs Roberto's decision, like the regeneration of 2026-12-01 |
| C. The badge in both groups | The 12 of financial companies and the 424 of non-financial companies with v1's rules, 436 in all; and the 4 examples in `docs/exemplos/` | PDF and screen match in everything | Changes most published PDFs and the versioned examples |

**Roberto's decision of 2026-12-24: option A'.** No published PDF changes, the registered generator does not change, and a new PDF never calls the financial companies' rule an alert. On the screen, next to the PDF link, one line says: "The PDF records study 1's rules and does not carry the badge; see State of Chiocca."

## d) The page text after the secondary evaluation

Written now, before any result. The fields in braces come from `docs/estudo_2_secundaria.json`, which the frozen script writes in the evaluation session: `resultado`, `motor.em_alerta.taxa`, `motor.fora_de_alerta.taxa`, `motor.dr`, `motor.dr_limite_inferior_95`, `regra_boba.dr`, `motor_menos_regra_boba.diferenca_dr`, `motor_menos_regra_boba.limite_inferior_95` and `motor_menos_regra_boba.resultado`. Both texts replace the "What is under test" section; the rest of the page stays.

### If v1 stays as an alert (both conclusions together)

> **What was tested**
>
> In study 2's secondary evaluation, done on {session date}, the result had both conclusions together: "positive association" and "the engine separates better than the naive rule".
>
> Among the evaluated non-financial company-years, {rate in alert} of those in alert and {rate out of alert} of those out of it restated their financial statements with a material difference in the following year. The difference was {engine RD}, with a lower bound of {RD bound} in the one-sided 95% interval. For the naive rule, the difference was {naive rule RD}. The engine was {difference} above the naive rule, with a lower bound of {difference bound}.
>
> So v1 stays as an alert, with these numbers alongside, and its badge goes from "under test" to "tested". Tested does not mean that every alert is right: it means that, in the test, companies in alert restated more than the others, and that the engine separated better than the naive rule.
>
> The primary evaluation, which is descriptive, comes after 2030-01-01, with the cases public by 2029-12-31.

In this case, v1's badge becomes "tested" (Roberto's decision of 2026-12-24). In the badge table, v1 moves to the "Tested" row, and the "Under test" row reads "No alert, today".

### In any other result

> **What was tested**
>
> In study 2's secondary evaluation, done on {session date}, the result was "{result}" and, in the comparison with the naive rule, "{comparison result}".
>
> It was not shown that the engine separates better than a simple leverage rule.
>
> So, since {date the result was published}, v1 is no longer an alert in Chiocca. The signals stay visible as description, with each one's value, rule and context. Not shown does not mean useless.
>
> The test's numbers: among the evaluated non-financial company-years, {rate in alert} of those in alert and {rate out of alert} of those out of it restated their financial statements with a material difference in the following year (difference of {engine RD}, with a lower bound of {RD bound} in the one-sided 95% interval; for the naive rule, {naive rule RD}).
>
> The primary evaluation, which is descriptive, comes after 2030-01-01, with the cases public by 2029-12-31.

The sentence "It was not shown that the engine separates better than a simple leverage rule." is the policy's, section 3. In the edge case, when "the engine separates better than the naive rule" comes out without "positive association", it would contradict the result; so, in that case, the sentence in the text above becomes "It was not shown that the companies in alert restate their financial statements more than the others." (Roberto's decision of 2026-12-24, recorded in the policy, section 3). The exit criterion does not change: v1 stops being an alert all the same.

In this case, v1's signals show as description, with no badge, only with the sentence (Roberto's decision of 2026-12-24: "exploratory" means that no test covers the rule, and that would not be true). The badge table stays on the page, without v1's row, because the financial companies' rule remains "exploratory".

## e) The implementation plan

Roberto brought forward to 2026-12-24 the badge code, which the policy left for January. Nothing is published on the official site without his approval; the code first goes to a preview, outside the official site.

**Files that change (none registered):**

- New:
  - `chiocca/v2/estado.py`: the page data, read from the JSON files of section a, and each rule's badge;
  - `docs/estado_do_chiocca_datas.json`: the page's dates with each one's document, section and excerpt (decision 6);
  - `web/app/estado-do-chiocca/page.tsx`: the page;
  - `web/components/SeloDeProva.tsx`: the badge.
- Changed:
  - `chiocca/v2/api.py` and `chiocca/v2/modelos.py`: the new route and model;
  - `chiocca/v2/demonstracao_estatica.py`: writes `demo/estado-do-chiocca.json`;
  - `chiocca/v2/gh_pages.py`: the assembly with the published demo starts accepting the new file, and only it;
  - `chiocca/v2/pdf_investigacao.py`: only in option A';
  - `web/components/Resumo.tsx`, `Sinais.tsx`, `Resumo30.tsx` and `Pecas.tsx`: the badge and the "Description" state;
  - `web/lib/textos.ts`, `tipos.ts`, `api.ts` and `contrato.mjs`: the PT and EN texts, the types, the call and the check of the new JSON;
  - `web/components/Topo.tsx` and `Rodape.tsx`: the page link;
  - `web/app/como-o-motor-foi-testado/page.tsx`: only the line with the link; the rules table does not change;
  - `docs/contratos.md` and `docs/en/contracts.md`: sections 3, 6 and 7.
- Left for the official publication round (decisions 7 and 8): the links to the page and to the policy in the README and the update of sections 4 and 6 of the policy.

**Tests:**

- A new test (`tests/test_v2_estado.py`): each number on the page equals the one in its source JSON; each date in the dates JSON is, with its excerpt, in the stated document and section, and study 2's dates match the pre-registration and the script's constant; each rule's badge matches the policy table, section 4; the financial companies' rule never shows as "Alert"; the page does not use the forbidden word and does not mention the US front; PT and EN have the same numbers.
- The API, site contract and static demo tests get the new route and file.
- On the site, the tests of the badge and of the "Description" state (`node --test`) and the screen test of the new page, in PT and EN.
- In option A', the route that regenerates the PDFs from the published JSON checks that all 534 come out equal (changed: 0).

**No registered file changes.** These do not change: the freeze records (`docs/*_congelado.json`) and the files they register, among them the engine (`chiocca/sinais/`, `chiocca/sinais_amostra.py`), the study 2 script (`chiocca/v2/estudo2/`), the seal (`chiocca/v2/lacre.py`) and the PDF generator (`chiocca/v2/pdf_simples.py`); the pre-registrations and the amendments; the timestamps; the records of the sealed lists; study 1 (`docs/resultados_numeros.json` and the ground truth). This is confirmed by the existing freeze tests and by each session's automatic report.

**Roberto's decisions of 2026-12-24:**

1. The page text and the badge sentences: approved, with the changes of item 1 of his reply to the report of 2026-12-24.
2. The PDF: option A'.
3. v1's badge becomes "tested" if both conclusions come out together.
4. In another result, v1's signals carry no badge, only the sentence. "Exploratory" means that no test covers the rule, and that would not be true.
5. The badge goes on its own route and file, without changing the 534 JSON files.
6. The dates go into a JSON of their own, with each one's document and section and a test against the pre-registration.
7. The README gets the links to the page and to the policy, only in the official publication round.
8. Sections 4 and 6 of the policy are updated in the same round.

## f) What came in with the publication of 2026-12-25

By Roberto's decision of 2026-12-25, the page and the badge go to the official site with these changes:

- on the page: the new text of "What Chiocca is", the section "The goal", the sentence "It is not an accusation: an alert does not prove fraud." and, under "In any other result", the edge-case sentence, which was already in the policy, section 3;
- the sentence next to v1's badge (section b);
- on the home page: "Research on accounting fraud detection in Brazilian listed companies." and "These 32 companies were chosen because they had a public case.", with the number counted in the demo;
- the case type: "CVM proceeding", in place of "CVM conviction", because each proceeding's final decision and judgment date have not yet been checked one by one; and the sentence "Public case since {date}: {type}.";
- the notice of a probable scale error by the company, computed on the screen, when all the accounts highlighted in the comparative change exactly a thousand times;
- in the footer, the data license and the request to report errors;
- fixes: the sentence for a single signal, the acronym CVM in capitals in the middle of the sentence, and the header on two lines on tablets.

## g) The three new sentences of 2026-12-25

By Roberto's decision in the reply to the report of 2026-12-25, with the text given by Roberto:

- in "What is under test", the sentence on the 2024 restatements says how many were seen before the sealing and that none was computed, in place of "no one on the project computes or looks at them before the evaluation"; the [signal policy](signal-policy.md), section 5, has the same text;
- in "What is not shown", the exploratory test [BR-EXP-002](lab/brazil/results/BR-EXP-002-v1.md);
- in "What is under test", the chance that the two conclusions come out together, by the simulation of `python -m chiocca.v2.republicacoes`.

Nothing else changes on the site with this publication.

## h) The two new sentences of the evening of 2026-12-25 and the Americanas autopsy

By Roberto's decision in the reply to the report of the evening of 2026-12-25, with the text given by Roberto:

- in "What is not shown", the exploratory test [BR-EXP-003](lab/brazil/results/BR-EXP-003-v2.md), of the candidates for a new signal;
- in "What is under test", beside the 24%, the smaller chance if the naive rule also has a link of its own with the restatements;
- the Americanas autopsy goes from the preview to a page of the site, at `/autopsia-da-americanas/`, with one sentence changed: "The pre-registration expected the M-score to fire because of net income that had not turned into cash and because of a decline in asset quality."

Nothing else changes on the site with this publication.

## i) The new sentence of 2026-12-26 and the "How it works" page

By Roberto's decision in the reply to the report of 2026-12-26, with the text proposed in the report and approved by Roberto:

- in "What is not shown", a single sentence for the exploratory tests [BR-EXP-006](lab/brazil/results/BR-EXP-006-v2.md) and [BR-EXP-007](lab/brazil/results/BR-EXP-007-v2.md);
- the "How it works" page goes from the preview to a page of the site, at `/como-funciona/`, with a link in the menu and on the home page and without the preview notice. Its text is the preview's, unchanged.

Nothing else changes on the site with this publication.
