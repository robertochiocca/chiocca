# US confirmation freeze checklist

> **A checklist, not registered: nothing here has been done.** Written by Claude on 2026-12-08, at Roberto's request (2026-12-08, item 4). No SHA-256 registry was generated and no file was stamped. The preregistration draft ([`us-confirmation-preregistration-draft.md`](us-confirmation-preregistration-draft.md)) and the confirmation code (`chiocca/confirmacao_eua/`) are frozen and stamped only with Roberto's approval, by 2027-03-31 (draft, section 8). The points that were proposals were decided by Roberto on 2026-12-08 and are marked in the text. Sections 6 and 7 came from the long version of the draft, without changing any rule, with the short version that Roberto requested on 2027-01-01. The Portuguese version is in [`docs/confirmacao-eua-congelamento.md`](../confirmacao-eua-congelamento.md).

The checklist follows what was already done in the US study (`docs/eua_codigo_congelado.json`, `chiocca/eua/registro.py`, `tests/test_eua_congelado.py` and `docs/carimbos/eua-registro.txt`) and in engine v2. No file of the earlier registries changes.

## 1. The files in the SHA-256 registry

The registry goes in `docs/confirmacao_eua_codigo_congelado.json`, the path the confirmation's reserve already expects (`chiocca.confirmacao_eua.reserva.REGISTRO`), which does not exist yet. The fields follow the US study's registry:

| Field | What it holds |
| --- | --- |
| `pre_registro` | the path of the registered Portuguese text and the hash of the registration commit (section 4, step 1) |
| `congelado_em`, `prazo`, `primeira_leitura` | the freeze date, 2027-03-31, and 2027-05-03, the date of the first analysis (the annual reading of 2025) |
| `python`, `requirements_lock_sha256` | Python 3.13 and the SHA-256 of `requirements-lock.txt` |
| `codigo` | every file of the `chiocca` package that the calculation loads: the confirmation modules and the frozen functions of the US study, v1 and v2 that they import; plus the registry module itself. Of the laboratory, only the nine files that do the calculation and its reserve (draft, section 4.1; Roberto's decision of 2026-12-31). `chiocca/v2/lacre.py` enters without the opening block (`sha256_registrado`), as in the earlier registries. |
| `minimo_de_companhias` | the 5 of `chiocca/laboratorio/saida.py`, the only value the calculation takes from a file of the laboratory that stays out of the registry (draft, section 4.1) |
| `entradas_versionadas` | the versioned files that the calculation reads or that the text's annex A cites: the coverage reference for 2020 to 2024 (`docs/confirmacao_eua_referencia_cobertura.json`), given to each analysis; the study's manifest (`data/eua_manifesto.csv`), which gives the SHA-256 of the quarters up to 2025q4 that the reserve checks before each reading (Roberto's decision of 2026-12-08). Three files that the calculation uses also enter (Roberto's decision of 2026-12-08). The US study's registered result (`docs/eua_resultado.json`) enters because the calculation reads from it the planned company-years of the information fraction. The sequential simulation (`docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json`) enters because the calculation reads from it the interim's expected fraction. The calibration (`docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json`) enters because the scale factors written in the code (1.08 and 1.06) came from it. |
| `registros_anteriores` | the SHA-256 of `docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json` and `docs/eua_codigo_congelado.json`, only for checking; they do not change |

Left out of the registry:

- **the tests**, as in the US study: the freeze test has to pass, but no test is registered;
- **the rehearsal** (`chiocca/confirmacao_eua/ensaio.py`), which is not part of the calculation: the calculation command reads the coverage reference through `calculo.le_referencia`, which moved from the rehearsal to the calculation (Roberto's decision of 2026-12-08), and the command's measured closure does not bring the rehearsal;
- **eight files of the laboratory that the calculation only imports**, such as the queue, the cards and the reserve of Brazil (the list is in section 6; Roberto's decision of 2026-12-31). Apart from them, the measured closure decides: no other file is removed by hand;
- **the deviations register** (`docs/confirmacao-eua/desvios.json`), created empty at the freeze, which grows afterwards;
- **the confirmation's manifest** (`data/confirmacao_eua_manifesto.csv`) and each analysis's DFF, created only by the dated downloads, from 2027-05-03.

## 2. How the registry is generated

- **The module:** `chiocca/confirmacao_eua/registro.py`, like `chiocca/eua/registro.py`, already exists and is tested only in temporary folders (`tests/test_confirmacao_eua_registro.py`). The function `calcular()` returns the registry, `python -m chiocca.confirmacao_eua.registro --commit <hash> --data <YYYY-MM-DD>` only shows it, and `--gravar` writes the JSON. Writing only accepts a registration commit that already holds the registered text (`docs/pre-registro-confirmacao-eua.md`), and never overwrites a registry: today, it is refused. The module was not run to write the real registry (Roberto's decision of 2026-12-08); the freeze test comes in only at the freeze.
- **The import closure:** a fresh process imports the calculation command (`chiocca.confirmacao_eua.comando`) and lists the `chiocca.*` modules loaded, like `chiocca.eua.registro.fecho`. Of the laboratory, only the ten in the list `registro.DO_LABORATORIO` stay. A test with made-up data measures which of them run (`tests/test_confirmacao_eua_inteira.py`).
- **Where and how it runs:** on Python 3.13, in a clean checkout of the commit to be frozen (empty `git status`), with the dependencies from the lock.
- **Before writing:** every file of the closure that is also in an earlier registry must have its SHA-256 there. The lab files in the table of the text's annex A must have the table's SHA-256. If any differs, nothing is written, and I report it.
- **The check in the calculation:** before reading any reserved data, downloading or writing to the confirmation folders, the reserve, the downloads and the report check the whole registry (each SHA-256, the lock, the 5 of `saida.py` and Python 3.13), like `chiocca.eua.estudo.confere_congelamento`, and the stamp (`registro.confere_congelamento`), and not only that they exist. Any difference refuses, without opening any data file.
- **The calculation command:** `python -m chiocca.confirmacao_eua.comando <analysis>` (`chiocca/confirmacao_eua/comando.py`, Roberto's decision of 2026-12-08), one analysis at a time, by the name in the draft's section 8 table (the annual readings from 2025 to 2029, the interim and the final); the rehearsal is refused and has its own command. Before creating the SEC client and before any request, it checks the registry, the stamp and the table date (`reserva.autoriza`), that the analysis's JSON does not exist yet (it is never overwritten), that the deviations register exists and, for the final, that the interim's JSON exists. Only then does it download the day's files, calculate through the reserve (in the interim and the final, with the planned company-years; in the final, with the boundary and the stop kept in the interim's JSON) and write the JSON and the reports in PT and EN. The package barrier makes an exception for it alone (Roberto's decision of 2026-12-08): besides `baixar.py`, only the command names `baixa`, `busca` and `Cliente`, and only through the `baixar` and `sec` modules, without importing any network module or opening any data. It is tested only with synthetic data, a fake client and a fake calculation (`tests/test_confirmacao_eua_comando.py`), and has never run for real.

## 3. The freeze test

`tests/test_confirmacao_eua_congelado.py`, like `tests/test_eua_congelado.py`, enters in the same commit that writes the registry and checks:

1. **the registry:** the recomputed registry equals the stored one, field by field, and the set of code files has not changed. Any change makes the test fail;
2. **the dates:** the freeze is by 2027-03-31 and before 2027-05-03, the first date in `analises.ANALISES`, and the registration commit appears in the registered text;
3. **the scope:** the confirmation modules and the study's frozen functions are in the code; of the laboratory, only the ten files of the draft's annex A (section 6); and no test;
4. **the earlier registries:** the files shared with them have the same SHA-256;
5. **the annex A table:** the SHA-256 values in the registered text's table are those of the registry;
6. **the stamp:** the `.ots` starts with the OpenTimestamps header and holds the SHA-256 of the stamped file, as in the tests of the earlier stamps;
7. **Python:** the calculation's check passes on Python 3.13 and refuses any other Python.

In CI, the test runs on both versions, 3.12 and 3.13; item 7 works as in `tests/test_eua_congelado.py`.

## 4. The registration commits

Each commit goes in its own push, with the whole Python suite before it and CI reported job by job, and none touches the files of the earlier registries. The order, as in the US study (Roberto's decision of 2026-12-08):

1. **The text's registration commit.** The draft becomes the registered text: `docs/pre-registro-confirmacao-eua-rascunho.md` becomes `docs/pre-registro-confirmacao-eua.md`, and `docs/en/us-confirmation-preregistration-draft.md` becomes `docs/en/us-confirmation-preregistration.md`. The draft notice goes away, and a registration section with the date comes in. The same commit changes the tests and texts that cite the old paths (today, the confirmation tests, `tests/test_v2_docs.py` and the lab in PT and EN) and the package docstrings that say "rascunho do pré-registro". This way, the registry of step 2 measures the code after this change.
2. **The freeze commit.** It brings the hash of commit 1, noted in the text without changing any rule, the registry written with `--gravar`, and the freeze test.
3. **The stamp commit:**
   - a single stamp, as in the US study (Roberto's decision of 2026-12-08): `docs/carimbos/confirmacao-eua-registro.txt`, generated by `registro.texto_do_carimbo`, with the hash of commit 1, the SHA-256 of the Portuguese text as it is there (`git show <commit>:<file> | sha256sum`), as in the earlier stamps, and the SHA-256 of the registry as it is in commit 2;
   - `ots stamp` only on that file, which creates `docs/carimbos/confirmacao-eua-registro.txt.ots`. That is the stamp the code checks (`registro.confere_carimbo`), and not an `.ots` next to the registry: the `.ots` must hold the SHA-256 of the stamped file, and the stamped file must hold the registration commit, the registered text and the SHA-256 of the registry as it is;
   - the empty deviations register (`[]`);
   - the stamp tests.
4. **The `ots upgrade`,** after the Bitcoin confirmation, in a commit of its own, as with the earlier stamps. The test keeps passing, because the header and the stored SHA-256 do not change.
5. **The PR:** with a merge commit, made by Roberto, when he asks; the release, only if he asks. The main branch changes only through that PR.

## 5. The order of steps until 2027-03-31

| When | Step |
| --- | --- |
| by 2027-03-15 | The text reviewed by Roberto (draft, section 8). The code pieces requested for this date already exist, with synthetic tests: the registry module, the check in the calculation and the command for the real calculation of each analysis on its date (section 2). |
| before the registration | The rehearsal, mandatory (Roberto's decision of 2026-12-08): it runs once, outside CI, on the commit to be frozen, after the code pieces (section 2), because the code changed after the rehearsal of 2026-12-08 (the mask and the jackknife); and the comparison with the registered result and with US-EXP-005 is done again before the freeze. |
| before the registration | The check of masking by subtraction (Roberto's decision of 2026-12-14): in each output of the confirmation that carries the outcome or the alert, check whether any masked cell ("fewer than 5") can be recovered by subtracting exact totals of the same output (for example, an exact total minus the other exact cells that make it up). Whatever is found is reported to Roberto before the registration. Only the check: nothing changes now. The EUA-19 count (`docs/auditoria/contagem_eua_19.json`) stays as it is, because it counts versions of public documents, with no outcome and no alert. |
| before the registration | The whole suite and CI on both Python versions; the tests of the earlier registries passing (no registered file changed); no dependency outside the lock. |
| before the registration | Roberto's explicit approval of the text and the code, citing the approved commit. |
| by 2027-03-31 | Steps 1 to 3 of section 4, in this order. |
| after the stamp | The `ots upgrade` (step 4) and the PR, when Roberto asks (step 5). |
| after the freeze | No registry file changes, and new lab work goes to new files (draft, section 4). No reserved data is read before 2027-05-03. Without the registry and the stamp, the reserve refuses to read the reserved data on any date. |

## 6. The laboratory files, in detail

The registry freezes only what does the calculation, in place of the rule of 2026-12-08, which froze everything the calculation imports (Roberto's decision of 2026-12-31). Today, the calculation imports 18 files of the laboratory: 10 enter, and 8 stay out.

**The ones that enter.** The first nine do the calculation. The last one enters to protect the reserve.

| File | What it does |
| --- | --- |
| [`eua/us_exp_005.py`](../../chiocca/laboratorio/eua/us_exp_005.py) | separates the companies into ten debt groups, compares within each group and runs C1's logistic regression |
| [`eua/poder_alerta.py`](../../chiocca/laboratorio/eua/poder_alerta.py) | redoes the ten groups in each draw and calculates the error of the comparison |
| [`eua/poder_sequencial.py`](../../chiocca/laboratorio/eua/poder_sequencial.py) | calculates the boundaries of the interim and of the final |
| [`eua/poder_r2a.py`](../../chiocca/laboratorio/eua/poder_r2a.py) | gives the R2a alert, puts C1's calculation together and makes the Holm correction |
| [`eua/us_exp_006_v2.py`](../../chiocca/laboratorio/eua/us_exp_006_v2.py) | calculates R2a, Z'' and the sector of each company |
| [`eua/us_exp_006.py`](../../chiocca/laboratorio/eua/us_exp_006.py) | looks up the accounts that Z'' uses |
| [`eua/us_exp_008.py`](../../chiocca/laboratorio/eua/us_exp_008.py) | calculates C1 and variant (d) of the M-score |
| [`eua/eua_03.py`](../../chiocca/laboratorio/eua/eua_03.py) | reads, in the SEC files, the accounts of Z'' and of variant (d) |
| [`procedencia.py`](../../chiocca/laboratorio/procedencia.py) | checks the SHA-256 of each SEC file before it is read |
| [`reserva.py`](../../chiocca/laboratorio/reserva.py) | does not do the calculation: it is the only file of the laboratory that opens the US data, and it refuses the reserved ones |

**The ones that stay out.** The calculation only imports them: none of them runs in it.

| File | What it does |
| --- | --- |
| [`registro.py`](../../chiocca/laboratorio/registro.py) | the queue and the cards of the US |
| [`ficha_br.py`](../../chiocca/laboratorio/ficha_br.py) | the cards of Brazil |
| [`reserva_br.py`](../../chiocca/laboratorio/reserva_br.py) | the reserve of Brazil |
| [`saida.py`](../../chiocca/laboratorio/saida.py) | writes the results of the laboratory, with the mask |
| [`eua/poder.py`](../../chiocca/laboratorio/eua/poder.py) | the first simulation of the chances |
| [`eua/eua_03_textos.py`](../../chiocca/laboratorio/eua/eua_03_textos.py) | the texts of the EUA-03 report |
| [`eua/__init__.py`](../../chiocca/laboratorio/eua/__init__.py) | the list of the US experiments and the command that runs them |
| [`__init__.py`](../../chiocca/laboratorio/__init__.py) | the description of the package |

- **The stored value:** the calculation takes a single value from a file that stays out, the 5 of `saida.py`. In R2a, the sectors with fewer than 5 companies go together into "others". The registry stores that 5, and the program refuses to run if it changes.
- **The test:** `tests/test_confirmacao_eua_inteira.py` runs the command of the 2025 reading, of the interim and of the final with made-up companies. It fails if another file of the laboratory enters the calculation, or if one of the nine leaves it.
- **How the US reserve stays protected:** with its file in the registry. Without it, the reserve would be less protected: whoever changed `reserva.py` could open the fiscal years from 2025 on in an experiment, and only the tests would show it, and they can change in the same commit. In the registry, any change to it makes the confirmation refuse to run. The lock of the confirmation itself (`chiocca/confirmacao_eua/reserva.py`) enters the registry too: it opens those data only after the registration, the stamp and the date of the analysis (draft, section 8).
- **What this costs:** if a new US experiment needs another kind of reading, it goes into a new file, and the barrier test changes with it. The queue, the cards, the reserve of Brazil and the writing of the results stay free.

**The three cited by the current commit** (draft, annex A; Roberto's decision of 2026-12-08). For each file, the diff since the result commit, definition by definition at the top level of the file, by the syntax tree: everything that changed only produces the short report or the later note, and nothing the confirmation calls changed, nor what those definitions use inside the file. The test `tests/test_confirmacao_eua_equivalencia.py` rebuilds this table from Git and checks that the functions called by the confirmation give the same output at both commits, on synthetic data.

| File | Result commit | Current commit | Lines | What changed (report text only) | What the confirmation calls (the same at both commits) |
| --- | --- | --- | --- | --- | --- |
| `us_exp_005.py` | `e664e85` | `771813d` | +175 −1 | the module docstring, `__doc__` (the use of the option for the later note); `gera_documentos`, which now writes the short report; the `__main__` block, with the later note; and, new, `RELATORIOS`, `_lista`, `premissas_da_leitura`, `relatorio`, `NOTA_HISTORICO`, `COMANDO_DA_NOTA`, `nota_do_historico` and `le_nota` | `decis` and `dr_nos_decis` |
| `us_exp_006_v2.py` | `c8e40fe` | `3b52f57` | +121 −2 | one line of the text of `documento` (the name of the unit in the note on "other"); `gera_documentos`, which now writes the short report; and, new, `RELATORIOS`, `DR_REGISTRADA_DO_V1`, `ORDEM_DA_PARTE_A`, `premissas_da_leitura` and `relatorio` | `r2a`, `z2`, `RETIDOS`, `EBIT` and `IMPOSTO` |
| `us_exp_008.py` | `7ae0257` | `0dd7115` | +123 −1 | `gera_documentos`, which now writes the short report; and, new, `RELATORIOS`, `_cel`, `premissas_da_leitura` and `relatorio` | `calcula_variantes`, `CANDIDATAS` and `TAGS` |

## 7. The rehearsal, in detail

- **In CI:** synthetic data only, with a hand-built case for each rule (the window, the episode, the fraction, the boundaries, the correction, Holm, the reserve's refusal), like the hand-calculated example of the registered study.
- **The rehearsal, outside CI:** the whole pipeline with fiscal years 2018 to 2022 in place of 2025 to 2029, shifting everything by 7 years: the interim with 2018 to 2020 "after 2022-04-30", with only the quarters up to 2021q2 and the 8-Ks up to 2022-04-30; the final with 2018 to 2022 "after 2024-04-30", with the quarters up to 2023q2 and the 8-Ks up to 2024-04-30; the planned company-years by the 2013 to 2017 mean times 5. The 2018 to 2022 data have already been seen in the lab and in the registered result: the rehearsal's numbers are not evidence and only check the code. The rehearsal's company-year counts and RDs by fiscal year must match those of the registered result and of US-EXP-005 in the same fiscal years; any difference is explained before the freeze. By design, each fiscal year's company-years and those without a public version count only the filings within the analysis's quarters and are not comparable with a later reading, which opens more quarters (Roberto's decision of 2026-12-08; in the rehearsal, the differences against the registered result, which opened all quarters up to 2025q4, were explained this way, and the assessed sample did not change).
- **No reserved data is read before the registration and the stamp:** the rehearsal uses only the files already downloaded (the 68 quarters up to 2025q4, with the SHA-256 checked against the study's manifest, the `submissions.zip` of the single calculation and the study's DFF), through the confirmation reserve (`chiocca.confirmacao_eua.reserva`), which refuses the rehearsal any fiscal year from 2025 on, any 8-K after 2026-04-30 and any quarter after 2025q4, like the lab reserve.
- **The rehearsal's outputs (Roberto's decision of 2026-12-08):** aggregates only. Each analysis's full outputs stay outside Git; in Git, only the comparison summary and a short report, in PT and EN, labeled "code rehearsal, not a result" (`python -m chiocca.confirmacao_eua.ensaio`). The coverage reference of the draft's section 5 (the 2020 to 2024 mean) is computed before the rehearsal, with real data and fiscal years only up to 2024, and is versioned. Each analysis's calculation reads this reference through `calculo.le_referencia`, which moved from the rehearsal to the calculation (Roberto's decision of 2026-12-08); the rehearsal on the commit to be frozen covers the change.
- **What changed in the code after the rehearsal of 2026-12-08:** the rehearsal on the commit to be frozen also covers the descriptions added later: the count of the partial amendment, the ROA and sales-growth deciles, the secondary questions within them and each part of v1 (draft, section 1.3).
- **The jackknife by fiscal year:** the rehearsal does not include it. The stored outputs do not have the counts by fiscal year and decile, and it is not run again for this.
