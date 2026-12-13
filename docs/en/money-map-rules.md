# Money map: the rules (change 5)

> Descriptive, not an alert nor an accusation. The map shows where the year's cash came from and where it went, as the company declared it in the cash flow statement (DFC). It does not become a signal, does not enter the engine, does not compare companies and has no ranking.

This document comes before the code (step (b) of change 5, [`ux-proposal.md`](ux-proposal.md)). The visual design is there; here are the data, the check, the classification of the lines and the arithmetic of the screen. R1 of the [money trail](money-trail.md) (section 8) is the same map, on the research side.

**Amendments of 2026-12-09 (approved by Roberto, written here before the code that applies them):** the plural `intangiveis`; the asset term alone in the investment rule; fundraisings (captações), amortization and principal payment as debt; a class of its own for financial investments and redemptions, by the net value; the expected direction of each class, with the opposite-sign line in "other inflows" or "other outflows"; the balance-sheet check said in words, with the difference in reais; and the citation of amendment 8 of study 1 in the repeated-lines rule.

**Amendment of 2026-12-09, after the first coverage (approved by Roberto, written here before the code that applies it):** the plural `aquisicoes de controlad` in rule 2, as was done with `intangiveis`.

## 1. The data

- **Only through the storage, with the seal:** the data come from the temporal storage (`chiocca/v2/armazem.py`), built only with fiscal years up to 2023, and only versions delivered up to 2024-12-31 carry accounts. The files `dfp_cia_aberta_2024.zip` and `dfp_cia_aberta_2025.zip` are never opened. No raw data goes into Git.
- **The files:** fiscal years 2010 to 2021 (DFP and FCA) come from `data/brutos/cvm`, with the SHA-256 equal to the one in `data/manifesto_brutos.csv` (the BR-03 manifest, which does not change). Fiscal years 2022 and 2023 (DFP and FCA) and the registry were downloaded again on 2026-12-08 and are in the change 5 manifest of its own, [`data/mudanca5_manifesto.csv`](../../data/mudanca5_manifesto.csv), with the SHA-256, the size, the download date and the old BR-03 SHA-256 beside it. Before building the storage, the code checks the SHA-256 of each file against the corresponding manifest and refuses any file of a fiscal year above 2023.

### 1.1 The check rule (Roberto's decision of 2026-12-08)

When a CVM file is downloaded again for use in the product, the versions delivered up to 2024-12-31 are compared between the old and the new copy, only with aggregates per file (versions, lines, equal and different):
- **Does not block:** a difference only in registry columns (`DENOM_CIA`, the company name). It is noted in the manifest, only with the count, without the company's name or CNPJ.
- **Blocks:** any difference in account, description, value, scale, version, delivery date, CNPJ or `CD_CVM`. In that case neither set is used, and the difference is reported to Roberto.

The check of 2026-12-08 (cash flow statement by the indirect and direct methods, consolidated and individual, fiscal years 2022 and 2023): the only difference was the `DENOM_CIA` of 1 version of 1 company, in both fiscal years (114 lines of the individual statement by the indirect method and 1 line of the index in each), with the same CNPJ and the same `CD_CVM`. It is noted in the manifest.

## 2. What goes into each company-year

- **The version:** the one in the open data (the last version of each document), as long as it was delivered up to 2024-12-31. If it was delivered later, the storage keeps only the structure, without values, and the screen says "open-data version delivered after 2024-12-31: no map".
- **The statement:** the consolidated cash flow statement, if there is one; otherwise, the individual one. The method (indirect or direct) is the one the company delivered. Only the fiscal-year column (`ÚLTIMO`).
- **The name:** the company name of the time, from the FCA: the last FCA version delivered up to the DFP delivery date. Never the DFP's `DENOM_CIA` nor the current registry name. Without an FCA up to that date, the screen says "FCA name not available on the date", without swapping in another name.
- **The source of each number:** the DFP, the fiscal year, the version, the delivery date, the open-data file and its SHA-256, from the storage manifest.
- **Repeated lines:** the open-data files sometimes repeat a line of the cash flow statement, mostly in fiscal years 2021 to 2023. Lines with the same account, the same description and the same value count once, and the source says how many were merged. If the same account appears more than once with a different description or value, there is no way to know which one holds: the company-year has no map, and the screen says "No map for this fiscal year: the cash flow statement has the same account more than once, with a different description or value." In the balance-sheet cash (`1.01.01`), different values in the same column leave the company-year without the balance-sheet check. This rule came in on 2026-12-09, after the first coverage run, which counted these lines twice (error fix, reported to Roberto). It is the same rule as the study 1 base (amendment 8, [`base.md`](base.md)): an account repeated with the same content is kept once; with different content, the company-year is not computed. One difference of detail: the base compares only the value of the repeated account, and the map also compares the description; the same account with the same value and another description is kept once in the base and leaves the company-year without a map here.

## 3. Classifying the lines

The fixed lines of the CVM cash flow statement enter by account code; the free lines of investing and financing activities enter by text.

**Fixed lines:**

| Account | Class | Side |
|---|---|---|
| `6.01` (total of operating activities) | cash from operations | source if positive; use ("cash consumed by operations") if negative |
| `6.04` (exchange variation on cash) | exchange variation | source if positive; use if negative |
| `6.05` (increase or decrease in cash) | change in cash | use ("increase in cash") if positive; source ("decrease in cash") if negative |

The lines below `6.01` do not enter this version: the bridge from profit to cash comes later.

**Free lines:** only the direct children of `6.02` and `6.03` (codes `6.02.XX` and `6.03.XX`); the grandchildren are detail of the children and are not added again. The compared text is the `DS_CONTA` in lowercase, without accents and with single spaces, as in the cash flow patterns of Amendment 5 (`scripts/fase0/dfc.py`, which does not change). A line matches a rule when it has at least one term of each "all" group and no "none" term. The rules are read in the order of the table, and the first match decides; then the class's expected direction (below) decides whether the line stays in it. The terms stay in Portuguese, as they appear in the statements.

| Order | Section | Class | All (one term of each group) | None |
|---|---|---|---|---|
| 1 | `6.02` | financial investments and redemptions | [aplicac, resgate, valores mobiliarios, tvm, fundos de investimento] | imobilizado, intangivel, intangiveis, ativo biologico, ativos biologicos, propriedade para investimento, propriedades para investimento, diferido, controlad, coligad, participac |
| 2 | `6.02` | acquisitions and stakes | [aquisicao de controlad, aquisicoes de controlad, aquisicao de participac, aquisicao de empresa, aquisicao de sociedade, aquisicao de investimento, aquisicao de subsidiaria, combinacao de negocio, aporte de capital em, aumento de capital em, adiantamento para futuro aumento de capital em, afac em] | venda, alienac |
| 3 | `6.02` | sale of assets | [venda, alienac] | — |
| 4 | `6.02` | investment | [imobilizado, intangivel, intangiveis, ativo biologico, ativos biologicos, propriedade para investimento, propriedades para investimento, diferido] | venda, alienac, baixa |
| 5 | `6.03` | share buybacks | [acoes em tesouraria, recompra, acoes proprias] | venda, alienac |
| 6 | `6.03` | dividends and interest on equity | [dividendo, juros sobre capital proprio, juros sobre o capital proprio, jcp] | recebid |
| 7 | `6.03` | share issuance | [aumento de capital, emissao de acoes, integralizacao de capital, subscricao de acoes, aporte de capital, adiantamento para futuro aumento de capital, afac] | — |
| 8 | `6.03` | debt | [emprestimo, financiamento, debenture, divida, arrendamento, nota promissoria, notas promissorias, bond, cedula de credito, mutuo, titulos a pagar, captacao, captacoes, amortizacao, pagamento de principal] | — |

- **Financial investments and redemptions (rule 1) enter by the net value:** it is the treasury's movement, and by the gross it would inflate sources and uses. In the drawing, the class appears only once, with the net value (investments minus redemptions, that is, the sum of the lines with their sign), on the sources side if the net is positive and on the uses side if it is negative; the table of lines shows each line with the gross value. The rule comes before the other `6.02` rules so that "aquisição de títulos e valores mobiliários" (purchase of securities) and "venda de aplicações financeiras" (sale of financial investments) do not fall into acquisitions or sale of assets.
- **Investment (rule 4) matches the asset term alone:** "Imobilizado", "Em intangível" or "Aquisição de ativos intangíveis" are enough; "venda", "alienação" and "baixa" (sale, disposal and write-off) stay out.
- **Debt (rule 8) splits by sign:** a line that matches rule 8 goes to "new debt" if the value is positive and to "debt repayment" if it is negative. So a line that only says "loans and financing", "captações" (fundraisings) or "amortização" (amortization), with the net value, falls on the right side, and interest paid on debt, when it sits in financing, enters debt repayment.
- **The expected direction of each class:** acquisitions and stakes, investment, share buybacks and dividends and interest on equity are outflows (negative value); sale of assets and share issuance are inflows (positive value). A line with the sign opposite to its class does not take that class's label: it goes to "other inflows" (if positive) or "other outflows" (if negative) of the same group, investing if it is from `6.02` and financing if it is from `6.03`, and the table shows the company's original description and the class the text pointed to. Debt has no opposite sign, because it splits by sign; neither do financial investments and redemptions, because they enter by the net. A line with a zero value stays in the text's class.
- **Hand-worked example, the positive acquisition:** a `6.02` line with the text "Aquisição de participação em controlada" (acquisition of a stake in a subsidiary) and a positive value of R$ 50 matches rule 2 by the text, but acquisitions is an outflow: the line goes to "other investing inflows", with the company's text and the class "acquisitions and stakes" shown in the table, and the acquisitions band receives nothing. The example is in the tests (`tests/test_mapa_do_dinheiro.py`), with the numbers checked by hand.
- **Hand-worked example, the plural of acquisitions:** a `6.02` line with the text "Aquisições de controladas, líquido do caixa adquirido" (acquisitions of subsidiaries, net of cash acquired) and a negative value of R$ 80 matches rule 2 by the plural and goes to "acquisitions and stakes", on the uses side, with R$ 80 in the band; before the amendment, no rule classified it, and it went to "other investing outflows". The example is also in the tests, with the numbers checked by hand.
- **Except for financial investments and redemptions, the side of every line is the sign:** positive is a source, negative is a use. The class comes from the text and the expected direction; the side, from the value.
- **"Other inflows" and "other outflows", always visible:** a `6.02.XX` or `6.03.XX` line that no rule classifies, or that has the sign opposite to its class, goes to "other" of investing or financing: on the sources side, named "other inflows"; on the uses side, "other outflows"; always with the line's text in the table. Nothing is hidden.
- **The difference between the total and the lines:** if the sum of the `6.02.XX` lines (or `6.03.XX`) is not equal to the `6.02` total (or `6.03`), the difference goes to "other" of that section, labelled "difference between the section total and the lines". If the section has no lines, the whole total goes to "other".
- **The difference within the cash flow statement:** if `6.01 + 6.02 + 6.03 + 6.04` is not equal to `6.05`, the difference appears as "difference within the cash flow statement" on the side that closes the account. Without `6.05`, the change in cash is that sum.

With these rules, the sum of sources always equals the sum of uses: it is the "year's cash", the middle column.

## 4. The four highlighted numbers

- **Generated by operations:** `6.01`.
- **Raised from third parties:** new debt + share issuance (the positive lines of these classes).
- **Returned to shareholders:** dividends and interest on equity + share buybacks (the negative lines of these classes, in absolute value).
- **The change in cash, checked against the balance sheet:** `6.05`, compared with the change in `1.01.01` (cash and cash equivalents) between the `ÚLTIMO` and `PENÚLTIMO` columns of the balance sheet of the same DFP and the same type (consolidated or individual). If the difference exceeds R$ 1, the screen says so in words, next to the highlighted numbers: "The change in cash in the cash flow statement does not match the balance sheet: difference of R$ x.", with x in reais. The text does not suggest a cause.

## 5. Each line's mini bar

For each class, the class's net value (sum of the lines, with sign) in the 5 fiscal years up to the screen's fiscal year, each from that fiscal year's DFP and with the same rules. A fiscal year without a DFP with accounts stays empty, with "no data".

## 6. Coverage

Before the screen, the aggregate coverage per fiscal year, from 2010 to 2023, across all companies in the storage: how many company-years have a cash flow statement with accounts, how many have a map, in how many the file repeats identical lines and in how many the same account repeats with different content, how much of the value of the free lines (in absolute value, line by line, also for financial investments and redemptions) falls in each class and in "other", how much of "other" comes from lines with the sign opposite to the class, and in how many the balance-sheet check closes. Only counts and fractions, with no company name, no list and no order; the coverage numbers come from a generated JSON, with a test, and are in [`money-map-coverage.md`](money-map-coverage.md).

## 7. Limits

- The map is what the company declared; classifying by text can err, and the error stays visible in the table, with each line's text.
- Banks, insurers and other financial companies have cash flow statements with a different logic: much of their value tends to fall in "other".
- The version is the open-data one; earlier versions, from ENET, are outside this version of the map.
