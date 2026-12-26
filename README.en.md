<div align="center">

# Chiocca

**Research on accounting fraud detection: manipulation alerts for Brazilian listed companies, computed only from what was public at the time.**

Formerly called Chiocca System.

[Português](README.md) · [Demo](https://robertochiocca.github.io/chiocca/)

</div>

> **Alert, not accusation.** Study and portfolio project: the system issues statistical alerts from public financial statements and is not investment advice. An alert says where to look; it does not prove fraud.

## In 30 seconds

Financial statements can be corrected years after they are published. Chiocca goes back to the time they came out and asks: did the numbers available then already show something worth a closer look?

It computes the Beneish M-score and Brazil-specific signals and shows a company's investigation as it was on the date, with the source of every figure.

<p><img src="docs/imagens/demonstracao-computador-en.png" alt="Americanas investigation in the demo, on a computer" width="620"> <img src="docs/imagens/demonstracao-celular-en.png" alt="The same investigation on a phone" width="200"></p>

**Study 1 (2010 to 2023), with the rules fixed before the data:** the engine detected 7 of 13 detectable cases, which does not beat chance (7.37 expected, in a calculation made after the result); it flagged 49.9% of evaluated non-financial company-years; and, over the whole period, it produced 108.3 false alarms per detected case, against 26.8 for the naive comparison rule (flag the 10% most indebted firms each year, within each group), which detected 6 ([results](docs/en/results.md)).

**Study 2 (2024 and 2025):** the same engine, unchanged, tested on fiscal years left out of study 1. The list was sealed on 2026-11-21, when the 2024 restatements were already public, and only its SHA-256 is public, timestamped on Bitcoin through OpenTimestamps; secondary evaluation from 2027-05-31 and primary from 2030-01-01 ([pre-registration](docs/en/study-2-preregistration.md)).

**Stack:** Python 3.12+ (pandas, DuckDB over Parquet, FastAPI), Next.js with TypeScript and GitHub Actions; open data from the CVM, under the [ODbL](https://opendatacommons.org/licenses/odbl/) license, and from Banco Central.

**Code license:** [AGPL-3.0-only](LICENSE); the versions published up to the `estado-do-chiocca` release remain MIT.

**Demo:** [robertochiocca.github.io/chiocca](https://robertochiocca.github.io/chiocca/). **What is tested and what is not:** the [State of Chiocca](https://robertochiocca.github.io/chiocca/estado-do-chiocca/) page and the [signal policy](docs/en/signal-policy.md).

## The problem

The CVM (Brazil's securities regulator) updates its open-data base when a company restates its financial statements. Downloading Americanas' 2021 balance sheet today returns the corrected figure: the R$544 million profit became a R$6.2 billion loss in the restatement. Testing a detector on restated numbers is getting it right by looking at the answer. Here, every calculation uses only the version that was public at the cut-off date.

## Demo

[https://robertochiocca.github.io/chiocca/](https://robertochiocca.github.io/chiocca/) is a static site, with no API, holding investigations generated beforehand by the product itself: the 32 ground-truth companies included in demo mode, on fixed dates (the cut-off date of each fiscal year of the affected period, the one of the previous fiscal year and 2024-12-31), in PT and EN, with the PDF. Search is only by name, CVM code or CNPJ. It does not show other companies, other dates or fiscal years from 2024 onward, reserved for study 2.

## First-version signals

Beneish M-score (eight indices that compare one year with the previous one), jump in days payable outstanding (the supplier-finance mechanism in the Americanas case), implied interest too high for the reported debt, earnings not backed by cash and, for financial companies only, the share of non-recurring gains. Formulas, DFP accounts and references are in [`catalogo_sinais.yaml`](catalogo_sinais.yaml), the single source of signals. Earnings not backed by cash appear on the alert sheet but do not trigger an alert on their own: they already enter the M-score through TATA ([study 1 pre-registration](docs/pre-registro.md), section 4, in Portuguese).

## Project status

### Software correctness

The automated tests (pytest) run in CI on Python 3.12 and 3.13. In the run of 2026-11-09, the invariant reproduced study 1 from the temporal store: 9,474 of 9,474 company-years equal to the study, column by column ([temporal storage](docs/en/temporal-storage.md)). The worked example checks every formula against hand-calculated values (`data/exemplo_resolvido.json`), and the quality checks test the CVM data itself ([data checks](docs/en/data-checks.md)). This shows that the software computes what the pre-registration prescribes.

### Detection effectiveness

Study 1's result is at the top and in the [summary](docs/summary.md). The [engine card](docs/en/engine-card.md) brings together the figures, the test against chance, the intended use and what is out of scope.

**After the result (descriptive analysis, not pre-registered).** With independent years, chance would produce 8.56 detections on average, and 7 or more with a probability of 90.0%. Since alerts repeat at the same company (73.8% of non-financial company-years in alert were also in alert in the previous year, against an alert rate of 49.9% of evaluated non-financial company-years), this number is a ceiling. With each case's chance measured on companies in the same group, without assuming independent years, chance would produce 7.37 detections, and 7 or more with a probability of 69.3%. Details in [`docs/en/post-study-1-analyses.md`](docs/en/post-study-1-analyses.md).

One does not prove the other: correctness is checked by the tests; effectiveness, only by the study, with a ground truth and a pre-registration.

The product (v2) and the history of the phases are in [`docs/en/history.md`](docs/en/history.md).

## Limitations

The main ones, from study 1's [summary](docs/summary.md) and [results](docs/en/results.md):

- The implied interest rate alone accounts for 59.8% of non-financial company-years in alert (2,001 of 3,345): finance costs (3.06.02) include exchange differences, lease interest and other items that are not interest on borrowings ([summary](docs/summary.md)).
- The M-score had no value in 1,548 of 6,938 company-years; in 1,306, DEPI was missing. The most common reason is a cash flow statement with no depreciation line in section 6.01.01 (1,135 company-years); when depreciation is combined with amortization in the same line, the total is used and DEPI is computed ([results](docs/en/results.md)).
- The M-score cut-off of -1.78 comes from Beneish (1999), estimated with US companies, and was not recalibrated for Brazil ([summary](docs/summary.md)).
- IRB cannot be detected with annual DFPs (amendment 3); catching it would require quarterly data (ITR) ([summary](docs/summary.md)).
- Few cases: 13 detectable out of 42 in the ground truth, none of them financial ([summary](docs/summary.md)).
- The ground truth only includes cases with a CVM conviction or admitted by the company itself in a material fact notice. If there were cases never discovered, they do not appear as possible hits, and the company in alert counts as a false alarm. Known cases may also differ from those nobody discovered. The study does not measure the size of this effect, and it is no justification for the false alarms ([pre-registration](docs/pre-registro.md), amendments, in Portuguese).
- The number of detections did not beat chance in the descriptive test done after the result: 7 detections, against 7.37 expected without assuming independent years (8.56 assuming independent years) ([analysis](docs/en/post-study-1-analyses.md)).
- Old versions recovered from ENET exist only for consolidated statements: from 2010 to 2023, 190 company-years whose point-in-time version had individual statements only were left out (amendment 8) ([temporal storage](docs/en/temporal-storage.md)).
- After the result, the data checks found 57 company-years in which an unfilled balance sheet entered the calculation as zero; 29 alerts depend on it. No ground-truth case was affected. Details in the [later note](docs/en/post-study-1-analyses.md), section 4.

## Principles

Point-in-time; pre-registration signed before the data ([`docs/pre-registro.md`](docs/pre-registro.md)); no hand-typed numbers; no list of flagged companies is released, only aggregate figures and the ground-truth cases, which are already public; a bad result is still a result; PT and EN with the same numbers, tested.

## How to run

```
python -m pip install -r requirements-lock.txt && python -m pip install -e . --no-deps
python -m pytest                      # offline tests
```

To see the demo on your computer, `make demo` (Node.js 22 or later): it serves the interface at `http://127.0.0.1:3000/` with the versioned examples in `docs/exemplos/` (Americanas, fiscal year 2021, on 2022-04-30 and 2024-12-31), without downloading anything from the CVM and with no API.

The study 1 invariant (9,474 of 9,474 company-years equal to the study) runs locally, with the store and the redone result. From the kept copies alone, study 1 also came out equal: 3,884 of 3,884 compared numbers ([check](docs/en/audit/study-1-reproduction.md)). CI does not have the downloaded data, and a code-only clone does not have the data branches: the tests that depend on them are skipped, with the reason written.

The full commands (download, base, signals, API, interface and demo) and the repository structure are in [`docs/en/how-to-reproduce.md`](docs/en/how-to-reproduce.md). There are also `gh-pages` (the site), `dados-brutos` (the kept copies of the data) and `estudo-2-dados` (the CVM files used in study 2); to clone only the code, `git clone --single-branch --branch main <repository address>`.

## How this project was built

Conceived, specified and reviewed by Roberto Chiocca, who owns the question, the methodology and the study decisions. The code was written with AI coding assistants, in phases, with a review stop before each phase. The worked example was computed by a separate script, written before the engine, and the modules reused from other projects have their origin in [`docs/origem-do-codigo.md`](docs/origem-do-codigo.md).

## References

Beneish (1999), *The Detection of Earnings Manipulation*; Beneish, Lee and Nichols (2013); Dechow, Ge, Larson and Sloan (2011); Schilit, Perler and Engelhart (2018), *Financial Shenanigans*; Bao et al. (2020). Full list, with pages, DOI and license: [`docs/en/references.md`](docs/en/references.md).
