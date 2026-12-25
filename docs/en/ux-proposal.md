# UX/UI proposal (draft for Roberto's review)

> English version of [`docs/ux-proposta.md`](../ux-proposta.md), since 2026-12-07; the Portuguese text prevails. A document only, with draft prototypes outside gh-pages ([`rascunhos/ux/`](../../rascunhos/ux/)), at Roberto's request of 2026-11-30. Nothing here is published and no dependency comes in before approval. The screenshots of the current site come from the published build (`web/out`, the same as gh-pages), redone with `node rascunhos/ux/capturar.mjs`; those of the prototypes, with `node rascunhos/ux/capturar_prototipos.mjs`. Changes 1, 2 and 4 are already on the site.

## a) Diagnosis

First screen of each page, in PT, light theme:

| Page | Phone (390 px) | Tablet (820 px) | Computer (1280 px) |
| --- | --- | --- | --- |
| Home | [screenshot](../../rascunhos/ux/atual/inicio_celular.png) | [screenshot](../../rascunhos/ux/atual/inicio_tablet.png) | [screenshot](../../rascunhos/ux/atual/inicio_computador.png) |
| Company | [screenshot](../../rascunhos/ux/atual/empresa_celular.png) | [screenshot](../../rascunhos/ux/atual/empresa_tablet.png) | [screenshot](../../rascunhos/ux/atual/empresa_computador.png) |
| Investigation | [screenshot](../../rascunhos/ux/atual/investigacao_celular.png) | [screenshot](../../rascunhos/ux/atual/investigacao_tablet.png) | [screenshot](../../rascunhos/ux/atual/investigacao_computador.png) |
| How the engine was tested | [screenshot](../../rascunhos/ux/atual/como-testado_celular.png) | [screenshot](../../rascunhos/ux/atual/como-testado_tablet.png) | [screenshot](../../rascunhos/ux/atual/como-testado_computador.png) |

![Investigation on a phone, today](../../rascunhos/ux/atual/investigacao_celular.png)

The five points where a lay person gets lost:

1. **The first screen does not answer the main question.** In the investigation, on a phone, the whole first screen is metadata: the former names, the dates, the PDF and CVM buttons, "6 accounts with a highlighted difference in the comparative of the DFP 2022" and "version 1 · open data · consolidated". Whether the company is under an alert, and what that means, only shows after scrolling. On a computer, the summary starts at the bottom of the screen. Before that, two notices in a row (the fixed one and the demonstration's) take about a fifth of the phone screen on every page.
2. **Unexplained jargon:** DFP, comparative, consolidated, open data, M-score, DPO, CDI, Z'', "F = 5/9", percentile, "case's affected period", "after the revelation", "Triggered" and "Below the cutoff". None of these has a definition where it appears.
3. **Too many numbers, all with the same weight.** The summary has four equal cards: the alert, two indicators that are "context only" and the ground-truth case. The difference between what raises an alert and what does not sits in a small label.
4. **The alert is not explained where it appears.** The home page says, in a paragraph, that "an alert says where to look, not that there was manipulation"; next to the "Under alert" badge, under the title "Possible manipulation", there is nothing on what it means and what it does not mean.
5. **The researcher does not reach the method in two clicks, and the honest result stays hidden.** "How the engine was tested" opens with the path of a JSON file; the result (the engine got 7 of 13 cases right, the simple rule 6, without beating chance) sits in the middle of the page; "how to reproduce" has no link on the site.

## b) Two audiences and two journeys

| | Interested person (investor, journalist, student) | Researcher |
| --- | --- | --- |
| Goal | understand what an alert means in 30 seconds | reach the method, the pre-registrations, the results and the reproduction in 2 clicks |
| Today | home, search, company, date, investigation and scrolling to the summary, with the jargon of point 2 | "How the engine was tested" and links to GitHub; the reproduction has no link on the site |
| Proposal | home with an example in one click; in the investigation, the "30-second summary" at the top | "Method" in the menu: one page with the result in plain language and six destinations one click away |

## c) Principles

- **Plain language first, the technical detail in layers ("see details"):** the top sentence says what happened; the computations, the sources and the formulas open with one tap.
- **One visual summary per company-year:** the badge, one sentence and "what it means / what it does not mean", before any context number.
- **Glossary in the text itself:** each technical term with a short definition on tap, from the glossary already versioned (`glossario_pt_en.yaml`), in PT and EN.
- **Clear visual hierarchy:** what raises an alert first and larger; context after and smaller; documents last.
- **Designed first for phone and tablet:** the phone's first screen answers the main question.
- **PT and EN,** with the same numbers.
- **Accessible contrast and font size:** contrast of at least 4.5:1 and an 18 px base font on phones, with the accessibility test (axe) that the screen test already runs.
- **A visual identity consistent with the name Chiocca:** a simple mark beside the name (in the prototype, an oval shape, which may recall the chioccia, the brooding hen, in Italian: caring and watching). The choice of the mark is Roberto's; the colors stay today's, with amber only on the alert badge. Replaced by change 10 (Roberto's decision of 2026-12-07): black, white and greys, and the oval mark stays, in black and white.
- **Honest results in plain language,** including when the engine does not beat the naive rule.

## d) Rules that do not change

- Alert, not accusation; no displayed text says "fraud". Changed by Roberto's decision of 2026-12-25: the word may appear on the site only as the project's theme, in sentences listed one by one, and stays out of the product's outputs ([contracts](contracts.md), section 0).
- No ranking or list of companies by alert.
- The usual notice, on every page.
- No investment recommendation.
- The US front off the site.
- The data within the seal: fiscal years up to 2023 and reference date up to 2024-12-31.

## e) Proposal: five changes, by impact and cost

| | Change | Impact | Cost | Prototype |
| --- | --- | --- | --- | --- |
| 1 | **Home page with the search and "what an alert is" in three steps on the first screen;** a compact notice on a single line (the fixed one and the demonstration's together); an example in one click | high | low | [`inicio.html`](../../rascunhos/ux/prototipos/inicio.html) |
| 2 | **"30-second summary" at the top of the investigation:** the badge, one plain sentence, "what it means / what it does not mean" and the public case; context separate and smaller; the rest in "see details" | high | low to medium: texts and layout, with the data the investigation JSON already carries and a new screen test | [`investigacao.html`](../../rascunhos/ux/prototipos/investigacao.html) |
| 3 | **Glossary in the text,** from `glossario_pt_en.yaml` | medium | medium | inside [`investigacao.html`](../../rascunhos/ux/prototipos/investigacao.html) |
| 4 | **"Method" page for researchers,** with the honest result at the top (7 of 13 against 6, without beating chance; 59.8% of the alerts coming from implied interest) and six destinations one click away; "How the engine was tested" without a file path on the first line | medium | low | [`pesquisadores.html`](../../rascunhos/ux/prototipos/pesquisadores.html) |
| 5 | **Money map,** after the design of the trail ([`money-trail.md`](money-trail.md), section 8): a descriptive section of the investigation in Brazil, up to fiscal year 2023, with no alert and no ranking, with "difference not explained by public data"; detailed as change 5 in section g | high for whoever investigates | high: new data, DFC classifier and tests | sketch without data at the end of [`investigacao.html`](../../rascunhos/ux/prototipos/investigacao.html) |

The prototypes are plain HTML and CSS, in PT only at this stage, with the numbers of the versioned example of Americanas (fiscal year 2021, as of 2024-12-31) and of the engine card. First screen of each:

| Prototype | Phone | Computer |
| --- | --- | --- |
| Home | [screenshot](../../rascunhos/ux/prototipos/capturas/inicio_celular.png) | [screenshot](../../rascunhos/ux/prototipos/capturas/inicio_computador.png) |
| Investigation | [screenshot](../../rascunhos/ux/prototipos/capturas/investigacao_celular.png) | [screenshot](../../rascunhos/ux/prototipos/capturas/investigacao_computador.png) |
| Method | [screenshot](../../rascunhos/ux/prototipos/capturas/pesquisadores_celular.png) | [screenshot](../../rascunhos/ux/prototipos/capturas/pesquisadores_computador.png) |

![Prototype of the investigation on a phone](../../rascunhos/ux/prototipos/capturas/investigacao_celular.png)

In the implementation, each change goes into the current site (Next.js, no new dependency), with the texts in `web/lib/textos.ts` (PT and EN), the rules test (no text with "fraude", no list by alert) and the screen test with axe.

## f) How to know whether it improved

A simple test, with 2 or 3 people (Roberto included), each on the current site and on the prototype, alternating the order:

| Task | Correct | Target |
| --- | --- | --- |
| 1. Was Americanas under an alert in fiscal year 2021, looking as of 2024-12-31? What does that mean, and what does it not mean? | says "under alert" and "where to look, not proof" | up to 30 seconds |
| 2. Find the pre-registration of study 1 and say how many cases the engine got right and how many the simple rule got right | 7 and 6 | up to 2 clicks |
| 3. What do "context only" and "percentile 46 in the sector" mean? | explains in their own words | understanding of 4 or 5, on a scale of 1 to 5 |

For each person and task, write down the time, the clicks, whether it was right, the understanding (from 1 to 5) and one sentence of theirs. Rule for adopting a change: at least two of the three people do the task faster or understand better, and nobody reads the alert as an accusation.

## g) Second round: changes 5 to 9, proposal only, and the visual identity (change 10)

> Roberto's request of 2026-12-07. Changes 5 to 9 are a proposal only, with no code, already described in the visual identity of change 10; none is implemented before Roberto's approval. The visual reference is a Claude sketch outside the repository and need not be reproduced. The rules of section d apply.

### Change 5. The money map in bands

- **The design:** three columns per company-year. On the left, the sources: operating cash, new debt, share issuance and asset sales. In the middle, the year's cash. On the right, the uses: investment, debt repayment, dividends and JCP, acquisitions and the cash increase. The width of each band is proportional to the value, in black and greys, with hatching to separate sources from uses.
- **One mini bar per row:** the last 5 fiscal years of that row, in grey, to see the trend without another chart.
- **"Chart | Table":** a toggle that swaps the drawing for a table with the same values, in reais and as a fraction of the total, in the order a screen reader reads.
- **Four highlighted numbers, above the drawing:** what was generated in operations; what was raised from third parties (new debt and share issuance); what was returned to shareholders (dividends, JCP and buybacks); and the cash change, checked against the balance sheet. If the check does not close, the difference shows as "difference not explained by public data".
- **The source of each number:** the DFP, the filing date and the file's SHA-256, as in today's PDFs.
- **A fixed band at the top of the section:** "descriptive, not an alert or an accusation".
- **The data:** the DFC, R1 of the money trail ([`money-trail.md`](money-trail.md), section 8), only for fiscal years up to 2023, within the seal. There is no ranking and no comparison with another company. A row the DFC classifier cannot classify stays in "other", visible, and is never hidden.
- **At Gate A:** it is the condition of Gate A.

### Change 6. The investigation timeline

- **The events, each on the date it became public:** the filings, the engine's alerts, the restatements, the auditor change, the material facts and the CVM proceedings.
- **The reference date:** a vertical line at the screen's date separates "as it was on <date>" from "after". The "after" area is hatched, in light grey: nothing in it entered the alert of that date, and the screen shows it.
- **Shortcuts:** 1Y, 3Y, 5Y and All.
- **Numbered events:** each event has a number, and the numbered legend below gives the date, the type, the document and the link to the source. So nothing depends on hovering.
- **The type of event:** is told apart by shape (circle, square, diamond, triangle) and fill (solid or hollow), not by color.
- **"See as table":** the same list.
- **The data:** those the investigation already carries (filings, material facts and notices). Restatements, the auditor change and CVM proceedings only enter if they are in the versioned data; whatever is missing stays out, with the note "no versioned public data".

### Change 7. The peer histogram behind the ruler of the "30-second summary"

- **The histogram:** behind the percentile ruler, a light-grey histogram of the companies in the same sector and fiscal year. The company is marked by a black line, with its value written.
- **No names:** no peer name, no list and no order; only the counts per bin, as in today's histogram.
- **The minimum number of companies:** the histogram only shows with at least 5 companies in the sector and fiscal year. Below that, the ruler stays as it is, with the sentence "fewer than 5 companies in the sector this fiscal year: no histogram".
- **"See as table":** the bins and the counts.

### Change 8. "See as table" on every chart

- **The button:** every chart gets a "See as table" button that swaps the drawing for a table with the same numbers, with headers for the screen reader.
- **Today's charts:** the sector histogram, the company's own timeline and the percentile ruler. By the accessibility rule of change 10, they already have the button in the preview.
- **The new charts:** those of changes 5, 6 and 7 are born with it.

### Change 9. The permanent link of the view and the PDF

- **"Link to this view":** copies the address with the company, the fiscal year, the reference date and the engine version (for example, `?empresa=<código CVM>&exercicio=<ano>&data=<data>&motor=<versão>`). Whoever receives the link sees the same screen, not today's. If the engine version in the link is not the current one, the screen says so.
- **"Download PDF":** the PDF of the same view, the one the engine already generates; the PDFs do not change.

### Out of the proposal, by rule

- Names of people.
- The corporate graph (layer 6, only with its own card).
- A case screen with status, priority or "fraud level".
- A single risk score.
- Lists of companies by alert.

### Change 10. The visual identity (Roberto's decision of 2026-12-07)

- **Colors:** black #0A0A0A, white #FFFFFF and neutral greys: #F5F5F5 for the background, #D9D9D9 for borders and #595959 for secondary text. No blue and no accent color. The "Under alert" badge is black, with white text; "No alert", white with a grey border; "Context only", light grey. The state is always written.
- **Typography:** titles in Source Serif 4 and text in Inter, with tabular figures; both fonts have an open license (OFL).
- **Layout:** a black top band with the navigation. White cards with a thin grey border. Rectangular buttons, black or outlined in black. No gradients, no decorative shadows and no emoji. The oval mark stays, in black and white.
- **Charts:** in black and greys. Differences show by lightness or hatching, never by tone alone.
- **Accessibility:** contrast of at least 4.5:1, visible focus, touch targets of at least 44 px and "see as table" on every chart.
- **Scope:** all pages in `web/`, in PT and EN: home, investigation, company, "how the engine was tested", method, 404 and "not found".
- **The PDFs do not change:** the generator is in the freezing records.
- **The fonts (Roberto's decision of 2026-12-07: embed them):** both are embedded in the site, from the files versioned in [`web/fontes/`](../../web/fontes/ORIGEM.md), downloaded once from the official Google Fonts repository (`google/fonts`), with the OFL licenses, the origin (URL and commit) and the SHA-256 of each file: only the weights in use (Inter 400, 600 and 700; Source Serif 4 600 and 700) and the Latin subset with the Portuguese accents, about 108 KiB in total. No new dependency, no font download at build time and no external server; the content policy still accepts only fonts from the site itself, with `font-display: swap` and Georgia and the system fonts as fallback. Source Serif 4 declares the reserved name "Source" in its license, and the subset is a modified version under the OFL: so the files derived from it are named Chiocca Serif, inside and in the CSS, with the same design. For now, only in the preview.
- **Where it is:** only in the preview (https://robertochiocca.github.io/chiocca/previa/), out of search engines; the official republication only when Roberto asks.

### The order

1. The visual identity in the preview (change 10).
2. The three-task test of section f, with 2 people, in the preview.
3. Change 5, the condition of Gate A.
4. Changes 6 and 7.

Change 8 already applies to today's charts, in the preview. Changes 5 to 9 are only implemented with Roberto's approval.

**Record of 2026-12-07:**

- **The three-task test:** Roberto did the test of the 3 tasks of section f in the preview and approved moving on, on 2026-12-07.
- **The visual identity (change 10):** approved. Publication on the official site goes with the next PR, when Roberto asks; until then, only the preview, with the rehearsal of the republication (the list of differences from the official site, checked, without publishing).
- **Change 5:** for the preview, in this order: (a) check whether the cash flow statement is already in the published data; (b) the classification rules, PT and EN, before the code; (c) the test with hand-made examples; (d) the coverage by fiscal year; (e) the screen. Only fiscal years up to 2023, inside the seal.
- **Step (a) of change 5 (2026-12-08):** the published demonstration data only carry the cash flow statement lines the engine uses as evidence (the cash from operations and a few lines below it), not the whole statement. The rest would need reading the Brazilian base; so steps (b) to (e) wait for Roberto's decision.
- **The change 5 data (Roberto's decision of 2026-12-08):** the difference only in the company name, found in the check between the copy of 2026-11-23 and that of 2026-12-08, does not block. The 2022 and 2023 files and the registry, downloaded on 2026-12-08, enter through the storage, with the seal and with their own manifest ([`data/mudanca5_manifesto.csv`](../../data/mudanca5_manifesto.csv)). Step (b): [the money map rules](money-map-rules.md), PT and EN, before the code.
- **Steps (c) to (e) of change 5 (2026-12-09):** the hand-made examples are in the tests; the aggregate coverage is in [`money-map-coverage.md`](money-map-coverage.md); the screen appears only in the preview build and reads one JSON per company, generated from the storage and kept out of git. The preview with the screen was built on a separate path (`/chiocca/previa-mapa/`) and published there on 2026-12-09, with Roberto's approval; on the same day, it was republished with Roberto's amendments to the rules (financial investments by the net value, the expected direction of each class, "other inflows" and "other outflows" and the balance-sheet check in words, with the difference in reais) and, once more, with the plural `aquisicoes de controlad` in rule 2. The official site does not change.
- **The approval of change 5 (2026-12-09):** Roberto approved change 5 (money map) in the preview, on 2026-12-09. The map section moves to the normal build of the site, on the investigation page, in PT and EN; on the company page, each fiscal year with a map gets the link to that section. The approved rules, data and text do not change: only the mention of the preview leaves the texts, in the subtitle and in the sentence for when there is no map. The map JSON files enter the site by the same path as the other published data, in the gh-pages assembly, with the SHA-256 manifest (`python -m chiocca.v2.mapa_do_dinheiro site`). Publication on the official site waits for Roberto's PR.
- **Changes 6 to 9:** wait.
