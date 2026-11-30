# Literature → engineering map (CHIOCCA_LITERATURE_TO_ENGINEERING_MAP)

> Pass 2 of the Phase 0 audit. Built only from the summaries verified by Roberto and by Claude (claude.ai) from the four PDFs, which are not in this environment; whatever goes beyond them is marked "not verified in the text". No reference justifies changing a frozen formula, and none enters now as a new signal: every diagnosis is exploratory and comes only after gates 2a, 2b and 3. Discretionary accruals were left out on purpose (engine v2 pre-registration, section 10, "What stays out"); the accruals literature enters here as a diagnosis of structural confounding, not as a model. Reading order: Collins, Young, Wells and Al-Khouri.

## 1. Collins, Pungaliya and Vijh, the effects of growth and specification in tests of quarterly earnings management

- **What it says (December 2012 working paper, the PDF version):** 203,090 Compustat firm-quarters, from 1991Q1 to 2007Q4 (section 3.1), with current accruals from the cash flow statement; sales growth dominates ROA, size, MB and EP as a source of error, in a non-linear relation; the modified Jones model with ROA matching rejects the null up to 72% and 63% of the time in the low and high growth quintiles (nominal 5%); matching on ROA and growth within the 2-digit SIC, with the Ball and Shivakumar (2006) adjustments, the tests become well specified, with power of 70% or more (t test) and 90% or more (Wilcoxon) for manipulation of 0.25% of assets (pp. 36–37); matching on growth barely biases when manipulation is through revenue.
- **What it does not say, and the limits:** the authors' caveat (p. 37): it is not the best measure in every context; if high-growth firms manipulate systematically, the estimates are biased toward zero. It is quarterly and American. The data of the published version were not checked: confirm before citing.
- **Chiocca component:** the M-score SGI and TATA (through sales growth and cash-flow accruals); the v2 score.
- **Testable diagnosis:** the alert rate and the distribution of each signal and of the score by quintile of sales growth and of ROA, within the fiscal year and the industry.
- **Data required:** revenue in t and t-1, earnings and assets (already in the base); industry (FCA in Brazil, SIC in the US).
- **Phase:** lab (gate 3). **Classification:** exploratory.

## 2. Young (1999), systematic measurement error in the estimation of discretionary accruals

- **What it says:** UK listed non-financial companies (Datastream), fiscal years 1993 to 1995, after FRS 3: 1,987 firm-years, 758 firms and 46 industry groups (p. 846). It compares Healy (total accruals ÷ assets in t-1), DeAngelo, modified DeAngelo, Jones and modified Jones (pp. 836–839), with balance-sheet accruals. It regresses each measure on operating cash flow, sales growth, fixed-asset intensity (net PP&E ÷ market value) and the average life of fixed assets (gross ÷ depreciation), controlling for leverage, directors' ownership, size and smoothing (pp. 839–845 and 848). All five measures have systematic error linked to cash, growth and asset structure (pp. 856–857); in Healy, the four variables explain more than 60% (adjusted R² of 0.61), and about 20% in the others (pp. 849–850, table 2); the cash coefficient is large and negative in all of them (p. 852); Jones and modified Jones do not err less than DeAngelo (p. 849); without depreciation, the effect of asset life disappears and that of intensity falls sharply (p. 856). Without controlling for the error, the conclusions about smoothing and directors' ownership change (p. 853).
- **What it does not say, and the limits:** part of the associations may be real manipulation, above all in fixed-asset intensity (pp. 857–858). It is from the UK in 1993 to 1995, with measures different from Chiocca's: it suggests a diagnosis, it proves nothing about the engines.
- **Chiocca component:** earnings not backed by cash and TATA (Healy is the closest relative; Chiocca uses the cash flow statement, Young the balance sheet); the v2 score; DEPI.
- **Testable diagnosis:** how much of the variation of earnings not backed by cash, of TATA and of the v2 score is explained by operating cash flow ÷ assets, sales growth, fixed-asset intensity and life; the alert rate by quintile of these variables. Brazil with 2010 to 2023; the US only after gates 2a, 2b and 3.
- **Caveats on record:** (1) the relation with cash is partly mechanical, because earnings not backed by cash is earnings minus cash; (2) Young's intensity uses market value, which is not in the DFP nor in the Financial Statement Data Sets, and replacing it with PP&E ÷ assets is a departure from his definition, to be declared; (3) Young treats depreciation as mostly non-discretionary, and DEPI reads its slowdown as possible manipulation (v2 still computes it from the DVA): a point of attention, not an error; (4) the differences of country, period and measure.
- **Data required:** operating cash flow, revenue, net and gross PP&E, depreciation, assets (in the base); gross PP&E and market value are not in the base (not verified in the text whether there is an equivalent alternative).
- **Phase:** lab (gate 3). **Classification:** exploratory.

## 3. Wells, Corporate Fraud Handbook, 4th ed., chapter 13

- **What it says:** five categories of financial statement manipulation: fictitious revenues, timing differences, concealed liabilities and expenses, improper disclosures and improper asset valuation; through double entry, each entry affects at least two accounts (p. 345). In the 2011 ACFE survey: 37.1%, 35.2% (asset valuation), 35.2% (concealed liabilities), 22.9% (disclosures) and 14.3% (timing differences) of the cases (p. 332). Signs of fictitious revenue: fast growth or unusual profitability relative to the industry; recurring negative operating cash flow with rising earnings; an unusual increase in receivable days (p. 348). Vertical, horizontal and ratio analysis (pp. 375–379): a change in a ratio proves nothing by itself, and these analyses do not catch small or immaterial cases.
- **What it does not say, and the limits:** it is a taxonomy and investigative practice, not evidence of a signal's effectiveness.
- **Chiocca component:** the signal → mechanism map: earnings not backed by cash and TATA ↔ negative cash with earnings; DSRI ↔ receivable days; implied interest rate and DPO ↔ concealed liabilities and reverse factoring; reader ↔ disclosures.
- **Testable diagnosis:** organizing the lab hypotheses by category (which signal covers which mechanism and which categories have no signal), without measuring effectiveness.
- **Data required:** none new. **Phase:** lab documentation. **Classification:** exploratory.

## 4. Al-Khouri, Bajleda and Al Shorman (2006), investors' reaction to discretion over accruals (Jordan)

- **What it says:** industrial companies of the Amman Stock Exchange, 1999 to 2003, 55 companies and 275 firm-years (p. 420), with the cross-sectional modified Jones model; total accruals carry information beyond operating cash flow; investors are fixated on net income; the relation between discretionary accruals and returns is not significant; explanatory power is low (p. 426).
- **What it does not say, and the limits:** a small sample, from one country and one period; it requires prices.
- **Chiocca component:** none direct; secondary priority.
- **Testable diagnosis:** none for now: prices are not in the CVM DFP nor in the Financial Statement Data Sets.
- **Phase:** only if price data exist. **Classification:** exploratory.

## 5. Two tensions

- **Growth:** in Collins and in Young it is a source of error in accrual measures; in Wells and in the M-score (SGI) it is a warning sign.
- **Depreciation:** in Young it is mostly non-discretionary; in DEPI, its slowdown is a warning sign.

The right diagnosis is to show how each signal and the score behave by quintile of growth, operating cash flow, ROA, size, fixed-asset intensity and life. Nothing is taken out of the frozen engines.

## 6. The question the US result leaves (hypothesis only, nothing computed)

v1 and the naive rule separated almost equally in the US (a difference of +0.07 p.p.). Possible mechanisms, to be tested only in the lab: (1) financial distress, which is associated both with indebtedness and with restatements; (2) the composition of the US v1: the M-score only exists in companies with the long-term debt and SG&A tags, and the alerts come mostly from DPO and the implied interest rate (EUA-03), which also carry debt and payment terms; (3) growth, which enters the SGI and the accruals; (4) an M-score that measures part of the same thing as indebtedness (LVGI is one of its components).

## 7. References that may be missing (proposal only, nothing added)

- Beneish, Lee and Nichols (2013), for TATA from the cash flow statement (already cited in the code; check whether it is in `docs/referencias.md`).
- Dechow, Ge, Larson and Sloan (2011), for the F-score and the AAER database (cited in section 10 of the v2 pre-registration).
- Hribar and Collins (2002), on cash-flow versus balance-sheet accruals (cited by Collins; not verified in the text here).
- Ball and Shivakumar (2006), cited by Collins.
