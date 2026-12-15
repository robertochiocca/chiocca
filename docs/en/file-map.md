# File map (proposal for approval)

> **Proposal, nothing was moved.** Roberto's request of 2026-12-15 ("the organization of the files"): each file in a folder by function, and nothing a number depends on living only in the environment. This document is the map and the list for approval. Nothing moves before it. Written by hand, with no generated numbers; after approval, the map becomes a versioned JSON, with the document generated from it and the test of item 2.

## 1. The functions, where they live and what protects them

"Environment" is the session's machine: it disappears when the session ends. "Public" is the `robertochiocca/chiocca` repository; "private" is `chiocca-dados-privados`.

| Function | Where it lives | Who writes it | What protects it | Who can read it |
| --- | --- | --- | --- | --- |
| Code and tests | `chiocca/`, `tests/`, `web/`, `scripts/` and `.github/` in the public repository; the working branch reaches `main` through a PR with a merge commit, made by Roberto | the agent, under Roberto's direction; the merge, only Roberto | Git without force push, one push per commit, the whole suite before each push, CI job by job; the frozen code in the SHA-256 records (`docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json`, `docs/eua_codigo_congelado.json`, `docs/leitor_congelado.json`, `docs/leitor_congelado_f1_2.json`), with tests | anyone |
| Raw CVM downloads, open data (DFP, FCA, FRE, IPE, register) | the orphan branch `dados-brutos` of the public repository, today in `brutos/<data>/`, with one `manifesto.csv` (URL, date and time, bytes, SHA-256); the working copy in `data/brutos/cvm/`, in the environment | today, `python -m chiocca.dados baixar` writes to the environment and the copy to `dados-brutos` is made separately | the branch is append-only, without force push; the SHA-256 in the manifest; the inventory on `main` (`docs/auditoria/inventario_dados_brutos.json`), with a test against the branch tip | anyone; the sealed fiscal years (2024 onwards) are kept without opening |
| CVM, ENET (consolidated tables) | `dados-brutos`, in `brutos/<data>/enet/`; the ENET manifest on `main` (`data/enet_manifesto.csv`); the working copy in `data/cache/enet/` | `python -m chiocca.enet_guardado`, which keeps on the same day and only then copies to the cache; `python -m chiocca.v2.buscar_enet` and the BR-03 manual job still download without keeping (open point of BR-18) | as above, and the BR-18 lock | anyone |
| CVM, IPE and ENET documents (PDF) | private, in `cvm/<data>/`; each with a row in the `dados-brutos` manifest that says where it is | `chiocca.enet_guardado` and `chiocca.recuperacao` | SHA-256 in the manifest row; the private repository without force push | Roberto and whoever he authorizes |
| Banco Central (CDI, SGS series 4389) | `data/cdi_sgs4389.csv` in the public repository (registered in the frozen code) and the copy in `dados-brutos` (`brutos/2026-11-07/`) | `python -m chiocca.dados` (CDI) | the SHA-256 records of the frozen code | anyone |
| SEC (FSDS and `submissions.zip`) | private, in `eua/2026-11-29/`, through Git LFS; one row per file in the `dados-brutos` manifest; the US front's manifest in the public repository (`data/eua_manifesto.csv`); the working copy in `data/eua/` | the frozen US-front commands write to `data/eua/`; the copy to the private repository was made separately | SHA-256 in the manifests; the timestamp of the US result | Roberto and whoever he authorizes; the US front stays out of the README, the site and the API |
| Study 2 inputs | the `estudo-2-dados` branch of the public repository (`brutos/`, `enet/`, `contingencia/` and `estudo_2_manifesto.csv`) | nobody: it does not change | the study 2 manifest cited by the sealed lists and the timestamps | anyone; the sealed fiscal years kept without opening |
| Generated results, aggregate | versioned JSONs in the public repository (`docs/resultados_numeros.json`, `docs/invariante_numeros.json`, `docs/conferencias_numeros.json`, `docs/auditoria/*.json`, `docs/laboratorio/**/resultados/*.json` and the others), with the documents generated from them | the commands of each study, check and experiment | Git; the documents' numbers come from the JSON, with a test | anyone |
| Generated results, per company | private: `estudo-1/2026-12-15/sinais_empresa_ano.csv` (the regenerated study 1 result) and `eua/2026-11-29/empresa_anos.csv.gz` (the US one), with the SHA-256 in the inventory; the commands first write to `resultados/`, in the environment | the frozen commands write to `resultados/`; the copy to the private repository is made separately | SHA-256 in the inventory and in the document that uses it | Roberto and whoever he authorizes; never in the public repository (it has alerts by company) |
| Frozen records | in the public repository: the pre-registrations and the registered amendments, the freeze records (`docs/*_congelado.json`), the timestamps (`docs/carimbos/`), the branches `estudo-1-final` and `congelamento-v2` to `congelamento-v8`, and the files the records list | nobody: they do not change | SHA-256 in the records, OpenTimestamps, tests that flag any change | anyone |
| Product, audit and laboratory documents (PT and EN) | `docs/` and `docs/en/`; the audit in `docs/auditoria/` and `docs/en/audit/`; the laboratory in `docs/laboratorio/`, `docs/en/lab/` and `docs/laboratorio-*.md` | the agent, under Roberto's direction, PT and EN in the same commit | PT and EN parity tests and number tests | anyone |
| Sealed lists | with Roberto; in the public repository, only the SHA-256 (`docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`) and the timestamps | Roberto | the SHA-256 timestamped on Bitcoin | only Roberto |
| PDFs | only in the private repository; the exceptions are the generated examples (`docs/exemplos/`) and `gh-pages` | whoever downloads or generates them | SHA-256 in the manifest | Roberto and whoever he authorizes |
| Working copies (environment) | `data/brutos/`, `data/cache/`, `data/base/`, `data/armazem*/`, `data/eua/`, `data/monitor/` and `resultados/` | the commands | nothing: they disappear with the environment | only the session |

The working copies keep existing: the frozen code reads from them (the study 2 pre-registration and the sealed lists cite `data/brutos`, `data/cache` and `data/base`), and nothing in it can change. The proposed rule is that no working copy is the only place of a file: each one must have the same SHA-256 as a file kept in a function folder, or be regenerable only from kept files.

## 2. The proposed structure, by source and set

In place of `brutos/<data>/`, for downloads from now on. Each set folder has its own `manifesto.csv` (name, URL, date and time of the download, bytes and SHA-256), and the root `manifesto.csv` stays as the index of everything, append-only.

**`dados-brutos`**

```
cvm/dados-abertos/dfp/<download date>/
cvm/dados-abertos/fca/<download date>/
cvm/dados-abertos/fre/<download date>/
cvm/dados-abertos/ipe/<download date>/        (the indexes; the PDF documents go to the private repository)
cvm/dados-abertos/cadastro/<download date>/
cvm/dados-abertos/metadados/<download date>/
cvm/enet/tabelas/<download date>/             (the consolidated tables)
cvm/enet/textos/<download date>/              (the text of the auditors' reports)
cvm/legislacao/<download date>/
bcb/sgs-4389/<download date>/
```

**`chiocca-dados-privados`**

```
cvm/ipe-documentos/<download date>/           (PDF)
cvm/enet-documentos/<download date>/          (PDF)
cvm/legislacao/<download date>/               (PDF)
sec/fsds/<download date>/                     (Git LFS)
sec/submissions/<download date>/              (Git LFS)
resultados/<study, check or experiment>/<run date>/   (per company)
ferramentas/<download date>/                  (third-party packages kept, like era_py)
```

## 3. What would move, what stays and why

**No existing file moves.** The new structure applies to what is written after the approval. What exists stays where it is:

- `dados-brutos`, `brutos/<data>/`: the branch is append-only (decision of 2026-12-14: never replaced or deleted), and the paths are cited by records that do not change. Amendment 1 of BR-EXP-001 cites `brutos/2026-11-23/`. The amendment of the study 1 reproduction check cites each ENET version by path, in `brutos/2026-11-23/enet/`, `brutos/2026-11-24/enet/` and `brutos/2026-12-15/enet/`. `data/enet_manifesto.csv` and the branch's `manifesto.csv`, both append-only, also hold the paths. Moving would delete cited paths.
- Private, `eua/2026-11-29/`: the US result cites `submissions.zip` and `empresa_anos.csv.gz` by path (`chiocca/eua/depois_do_resultado.py`, `docs/eua-depois-do-resultado.md` and the EN), and the US result does not move.
- Private, `estudo-1/2026-12-15/`: cited by the reproduction check (`docs/auditoria/reproducao_estudo_1.json` and the PT and EN documents) and by the inventory.
- Private, `cvm/2026-12-14/`, `cvm/2026-12-15/` and `eua/2026-11-23/`: cited by the rows of the `dados-brutos` manifest, which is append-only (and `cvm/2026-12-15/` also by `tests/test_enet_guardado.py`).
- `estudo-2-dados`: nothing changes.
- In the public repository, `data/`: the manifests and the versioned data stay. `data/manifesto_brutos.csv` (the 2026-11-07 copies) is cited by the study 2 pre-registration and the BR-EXP-001 card; `data/estudo_2_manifesto.csv`, by the sealed lists and the timestamps; `data/cdi_sgs4389.csv`, `data/eua_dff.csv`, the examples and `data/leitor/`, by the frozen code records; `data/gabarito_*.csv` and `data/casos_em_observacao.csv`, by the pre-registrations.

**What would be kept (a copy, not a move)**, because it exists today only in the environment and a number depends on it:

- the company-year results of the US experiments (`resultados/laboratorio/*_empresa_anos.csv`), per company, to `resultados/laboratorio/<experiment>/<data>/` in the private repository, with the SHA-256 in the inventory. The registered numbers of those experiments are in the aggregate JSONs; these files are the detail they came from. Proposal: keep them; Roberto decides.

The rest of the environment is a working copy of files already kept (`data/brutos/`, `data/cache/enet/`, `data/eua/`, `resultados/sinais_empresa_ano.csv` and `resultados/eua/empresa_anos.csv.gz`, equal by SHA-256 to the kept ones) or is regenerable from them (`data/base/` and `data/armazem_mudanca5/`). The end-of-session check (item 2 of the request, after the approval) checks this file by file.

## 4. What changes in each proposal, and what to update with it

| Change | Links, tests and manifests to update in the same commit |
| --- | --- |
| (a) The kept ENET download writes to `cvm/enet/tabelas/<data>/`, and the text of the reports to `cvm/enet/textos/<data>/` | `chiocca/enet_guardado.py` (the path and `tabelas_guardadas`, which today looks for `/enet/`), `tests/test_enet_guardado.py`, the `dados-brutos` `README.md` (PT and EN), `docs/como-reproduzir.md` and `docs/en/how-to-reproduce.md`, the inventory (`chiocca/inventario_dados_brutos.py`, the JSON and the PT and EN documents) and `tests/test_inventario_dados_brutos.py` |
| (b) The CVM open-data download writes directly to `cvm/dados-abertos/<conjunto>/<data>/` of a working copy of `dados-brutos`, with the folder manifest, and only then copies to `data/brutos/cvm/`, checking the SHA-256; it stops rewriting `data/manifesto_brutos.csv`, which stays as the 2026-11-07 record | `chiocca/dados.py` (not in any frozen record), its tests, `docs/como-reproduzir.md` and the EN, the inventory and its test. The frozen reader keeps reading `data/brutos/cvm/` |
| (c) `python -m chiocca.v2.buscar_enet` and the BR-03 manual job download through `chiocca.enet_guardado` (the open point of BR-18) | `chiocca/v2/buscar_enet.py` (not in any frozen record; `chiocca/enet.py`, frozen, does not change), the BR-03 workflow (`.github/workflows/reproducao-manual.yml`), their tests, BR-18 in the findings register (PT and EN) |
| (d) The SEC downloads and the per-company result of a frozen command (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py` and `chiocca/sinais_amostra.py` cannot change) are kept by a new command, which runs on the same day, copies to the private function folder and checks the SHA-256 | a new module, with a test; the private `README.md`; the inventory and its test |
| (e) The PDF documents and the per-company results go to the new folders of the private repository | `chiocca/enet_guardado.py` (`guarda_documento`), `chiocca/recuperacao.py`, their tests, the private `README.md`, the inventory |
| (f) The company-year results of the US experiments kept in the private repository (if Roberto approves) | the inventory (JSON, PT and EN documents), the private `README.md` |
| (g) The end-of-session check: a command that lists the data and result files that exist only in the environment (`data/`, `resultados/` and the caches) and that a number, a card or a document depends on, comparing the SHA-256 of each one with the manifests of the function folders; it runs before each report, and the report states the result ("Nada só no ambiente", nothing only in the environment, is the expected answer) | a new module, with a synthetic test; `docs/como-reproduzir.md` and the EN |
| (h) A test that fails if a command writes data or results outside the map's folders | the map's JSON (the document becomes generated from it), the new test, and this document and the PT |

The proposed order: (g) and (h) first, because they show today's state and lock what comes next; then (a) to (f), one per commit, each with the manifests and the inventory in the same commit.

## 5. Problems the map shows

- The command that downloads the CVM open data (`python -m chiocca.dados baixar`) rewrites `data/manifesto_brutos.csv`, the record of the 2026-11-07 copies cited by the study 2 pre-registration and the BR-EXP-001 card. Running it today would change that file in the Git working copy (the commit would show the change, and nothing was pushed that way). Change (b) fixes this.
- The frozen commands write where the pre-registration says, in the environment; that is why the keeping is done by a separate command, and the end-of-session check is what ensures it happened.
- The temporal store (`data/armazem/`) is not in this environment. It was built in Phase C1 with the 2026-11-07 copies, part of which were lost (BR-18); today it can only be rebuilt with the kept copies, part of which have other bytes, and the invariant was not redone on a rebuilt store. This is recorded here and changes no number.
