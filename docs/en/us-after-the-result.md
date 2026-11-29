# After the US study result

> This document sits beside the [registered result](us-results.md), which does not change: the JSON, the reports and the timestamp stay as they are, and the study is not run again. What comes here is later than the result and is not registered. A flag, not an accusation; aggregate counts only, no list of companies.

## 1. The AAER description (section 8 of the pre-registration)

- **The deviation:** section 8 asks "how many cases v1, v2 and the naive rule flagged in at least one affected fiscal year", over the 25 Bao et al. cases (47 company-years). The frozen code (function `aaers` in `chiocca/eua/estudo.py`, commit `dd9b662e1f2d52355722b6fe102d7e5515782115`) counts the v2 alert and the naive-rule alert only in company-years evaluated by v1, a restriction the text does not have and that was not written in the procedure notes. Finding of the Phase 0 audit, pass 1.
- **The classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can change a registered number). It is a description without a test: it changes neither the RD, the paired comparisons nor the marking of any prediction (prediction 8 stays not confirmed, because the v1 part is not affected).
- **Roberto's decision (2026-11-29):** the literal reading of section 8, with a corrected count and the rule fixed before any look: v1 counts a v1 alert in an affected company-year evaluated by v1 (as registered); v2, a v2 alert in an affected company-year that v2 evaluates; the naive rule, its alert in an affected company-year where the frozen code defines it, without widening its universe.
- **How it was done:** a separate script, outside the registered files (`chiocca/eua/depois_do_resultado.py`, commit `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`), reads the company-year table in `resultados/eua/` (outside Git, SHA-256 `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64`) and links the cases as the `aaers` function does. With the restriction on, it reproduces the registered numbers exactly (the test checks); the corrected count ran once, with the restriction off, at 2026-11-29T15:15:59 (UTC).

| Count | Registered (official) | Correction after the result, not registered |
| --- | ---: | ---: |
| Bao et al. cases with affected years from 2009 to 2014 | 57 | 57 |
| With a computed company-year | 25 | 25 |
| With a non-financial company-year evaluated by v1 | 20 | 20 |
| Flagged by v1 in at least one affected fiscal year | 3 | 3 |
| Flagged by v2 in at least one affected fiscal year | 2 | 2 |
| Flagged by the naive rule in at least one affected fiscal year | 0 | 0 |

The corrected count came out equal to the registered one in every row: the deviation changed no number. The registered number stays the official one; the corrected one sits beside it, never in its place.

## 2. The commits

- Frozen code: `dd9b662e1f2d52355722b6fe102d7e5515782115`; registered result: `9be6a9777f6994826f4aaeb38ae1c55e9d0733e8`; script and reproduction test: `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`; corrected count and this document: the commit that introduces `docs/eua_depois_do_resultado.json`.
