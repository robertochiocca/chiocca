# US confirmation code rehearsal

**Code rehearsal, not a result.**

The whole confirmation pipeline (preregistration draft, section 9.3) ran on fiscal years 2018 to 2022, in place of 2025 to 2029, with everything shifted 7 years and only with the files already downloaded. These data were already seen in the lab and in the registered result: the numbers below are not evidence and only check the code. Each analysis's full outputs stayed outside Git; here, only the comparison's aggregates, generated from [`confirmacao_eua_ensaio.json`](../confirmacao_eua_ensaio.json). A count of 1 to 4 firm-years appears as "fewer than 5", and zero as 0. An alert, not an accusation.

## Run

- Code commit: `577d24c`
- Comparison and diagnosis commit: `577d24c`
- Regenerated without a new run on 2026-12-08, from the stored outputs and the diagnosis of `577d24c`, with the new mask (zero as 0; Roberto's decision of 2026-12-08); the code is that of the commit that versions this report, on top of `2225208`
- Rehearsal date: 2026-12-08
- Resamples and seed: 10,000; `20270430`
- Inputs (SHA-256):
  - `submissions.zip`: `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd`
  - `eua_dff.csv`: `dde81ce4ff14adbff6fa161e0059bdafad19f047810a83d407b3dec72629602f`
  - `US-EXP-005-v1_empresa_anos.csv`: `0d6d77a407eaebb0ed1f1e540e29c936c055a43f663d8a4c4e05cb05eb5a0ab1`
  - `confirmacao_eua_referencia_cobertura.json`: `2e9b901cda19867fd2ec1643b699f899519a70ecb6d5764ba4375f83a2876998`

## The rehearsal calendar

| Analysis | Fiscal years | Quarters | 8-Ks up to | Observed | Reached the decision | Accounts below half |
| --- | --- | --- | --- | --- | --- | --- |
| `ensaio_leitura_2018` | 2018 | 2018q1–2019q2 | 2020-04-30 | 2,491 | — | 0 |
| `ensaio_leitura_2019` | 2019 | 2019q1–2020q2 | 2021-04-30 | 2,319 | — | 0 |
| `ensaio_leitura_2020` | 2020 | 2020q1–2021q2 | 2022-04-30 | 2,393 | — | 0 |
| `ensaio_leitura_2021` | 2021 | 2021q1–2022q2 | 2023-04-30 | 2,575 | — | 0 |
| `ensaio_leitura_2022` | 2022 | 2022q1–2023q2 | 2024-04-30 | 2,479 | — | 0 |
| `ensaio_intermediaria` | 2018–2020 | 2018q1–2021q2 | 2022-04-30 | 7,203 | yes | 0 |
| `ensaio_final` | 2018–2022 | 2018q1–2023q2 | 2024-04-30 | 12,257 | yes | 0 |

Planned: 13,003, the mean of firm-years assessed by v1 from 2013 to 2017 times 5. At the interim, observed fraction 0.554 (expected 0.607), boundary c1 = 2.389, stored before the outcome; at the final, t1′ = 0.588 and c2 = 1.668, also stored before the outcome.

## The comparison (section 9.3)

The US-EXP-005 firm-year table reproduces the v1 DR within deciles for 2011 to 2024 published in its JSON: 1.45 pp published, 1.45 pp recomputed from the table.

### By fiscal year: counts against the registered result

When both counts appear as "fewer than 5", "yes" means that both are from 1 to 4; the simple DR is only recomputed from the counts when none of them is masked.

| Fiscal year | Source | Firm-years | No version | Financials | SPAC | No revenue | Non-financials | Assessed v1 | On alert | Positives | Positives on alert |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | Rehearsal | 5,651 | 127 | 1,260 | 114 | 621 | 3,529 | 2,491 | 311 | 35 | 6 |
| 2018 | Registered | 5,781 | 257 | 1,260 | 114 | 621 | 3,529 | 2,491 | 311 | 35 | 6 |
| 2018 | Matches | no | no | yes | yes | yes | yes | yes | yes | yes | yes |
| 2019 | Rehearsal | 5,472 | 289 | 1,192 | 124 | 589 | 3,278 | 2,319 | 304 | 28 | 6 |
| 2019 | Registered | 5,623 | 440 | 1,192 | 124 | 589 | 3,278 | 2,319 | 304 | 28 | 6 |
| 2019 | Matches | no | no | yes | yes | yes | yes | yes | yes | yes | yes |
| 2020 | Rehearsal | 5,661 | 143 | 1,187 | 269 | 625 | 3,437 | 2,393 | 310 | 41 | 13 |
| 2020 | Registered | 5,780 | 262 | 1,187 | 269 | 625 | 3,437 | 2,393 | 310 | 41 | 13 |
| 2020 | Matches | no | no | yes | yes | yes | yes | yes | yes | yes | yes |
| 2021 | Rehearsal | 6,421 | 102 | 1,188 | 619 | 778 | 3,734 | 2,575 | 372 | 57 | 11 |
| 2021 | Registered | 6,482 | 163 | 1,188 | 619 | 778 | 3,734 | 2,575 | 372 | 57 | 11 |
| 2021 | Matches | no | no | yes | yes | yes | yes | yes | yes | yes | yes |
| 2022 | Rehearsal | 6,186 | 155 | 1,175 | 422 | 803 | 3,631 | 2,479 | 324 | 61 | 12 |
| 2022 | Registered | 6,252 | 221 | 1,175 | 422 | 803 | 3,631 | 2,479 | 324 | 61 | 12 |
| 2022 | Matches | no | no | yes | yes | yes | yes | yes | yes | yes | yes |

### By fiscal year: the DRs

| Fiscal year | Simple DR, rehearsal | Simple DR, registered | Matches | DR within deciles, rehearsal | DR within deciles, US-EXP-005 | Matches |
| --- | --- | --- | --- | --- | --- | --- |
| 2018 | 0.60 pp | 0.60 pp | yes | 0.10 pp | 0.10 pp | yes |
| 2019 | 0.88 pp | 0.88 pp | yes | 0.48 pp | 0.48 pp | yes |
| 2020 | 2.85 pp | 2.85 pp | yes | 2.84 pp | 2.84 pp | yes |
| 2021 | 0.87 pp | 0.87 pp | yes | 1.11 pp | 1.11 pp | yes |
| 2022 | 1.43 pp | 1.43 pp | yes | 1.50 pp | 1.50 pp | yes |

### The interim and the final, with the fiscal years pooled

| Analysis | Source | Assessed v1 | On alert | Positives | Positives on alert | DR within deciles |
| --- | --- | --- | --- | --- | --- | --- |
| `ensaio_intermediaria` | Rehearsal | 7,203 | 925 | 104 | 25 | 1.12 pp |
| `ensaio_intermediaria` | Registered | 7,203 | 925 | 104 | 25 | — |
| `ensaio_intermediaria` | US-EXP-005 | 7,203 | 925 | 104 | 25 | 1.12 pp |
| `ensaio_final` | Rehearsal | 12,257 | 1,621 | 222 | 48 | 1.20 pp |
| `ensaio_final` | Registered | 12,257 | 1,621 | 222 | 48 | — |
| `ensaio_final` | US-EXP-005 | 12,257 | 1,621 | 222 | 48 | 1.20 pp |

### The differences

- 2018, Firm-years, against the registered result: explained below.
- 2018, No version, against the registered result: explained below.
- 2019, Firm-years, against the registered result: explained below.
- 2019, No version, against the registered result: explained below.
- 2020, Firm-years, against the registered result: explained below.
- 2020, No version, against the registered result: explained below.
- 2021, Firm-years, against the registered result: explained below.
- 2021, No version, against the registered result: explained below.
- 2022, Firm-years, against the registered result: explained below.
- 2022, No version, against the registered result: explained below.

- **2018:** the annual reading opens the quarters from 2018q1 to 2019q2; the registered study opened all of them up to 2025q4. 130 firm-years of the fiscal year only appear in the quarters after 2019q2 (the filing came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears only in the annual reading. In the others, the exclusion is the same, and in the 3,529 common non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and the cutoff are equal. The assessed sample does not change.
- **2019:** the annual reading opens the quarters from 2019q1 to 2020q2; the registered study opened all of them up to 2025q4. 151 firm-years of the fiscal year only appear in the quarters after 2020q2 (the filing came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears only in the annual reading. In the others, the exclusion is the same, and in the 3,278 common non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and the cutoff are equal. The assessed sample does not change.
- **2020:** the annual reading opens the quarters from 2020q1 to 2021q2; the registered study opened all of them up to 2025q4. 119 firm-years of the fiscal year only appear in the quarters after 2021q2 (the filing came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears only in the annual reading. In the others, the exclusion is the same, and in the 3,437 common non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and the cutoff are equal. The assessed sample does not change.
- **2021:** the annual reading opens the quarters from 2021q1 to 2022q2; the registered study opened all of them up to 2025q4. 61 firm-years of the fiscal year only appear in the quarters after 2022q2 (the filing came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears only in the annual reading. In the others, the exclusion is the same, and in the 3,734 common non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and the cutoff are equal. The assessed sample does not change.
- **2022:** the annual reading opens the quarters from 2022q1 to 2023q2; the registered study opened all of them up to 2025q4. 66 firm-years of the fiscal year only appear in the quarters after 2023q2 (the filing came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears only in the annual reading. In the others, the exclusion is the same, and in the 3,631 common non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and the cutoff are equal. The assessed sample does not change.

All the differences are explained, and all the other counts and DRs match those of the registered result and of US-EXP-005.
