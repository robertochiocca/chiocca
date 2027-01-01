# The tables of the sample, for the article

> **Description only.** These tables say who is in Chiocca's studies and who is left out. Nothing here is crossed with a correction, a case, an alert or an index. They were made on 2027-01-01, at Roberto's request (message of 2026-12-31), with the data the studies had already used. No company is named. The page goes with [the outline of the article](article-outline.md) and, like it, stays out of the README, the site and the API. In Portuguese: [the same tables](../artigo-amostra.md).

## 1. How to read

- **Company-year:** one company in one fiscal year. A company with ten fiscal years counts ten times.
- **In:** the company-year in which at least one signal of engine v1 can be computed.
- **Left out:** the one that falls under one of these reasons. The first on the list counts:
  - **no version:** the data have no version of the statements filed by the cutoff, the last day of the fourth month after the fiscal year end;
  - **financial,** only in the US: banks, insurers and the like, by the sector code (SIC) from 6000 to 6999, except 6770. In Brazil they are in: those that use the chart of accounts of banks or insurers, with a single signal; the others of the sector, as non-financial ones;
  - **SPAC,** only in the US, by code 6770: a company with no business, set up to buy another one;
  - **no revenue:** revenue is absent or zero, as in holdings and in companies that have not started to operate;
  - **no signal:** accounts are missing for every signal.
- **Size:** total assets, in millions of reais or of dollars, with no currency conversion and no adjustment for inflation. The amounts of the two countries cannot be compared directly.
- **Debt:** the leverage of the studies, that is, the part of the assets paid for with other people's money. In Brazil, it is total assets minus equity, divided by total assets. In the US, it is total liabilities divided by total assets. It goes above 100% when the company owes more than it has.
- **Median:** half are below it. **1st quartile:** a quarter are below it. **3rd quartile:** three quarters are below it.
- **Small numbers:** from 1 to 4 it says “fewer than 5”. “Hidden” is a number of 5 or more that comes from fewer than 5 companies, or that would let another one be worked out.

## 2. Brazil, from 2010 to 2023

Of 9,474 company-years, 7,010 are in (74.0%), from 948 companies. The sample of [study 1](results.md), of 7,455 company-years, adds up those that are in and those with no signal.

### Table 1. Brazil: who is in and who is left out, by fiscal year

| Fiscal year | All | In | No version | No revenue | No signal |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010 | 663 | 421 | 94 | 102 | 46 |
| 2011 | 684 | 446 | 81 | 118 | 39 |
| 2012 | 662 | 448 | 67 | 113 | 34 |
| 2013 | 652 | 467 | 50 | 96 | 39 |
| 2014 | 652 | 456 | 66 | 90 | 40 |
| 2015 | 633 | 463 | 44 | 91 | 35 |
| 2016 | 626 | 451 | 54 | 83 | 38 |
| 2017 | 632 | 474 | 46 | 77 | 35 |
| 2018 | 631 | 471 | 55 | 70 | 35 |
| 2019 | 671 | 468 | 114 | 59 | 30 |
| 2020 | 733 | 569 | 83 | 61 | 20 |
| 2021 | 771 | 624 | 44 | 76 | 27 |
| 2022 | 731 | 625 | 39 | 53 | 14 |
| 2023 | 733 | 627 | 43 | 50 | 13 |
| **Total** | **9,474** | **7,010** | **880** | **1,139** | **445** |

### Table 2. Brazil: who is in and who is left out, by sector

The sector is the one the company reported to the CVM, and a holding goes to that of its companies. A company that changed sector counts as a company in each one: that is why the sum is above the total.

| Sector | In | Companies | No version | No revenue | No signal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agriculture, fishing and forestry | 161 | 21 | 18 | hidden | fewer than 5 |
| Mining | 73 | 16 | 12 | 57 | fewer than 5 |
| Oil and gas | 117 | 20 | 20 | 15 | fewer than 5 |
| Construction | 659 | 83 | 58 | 32 | hidden |
| Food, beverages, tobacco and clothing | 562 | 74 | 48 | 40 | fewer than 5 |
| Drugs and personal care | 89 | 14 | 11 | hidden | fewer than 5 |
| Chemicals and rubber | 127 | 18 | 7 | 0 | 0 |
| Machinery, metals and other manufacturing | 886 | 99 | 58 | 35 | fewer than 5 |
| Electricity, water and gas | 1,257 | 159 | 158 | 85 | 8 |
| Transportation | 961 | 122 | 112 | 47 | fewer than 5 |
| Telecommunications | 182 | 40 | 30 | 91 | fewer than 5 |
| Wholesale and retail trade | 438 | 71 | 56 | hidden | 7 |
| Services | 416 | 73 | 69 | 40 | hidden |
| Banks, insurance and credit | 439 | 63 | 41 | 62 | 229 |
| Securitization companies and exchanges | 364 | 75 | 87 | 235 | 159 |
| No sector | 279 | 46 | 95 | 376 | 17 |
| **Total** | **7,010** | **948** | **880** | **1,139** | **445** |

### Table 3. Brazil: size and debt, by fiscal year

Only the non-financial ones that are in, because a bank's balance sheet is another thing. Assets are in millions of reais.

| Fiscal year | Company-years | Assets: 1st quartile | Assets: median | Assets: 3rd quartile | Debt: 1st quartile | Debt: median | Debt: 3rd quartile |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2010 | 408 | 322.3 | 1,377.9 | 3,994.4 | 44.7% | 59.0% | 74.0% |
| 2011 | 427 | 411.8 | 1,518.0 | 4,296.3 | 45.5% | 61.1% | 76.0% |
| 2012 | 427 | 399.4 | 1,430.6 | 4,677.8 | 45.9% | 61.5% | 76.2% |
| 2013 | 445 | 416.9 | 1,586.5 | 5,003.5 | 46.4% | 62.3% | 77.8% |
| 2014 | 434 | 425.2 | 1,680.2 | 5,530.4 | 47.3% | 62.8% | 78.4% |
| 2015 | 441 | 423.2 | 1,747.2 | 6,023.5 | 50.0% | 66.4% | 82.7% |
| 2016 | 432 | 368.4 | 1,740.3 | 5,416.2 | 48.8% | 65.0% | 84.1% |
| 2017 | 454 | 367.5 | 1,688.5 | 5,863.2 | 47.0% | 66.3% | 81.2% |
| 2018 | 451 | 347.9 | 1,815.5 | 6,543.5 | 46.6% | 65.8% | 82.7% |
| 2019 | 450 | 456.8 | 2,008.0 | 7,900.8 | 48.8% | 65.7% | 82.8% |
| 2020 | 544 | 483.1 | 2,045.5 | 6,801.1 | 49.7% | 67.3% | 84.0% |
| 2021 | 598 | 635.6 | 2,431.7 | 7,476.2 | 50.2% | 66.1% | 81.5% |
| 2022 | 597 | 925.7 | 2,808.8 | 10,026.1 | 49.6% | 66.3% | 80.1% |
| 2023 | 602 | 978.2 | 3,053.8 | 11,054.6 | 49.3% | 67.1% | 80.5% |
| **All** | **6,710** | **506.8** | **2,006.6** | **6,552.8** | **47.8%** | **64.8%** | **80.2%** |

### Table 4. Brazil: size and debt, by sector

All that are in. Assets are in millions of reais.

| Sector | Company-years | Assets: 1st quartile | Assets: median | Assets: 3rd quartile | Debt: 1st quartile | Debt: median | Debt: 3rd quartile |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agriculture, fishing and forestry | 161 | 828.4 | 3,116.6 | 11,566.7 | 51.3% | 64.0% | 75.0% |
| Mining | 73 | 405.4 | 3,794.9 | 14,281.3 | 50.5% | 57.5% | 80.7% |
| Oil and gas | 117 | 1,082.4 | 3,430.3 | 8,137.1 | 31.1% | 62.7% | 78.4% |
| Construction | 659 | 515.8 | 1,774.3 | 4,295.8 | 43.6% | 60.4% | 77.6% |
| Food, beverages, tobacco and clothing | 562 | 403.0 | 1,168.5 | 3,920.8 | 44.2% | 60.6% | 82.3% |
| Drugs and personal care | 89 | 388.8 | 1,253.4 | 9,395.0 | 42.6% | 61.0% | 83.3% |
| Chemicals and rubber | 127 | 460.6 | 1,009.4 | 2,724.9 | 47.3% | 72.8% | 89.7% |
| Machinery, metals and other manufacturing | 886 | 226.5 | 913.4 | 4,489.9 | 47.6% | 63.8% | 87.7% |
| Electricity, water and gas | 1,257 | 1,928.0 | 4,575.8 | 13,190.9 | 54.1% | 65.7% | 75.5% |
| Transportation | 961 | 867.4 | 2,004.0 | 4,838.8 | 58.9% | 72.3% | 81.2% |
| Telecommunications | 182 | 2,052.9 | 5,768.7 | 47,778.0 | 48.1% | 65.3% | 78.6% |
| Wholesale and retail trade | 438 | 1,295.9 | 3,593.1 | 12,276.0 | 49.1% | 64.9% | 78.6% |
| Services | 416 | 416.8 | 1,433.6 | 3,869.3 | 40.1% | 55.9% | 73.0% |
| Banks, insurance and credit | 439 | 3,236.6 | 13,402.2 | 42,674.3 | 68.1% | 86.1% | 90.6% |
| Securitization companies and exchanges | 364 | 3.1 | 22.5 | 111.3 | 39.2% | 80.9% | 99.4% |
| No sector | 279 | 323.3 | 1,487.7 | 3,562.4 | 28.7% | 48.5% | 75.7% |
| **All** | **7,010** | **532.8** | **2,198.2** | **7,905.5** | **48.6%** | **65.7%** | **82.5%** |

Left out of the quartiles because the number is missing: total assets in 0, and debt in fewer than 5.

## 3. The US, from 2011 to 2024

Of 86,566 company-years, 34,984 are in (40.4%), from 5,959 companies. Those with no signal are the ones engine v1 does not evaluate. Engine v2, which has other signals, evaluated almost all of them ([US result](us-results.md)).

### Table 5. US: who is in and who is left out, by fiscal year

| Fiscal year | All | In | No version | Financial | SPAC | No revenue | No signal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 6,049 | 2,354 | 178 | 1,492 | 149 | 844 | 1,032 |
| 2012 | 6,993 | 2,733 | 273 | 1,529 | 179 | 1,084 | 1,195 |
| 2013 | 6,955 | 2,754 | 279 | 1,496 | 156 | 1,084 | 1,186 |
| 2014 | 6,832 | 2,730 | 280 | 1,471 | 137 | 1,004 | 1,210 |
| 2015 | 6,514 | 2,620 | 310 | 1,409 | 131 | 896 | 1,148 |
| 2016 | 6,004 | 2,447 | 306 | 1,327 | 100 | 784 | 1,040 |
| 2017 | 5,931 | 2,452 | 280 | 1,300 | 106 | 791 | 1,002 |
| 2018 | 5,781 | 2,491 | 257 | 1,260 | 114 | 621 | 1,038 |
| 2019 | 5,623 | 2,319 | 440 | 1,192 | 124 | 589 | 959 |
| 2020 | 5,780 | 2,393 | 262 | 1,187 | 269 | 625 | 1,044 |
| 2021 | 6,482 | 2,575 | 163 | 1,188 | 619 | 778 | 1,159 |
| 2022 | 6,252 | 2,479 | 221 | 1,175 | 422 | 803 | 1,152 |
| 2023 | 5,824 | 2,358 | 245 | 1,149 | 182 | 807 | 1,083 |
| 2024 | 5,546 | 2,279 | 183 | 1,147 | 157 | 757 | 1,023 |
| **Total** | **86,566** | **34,984** | **3,677** | **18,322** | **2,845** | **11,467** | **15,271** |

### Table 6. US: who is in and who is left out, by sector

The sector comes from the SIC code, which is in the filing itself. That is why those with no version have no sector. A company that changed sector counts as a company in each one: that is why the sum is above the total. Fewer than 5 companies with no sector are in: they were added to Services.

| Sector | In | Companies | No version | Financial | SPAC | No revenue | No signal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agriculture, fishing and forestry | 294 | 62 | 0 | 0 | 0 | 77 | 70 |
| Mining | 429 | 89 | 0 | 0 | 0 | 1,236 | 286 |
| Oil and gas | 857 | 203 | 0 | 0 | 0 | 732 | 1,881 |
| Construction | 369 | 64 | 0 | 0 | 0 | 179 | 314 |
| Food, beverages, tobacco and clothing | 1,753 | 292 | 0 | 0 | 0 | 242 | 203 |
| Drugs and personal care | 2,795 | 601 | 0 | 0 | 0 | 3,154 | 2,594 |
| Chemicals and rubber | 1,642 | 243 | 0 | 0 | 0 | 238 | 242 |
| Machinery, metals and other manufacturing | 12,723 | 1,887 | 0 | 0 | 0 | 1,347 | 1,870 |
| Electricity, water and gas | 1,246 | 224 | 0 | 0 | 0 | 679 | 597 |
| Transportation | 595 | 127 | 0 | 0 | 0 | 151 | 780 |
| Telecommunications | 878 | 176 | 0 | 0 | 0 | 141 | 579 |
| Wholesale and retail trade | 4,043 | 679 | 0 | 0 | 0 | 665 | 1,229 |
| Services | 7,360 | 1,544 | 0 | 0 | 0 | 2,169 | 4,612 |
| Banks, insurance and credit | 0 | 0 | 0 | 18,322 | 2,845 | 0 | 0 |
| No sector | in Services | in Services | 3,677 | 0 | 0 | 457 | 14 |
| **Total** | **34,984** | **5,959** | **3,677** | **18,322** | **2,845** | **11,467** | **15,271** |

### Table 7. US: size and debt, by fiscal year

Only those that are in. Assets are in millions of dollars.

| Fiscal year | Company-years | Assets: 1st quartile | Assets: median | Assets: 3rd quartile | Debt: 1st quartile | Debt: median | Debt: 3rd quartile |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2,354 | 50.1 | 453.9 | 2,365.6 | 33.6% | 53.9% | 74.8% |
| 2012 | 2,733 | 43.3 | 368.7 | 2,074.4 | 33.3% | 53.8% | 75.7% |
| 2013 | 2,754 | 45.6 | 406.3 | 2,234.2 | 33.1% | 53.9% | 75.2% |
| 2014 | 2,730 | 48.0 | 455.6 | 2,391.1 | 34.3% | 55.4% | 76.1% |
| 2015 | 2,620 | 51.9 | 475.1 | 2,464.1 | 35.5% | 57.6% | 78.4% |
| 2016 | 2,447 | 56.1 | 573.5 | 2,758.3 | 38.0% | 59.0% | 79.8% |
| 2017 | 2,452 | 60.8 | 618.8 | 2,941.6 | 37.3% | 57.3% | 76.9% |
| 2018 | 2,491 | 62.6 | 672.8 | 3,010.4 | 38.0% | 57.5% | 76.6% |
| 2019 | 2,319 | 94.0 | 828.8 | 3,679.2 | 38.9% | 58.5% | 76.6% |
| 2020 | 2,393 | 79.1 | 797.2 | 3,657.4 | 39.5% | 58.9% | 78.3% |
| 2021 | 2,575 | 103.7 | 777.5 | 3,492.4 | 34.9% | 55.1% | 74.8% |
| 2022 | 2,479 | 99.4 | 797.7 | 3,817.4 | 37.6% | 56.8% | 76.5% |
| 2023 | 2,358 | 107.3 | 939.8 | 4,508.8 | 38.6% | 57.2% | 76.4% |
| 2024 | 2,279 | 118.2 | 1,032.6 | 4,894.7 | 38.0% | 56.4% | 77.8% |
| **All** | **34,984** | **66.8** | **619.0** | **3,057.2** | **36.4%** | **56.5%** | **76.7%** |

### Table 8. US: size and debt, by sector

The same as in the previous table. Assets are in millions of dollars.

| Sector | Company-years | Assets: 1st quartile | Assets: median | Assets: 3rd quartile | Debt: 1st quartile | Debt: median | Debt: 3rd quartile |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agriculture, fishing and forestry | 294 | 37.3 | 207.3 | 744.9 | 26.2% | 41.3% | 61.4% |
| Mining | 429 | 187.5 | 1,093.4 | 2,678.0 | 38.2% | 53.9% | 69.0% |
| Oil and gas | 857 | 306.7 | 1,654.8 | 9,264.9 | 41.7% | 54.9% | 74.1% |
| Construction | 369 | 226.7 | 773.8 | 2,604.0 | 51.7% | 61.2% | 69.9% |
| Food, beverages, tobacco and clothing | 1,753 | 78.4 | 907.2 | 5,139.1 | 34.8% | 55.4% | 75.1% |
| Drugs and personal care | 2,795 | 31.1 | 183.9 | 1,243.1 | 31.1% | 55.0% | 84.6% |
| Chemicals and rubber | 1,642 | 97.4 | 1,045.0 | 3,534.0 | 40.0% | 57.5% | 74.2% |
| Machinery, metals and other manufacturing | 12,723 | 56.6 | 464.9 | 2,331.9 | 29.9% | 49.3% | 68.7% |
| Electricity, water and gas | 1,246 | 2,036.0 | 9,362.0 | 26,736.6 | 61.5% | 68.8% | 74.3% |
| Transportation | 595 | 627.9 | 1,924.1 | 5,870.4 | 51.3% | 66.2% | 82.2% |
| Telecommunications | 878 | 203.9 | 1,190.1 | 11,928.3 | 53.7% | 71.0% | 93.8% |
| Wholesale and retail trade | 4,043 | 241.9 | 1,213.4 | 4,309.8 | 46.9% | 64.6% | 81.6% |
| Services | 7,360 | 35.2 | 420.6 | 2,072.3 | 37.9% | 59.3% | 85.0% |
| **All** | **34,984** | **66.8** | **619.0** | **3,057.2** | **36.4%** | **56.5%** | **76.7%** |

Left out of the quartiles because the number is missing: total assets in 49, and debt in 358.

## 4. The accounts that are missing

The base here is another one: these are the non-financial companies with revenue, whether they are in or not, because missing accounts are one of the reasons for being left out. They are 6,923 company-years in Brazil, without those that use the chart of accounts of banks or insurers, and 50,255 in the US.

- **Missing:** the account is not in the filing in the fiscal year or, when the signals use it in both years, in the previous year.
- **Zero:** the account is there, but it is zero in at least one of those years.
- **No previous year in the filing:** 20 in Brazil and fewer than 5 in the US. In these, every account the signals use in both years is missing.
- **Used in:** M-score; payment days (the days to pay suppliers); interest (the implied interest); profit without cash; debt (the leverage); and index (the laboratory's indexes). The dash marks the account that the country's study does not use.

### Table 9. The accounts that are missing and those that come as zero

| Account | Used in | Brazil: missing | Brazil: zero | US: missing | US: zero |
| --- | --- | ---: | ---: | ---: | ---: |
| Total assets | M-score, profit without cash, debt, index | 20 (0.3%) | 57 (0.8%) | 256 (0.5%) | 53 (0.1%) |
| Revenue | M-score, index | 20 (0.3%) | 153 (2.2%) | 1,257 (2.5%) | 476 (0.9%) |
| Receivables | M-score, index | 20 (0.3%) | 386 (5.6%) | 9,867 (19.6%) | 561 (1.1%) |
| Inventories | index | 20 (0.3%) | 2,368 (34.2%) | 19,353 (38.5%) | 430 (0.9%) |
| Current assets | M-score | 20 (0.3%) | 61 (0.9%) | 1,298 (2.6%) | 45 (0.1%) |
| Property, plant and equipment | M-score | 20 (0.3%) | 708 (10.2%) | 5,984 (11.9%) | 278 (0.6%) |
| Payables to suppliers | payment days, index | 20 (0.3%) | 481 (6.9%) | 5,663 (11.3%) | 124 (0.2%) |
| Current liabilities | M-score | 20 (0.3%) | 81 (1.2%) | 1,610 (3.2%) | 16 (<0.1%) |
| Short-term debt | interest, index | 20 (0.3%) | 1,128 (16.3%) | 32,471 (64.6%) | 2,365 (4.7%) |
| Long-term debt | M-score, interest, index | 20 (0.3%) | 1,298 (18.7%) | 26,903 (53.5%) | 1,104 (2.2%) |
| Cost of sales | payment days, index | 20 (0.3%) | 562 (8.1%) | 16,518 (32.9%) | 409 (0.8%) |
| Gross profit | M-score | 20 (0.3%) | 166 (2.4%) | 14,703 (29.3%) | 272 (0.5%) |
| Selling and administrative expenses | M-score | 20 (0.3%) | 167 (2.4%) | 26,653 (53.0%) | fewer than 5 |
| Depreciation | M-score | 1,135 (16.4%) | 194 (2.8%) | 5,443 (10.8%) | 169 (0.3%) |
| Financial expenses (interest) | interest, index | 0 | 274 (4.0%) | 18,624 (37.1%) | 295 (0.6%) |
| Profit from continuing operations | M-score | 0 | 35 (0.5%) | 1,055 (2.1%) | 13 (<0.1%) |
| Net profit | profit without cash, index | 0 | 32 (0.5%) | 1,282 (2.6%) | hidden |
| Cash from operations | M-score, profit without cash, index | 0 | 20 (0.3%) | 192 (0.4%) | fewer than 5 |
| Equity | debt | 0 | fewer than 5 | — | — |
| Total liabilities | debt | — | — | 801 (1.6%) | 17 (<0.1%) |
| Cash and equivalents | index | hidden | 165 (2.4%) | — | — |
| Financial investments | index | 20 (0.3%) | 3,438 (49.7%) | — | — |
| Financial income | index | 0 | 288 (4.2%) | — | — |

The signal of Brazil's financial companies uses two lines of the income statement. In their 517 company-years, other operating income is missing in fewer than 5, and profit before taxes, in 215.

## 5. The sectors, and where the numbers come from

The groups have the same name in both countries, so that they can be compared, but the comparison is approximate: building materials, for instance, are under construction in Brazil and under machinery, metals and other manufacturing in the US. The groups were made for this page, and no test uses them.

### Table 10. What goes into each sector

| Sector | Brazil: CVM names | US: SIC codes |
| --- | --- | --- |
| Agriculture, fishing and forestry | Agricultura (Açúcar, Álcool e Cana); Reflorestamento; Pesca | 100 to 999 |
| Mining | Extração Mineral | 1000 to 1299; 1400 to 1499 |
| Oil and gas | Petróleo e Gás | 1300 to 1399; 2900 to 2999 |
| Construction | Construção Civil, Mat. Constr. e Decoração | 1500 to 1999 |
| Food, beverages, tobacco and clothing | Alimentos; Bebidas e Fumo; Têxtil e Vestuário | 2000 to 2399; 3100 to 3199 |
| Drugs and personal care | Farmacêutico e Higiene | 2830 to 2849 |
| Chemicals and rubber | Petroquímicos e Borracha | 2800 to 2829; 2850 to 2899; 3000 to 3099 |
| Machinery, metals and other manufacturing | Máquinas, Equipamentos, Veículos e Peças; Metalurgia e Siderurgia; Papel e Celulose; Embalagens; Gráficas e Editoras; Brinquedos e Lazer | 2400 to 2799; 3200 to 3999 |
| Electricity, water and gas | Energia Elétrica; Saneamento, Serv. Água e Gás | 4900 to 4999 |
| Transportation | Serviços Transporte e Logística | 4000 to 4799 |
| Telecommunications | Telecomunicações | 4800 to 4899 |
| Wholesale and retail trade | Comércio (Atacado e Varejo) | 5000 to 5999 |
| Services | Comunicação e Informática; Hospedagem e Turismo; Educação; Serviços médicos | 7000 to 8999 |
| Banks, insurance and credit | Bancos; Intermediação Financeira; Arrendamento Mercantil; Seguradoras e Corretoras; Crédito Imobiliário | 6000 to 6999 |
| Securitization companies and exchanges | Securitização de Recebíveis; Factoring; Bolsas de Valores/Mercadorias e Futuros; Emp. Adm. Part.-Bolsas de Valores/Mercadorias e Futuros | — |
| No sector | Sem Setor Principal; Cooperativas | no code, or another code |

- **The numbers:** they all come from the [recorded result](../laboratorio/amostra-do-artigo-v1.json), with commit `4759078`. The command is `python -m chiocca.laboratorio.amostra_do_artigo`.
- **The files read** are the ones the studies had already used: the SHA-256 of each one is in the result and is that of the stored copy.
- **The check:** the debt of each company-year was computed again from the accounts and came out equal to that of the studies.
- **The tables by company** stay only in the project's private repository.

## 6. What the tables show about the difference between the two countries

- **Who is in:** there are 34,984 company-years in the US, from 5,959 companies, and 7,010 in Brazil, from 948. But 40.4% of the US company-years are in, and 74.0% of those of Brazil. The US study takes out the financial companies and the SPACs (24.5%), and in 17.6% no signal can be computed, against 4.7% in Brazil.
- **Sectors,** by the share of those that are in: what weighs more in Brazil is electricity, water and gas (17.9% against 3.6% in the US), transportation (13.7% against 1.7%) and construction (9.4% against 1.1%); in the US, machinery, metals and other manufacturing (36.4% against 12.6% in Brazil), services (21.0% against 5.9%) and drugs and personal care (8.0% against 1.3%). The comparison is approximate (section 5).
- **Size:** the non-financial companies of the US are more unequal. The assets at the 3rd quartile are 46 times those at the 1st; in Brazil, 13 times.
- **Debt:** at the median of the non-financial companies, it is 64.8% of the assets in Brazil and 56.5% in the US.
- **Missing accounts:** this is the clearest difference. In Brazil, the CVM's form has fixed lines: only one account is often missing, depreciation (16.4%), but many come as zero. In the US, each company chooses the tags of its numbers, and the accounts most often missing are short-term debt (64.6%), long-term debt (53.5%) and selling and administrative expenses (53.0%).
- **What the tables do not say:** whether these differences change the result of the signals. And the same situation can show up as zero in Brazil and as a missing account in the US: a company with no debt, for example.
