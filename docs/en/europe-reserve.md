# Europe: the reserve rule

> Roberto's decision of 2026-12-27. This page was written and sent before any download of European data. Nothing from Europe goes into the README, the site or the API.

## The rule

The European data stay with no calculation of any signal, index or correction until a card approved by Roberto.

The reason: in Brazil and in the US, the proof of a new index would only come out from 2030 on. Listed companies in Europe have filed their financial statements in a digital format (ESEF) since fiscal years 2020 and 2021, and the project has never looked at them. As long as nobody looks, they can serve as the first proof.

## What the reconnaissance of the data may do

Roberto authorized only this, in the same message:

1. Count the filings.xbrl.org reports by country and by fiscal year, only with the index files, without repeating the same company in the same fiscal year. Ukraine is shown separately, because it may have many companies that are not listed.
2. Draw 200 reports and say in how many each account that the six ingredients and leverage ask for exists, and in how many the previous-year value exists.
3. Count the company-years with two consecutive fiscal years and say whether the data serve for a card.

## What it may not do

- Calculate an ingredient, the index, leverage or any ratio, even in the sample.
- Compare the previous-year value with what was published before: that would be seeing the corrections.
- Show or write any number read in the reports: no account value goes into a document, log or result. Only whether the account exists.
- Open a report outside the sample.

## How it counts

- **Company:** the LEI code. **Fiscal year:** the year in which the report's period ends.
- **Repeats:** if the company has more than one report for the same fiscal year (another language, another version), the first one the site received counts; in a tie, the one with the smallest identifier.
- **Sample:** 200 reports, from all countries and fiscal years, drawn from those left without the repeats and without Ukraine, in the order of country, LEI and fiscal year, with the seed 20261227 (`random.Random(20261227).sample`). A drawn report that the site does not deliver in data format stays in the sample and counts as without the accounts.
- **The account exists** when the report carries a numeric value of it, for the company's total (not split by segment, component or minority interest), at the end of the fiscal year, for balances, or for the fiscal year, for flows. **The previous-year value exists** when the same account, under the same name, also carries that of the fiscal year before.
- **Two consecutive fiscal years:** the company has the report of the fiscal year and that of the previous one.

The names accepted for each account are these, from the IFRS taxonomy, written before opening any report. If the sample shows another name that would serve, it is shown separately, and the count with this list stays.

| Account | Accepted names |
| --- | --- |
| Total assets | `Assets` |
| Equity | `Equity`, `EquityAttributableToOwnersOfParent` |
| Cash and equivalents | `CashAndCashEquivalents`, `Cash`, `CashAndBankBalancesAtCentralBanks` |
| Financial investments | `CurrentFinancialAssets`, `OtherCurrentFinancialAssets`, `CurrentInvestments`, `CurrentFinancialAssetsAtFairValueThroughProfitOrLoss`, `CurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome`, `CurrentFinancialAssetsAtAmortisedCost`, `ShorttermDepositsNotClassifiedAsCashEquivalents`, `FinancialAssets`, `OtherFinancialAssets` |
| Receivables | `TradeAndOtherCurrentReceivables`, `CurrentTradeReceivables`, `TradeAndOtherReceivables`, `TradeReceivables`, `CurrentReceivablesFromContractsWithCustomers`, `ReceivablesFromContractsWithCustomers` |
| Inventories | `Inventories`, `InventoriesTotal` |
| Suppliers | `TradeAndOtherCurrentPayablesToTradeSuppliers`, `TradeAndOtherPayablesToTradeSuppliers`, `TradeAndOtherCurrentPayables`, `TradeAndOtherPayables` |
| Short-term debt | `CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings`, `ShorttermBorrowings`, `CurrentPortionOfLongtermBorrowings`, `CurrentLoansReceivedAndCurrentPortionOfNoncurrentLoansReceived`, `CurrentFinancialLiabilities`, `OtherCurrentFinancialLiabilities` |
| Long-term debt | `LongtermBorrowings`, `NoncurrentPortionOfNoncurrentBorrowings`, `NoncurrentPortionOfNoncurrentLoansReceived`, `NoncurrentFinancialLiabilities`, `OtherNoncurrentFinancialLiabilities` |
| Net revenue | `Revenue`, `RevenueFromContractsWithCustomers`, `RevenueFromSaleOfGoods`, `RevenueFromRenderingOfServices` |
| Cost of sales | `CostOfSales`, `CostOfMerchandiseSold` |
| Financial income | `FinanceIncome`, `OtherFinanceIncome`, `RevenueFromInterest`, `InterestRevenueCalculatedUsingEffectiveInterestMethod`, `InvestmentIncome` |
| Financial expenses | `FinanceCosts`, `OtherFinanceCost`, `InterestExpense`, `InterestExpenseOnBorrowings` |
| Net income | `ProfitLoss`, `ProfitLossAttributableToOwnersOfParent` |
| Operating cash flow | `CashFlowsFromUsedInOperatingActivities`, `CashFlowsFromUsedInOperatingActivitiesContinuingOperations` |

## Source, contact and storage

- The source is filings.xbrl.org, which has a public API. The terms of use are read before the first download; if they do not allow downloading and storing for research, the reconnaissance stops.
- The contact given to the site is the repository link (https://github.com/robertochiocca/chiocca), never an email.
- The index and the sample go to the private repository on the same day, with the date and the SHA-256, before being used.
