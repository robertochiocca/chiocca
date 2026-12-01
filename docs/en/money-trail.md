# Money trail: design (US-EXP-006)

> Design approved by Roberto as written (2026-11-30); the Portuguese version is [`docs/rastro-do-dinheiro.md`](../rastro-do-dinheiro.md). Exploratory, not registered: nothing has been counted, and nothing here runs before an approved card (the first is the coverage card, US-EXP-006-v1, section 7). An alert, not an accusation: the trail measures differences that the public data do not explain, not intent, and nothing is called fraud. The US front stays out of the README, the site and the API.

## 1. Principle

Under double-entry bookkeeping, no money appears out of nowhere: every change in cash or in earnings has a counterpart in another account. The trail measures cash and earnings whose origin the public data themselves do not explain, and only counts what is left after the visible legitimate explainers are deducted (section 3). Each number of the trail comes with the list of explainers checked.

## 2. The six components (closed list)

Nothing outside this list is tested in this round. "Average assets" is the mean of total assets in t and in t-1; t-1 comes from the same 10-K, as in the US study.

| | Component | Calculation | Direction (fixed by the mechanism) | May repeat |
| --- | --- | --- | --- | --- |
| R1 | Sources and uses of cash | where the year's cash came from (operations, new debt, equity, asset sales) and where it went (investment, acquisitions, dividends, repayment) | descriptive only, not a signal | — |
| R2a | Operating cash borrowed from suppliers | [Δpayables − payables(t−1) × cost growth] ÷ average assets | larger = more cash coming from supplier terms beyond what cost explains | the DPO jump |
| R2b | Operating cash borrowed from receivables (factoring or sale) | [receivables(t−1) × sales growth − Δreceivables] ÷ average assets | larger = receivables grew less than sales would require | the DSRI |
| R3 | Wrong door | investment (PP&E plus developed intangibles) ÷ revenue, above the company's own history, with flat revenue | larger = more spending going to assets without revenue to match | the AQI |
| R4 | Balance sheet × cash flow statement check | residual of each account = change on the balance sheet − flow in the cash flow statement − visible explainers, for receivables, inventories, payables, PP&E, debt and cash; signal = sum of absolute residuals ÷ assets | larger = more balance sheet change with no flow and no explainer | — |
| R5 | Year-end close | the 4th quarter's share of revenue and receivables against the company's history; cash and payables at the close against the average of the quarters | larger = more concentration at the close than the company itself usually has | — |
| R6 | Silent revisions | t−1 values in the 10-K of t that differ from those in the original 10-K of t−1, both available at the cutoff of t | larger = more prior-year values changed without notice | — |

- **R4, data error:** if ending cash in the cash flow statement differs from cash on the balance sheet, the company-year leaves R4 and is counted apart, as a data error, not as a signal.
- **R5, the quarters:** from the 10-Qs in the same data set, only for fiscal years up to 2024. Extending the reserve to 10-Qs is approved in principle (2026-11-30): the same filter by fiscal year (a quarter only enters if it belongs to a fiscal year from 2011 to 2024, never to 2025), with a test that no 10-Q for fiscal year 2025 onward is read, before the card that uses R5.
- **R6 and the outcome:** a restatement already announced before the cutoff of t shows up as a revision of t−1 in the 10-K of t. That is why R6 is always compared with the baseline of the history of 8-Ks with item 4.02 known at the cutoff (section 6).
- **Components that may repeat v1 signals:** the test says whether they add anything (section 6); repetition is neither assumed nor ruled out.

## 3. Explainers, deducted before any residual

| Explainer | How it shows up in the US data (candidate tags; the final list goes into the card before counting) |
| --- | --- |
| Business acquisition or sale | investing lines of the cash flow statement: `PaymentsToAcquireBusinessesNetOfCashAcquired`, `ProceedsFromDivestitureOfBusinessesNetOfCashDivested` |
| Exchange rates | the exchange rate line: `EffectOfExchangeRateOnCashAndCashEquivalents` and `EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` |
| Discontinued operations | the cash lines of discontinued operations in the cash flow statement and the assets and liabilities held for sale on the balance sheet |
| Year a standard is adopted | a flag by fiscal year: ASC 842 (leases) in 2019; restricted cash in the cash flow statement in 2018 |
| Change of fiscal year | a period other than 12 months between the reference date of t and that of t−1 |
| Conversions and non-cash items | conversion of debt into equity, acquisitions paid in shares and other reported non-cash items (for example, `DebtConversionConvertedInstrumentAmount1`) |
| Capitalized interest | `InterestPaidCapitalized` |

Each residual comes with the list of explainers checked, including those that did not apply. An explainer missing from the data is not treated as zero without a flag: the company-year gets the flag "explainer not reported".

## 4. Confounders handled in the design

- **Growth (Collins and Young):** R2 and R3 are relative to the company's own cost, sales and revenue growth, not to levels.
- **Sector and year:** the percentiles of each component are computed within fiscal year × sector (2-digit SIC), with small groups joined as in the laboratory rule (fewer than 5 companies goes to "other").
- **Leverage:** the evaluation is always within the leverage deciles; no component uses the level of debt (R4 only uses the change in debt against the cash flow statement flow).
- **Direction:** fixed by the mechanism (section 2), not estimated from the data.

## 5. Data

- **US first:** the standardized cash flow statement tags are already in the 68 quarters in the environment, inside the laboratory reserve. Examples: `NetCashProvidedByUsedInOperatingActivities`, `IncreaseDecreaseInAccountsReceivable`, `IncreaseDecreaseInInventories`, `IncreaseDecreaseInAccountsPayable`, `PaymentsToAcquirePropertyPlantAndEquipment`, `PaymentsToDevelopSoftware`, `PaymentsToAcquireBusinessesNetOfCashAcquired`, `ProceedsFromIssuanceOfLongTermDebt`, `RepaymentsOfLongTermDebt`, `ProceedsFromIssuanceOfCommonStock`, `PaymentsOfDividends`, `PaymentsForRepurchaseOfCommonStock`, `ProceedsFromSaleOfPropertyPlantAndEquipment`, `EffectOfExchangeRateOnCashAndCashEquivalents`, `CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` and `CashAndCashEquivalentsAtCarryingValue`. The final list for each component, with the order of preference and the rule for each account, is written in the card before any count, as in the US pre-registration (section 3.1.1); no tag comes in after the count is seen.
- **Balances:** from the accounts of the frozen map (`chiocca/eua/mapa.py`) where they exist (receivables, payables, PP&E, assets, debt); inventories and cash from new tags, listed in the card.
- **Brazil later:** the CVM cash flow statement has fixed lines down to 6.01.02, and the lines below it are free text. Brazil calls for a text classifier of those lines, checked by hand on a sample, before any component, and only with fiscal years up to 2023.

## 6. Test

1. **Coverage, without the outcome:** how much of each component is computable and in how many companies the R4 check closes (card US-EXP-006-v1).
2. **Choices in 2011 to 2016, 2017 as a gap and a single measure in 2018 to 2024**, by the same method as US-EXP-005, after it (a label only enters a choice if its window closed before the first cutoff of the measurement period).
3. **Confirmation with 1 or 2 components on the reserved 2025 data**, in the confirmatory test of the plan (section 10 of [`docs/en/us-lab.md`](us-lab.md)).

- **Baselines:** leverage, the history of 8-Ks with item 4.02 known at the cutoff, v1, the M-score and a random draw with the same budget.
- **Combination without fitted weights:** the count of components in the top decile, or the largest percentile among them.
- **Criterion written beforehand:** a component adds if, in 2018 to 2024, both conditions hold:
  - the RD within the leverage deciles has a lower bound above zero;
  - precision in the top 5% beats leverage's, with the lower bound of the paired difference above zero.

  If either fails, the component does not add. The bootstrap is by company, as in study 2.

## 7. The coverage card (US-EXP-006-v1)

Coverage only, without the outcome: for each component, how many company-years from 2011 to 2024 have it computable, by fiscal year and by sector (small groups); in how many companies and company-years ending cash in the cash flow statement matches balance sheet cash; how many have each explainer; and the final list of tags for each account, written before counting.

**When:** under the one-experiment-at-a-time rule (addition c of the approval of 2026-11-30), the registry refuses a new card while the previous one does not have its result and short report. Card US-EXP-006-v1 enters the queue after the result and report of US-EXP-005, and stops at Roberto's approval.

## 8. For the user, later: the money map

A descriptive "money map" in the Brazilian product, up to fiscal year 2023:
- the bridge from earnings to cash;
- sources and uses;
- the balance sheet × cash flow statement check, with the explainers and the excerpts from the notes;
- the quarterly timeline;
- the revisions.

No alert and no ranking, with the text "difference not explained by the public data". It goes into the UX/UI proposal ([`docs/ux-proposta.md`](../ux-proposta.md)) as a visual piece; nothing is implemented now.

## 9. Limits

- An unexplained difference is not an irregularity: it may come from an explainer the data do not carry, from a tag used differently or from a data error.
- The outcome is still the non-reliance statement (8-K with item 4.02); its absence does not prove the absence of a problem.
- Choices in 2011 to 2016 and the measure in 2018 to 2024 reduce the bias of using the same data as the registered result, but do not remove it; only the confirmation on the reserved 2025 data confirms.
- The US does not automatically carry over to Brazil, where the cash flow statement has free lines and another standard.
