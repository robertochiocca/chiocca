# The number of employees in the CVM open data

A check Roberto asked for on 2026-12-14. Aggregate counts of companies only: no outcome, ground truth, revenue, signal or card, and nothing here enters the product. Data rule: fiscal years up to 2023 and only versions delivered by 2024-12-31. The numbers come from [`docs/funcionarios_fre_numeros.json`](../funcionarios_fre_numeros.json), written by `python -m chiocca.v2.funcionarios_fre`, and a test checks this document against it. Cells of 1 to 4 companies appear as "fewer than 5". [Português](../funcionarios-nos-dados-da-cvm.md)

## Short answer

- **Where:** only the Reference Form (Formulário de Referência, FRE) carries the number of employees in structured form. In the other datasets the project already has (the DFP from 2010 to 2023, the FCA and IPE from 2010 to 2024, and the company register), no file inside the zips and no column has "empreg", "funcion", "colaborador" or "pessoal" in its name (0 in 14, 15, 15 and 1 files). Until 2026-12-14, the search also opened the 2024 DFP zip, only for the file names and headers; since then, every table is read through the reader with the seal, which does not open that zip (finding BR-17 in the [findings register](audit/findings-register.md)). The DFP's value-added statement (DVA) carries personnel expense in reais, as an account, not the number of people. The quarterly ITR was not downloaded, and the portal's other datasets were not searched.
- **Since when:** from the 2023 form on, that is, from fiscal year 2022. The form files from 2010 to 2022 (13 years) have no employee table.
- **How many companies:** with a total above zero, 492 in fiscal year 2022 and 83 in 2023; 65 have the number in both fiscal years.

## File and field

- File `fre_cia_aberta_<ano>.zip` (already downloaded, with its SHA-256 in the manifest), with 8 tables `fre_cia_aberta_empregado_*_<ano>.csv`, from item 10.1 of Annex C to CVM Resolution 80: position by region, by gender, by colour or race and by age band; region by gender, by colour or race and by age band; and people with disabilities by position.
- There is no total field. The number is the sum of the `Quantidade_*` columns over the document's rows. In the position-by-region table (`fre_cia_aberta_empregado_posicao_local_<ano>.csv`), the rows are the positions "Liderança" (leadership) and "Não-liderança" (non-leadership), and the columns are `Quantidade_Norte`, `Quantidade_Nordeste`, `Quantidade_Centro_Oeste`, `Quantidade_Sudeste`, `Quantidade_Sul` and `Quantidade_Exterior`.
- The 7 position and region tables give the same total for every company with the tables: 499 of 499 in fiscal year 2022 and 87 of 87 in 2023. The disabilities table has almost no rows: 0 companies in fiscal year 2022 and fewer than 5 in 2023.
- The version and the delivery date come from the index `fre_cia_aberta_<ano>.csv` (`ID_DOC`, `VERSAO` and `DT_RECEB`), linked to the tables by `ID_Documento`. The table rows are filtered by delivery date before any sum.

## By fiscal year

| | Fiscal year 2022 (2023 form) | Fiscal year 2023 (2024 form) |
|---|---:|---:|
| Companies with some version delivered by 2024-12-31 | 716 | 715 |
| Of these, with the last version delivered after 2024-12-31 | 14 | 540 |
| With the employee tables in a version delivered by 2024-12-31 | 499 | 87 |
| With the number (total above zero) | 492 | 83 |
| Category A: companies / with the number | 492 / 455 | 470 / 68 |
| Category B: companies / with the number | 217 / 33 | 225 / 13 |
| Without a registration form (FCA) for the year by that date: companies / with the number | 7 / fewer than 5 | 20 / fewer than 5 |

The category comes from the registration form (FCA) of the same year, in the last version delivered by 2024-12-31. Item 10.1 is optional for category B issuers (Annex C to CVM Resolution 80), which explains most of the category B companies without the number.

## Why fiscal year 2023 nearly disappears

In each form table, the open data keeps only the last version of each company, as had already been seen in the related-party transactions table (the reader's check of 2026-11-11). Companies redeliver the form during the year: the 2024 form received 1,897 versions after 2024-12-31, and the 2023 form, 15. In the 2024 form, 540 companies have their last version delivered after that date, and none of them has employee rows in a version up to the date (0). Under the rule, those companies' number is not in the open data: the version delivered by 2024-12-31 does not appear in the tables. In the 2023 form, this affects 14 companies.

## The date of the number

- The first version of a year's form is the annual delivery, within 5 months after the fiscal year ends (CVM Resolution 80, art. 25, § 1). The first version came in May 2023 for 638 of 717 companies in the 2023 form, and in May 2024 for 630 of 721 in the 2024 form. Hence the reader's convention: the form of year E + 1 carries fiscal year E.
- The tables only carry the form's reference date (`Data_Referencia`), which is the end of the fiscal year under way at the first delivery. It is 31 December of the form's year in 499 of 499 documents in fiscal year 2022 and in 78 of 88 in 2023. The 9 companies whose fiscal year does not end in December delivered their first version in the year before (9 of 9), which keeps the convention.
- The Annex C note that said that, in the annual delivery, item 10.1 refers to the last fiscal year was revoked by CVM Resolution 180 of 2023-03-22, and the current text does not say the date of the count. Before any use, that date (the end of the previous fiscal year or the date of the version) has to be checked in the forms themselves; this check opened none.

## For the later idea: parked

Comparing revenue growth with growth in non-financial measures (Brazel, Jones and Zimbelman, 2009, Journal of Accounting Research, 47(5)) needs the number in two consecutive fiscal years of the same company. Under the data rule, there is only the 2022 and 2023 pair, with 65 companies. Nothing was computed with revenue, and no card was written.

**Roberto's decision of 2026-12-14:** the revenue-against-employees signal is parked, without a card. The number only exists from fiscal year 2022; under the data rule, only 65 companies have two consecutive fiscal years; and the date of the count is not known. It is considered again only when the data rule allows at least three consecutive fiscal years with the number and the date of the count has been checked in the forms themselves. The decision is also in the queue of the [Brazil lab](brazil-lab.md).
