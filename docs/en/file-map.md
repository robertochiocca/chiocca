# File map

> **Approved by Roberto on 2026-12-15.** Roberto's request of 2026-12-15 ("the organization of the files"): each file in a folder by function, and nothing a number depends on living only in the environment. No existing file moves; the new structure applies to what is written from now on; `estudo-2-dados` and the manifests in `data/` do not change. In the approval, Roberto also approved change (f) and asked for the index by function (section 6). This document is generated from `docs/mapa_dos_arquivos.json` and the manifests (`python -m chiocca.mapa_dos_arquivos --documentos`), with a test.

## 1. The functions, where they live and what protects them

"Environment" is the session's machine: it disappears when the session ends. "Public" is the `robertochiocca/chiocca` repository; "private" is `chiocca-dados-privados`.

| Function | Where it lives | Who writes it | What protects it | Who can read it |
| --- | --- | --- | --- | --- |
| Code and tests | `chiocca/`, `tests/`, `web/`, `scripts/` and `.github/` in the public repository; the working branch reaches `main` through a PR with a merge commit, made by Roberto | the agent, under Roberto's direction; the merge, only Roberto | Git without force push, one push per commit, the whole suite before each push, CI job by job; the frozen code in the SHA-256 records (`docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json`, `docs/eua_codigo_congelado.json`, `docs/leitor_congelado.json`, `docs/leitor_congelado_f1_2.json`), with tests | anyone |
| Raw CVM downloads, open data (DFP, FCA, FRE, IPE, register) | the orphan branch `dados-brutos` of the public repository: the copies from before change (b) in `brutos/<data>/`; since then, in `cvm/dados-abertos/<conjunto>/<data>/`, each set folder with its own `manifesto.csv`; the root `manifesto.csv` (URL, date and time, bytes, SHA-256) is the index of everything; the working copy in `data/brutos/cvm/`, in the environment | `python -m chiocca.dados baixar --dados-brutos <cópia de trabalho>` (change b), which keeps in `dados-brutos` before use and only then copies to `data/brutos/cvm/`, checking the SHA-256; the branch working copy is pushed separately; since 2026-12-21, the BR-03 manual job downloads no open data: it copies the copies kept in `dados-brutos` (the one with the bytes of 2026-11-07 or the one of 2026-11-23, by the rule of the study 1 reproduction check), with the SHA-256 checked, and the `dados-do-dia` mode only says which files of the day changed, without writing them | the branch is append-only, without force push; the SHA-256 in the manifest; the inventory on `main` (`docs/auditoria/inventario_dados_brutos.json`), with a test against the branch tip | anyone; the sealed fiscal years (2024 onwards) are kept without opening |
| CVM, ENET (consolidated tables) | `dados-brutos`, in `brutos/<data>/enet/` (the copies from before change a) and in `cvm/enet/tabelas/<data>/` (the table and, since change c, the page scale); the ENET manifest on `main` (`data/enet_manifesto.csv`); the working copy in `data/cache/enet/` | `python -m chiocca.enet_guardado` and `python -m chiocca.v2.buscar_enet` (which goes through it since change c), which keep on the same day and only then copy to the cache; the BR-03 manual job downloads no ENET table: it copies the kept ones, read with read permission only, and fails if any is missing | as above, and the BR-18 lock | anyone |
| CVM, IPE and ENET documents (PDF) | private: the ones from before change e in `cvm/<data>/`; since then, in `cvm/ipe-documentos/<data do download>/` and `cvm/enet-documentos/<data do download>/`, with the folder manifest; each with a row in the `dados-brutos` manifest that says where it is | `chiocca.enet_guardado` (the ENET notes) and `chiocca.recuperacao` (what matches, with `--dados-brutos` and `--privados`), directly in the new folders since change e; the BR-03 manual job downloads the reader documents on the runner, without keeping them (they cannot go to the public repository, and the job does not read the private one), and checks each one against the SHA-256 of the demonstration published on gh-pages; if one does not match, the job stops | SHA-256 in the manifest row; the private repository without force push | Roberto and whoever he authorizes |
| CVM, legislation (resolutions) | the text (`.docx`) in `dados-brutos`, in `brutos/<data>/`; the PDFs in the private repository, in `cvm/<data>/`; each with a row in the `dados-brutos` manifest | the copy was made separately, on the day of the download (2026-12-14) | SHA-256 in the manifest; the branch and the private repository without force push | anyone (the text); Roberto and whoever he authorizes (the PDFs) |
| Banco Central (CDI, SGS series 4389) | `data/cdi_sgs4389.csv` in the public repository (registered in the frozen code) and the copy in `dados-brutos` (`brutos/2026-11-07/`) | `python -m chiocca.dados` (CDI) | the SHA-256 records of the frozen code | anyone |
| SEC (FSDS and `submissions.zip`) | private, through Git LFS: the 2026-11-29 ones in `eua/2026-11-29/`; since change d, in `sec/<conjunto>/<data do download>/`, with the folder manifest; one row per file in the `dados-brutos` manifest; the US front's manifest in the public repository (`data/eua_manifesto.csv`); the working copy in `data/eua/` | the frozen US-front commands write to `data/eua/`; on the same day, `python -m chiocca.guarda_privado sec` copies to the private repository, checking the SHA-256 against the US manifest (change d) | SHA-256 in the manifests; the timestamp of the US result | Roberto and whoever he authorizes; the US front stays out of the README, the site and the API |
| Kept third-party tools (Python packages) | private, in `eua/2026-11-23/era_py/`, through Git LFS; a row in the `dados-brutos` manifest | the copy to the private repository was made separately | SHA-256 in the `dados-brutos` manifest and in the US manifest (`data/eua_manifesto.csv`) | Roberto and whoever he authorizes |
| Study 2 inputs | the `estudo-2-dados` branch of the public repository (`brutos/`, `enet/`, `contingencia/` and `estudo_2_manifesto.csv`) | nobody: it does not change | the study 2 manifest cited by the sealed lists and the timestamps | anyone; the sealed fiscal years kept without opening |
| Generated results, aggregate | versioned JSONs in the public repository (`docs/resultados_numeros.json`, `docs/invariante_numeros.json`, `docs/conferencias_numeros.json`, `docs/auditoria/*.json`, `docs/laboratorio/**/resultados/*.json` and the others), with the documents generated from them; the generated files with no per-company value that do not come out the same when rebuilt, in `dados-brutos`, in `gerados/<conjunto>/<date it was generated>/` (regenerable rule of 2026-12-21) | the commands of each study, check and experiment | Git; the documents' numbers come from the JSON, with a test | anyone |
| Generated results, per company | private: `estudo-1/2026-12-15/sinais_empresa_ano.csv` (the regenerated study 1 result) and `eua/2026-11-29/empresa_anos.csv.gz` (the US one); since change d, in `resultados/<estudo, conferência ou experimento>/<data da execução>/`, with the folder manifest (the 8 company-year tables of the US lab run up to 2026-12-14 in `resultados/laboratorio/<experimento>/<data da execução>/`, since change f); the SHA-256 in the inventory; the commands first write to `resultados/`, in the environment; the generated files with per-company values that do not come out the same when rebuilt (the Brazil base, the accounts table of the store), in `resultados/<conjunto>/<date it was generated>/` (regenerable rule of 2026-12-21) | the frozen commands write to `resultados/`; on the same day, `python -m chiocca.guarda_privado resultado` copies to the private repository, checks the SHA-256 and puts it in the inventory (change d); the US lab tables, `python -m chiocca.guarda_privado laboratorio`, only if the file was written inside the run registered in the experiment's JSON (change f) | SHA-256 in the inventory and in the document that uses it | Roberto and whoever he authorizes; never in the public repository (it has alerts by company) |
| Frozen records | in the public repository: the pre-registrations and the registered amendments, the freeze records (`docs/*_congelado.json`), the timestamps (`docs/carimbos/`), the branches `estudo-1-final` and `congelamento-v2` to `congelamento-v8`, and the files the records list | nobody: they do not change | SHA-256 in the records, OpenTimestamps, tests that flag any change | anyone |
| Product, audit and laboratory documents (PT and EN) | `docs/` and `docs/en/`; the audit in `docs/auditoria/` and `docs/en/audit/`; the laboratory in `docs/laboratorio/`, `docs/en/lab/` and `docs/laboratorio-*.md` | the agent, under Roberto's direction, PT and EN in the same commit | PT and EN parity tests and number tests | anyone |
| Sealed lists | with Roberto; in the public repository, only the SHA-256 (`docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`) and the timestamps | Roberto | the SHA-256 timestamped on Bitcoin | only Roberto |
| PDFs | only in the private repository; the exceptions are the generated examples (`docs/exemplos/`) and `gh-pages` | whoever downloads or generates them | SHA-256 in the manifest | Roberto and whoever he authorizes |
| Working copies (environment) | `data/brutos/`, `data/cache/`, `data/base/`, `data/armazem*/`, `data/eua/`, `data/monitor/` and `resultados/` | the commands | nothing: they disappear with the environment | only the session |

The working copies keep existing: the frozen code reads from them (the study 2 pre-registration and the sealed lists cite `data/brutos`, `data/cache` and `data/base`), and nothing in it can change. The proposed rule is that no working copy is the only place of a file: each one must have the same SHA-256 as a file kept in a function folder, or be regenerable only from kept files. Since 2026-12-21 (Roberto's decision), regenerable means already rebuilt at least once with the same SHA-256, with the check recorded in the inventory (section 8).

## 2. The structure, by source and set

In place of `brutos/<data>/`, for downloads from now on; what already exists stays where it is (section 3) and is found by function in the index (section 6). Each set folder has its own `manifesto.csv` (name, URL, date and time of the download, bytes and SHA-256), and the root `manifesto.csv` stays as the index of everything, append-only.

**`dados-brutos`**

```
cvm/dados-abertos/dfp/<download date>/
cvm/dados-abertos/fca/<download date>/
cvm/dados-abertos/fre/<download date>/
cvm/dados-abertos/ipe/<download date>/           (the indexes; the PDF documents go to the private repository)
cvm/dados-abertos/cadastro/<download date>/
cvm/dados-abertos/metadados/<download date>/
cvm/enet/tabelas/<download date>/                (the consolidated tables)
cvm/enet/textos/<download date>/                 (the text of the auditors' reports)
cvm/legislacao/<download date>/
bcb/sgs-4389/<download date>/
gerados/<conjunto>/<date it was generated>/      (generated files with no per-company value that do not come out the same when rebuilt, since 2026-12-21)
```

**`chiocca-dados-privados`**

```
cvm/ipe-documentos/<download date>/              (PDF)
cvm/enet-documentos/<download date>/             (PDF)
cvm/legislacao/<download date>/                  (PDF)
sec/fsds/<download date>/                        (Git LFS)
sec/submissions/<download date>/                 (Git LFS)
resultados/<study, check or experiment>/<run date>/ (per company)
resultados/<conjunto>/<date it was generated>/   (per-company generated files that do not come out the same when rebuilt, since 2026-12-21)
ferramentas/<download date>/                     (third-party packages kept, like era_py)
```

## 3. What stays and why, and what is kept as a copy

**No existing file moves.** The new structure applies to what is written after the approval of 2026-12-15. What exists stays where it is:

- `dados-brutos`, `brutos/<data>/`: the branch is append-only (decision of 2026-12-14: never replaced or deleted), and the paths are cited by records that do not change. Amendment 1 of BR-EXP-001 cites `brutos/2026-11-23/`. The amendment of the study 1 reproduction check cites each ENET version by path, in `brutos/2026-11-23/enet/`, `brutos/2026-11-24/enet/` and `brutos/2026-12-15/enet/`. `data/enet_manifesto.csv` and the branch's `manifesto.csv`, both append-only, also hold the paths. Moving would delete cited paths.
- Private, `eua/2026-11-29/`: the US result cites `submissions.zip` and `empresa_anos.csv.gz` by path (`chiocca/eua/depois_do_resultado.py`, `docs/eua-depois-do-resultado.md` and the EN), and the US result does not move.
- Private, `estudo-1/2026-12-15/`: cited by the reproduction check (`docs/auditoria/reproducao_estudo_1.json` and the PT and EN documents) and by the inventory.
- Private, `cvm/2026-12-14/`, `cvm/2026-12-15/` and `eua/2026-11-23/`: cited by the rows of the `dados-brutos` manifest, which is append-only (and `cvm/2026-12-15/` also by `tests/test_enet_guardado.py`).
- `estudo-2-dados`: nothing changes.
- In the public repository, `data/`: the manifests and the versioned data stay. `data/manifesto_brutos.csv` (the 2026-11-07 copies) is cited by the study 2 pre-registration and the BR-EXP-001 card; `data/estudo_2_manifesto.csv`, by the sealed lists and the timestamps; `data/cdi_sgs4389.csv`, `data/eua_dff.csv`, the examples and `data/leitor/`, by the frozen code records; `data/gabarito_*.csv` and `data/casos_em_observacao.csv`, by the pre-registrations.

**What is kept (a copy, not a move)**, because it exists only in the environment and a number depends on it:

- the company-year results of the US experiments (`resultados/laboratorio/*_empresa_anos.csv`), per company, to `resultados/laboratorio/<experiment>/<data>/` in the private repository, with the SHA-256 in the inventory. The registered numbers of those experiments are in the aggregate JSONs; these files are the detail they came from. Approved by Roberto on 2026-12-15; done on 2026-12-20 (change f).
- the BR-EXP-001 diagnostic script of 2026-12-15, which became versioned code (`chiocca/laboratorio/brasil/br_exp_001_diagnostico.py`), and the logs of the two stopped runs and the diagnostic output, which only have counts, in `docs/laboratorio/brasil/resultados/`. Done, by Roberto's decision of 2026-12-15.
- the Brazil base of 2026-12-15 (the 15 files of `data/base/` read by BR-EXP-001, with the SHA-256 cited by its result checked first, 15 of 15) and the accounts table of the change 5 store of 2026-12-09, per company, to `resultados/base/2026-12-15/` and `resultados/armazem-mudanca5/2026-12-09/` in the private repository; the store manifest, with no per-company value, to `gerados/armazem-mudanca5/2026-12-09/` in `dados-brutos`. Done on 2026-12-21 by `python -m chiocca.guarda_privado excecao`, with the date each file was generated (the folder) and the date it was kept (the folder manifest). It is a one-off exception to the same-day rule, approved by Roberto on 2026-12-21: the cited SHA-256 guarantees that the bytes are the same. The command only accepts a file declared in the inventory as generated and only in the environment, and a base file only with the SHA-256 cited by BR-EXP-001; if any does not match, nothing is kept.

The rest of the environment is a working copy of files already kept (`data/brutos/`, `data/cache/enet/`, `data/eua/`, `resultados/sinais_empresa_ano.csv` and `resultados/eua/empresa_anos.csv.gz`, equal by SHA-256 to the kept ones) or is regenerable from them, with the 2026-12-21 check recorded (the 8 tables of `data/armazem_mudanca5/` that came out the same when rebuilt). The 15 files of `data/base/`, the accounts table and the store manifest, which did not come out the same when rebuilt (or, for `empresa_ano.csv`, were kept with the base), are kept under the 2026-12-21 exception. The end-of-session check (change g) checks this file by file.

## 4. The approved changes, and what to update with them

| Change | Links, tests and manifests to update in the same commit | Status |
| --- | --- | --- |
| (a) The kept ENET download writes to `cvm/enet/tabelas/<data>/`, and the text of the reports to `cvm/enet/textos/<data>/` | `chiocca/enet_guardado.py` (the path and `tabelas_guardadas`, which today looks for `/enet/`), `tests/test_enet_guardado.py`, the `dados-brutos` `README.md` (PT and EN), `docs/como-reproduzir.md` and `docs/en/how-to-reproduce.md`, the inventory (`chiocca/inventario_dados_brutos.py`, the JSON and the PT and EN documents) and `tests/test_inventario_dados_brutos.py` | done, in `chiocca/enet_guardado.py`, with a test; the index has the rules for the new folders |
| (b) The CVM open-data download writes directly to `cvm/dados-abertos/<conjunto>/<data>/` of a working copy of `dados-brutos`, with the folder manifest, and only then copies to `data/brutos/cvm/`, checking the SHA-256; it stops rewriting `data/manifesto_brutos.csv`, which stays as the 2026-11-07 record | `chiocca/dados.py` (not in any frozen record), its tests, `docs/como-reproduzir.md` and the EN, the inventory and its test. The frozen reader keeps reading `data/brutos/cvm/` | done, in `chiocca/dados.py`, with a test; the index has the rules for the new folders |
| (c) `python -m chiocca.v2.buscar_enet` and the BR-03 manual job download through `chiocca.enet_guardado` (the open point of BR-18) | `chiocca/v2/buscar_enet.py` (not in any frozen record; `chiocca/enet.py`, frozen, does not change), the BR-03 workflow (`.github/workflows/reproducao-manual.yml`), their tests, BR-18 in the findings register (PT and EN) | done, with a test: `python -m chiocca.v2.buscar_enet` goes through `chiocca.enet_guardado`, which keeps the table and the page scale before use. The BR-03 manual job only has read permission and uses no secret, so it downloads no ENET table: it reads the kept copies from `dados-brutos`, checks the SHA-256 and fails counting the missing ones, which are kept outside the job before running again. Since 2026-12-21 (Roberto's decision), the job does not download the CVM open data either: it copies the kept copies. The reader step downloads the documents on the runner, without keeping them, and checks each one against the SHA-256 of the public list, the one of the demonstration published on gh-pages; the inventory does not have that list: open point for Roberto, in BR-18 |
| (d) The SEC downloads and the per-company result of a frozen command (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py` and `chiocca/sinais_amostra.py` cannot change) are kept by a new command, which runs on the same day, copies to the private function folder and checks the SHA-256 | a new module, with a test; the private `README.md`; the inventory and its test | done, in `chiocca/guarda_privado.py`, with a test: `sec` for the SEC downloads, only on the download day and only to a destination that the private repository's `.gitattributes` sends to Git LFS; `resultado` for the per-company result, only on the run day, which also puts the SHA-256 in the inventory; the index has the rules for the new folders |
| (e) The PDF documents and the per-company results go to the new folders of the private repository | `chiocca/enet_guardado.py` (`guarda_documento`), `chiocca/recuperacao.py`, their tests, the private `README.md`, the inventory | done, with a test: the ENET notes PDF goes to `cvm/enet-documentos/<data>/`, and what the recovery finds equal goes to `cvm/ipe-documentos/<data>/`, `cvm/enet-documentos/<data>/` or, the text, `cvm/enet/textos/<data>/`, on the same day, each folder with its own manifest; the per-company results go to `resultados/` through the change d command; the index has the rules for the new folders; no file changed place |
| (f) The company-year results of the US experiments kept in the private repository, approved by Roberto on 2026-12-15 | the inventory (JSON, PT and EN documents), the private `README.md` | done, with a test: `python -m chiocca.guarda_privado laboratorio` kept the 8 tables (EUA-03 v1, US-EXP-005 v1, US-EXP-006 v1 and v2, US-EXP-007 v1, US-EXP-008 v1, US-EXP-009 v1, US-EXP-010 v1) in `resultados/laboratorio/<experimento>/<data da execução>/`, with the folder manifest and the SHA-256 in the inventory; it is the only guard of a file from another day, and only if the file was written inside the run registered in the experiment's JSON (from the start to 60 seconds after the end); the 3 that were in the inventory as only in the environment became kept |
| (g) The end-of-session check: a command that lists the data and result files that exist only in the environment (`data/`, `resultados/` and the caches) and that a number, a card or a document depends on, comparing the SHA-256 of each one with the manifests of the function folders; it runs before each report, and the report states the result ("Nada só no ambiente", nothing only in the environment, is the expected answer) | a new module, with a synthetic test; `docs/como-reproduzir.md` and the EN | done (section 8), in the map module (`chiocca/mapa_dos_arquivos.py`), with a synthetic test |
| (h) A test that fails if a command writes data or results outside the map's folders | the map's JSON (the document becomes generated from it), the new test, and this document and the PT | done (section 7) |

The order decided by Roberto on 2026-12-15: first (g) and (h); right after, (b), because the download command cannot rewrite `data/manifesto_brutos.csv`, the record of 2026-11-07; then (a), (c), (d), (e) and (f), one per commit, each with the manifests and the inventory in the same commit. From (g) on, the end-of-session check runs before each report to Roberto, and the report states the result.

## 5. Problems the map shows

- The command that downloads the CVM open data (`python -m chiocca.dados baixar`) used to rewrite `data/manifesto_brutos.csv`, the record of the 2026-11-07 copies cited by the study 2 pre-registration and the BR-EXP-001 card (nothing was pushed that way). Change (b) fixed this: the command keeps the files in `dados-brutos` before use and no longer writes to that file, and a test fails if any module writes to it.
- The frozen commands write where the pre-registration says, in the environment; that is why the keeping is done by a separate command, and the end-of-session check is what ensures it happened.
- The temporal store (`data/armazem/`) is not in this environment. It was built in Phase C1 with the 2026-11-07 copies, part of which were lost (BR-18); today it can only be rebuilt with the kept copies, part of which have other bytes, and the invariant was not redone on a rebuilt store. This is recorded here and changes no number.

## 6. Index by function

Generated from the manifests, without moving anything: the `dados-brutos` `manifesto.csv` (including the rows that point to `chiocca-dados-privados`), the two `estudo-2-dados` manifests and, for the results kept in the private repository, the raw-data inventory (`docs/auditoria/inventario_dados_brutos.json`). Each kept file, including the old ones in `brutos/<data>/`, appears once, under its function and its set, with the folder where it is; the names are in order. There are 601 files. A new file in a manifest without a rule in the map stops the generation and the test.

### Raw CVM downloads, open data (DFP, FCA, FRE, IPE, register) (73 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| DFP | `dados-brutos` | `brutos/2026-11-23/` | 17 files: `dfp_cia_aberta_2010.zip`, `dfp_cia_aberta_2011.zip`, `dfp_cia_aberta_2012.zip`, `dfp_cia_aberta_2013.zip`, `dfp_cia_aberta_2014.zip`, `dfp_cia_aberta_2015.zip`, `dfp_cia_aberta_2016.zip`, `dfp_cia_aberta_2017.zip`, `dfp_cia_aberta_2018.zip`, `dfp_cia_aberta_2019.zip`, `dfp_cia_aberta_2020.zip`, `dfp_cia_aberta_2021.zip`, `dfp_cia_aberta_2022.zip`, `dfp_cia_aberta_2023.zip`, `dfp_cia_aberta_2024.zip`, `dfp_cia_aberta_2025.zip`, `dfp_cia_aberta_2026.zip` |
| DFP | `dados-brutos` | `brutos/2026-12-08/` | 2 files: `dfp_cia_aberta_2022.zip`, `dfp_cia_aberta_2023.zip` |
| FCA | `dados-brutos` | `brutos/2026-11-23/` | 18 files: `fca_cia_aberta.zip`, `fca_cia_aberta_2010.zip`, `fca_cia_aberta_2011.zip`, `fca_cia_aberta_2012.zip`, `fca_cia_aberta_2013.zip`, `fca_cia_aberta_2014.zip`, `fca_cia_aberta_2015.zip`, `fca_cia_aberta_2016.zip`, `fca_cia_aberta_2017.zip`, `fca_cia_aberta_2018.zip`, `fca_cia_aberta_2019.zip`, `fca_cia_aberta_2020.zip`, `fca_cia_aberta_2021.zip`, `fca_cia_aberta_2022.zip`, `fca_cia_aberta_2023.zip`, `fca_cia_aberta_2024.zip`, `fca_cia_aberta_2025.zip`, `fca_cia_aberta_2026.zip` |
| FCA | `dados-brutos` | `brutos/2026-12-08/` | 2 files: `fca_cia_aberta_2022.zip`, `fca_cia_aberta_2023.zip` |
| FRE | `dados-brutos` | `brutos/2026-11-23/` | 15 files: `fre_cia_aberta_2010.zip`, `fre_cia_aberta_2011.zip`, `fre_cia_aberta_2012.zip`, `fre_cia_aberta_2013.zip`, `fre_cia_aberta_2014.zip`, `fre_cia_aberta_2015.zip`, `fre_cia_aberta_2016.zip`, `fre_cia_aberta_2017.zip`, `fre_cia_aberta_2018.zip`, `fre_cia_aberta_2019.zip`, `fre_cia_aberta_2020.zip`, `fre_cia_aberta_2021.zip`, `fre_cia_aberta_2022.zip`, `fre_cia_aberta_2023.zip`, `fre_cia_aberta_2024.zip` |
| IPE (the indexes) | `dados-brutos` | `brutos/2026-11-23/` | 15 files: `ipe_cia_aberta_2010.zip`, `ipe_cia_aberta_2011.zip`, `ipe_cia_aberta_2012.zip`, `ipe_cia_aberta_2013.zip`, `ipe_cia_aberta_2014.zip`, `ipe_cia_aberta_2015.zip`, `ipe_cia_aberta_2016.zip`, `ipe_cia_aberta_2017.zip`, `ipe_cia_aberta_2018.zip`, `ipe_cia_aberta_2019.zip`, `ipe_cia_aberta_2020.zip`, `ipe_cia_aberta_2021.zip`, `ipe_cia_aberta_2022.zip`, `ipe_cia_aberta_2023.zip`, `ipe_cia_aberta_2024.zip` |
| register | `dados-brutos` | `brutos/2026-11-23/` | 1 file: `cad_cia_aberta.csv` |
| register | `dados-brutos` | `brutos/2026-12-08/` | 1 file: `cad_cia_aberta.csv` |
| metadata | `dados-brutos` | `brutos/2026-11-23/` | 2 files: `meta_cad_cia_aberta.txt`, `meta_dfp_cia_aberta_txt.zip` |

### CVM, ENET (consolidated tables) (365 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| consolidated tables (and the page scale, since change c) | `dados-brutos` | `brutos/2026-11-23/enet/` | 117 files: `120585_con.csv`, `123489_con.csv`, `123589_con.csv`, `123946_con.csv`, `123973_con.csv`, `123987_con.csv`, `124049_con.csv`, `124061_con.csv`, `124126_con.csv`, `124174_con.csv`, `124200_con.csv`, `124202_con.csv`, `124244_con.csv`, `124254_con.csv`, `124316_con.csv`, `124435_con.csv`, `124525_con.csv`, `124526_con.csv`, `124601_con.csv`, `124666_con.csv`, `124670_con.csv`, `124706_con.csv`, `124711_con.csv`, `124729_con.csv`, `124791_con.csv`, `124794_con.csv`, `124796_con.csv`, `124948_con.csv`, `125310_con.csv`, `133844_con.csv`, `134393_con.csv`, `134515_con.csv`, `134729_con.csv`, `134849_con.csv`, `134914_con.csv`, `135293_con.csv`, `135348_con.csv`, `135397_con.csv`, `135537_con.csv`, `135764_con.csv`, `135807_con.csv`, `14118_con.csv`, `14369_con.csv`, `14391_con.csv`, `14471_con.csv`, `14613_con.csv`, `14641_con.csv`, `14650_con.csv`, `14826_con.csv`, `14953_con.csv`, `14976_con.csv`, `15004_con.csv`, `15034_con.csv`, `15057_con.csv`, `15104_con.csv`, `15220_con.csv`, `15380_con.csv`, `15399_con.csv`, `15485_con.csv`, `15693_con.csv`, `15697_con.csv`, `15846_con.csv`, `15864_con.csv`, `15868_con.csv`, `15897_con.csv`, `16024_con.csv`, `16055_con.csv`, `24348_con.csv`, `24654_con.csv`, `24966_con.csv`, `25038_con.csv`, `25206_con.csv`, `25237_con.csv`, `25263_con.csv`, `25562_con.csv`, `26082_con.csv`, `26274_con.csv`, `4728_con.csv`, `4749_con.csv`, `4803_con.csv`, `4936_con.csv`, `4962_con.csv`, `5077_con.csv`, `5111_con.csv`, `5205_con.csv`, `5230_con.csv`, `5293_con.csv`, `5309_con.csv`, `5311_con.csv`, `5369_con.csv`, `5444_con.csv`, `5479_con.csv`, `5480_con.csv`, `5491_con.csv`, `5494_con.csv`, `5525_con.csv`, `5564_con.csv`, `5602_con.csv`, `5617_con.csv`, `5641_con.csv`, `5757_con.csv`, `5777_con.csv`, `5885_con.csv`, `5890_con.csv`, `6049_con.csv`, `6178_con.csv`, `6280_con.csv`, `6291_con.csv`, `6294_con.csv`, `6344_con.csv`, `6404_con.csv`, `6570_con.csv`, `6590_con.csv`, `6608_con.csv`, `6657_con.csv`, `6745_con.csv`, `6769_con.csv` |
| consolidated tables (and the page scale, since change c) | `dados-brutos` | `brutos/2026-11-24/enet/` | 37 files: `15339_con.csv`, `15675_con.csv`, `24884_con.csv`, `24979_con.csv`, `26284_con.csv`, `26437_con.csv`, `35027_con.csv`, `35123_con.csv`, `35214_con.csv`, `35244_con.csv`, `35261_con.csv`, `35560_con.csv`, `35587_con.csv`, `35767_con.csv`, `35854_con.csv`, `35950_con.csv`, `36473_con.csv`, `44282_con.csv`, `44952_con.csv`, `45062_con.csv`, `45161_con.csv`, `45259_con.csv`, `45587_con.csv`, `45588_con.csv`, `54003_con.csv`, `5406_con.csv`, `54373_con.csv`, `54536_con.csv`, `54757_con.csv`, `54774_con.csv`, `54892_con.csv`, `5519_con.csv`, `5637_con.csv`, `5643_con.csv`, `5754_con.csv`, `6383_con.csv`, `6547_con.csv` |
| consolidated tables (and the page scale, since change c) | `dados-brutos` | `brutos/2026-12-15/enet/` | 210 files: `100011_con.csv`, `100096_con.csv`, `100122_con.csv`, `100140_con.csv`, `100981_con.csv`, `101033_con.csv`, `101043_con.csv`, `102325_con.csv`, `102340_con.csv`, `102601_con.csv`, `102606_con.csv`, `102620_con.csv`, `102657_con.csv`, `102706_con.csv`, `111573_con.csv`, `111793_con.csv`, `111885_con.csv`, `112389_con.csv`, `112461_con.csv`, `112586_con.csv`, `112593_con.csv`, `112673_con.csv`, `112681_con.csv`, `112709_con.csv`, `112806_con.csv`, `112887_con.csv`, `112928_con.csv`, `112949_con.csv`, `113023_con.csv`, `113035_con.csv`, `113074_con.csv`, `113171_con.csv`, `113249_con.csv`, `113359_con.csv`, `113449_con.csv`, `113486_con.csv`, `11610_con.csv`, `120419_con.csv`, `123445_con.csv`, `123854_con.csv`, `123919_con.csv`, `123983_con.csv`, `123990_con.csv`, `123998_con.csv`, `124189_con.csv`, `124210_con.csv`, `124262_con.csv`, `124360_con.csv`, `124521_con.csv`, `124592_con.csv`, `124707_con.csv`, `124864_con.csv`, `124911_con.csv`, `124943_con.csv`, `133901_con.csv`, `133958_con.csv`, `134435_con.csv`, `134538_con.csv`, `134712_con.csv`, `134753_con.csv`, `134770_con.csv`, `134858_con.csv`, `135029_con.csv`, `135035_con.csv`, `135091_con.csv`, `135220_con.csv`, `135283_con.csv`, `135370_con.csv`, `135604_con.csv`, `135967_con.csv`, `136001_con.csv`, `14563_con.csv`, `14583_con.csv`, `14773_con.csv`, `15032_con.csv`, `15099_con.csv`, `15225_con.csv`, `15230_con.csv`, `15425_con.csv`, `15872_con.csv`, `15889_con.csv`, `16196_con.csv`, `16538_con.csv`, `16561_con.csv`, `24535_con.csv`, `24542_con.csv`, `24646_con.csv`, `24811_con.csv`, `24850_con.csv`, `25178_con.csv`, `25373_con.csv`, `25692_con.csv`, `25933_con.csv`, `30100_con.csv`, `31274_con.csv`, `34905_con.csv`, `34940_con.csv`, `35427_con.csv`, `35576_con.csv`, `35852_con.csv`, `35994_con.csv`, `36083_con.csv`, `36474_con.csv`, `44619_con.csv`, `44922_con.csv`, `45032_con.csv`, `45616_con.csv`, `45746_con.csv`, `45906_con.csv`, `53543_con.csv`, `53578_con.csv`, `53610_con.csv`, `53731_con.csv`, `53836_con.csv`, `53997_con.csv`, `54131_con.csv`, `54521_con.csv`, `54543_con.csv`, `54668_con.csv`, `54670_con.csv`, `54869_con.csv`, `5489_con.csv`, `54916_con.csv`, `54973_con.csv`, `55088_con.csv`, `5656_con.csv`, `5731_con.csv`, `5914_con.csv`, `6111_con.csv`, `62483_con.csv`, `62614_con.csv`, `62710_con.csv`, `62839_con.csv`, `63076_con.csv`, `63099_con.csv`, `63120_con.csv`, `63139_con.csv`, `6347_con.csv`, `63482_con.csv`, `63486_con.csv`, `63492_con.csv`, `63622_con.csv`, `63753_con.csv`, `63825_con.csv`, `63836_con.csv`, `63891_con.csv`, `63902_con.csv`, `63909_con.csv`, `63943_con.csv`, `64047_con.csv`, `64174_con.csv`, `64527_con.csv`, `71213_con.csv`, `71428_con.csv`, `71561_con.csv`, `71658_con.csv`, `71782_con.csv`, `71795_con.csv`, `71851_con.csv`, `71894_con.csv`, `71980_con.csv`, `72318_con.csv`, `72337_con.csv`, `72557_con.csv`, `72857_con.csv`, `72869_con.csv`, `72993_con.csv`, `73014_con.csv`, `73070_con.csv`, `73074_con.csv`, `73112_con.csv`, `73284_con.csv`, `80730_con.csv`, `80785_con.csv`, `80865_con.csv`, `80934_con.csv`, `81412_con.csv`, `81415_con.csv`, `81418_con.csv`, `81667_con.csv`, `81691_con.csv`, `81846_con.csv`, `81847_con.csv`, `81848_con.csv`, `81860_con.csv`, `81879_con.csv`, `81920_con.csv`, `81945_con.csv`, `82446_con.csv`, `82502_con.csv`, `90922_con.csv`, `90948_con.csv`, `91057_con.csv`, `91094_con.csv`, `91182_con.csv`, `91273_con.csv`, `91363_con.csv`, `91508_con.csv`, `91558_con.csv`, `91563_con.csv`, `91626_con.csv`, `91852_con.csv`, `91911_con.csv`, `91963_con.csv`, `92005_con.csv`, `92066_con.csv`, `92122_con.csv`, `92208_con.csv`, `92412_con.csv`, `94365_con.csv` |
| text of the auditors' reports | `dados-brutos` | `brutos/2026-12-15/` | 1 file: `enet_112049_relatorio.txt` |

### CVM, IPE and ENET documents (PDF) (4 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| IPE documents (PDF) | private | `cvm/2026-12-15/` | 3 files: `ipe_833599.pdf`, `ipe_858751_v2.pdf`, `ipe_875411.pdf` |
| ENET documents (PDF) | private | `cvm/2026-12-15/` | 1 file: `enet_112049_notas.pdf` |

### CVM, legislation (resolutions) (3 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| resolutions | `dados-brutos` | `brutos/2026-12-14/` | 1 file: `resol080consolid.docx` |
| resolutions | private | `cvm/2026-12-14/` | 2 files: `resol080.pdf`, `resol080consolid.pdf` |

### Banco Central (CDI, SGS series 4389) (1 file)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| CDI (SGS series 4389) | `dados-brutos` | `brutos/2026-11-07/` | 1 file: `cdi_sgs4389.csv` |

### SEC (FSDS and `submissions.zip`) (69 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| FSDS (the quarters) | private | `eua/2026-11-29/fsds/` | 68 files: `2009q1.zip`, `2009q2.zip`, `2009q3.zip`, `2009q4.zip`, `2010q1.zip`, `2010q2.zip`, `2010q3.zip`, `2010q4.zip`, `2011q1.zip`, `2011q2.zip`, `2011q3.zip`, `2011q4.zip`, `2012q1.zip`, `2012q2.zip`, `2012q3.zip`, `2012q4.zip`, `2013q1.zip`, `2013q2.zip`, `2013q3.zip`, `2013q4.zip`, `2014q1.zip`, `2014q2.zip`, `2014q3.zip`, `2014q4.zip`, `2015q1.zip`, `2015q2.zip`, `2015q3.zip`, `2015q4.zip`, `2016q1.zip`, `2016q2.zip`, `2016q3.zip`, `2016q4.zip`, `2017q1.zip`, `2017q2.zip`, `2017q3.zip`, `2017q4.zip`, `2018q1.zip`, `2018q2.zip`, `2018q3.zip`, `2018q4.zip`, `2019q1.zip`, `2019q2.zip`, `2019q3.zip`, `2019q4.zip`, `2020q1.zip`, `2020q2.zip`, `2020q3.zip`, `2020q4.zip`, `2021q1.zip`, `2021q2.zip`, `2021q3.zip`, `2021q4.zip`, `2022q1.zip`, `2022q2.zip`, `2022q3.zip`, `2022q4.zip`, `2023q1.zip`, `2023q2.zip`, `2023q3.zip`, `2023q4.zip`, `2024q1.zip`, `2024q2.zip`, `2024q3.zip`, `2024q4.zip`, `2025q1.zip`, `2025q2.zip`, `2025q3.zip`, `2025q4.zip` |
| EDGAR filing history | private | `eua/2026-11-29/` | 1 file: `submissions.zip` |

### Kept third-party tools (Python packages) (1 file)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| Python packages | private | `eua/2026-11-23/era_py/` | 1 file: `era_py-0.0.37-py3-none-any.whl` |

### Study 2 inputs (57 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| CVM open data | `estudo-2-dados` | `brutos/` | 5 files: `cad_cia_aberta.csv`, `dfp_cia_aberta_2024.zip`, `dfp_cia_aberta_2025.zip`, `fca_cia_aberta_2024.zip`, `fca_cia_aberta_2025.zip` |
| ENET tables | `estudo-2-dados` | `enet/` | 26 files: `138015_con.csv`, `141578_con.csv`, `144598_con.csv`, `145225_con.csv`, `145462_con.csv`, `145588_con.csv`, `145626_con.csv`, `145711_con.csv`, `145801_con.csv`, `145888_con.csv`, `145889_con.csv`, `145896_con.csv`, `145948_con.csv`, `145968_con.csv`, `146029_con.csv`, `146064_con.csv`, `146070_con.csv`, `146154_con.csv`, `146245_con.csv`, `146306_con.csv`, `146383_con.csv`, `154846_con.csv`, `155446_con.csv`, `155516_con.csv`, `155969_con.csv`, `156095_con.csv` |
| ENET contingency of 2026-11-07 | `estudo-2-dados` | `contingencia/enet-2026-11-07/` | 26 files: `138015_con.csv`, `141578_con.csv`, `144598_con.csv`, `145225_con.csv`, `145462_con.csv`, `145588_con.csv`, `145626_con.csv`, `145711_con.csv`, `145801_con.csv`, `145888_con.csv`, `145889_con.csv`, `145896_con.csv`, `145948_con.csv`, `145968_con.csv`, `146029_con.csv`, `146064_con.csv`, `146070_con.csv`, `146154_con.csv`, `146245_con.csv`, `146306_con.csv`, `146383_con.csv`, `154846_con.csv`, `155446_con.csv`, `155516_con.csv`, `155969_con.csv`, `156095_con.csv` |

### Generated results, aggregate (1 file)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| generated files with no per-company value that do not come out the same when rebuilt (the manifest of the change 5 store), under the regenerable rule of 2026-12-21 | `dados-brutos` | `gerados/armazem-mudanca5/2026-12-09/` | 1 file: `manifesto.json` |

### Generated results, per company (27 files)

| Set | Where | Folder | Files |
| --- | --- | --- | --- |
| the regenerated study 1 result | private | `estudo-1/2026-12-15/` | 1 file: `sinais_empresa_ano.csv` |
| the US result by company-year | private | `eua/2026-11-29/` | 1 file: `empresa_anos.csv.gz` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/BR-EXP-001-v1/2026-12-20/` | 1 file: `BR-EXP-001-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/EUA-03-v1/2026-11-30/` | 1 file: `EUA-03-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-005-v1/2026-11-30/` | 1 file: `US-EXP-005-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-006-v1/2026-12-01/` | 1 file: `US-EXP-006-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-006-v2/2026-12-06/` | 1 file: `US-EXP-006-v2_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-007-v1/2026-12-07/` | 1 file: `US-EXP-007-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-008-v1/2026-11-30/` | 1 file: `US-EXP-008-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-009-v1/2026-12-14/` | 1 file: `US-EXP-009-v1_empresa_anos.csv` |
| per-company results kept on the run day (change d) | private | `resultados/laboratorio/US-EXP-010-v1/2026-12-14/` | 1 file: `US-EXP-010-v1_empresa_anos.csv` |
| generated files with per-company values that do not come out the same when rebuilt (the Brazil base, the accounts table of the change 5 store), under the regenerable rule of 2026-12-21 | private | `resultados/armazem-mudanca5/2026-12-09/` | 1 file: `contas.parquet` |
| generated files with per-company values that do not come out the same when rebuilt (the Brazil base, the accounts table of the change 5 store), under the regenerable rule of 2026-12-21 | private | `resultados/base/2026-12-15/` | 15 files: `contas_2010.csv.gz`, `contas_2011.csv.gz`, `contas_2012.csv.gz`, `contas_2013.csv.gz`, `contas_2014.csv.gz`, `contas_2015.csv.gz`, `contas_2016.csv.gz`, `contas_2017.csv.gz`, `contas_2018.csv.gz`, `contas_2019.csv.gz`, `contas_2020.csv.gz`, `contas_2021.csv.gz`, `contas_2022.csv.gz`, `contas_2023.csv.gz`, `empresa_ano.csv` |

## 7. The folders where the commands write (change h)

The test `tests/test_mapa_dos_arquivos.py` fails if a command writes outside these folders: every path written in the code (`chiocca/` and `scripts/`), read or written, built from the repository root or starting with a top-level folder, has to fall in one of them; and every module that writes a file has to be in the list below, which the test checks against the code, both ways. A path that only exists at run time (coming from an argument or an environment variable) is not seen by the test; the default destination written in the code is.

| Folder | Where | What it is |
| --- | --- | --- |
| `chiocca/**` | Git (public) | the code |
| `scripts/**` | Git (public) | the scripts (the push, the lock, the US Phase 0) |
| `tests/**` | Git (public) | the tests and their synthetic data |
| `web/**` | Git (public) | the site and the API (`web/out/` is generated) |
| `.github/**` | Git (public) | the CI and manual job workflows |
| `docs/**` | Git (public) | the documents (PT and EN), the frozen records, the timestamps, the aggregate results and the examples |
| `data/*.csv` | Git (public) | the manifests and the versioned data (CDI, DFF, answer keys, cases under observation) |
| `data/*.json` | Git (public) | the versioned examples |
| `data/leitor/**` | Git (public) | the reader's versioned lists |
| `data/eua/confirmacao/*/dff.csv` | Git (public) | the DFF series of each US confirmation analysis |
| `rascunhos/**` | Git (public) | the UX drafts |
| `pyproject.toml` | Git (public) | the Python package configuration |
| `requirements-lock.txt` | Git (public) | the dependency lock |
| `data/brutos/**` | environment | the working copy of the CVM open data |
| `data/cache/**` | environment | the working copy of ENET and the reader's caches |
| `data/base/**` | environment | the base as it was at the time (regenerable only with the check, section 8) |
| `data/armazem/**` | environment | the v2 temporal store (regenerable only with the check, section 8) |
| `data/armazem_mudanca5/**` | environment | the money map store (regenerable only with the check, section 8) |
| `data/eua/**` | environment | the working copy of the SEC data |
| `data/monitor/**` | environment | the state of the CVM monitor |
| `data/privado/**` | environment | the clone of the private repository |
| `resultados/**` | environment | the per-company results of the commands and the laboratory's intermediate tables |
| `referencias/**` | environment | the study books and PDFs, local only |
| `brutos/**` | `dados-brutos` | the copies up to 2026-12-15, by date |
| `manifesto.csv` | `dados-brutos` | the index of everything, append-only |
| `cvm/**` | `dados-brutos` | the new CVM structure (section 2) |
| `bcb/**` | `dados-brutos` | the new Banco Central structure (section 2) |
| `enet/**` | `estudo-2-dados` | the study 2 ENET tables (does not change) |
| `contingencia/**` | `estudo-2-dados` | the ENET contingency (does not change) |
| `cvm/**` | private | the CVM PDFs, by date and, from now on, by set |
| `eua/**` | private | the US data and result (does not move) |
| `estudo-1/**` | private | the regenerated study 1 result |
| `sec/**` | private | the new SEC structure (section 2) |
| `resultados/**` | private | the new structure of the per-company results (section 2) |
| `ferramentas/**` | private | the new structure of third-party tools (section 2) |

The 73 modules that write files:

`chiocca/americanas.py`, `chiocca/cdi.py`, `chiocca/confirmacao_eua/baixar.py`, `chiocca/confirmacao_eua/comando.py`, `chiocca/confirmacao_eua/ensaio.py`, `chiocca/confirmacao_eua/registro.py`, `chiocca/confirmacao_eua/relatorio.py`, `chiocca/dados.py`, `chiocca/emenda5.py`, `chiocca/enet.py`, `chiocca/enet_guardado.py`, `chiocca/eua/contagem_eua_19.py`, `chiocca/eua/contagens_depois.py`, `chiocca/eua/depois_do_resultado.py`, `chiocca/eua/estudo.py`, `chiocca/eua/fase0.py`, `chiocca/eua/notas.py`, `chiocca/eua/pre_registro.py`, `chiocca/eua/protecao.py`, `chiocca/eua/registro.py`, `chiocca/eua/relatorio.py`, `chiocca/eua/rotulos.py`, `chiocca/eua/sec.py`, `chiocca/eua/taxa.py`, `chiocca/guarda_privado.py`, `chiocca/inventario_dados_brutos.py`, `chiocca/laboratorio/saida.py`, `chiocca/mapa_dos_arquivos.py`, `chiocca/montar_base.py`, `chiocca/recuperacao.py`, `chiocca/relatorio_base.py`, `chiocca/relatorio_resultados.py`, `chiocca/reproducao_estudo_1.py`, `chiocca/sinais_amostra.py`, `chiocca/v2/analises_pos_estudo_1.py`, `chiocca/v2/analises_pos_estudo_1_dados.py`, `chiocca/v2/armazem.py`, `chiocca/v2/auditoria_assunto.py`, `chiocca/v2/catalogo_web.py`, `chiocca/v2/demonstracao_estatica.py`, `chiocca/v2/estudo2/lista.py`, `chiocca/v2/estudo2/registro.py`, `chiocca/v2/estudo2/secundaria.py`, `chiocca/v2/estudo2_numeros.py`, `chiocca/v2/exemplos.py`, `chiocca/v2/ficha_do_motor.py`, `chiocca/v2/funcionarios_fre.py`, `chiocca/v2/gh_pages.py`, `chiocca/v2/invariante.py`, `chiocca/v2/ipe.py`, `chiocca/v2/leitor/avaliar.py`, `chiocca/v2/leitor/baixar.py`, `chiocca/v2/leitor/enet_documentos.py`, `chiocca/v2/leitor/excecoes.py`, `chiocca/v2/leitor_f1_2/assunto.py`, `chiocca/v2/leitor_f1_2/avaliar.py`, `chiocca/v2/leitura_real.py`, `chiocca/v2/mapa_do_dinheiro.py`, `chiocca/v2/mapa_do_dinheiro_relatorio.py`, `chiocca/v2/monitor.py`, `chiocca/v2/motor_v2/avaliacao.py`, `chiocca/v2/motor_v2/lista.py`, `chiocca/v2/motor_v2/registro.py`, `chiocca/v2/motor_v2_br14_br15.py`, `chiocca/v2/motor_v2_dentro_da_amostra.py`, `chiocca/v2/motor_v2_descricoes.py`, `chiocca/v2/motor_v2_invariante.py`, `chiocca/v2/na_data.py`, `chiocca/v2/relatorio_conferencias.py`, `chiocca/v2/reproducao_manual.py`, `scripts/fase0/baixar.py`, `scripts/fase0/varredura_pas.py`, `scripts/gerar_lock.py`

## 8. The end-of-session check (change g)

`python -m chiocca.mapa_dos_arquivos --fim-de-sessao`, with `--repositorio` for each other clone used in the session (the `dados-brutos` one and the private one). It lists the files in the environment folders (section 7) that Git does not version and whose SHA-256 is not in a function folder (the `dados-brutos` and `estudo-2-dados` manifests, including the rows that point to the private repository, and the raw-data inventory), except the regenerable ones in the table below that have already been rebuilt with the same SHA-256, with the check recorded in the inventory; and, in each clone, the files outside Git, the ones changed without a commit and the commits not pushed. It computes the SHA-256 of the bytes of each file, as the guard does, without interpreting the content. With `--envio SHA`, as `scripts/envia.sh` runs it before sending (Roberto's decision of 2026-12-21), what that send carries does not count as pending: the main commit and the commits not yet pushed in the data copies, which the script pushes before it. By Roberto's decision of 2026-12-15, it runs before each report to him, and the report states the result; "Nada só no ambiente" (nothing only in the environment) is the expected answer, and the command exits with an error when it is not. A regenerable file counts because its inputs are checked in the same pass: if an input is not kept, it appears in the list. Under Roberto's rule of 2026-12-21, a generated file can only be declared regenerable if it has already been rebuilt at least once with the same SHA-256, and that check is recorded: `python -m chiocca.mapa_dos_arquivos --conferir-regeracao CLONE` compares each file in the environment's regenerable folders with the same file rebuilt in another clone (at a known commit, with the same inputs) and records in the inventory the ones that come out the same (the file, the command, the day, the commit and `mesmo_sha256`). What does not come out the same, like the base `.gz` files (the time in the gzip header), has to be kept on the day it is generated: in the private repository if it has per-company values, in `dados-brutos` if it does not. The check and the inventory lock apply the rule, with tests: a file in a regenerable folder without the check shows up as only in the environment, and a generated item only in the environment, or regenerable without the check, makes the lock fail. The last column of the table says what the 2026-12-21 check found, rebuilt at commit `7437a23`.

| Regenerable folder or file | Command | From what | Check of 2026-12-21 |
| --- | --- | --- | --- |
| `data/base/**` | `python -m chiocca.montar_base_ate_2023` | from the CVM open data in `data/brutos/cvm/` and the ENET tables in `data/cache/enet/` | `empresa_ano.csv` came out the same; the 14 `contas_<ano>.csv.gz` came out with the same decompressed content and another SHA-256 (the time in the gzip header). The 15 were kept in the private repository under the 2026-12-21 exception; a new base is kept on the day it is generated |
| `data/cache/enet/pendentes.txt` | `python -m chiocca.montar_base_ate_2023` | the list of ENET versions missing from the cache, written by the base build | came out the same (empty); the empty bytes are versioned in Git |
| `data/armazem/**` | `python -m chiocca.v2.armazem` | from `data/brutos/cvm/` and `data/cache/enet/` | no file in the environment or in the inventory: nothing to check; if rebuilt, it only counts as regenerable after being rebuilt with the same SHA-256 |
| `data/armazem_mudanca5/**` | `python -m chiocca.v2.mapa_do_dinheiro armazem` | from the sources checked by `data/mudanca5_manifesto.csv`, in `data/brutos/mudanca5/` | 8 of the 10 files came out the same (the tables other than the accounts one; check in the inventory); the accounts table and `manifesto.json` came out with another SHA-256, because the ENET tables in the environment went from 139 to 341 documents after 2026-12-09, and they were kept under the exception (accounts in the private repository, the manifest in `dados-brutos`) |

Left out of the check:

- `data/privado/**`: it is a clone of the private repository, which is itself the function folder; the clone comes in through `--repositorio`
- `referencias/**`: study books and PDFs, copyrighted, for local reading only; no number is computed from them
