# US study results

> Single computation of 2026-11-29, authorized by Roberto after PR #18 and the `eua-congelado` release, with the code frozen in commit `dd9b662e1f2d52355722b6fe102d7e5515782115`, checked against the SHA-256 registry before reading any data, and run at commit `4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`. The numbers come from [`docs/eua_resultado.json`](../eua_resultado.json), whose SHA-256 is recorded and timestamped in a separate commit. A flag, not an accusation: an 8-K with Item 4.02 states that published financial statements should no longer be relied upon. Aggregates only: no list or ranking of companies by alert, and nothing here is investment advice.

## 1. The sample and the exclusions, in order (section 4)

| Step | Company-years | Remaining |
| --- | ---: | ---: |
| Original 10-Ks with a report date from 2011 to 2024 | 86,566 | 86,566 |
| (1) no public XBRL version by the cut-off | 3,677 | 82,889 |
| (2) financial companies (SIC 6000 to 6999, except 6770) | 18,322 | 64,567 |
| (3) SPACs (SIC 6770) | 2,845 | 61,722 |
| (4) no revenue | 11,467 | 50,255 |
| (5) no computable signal (neither v1 nor v2) | 28 | 50,227 |

Of those remaining, 34,984 company-years of 5,959 companies are evaluated by v1, the base of the measures (section 6), and 15,243 only by v2, counted apart.

## 2. The outcome: 8-K Item 4.02 episodes (section 5)

Episodes opened by 2026-04-30, from the 8-Ks since 2004 (rule (x) of the [procedure notes](us-procedure-notes.md)): 6,953; 1,016 fell in the window of a sample company-year and 5,937 fell outside all of them, description only. Outcome rate among the company-years evaluated by v1, all fiscal years together: 1.93% (676 of 34,984).

| Opening year | Episodes |
| --- | ---: |
| 2004 | 190 |
| 2005 | 950 |
| 2006 | 863 |
| 2007 | 611 |
| 2008 | 436 |
| 2009 | 349 |
| 2010 | 344 |
| 2011 | 304 |
| 2012 | 268 |
| 2013 | 252 |
| 2014 | 185 |
| 2015 | 188 |
| 2016 | 141 |
| 2017 | 120 |
| 2018 | 121 |
| 2019 | 90 |
| 2020 | 92 |
| 2021 | 674 |
| 2022 | 212 |
| 2023 | 211 |
| 2024 | 207 |
| 2025 | 113 |
| 2026 | 32 |

## 3. Alert and outcome rates, by fiscal year

| Fiscal year | Evaluated by v1 | v1 alert | Evaluated by v2 | v2 alert | Outcome (evaluated by v1) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2011 | 2,354 | 16.0% | 3,385 | 10.01% | 3.14% |
| 2012 | 2,733 | 15.7% | 3,923 | 10.02% | 2.56% |
| 2013 | 2,754 | 15.5% | 3,935 | 10.01% | 1.85% |
| 2014 | 2,730 | 14.3% | 3,936 | 10.01% | 2.23% |
| 2015 | 2,620 | 13.5% | 3,763 | 10.02% | 1.37% |
| 2016 | 2,447 | 13.4% | 3,485 | 10.01% | 1.39% |
| 2017 | 2,452 | 13.3% | 3,454 | 10.02% | 1.67% |
| 2018 | 2,491 | 12.5% | 3,529 | 10.00% | 1.41% |
| 2019 | 2,319 | 13.1% | 3,278 | 10.01% | 1.21% |
| 2020 | 2,393 | 13.0% | 3,436 | 10.01% | 1.71% |
| 2021 | 2,575 | 14.4% | 3,731 | 10.02% | 2.21% |
| 2022 | 2,479 | 13.1% | 3,631 | 10.02% | 2.46% |
| 2023 | 2,358 | 11.7% | 3,440 | 10.00% | 2.59% |
| 2024 | 2,279 | 11.9% | 3,301 | 10.03% | 1.14% |

## 4. The main measure: the risk difference (section 6)

On the 34,984 company-years evaluated by v1, from 5,959 companies, all fiscal years together. RD = outcome rate in alert minus out of alert; RR = the ratio of the two. The lower bound is that of the one-sided 95% interval from the company bootstrap (10,000 resamples, seed 20270430, the same draws for all three); resamples with an undefined RD: v1 0, v2 0, naive rule 0. The v2 alert comes from all company-years v2 evaluates.

| Rule | In alert: company-years | In alert: positives | In alert: rate | Out: company-years | Out: positives | Out: rate | RD | RD lower bound | RR | RR lower bound | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| v1 | 4,798 | 157 | 3.27% | 30,186 | 519 | 1.72% | 1.55 pp | 1.11 pp | 1.90 | 1.63 | positive association |
| v2 | 4,027 | 103 | 2.56% | 30,957 | 573 | 1.85% | 0.71 pp | 0.28 pp | 1.38 | 1.15 | positive association |
| Naive rule | 2,916 | 96 | 3.29% | 32,068 | 580 | 1.81% | 1.48 pp | 0.92 pp | 1.82 | 1.50 | positive association |

## 5. The paired comparisons (section 6)

| Comparison | RD difference | Lower bound | Result |
| --- | ---: | ---: | --- |
| v1 minus naive rule | 0.07 pp | -0.57 pp | no declared winner |
| v2 minus naive rule | -0.78 pp | -1.41 pp | no declared winner |
| v2 minus v1 | -0.85 pp | -1.27 pp | no declared winner |

## 6. The registered descriptives (section 6)

### 6.1 The ranking metrics

Precision and lift at the top and NDCG@k, on the same company-years, by the study 2 orders: v1 (signals fired, then the M-score), v2 (the score) and the naive rule (leverage). Value and lower bound from the same bootstrap.

| Top | k | Metric | v1 | v2 | Naive rule |
| --- | ---: | --- | ---: | ---: | ---: |
| 1% | 350 | precision | 3.14% (1.70%) | 2.00% (0.85%) | 3.43% (1.74%) |
| 1% | 350 | lift | 1.63 (0.87) | 1.04 (0.44) | 1.77 (0.95) |
| 1% | 350 | NDCG@k | 0.031 (0.016) | 0.026 (0.009) | 0.035 (0.018) |
| 5% | 1,750 | precision | 3.14% (2.39%) | 3.03% (2.32%) | 3.31% (2.61%) |
| 5% | 1,750 | lift | 1.63 (1.25) | 1.57 (1.21) | 1.72 (1.36) |
| 5% | 1,750 | NDCG@k | 0.068 (0.052) | 0.067 (0.051) | 0.072 (0.057) |
| 10% | 3,499 | precision | 3.03% (2.56%) | 2.63% (2.18%) | 3.14% (2.68%) |
| 10% | 3,499 | lift | 1.57 (1.35) | 1.36 (1.15) | 1.63 (1.41) |
| 10% | 3,499 | NDCG@k | 0.118 (0.100) | 0.105 (0.087) | 0.123 (0.106) |

### 6.2 The risk difference of each fiscal year

| Fiscal year | v1 RD | v2 RD | Naive-rule RD |
| --- | ---: | ---: | ---: |
| 2011 | 0.69 pp | 0.66 pp | -0.06 pp |
| 2012 | 1.95 pp | 1.42 pp | 0.53 pp |
| 2013 | 1.96 pp | 1.85 pp | 3.72 pp |
| 2014 | 1.28 pp | 0.35 pp | 1.26 pp |
| 2015 | 2.65 pp | 2.11 pp | 0.06 pp |
| 2016 | 1.22 pp | -0.75 pp | 1.79 pp |
| 2017 | 0.19 pp | -0.29 pp | 1.54 pp |
| 2018 | 0.60 pp | 0.42 pp | 3.23 pp |
| 2019 | 0.88 pp | -0.52 pp | 0.75 pp |
| 2020 | 2.85 pp | 0.91 pp | 1.83 pp |
| 2021 | 0.87 pp | 1.70 pp | 1.15 pp |
| 2022 | 1.43 pp | -0.44 pp | 0.31 pp |
| 2023 | 4.89 pp | 1.76 pp | 2.96 pp |
| 2024 | -0.04 pp | 0.38 pp | 1.89 pp |

Company-years only v2 evaluates (no v1 signal): 15,243, of which 1,003 in v2 alert; outcome rate 2.23%.

### 6.3 The 2009 to 2014 AAERs (section 8)

Bao et al. cases with affected years from 2009 to 2014: 57; with a computed company-year: 25; with a non-financial company-year evaluated by v1: 20. In alert in at least one affected fiscal year, with the public version at the cut-off: v1 3, v2 2, naive rule 0. Counts only, no test and no list.

## 7. The predictions written before the data (section 9)

The criteria are in `chiocca/eua/relatorio.py`, written before the single computation: each range is checked on the number rounded to the precision in which the prediction was written, with the unrounded value alongside; a prediction with several parts is confirmed only with all of them.

| Prediction | Part | Observed | In range |
| --- | --- | ---: | --- |
| 1. v1 alert rate between 25% and 45% in each fiscal year: **not confirmed** | fiscal years in range | 0 / 14 | no |
| 2. v2 alert rate between 10.0% and 11.0% in each fiscal year: **confirmed** | fiscal years in range | 14 / 14 | yes |
| 3. Outcome rate between 1.5% and 4.0% of those evaluated: **confirmed** | rate | 1.9% (1.9323%) | yes |
| 4. v1 RD positive, RR between 1.1 and 1.5 and positive association: **not confirmed** | positive RD | 1.55 pp | yes |
|  | RR in range | 1.9 (1.9032) | no |
|  | result | positive association | yes |
| 5. v2 RD positive, RR between 1.2 and 2.0 and positive association: **confirmed** | positive RD | 0.71 pp | yes |
|  | RR in range | 1.4 (1.3818) | yes |
|  | result | positive association | yes |
| 6. v2 separates better than v1: **not confirmed** | positive difference | -0.85 pp | no |
|  | lower bound above zero | -1.27 pp | no |
| 7. v2 against the naive rule: no declared winner: **confirmed** | result | no declared winner | yes |
| 8. AAERs: between 30% and 60% flagged by v1 and between 10% and 30% by v2: **not confirmed** | v1 (of 25 cases) | 3 (12%) | no |
|  | v2 (of 25 cases) | 2 (8%) | no |

## 8. The run

Commit `4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`; Python 3.13; start 2026-11-29T14:03:50 and end 2026-11-29T14:31:27 (UTC); code without local changes: yes. The SHA-256 of the 71 files read (the Financial Statement Data Sets quarters and the EDGAR filing history, downloaded again on the day, the era-py file and the DFF series) are in the JSON and in the US manifest. The company-year table stays in `resultados/eua/`, outside Git.

## 9. After the result, not pre-registered

No analysis outside what was registered was done.
