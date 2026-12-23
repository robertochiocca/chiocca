# Study 1 reproduction check

> Roberto's decision of 2026-12-15. This is not a lab experiment: it is a reproduction check. It runs on its own, before BR-EXP-001, with its own command and commit, using nothing from the BR-EXP-001 module. The rule below was written and sent before running; the result goes in the last section. Generated from `docs/auditoria/reproducao_estudo_1.json` by `python -m chiocca.reproducao_estudo_1 --documentos`.

## Why

Study 1's company-by-company result, of 2026-11-07 (`resultados/sinais_empresa_ano.csv`), was never versioned and never had its SHA-256 registered, and it is not kept anywhere. Of the 68 copies in the study 1 manifest (`data/manifesto_brutos.csv`), 52 are in `dados-brutos` with the same bytes, and the others were lost ([inventory](raw-data-inventory.md)). The check redoes study 1 with what is kept and checks whether the registered numbers come out the same.

## The code

- The code of commit `891d5994a47645ba2f6b1da87db3bcd0bc5aac96`, the one of the run registered in `docs/resultados_numeros.json` (`execucao.commit`), in a separate checkout (`git worktree`), with no line changed. Study 1's code is the same at the `estudo-1` tag, which after that only changed documents.
- Before running, the command checks that the checkout is at that commit and clean, and that the 19 study 1 files registered in `docs/estudo_2_codigo_congelado.json` (the code outside `chiocca/v2/` and the versioned CDI) have the registered SHA-256.
- Python 3.13, with the dependencies in `requirements-lock.txt` (pandas and numpy at the study's versions).

## The inputs

- 29 files, the DFP and the FCA from 2010 to 2023 and the company register, copied from `dados-brutos` with the SHA-256 checked:
  - 24 with the same bytes as the 2026-11-07 copies;
  - 5 replaced by the 2026-11-23 copies, because the 2026-11-07 ones were lost: the 2022 DFP, the 2023 DFP, the 2022 FCA, the 2023 FCA, and the company register. The 2026-11-23 register has the bytes registered on 2026-11-20 in the study 2 manifest.
- The other 28 copies equal to the registered ones are not read by study 1's code: the register's data dictionary, the FRE (downloaded on 2026-11-11) and the IPE (downloaded on 2026-11-12), both after the run.
- No file of a fiscal year from 2024 on goes into the folder, nor the FRE or the IPE. The build runs only from 2010 to 2023.
- The as-of versions that come from ENET are the ones the build asks for in the code's own pending list, taken from the 2026-11-23 and 2026-11-24 copies in `dados-brutos`, with the SHA-256 checked. The 2026-11-07 ENET copies never had a SHA-256 registered. The frozen code downloads nothing; if a version is missing, the check stops before the signals.

| File | Copy | SHA-256 | Same as 2026-11-07 |
|---|---|---|---|
| `dfp_cia_aberta_2010.zip` | `brutos/2026-11-23/dfp_cia_aberta_2010.zip` | `c6a9c95c2510e8a7` | yes |
| `dfp_cia_aberta_2011.zip` | `brutos/2026-11-23/dfp_cia_aberta_2011.zip` | `858423fba40124d7` | yes |
| `dfp_cia_aberta_2012.zip` | `brutos/2026-11-23/dfp_cia_aberta_2012.zip` | `3aff7a726d324d29` | yes |
| `dfp_cia_aberta_2013.zip` | `brutos/2026-11-23/dfp_cia_aberta_2013.zip` | `ef379ac9aab95674` | yes |
| `dfp_cia_aberta_2014.zip` | `brutos/2026-11-23/dfp_cia_aberta_2014.zip` | `b8795dba13475447` | yes |
| `dfp_cia_aberta_2015.zip` | `brutos/2026-11-23/dfp_cia_aberta_2015.zip` | `39a7001be9eaa91a` | yes |
| `dfp_cia_aberta_2016.zip` | `brutos/2026-11-23/dfp_cia_aberta_2016.zip` | `772f06a73c5fe805` | yes |
| `dfp_cia_aberta_2017.zip` | `brutos/2026-11-23/dfp_cia_aberta_2017.zip` | `1ff8185d61759e49` | yes |
| `dfp_cia_aberta_2018.zip` | `brutos/2026-11-23/dfp_cia_aberta_2018.zip` | `280dcf5acd7bdb52` | yes |
| `dfp_cia_aberta_2019.zip` | `brutos/2026-11-23/dfp_cia_aberta_2019.zip` | `bc82a1162b44686e` | yes |
| `dfp_cia_aberta_2020.zip` | `brutos/2026-11-23/dfp_cia_aberta_2020.zip` | `8fb97d1887aed1e1` | yes |
| `dfp_cia_aberta_2021.zip` | `brutos/2026-11-23/dfp_cia_aberta_2021.zip` | `64b8693b709538a0` | yes |
| `dfp_cia_aberta_2022.zip` | `brutos/2026-11-23/dfp_cia_aberta_2022.zip` | `9eb49d92587a031b` | no |
| `dfp_cia_aberta_2023.zip` | `brutos/2026-11-23/dfp_cia_aberta_2023.zip` | `504b124cb4073ff9` | no |
| `fca_cia_aberta_2010.zip` | `brutos/2026-11-23/fca_cia_aberta_2010.zip` | `9a9b933fa02c96f7` | yes |
| `fca_cia_aberta_2011.zip` | `brutos/2026-11-23/fca_cia_aberta_2011.zip` | `f5c7aaa2a4464b42` | yes |
| `fca_cia_aberta_2012.zip` | `brutos/2026-11-23/fca_cia_aberta_2012.zip` | `ba68b8e8c12b74fc` | yes |
| `fca_cia_aberta_2013.zip` | `brutos/2026-11-23/fca_cia_aberta_2013.zip` | `d62ef489d8c1208e` | yes |
| `fca_cia_aberta_2014.zip` | `brutos/2026-11-23/fca_cia_aberta_2014.zip` | `1f70b5e3a544535a` | yes |
| `fca_cia_aberta_2015.zip` | `brutos/2026-11-23/fca_cia_aberta_2015.zip` | `74326a566c405d70` | yes |
| `fca_cia_aberta_2016.zip` | `brutos/2026-11-23/fca_cia_aberta_2016.zip` | `229b2cfc8c0ac5e6` | yes |
| `fca_cia_aberta_2017.zip` | `brutos/2026-11-23/fca_cia_aberta_2017.zip` | `48127cf15d8baf4d` | yes |
| `fca_cia_aberta_2018.zip` | `brutos/2026-11-23/fca_cia_aberta_2018.zip` | `b20056b00927c526` | yes |
| `fca_cia_aberta_2019.zip` | `brutos/2026-11-23/fca_cia_aberta_2019.zip` | `09f84e5f5485217c` | yes |
| `fca_cia_aberta_2020.zip` | `brutos/2026-11-23/fca_cia_aberta_2020.zip` | `ccf2ac081747da9c` | yes |
| `fca_cia_aberta_2021.zip` | `brutos/2026-11-23/fca_cia_aberta_2021.zip` | `65ba4b0225e9b210` | yes |
| `fca_cia_aberta_2022.zip` | `brutos/2026-11-23/fca_cia_aberta_2022.zip` | `653e2e4c5dfe58a1` | no |
| `fca_cia_aberta_2023.zip` | `brutos/2026-11-23/fca_cia_aberta_2023.zip` | `35f134a03febcb16` | no |
| `cad_cia_aberta.csv` | `brutos/2026-11-23/cad_cia_aberta.csv` | `bfa32041402a430b` | no |

## The steps

In the checkout, through the command `python -m chiocca.reproducao_estudo_1 rodar PASTA`:

1. the base build with the frozen function `montar_base.monta` and the fiscal years from 2010 to 2023 (`range(2010, 2024)`), the same as the `chiocca.montar_base_ate_2023` entry point does today, which did not exist at the commit;
2. the requested ENET versions, copied from `dados-brutos`;
3. the same build again, checking that nothing is left pending;
4. `python -m chiocca.sinais_amostra`, `python -m chiocca.emenda5`, `python -m chiocca.americanas` and `python -m chiocca.relatorio_resultados`, which regenerates `docs/resultados_numeros.json` in the checkout.

## What is compared and the rule

- Every leaf of `docs/resultados_numeros.json`: 3,886 leaves (numbers, yes and no, texts, empty values and empty lists) in 22 sections. This includes the answer-key cases and the hits (`casos`, `acerto`, `alarmes`, `robustez`, `secundaria`, `emenda_1`, `emenda_3`, `observacao` and `previsoes`), the sample, the flags, the rates, the signals, amendment 5, Americanas and the example card.
- The rule: every leaf must come out exactly the same, with the same type and the same value, with no tolerance at all, and no leaf may be missing or extra. `execucao.commit` must come out as the commit above, and `execucao.codigo_sem_alteracao_local` as true.
- Only 2 leaves are left out, because they are the time of the run and not a result: `execucao.inicio_utc`, `execucao.fim_utc`.
- If everything matches: this document says so, and the regenerated company-by-company result (`resultados/sinais_empresa_ano.csv`) goes to the private repository `chiocca-dados-privados`, never to a public place (it has alerts per company), with its SHA-256 registered here and in the inventory.
- If any number does not match: the check stops; the numbers that did not match are reported to Roberto (which, by how much and why, if it can be known) and registered as a finding. Study 1 stays as it was registered, and nothing is replaced.

## Result

- Ran on 2026-12-15, from `2026-12-15T11:49:33+00:00` to `2026-12-15T11:52:13+00:00`.
- The checkout was at the commit and clean, Python imported its code, and the 19 registered files had the registered SHA-256.
- **Stopped before the signals, as the rule requires:** the build asked for 364 ENET versions; 154 were in `dados-brutos` and 210 were not. No version was copied, no signal was computed and no number was compared. The list of the 210 missing versions is in the JSON. Study 1 stays as it was registered, and nothing was replaced.

## Amendment of 2026-12-15 (Roberto's decision), before the second run

The first run stopped at ENET, as the rule requires. The amendment was written and sent in its own commit, before the second run. In Roberto's words (translated; the dates are day/month, as in the original):

> - the inputs are the kept copies: the ones of 07/11 that remained or were recovered; in place of the others, the ones of 23/11; the 154 ENET versions of 23 and 24/11; and the 210 of 15/12
> - what the test shows: whether the copies kept today reproduce every registered number of study 1, and not that the copies of 07/11 would
> - the evidence in favour of the ENET documents not changing: in item 3, ENET document 112049 and the three IPE ones came back with the same bytes. It is evidence, not proof.

- Item 3 is the recovery of the cited documents, of 2026-12-15, which is in the [inventory](raw-data-inventory.md).
- No copy of 2026-11-07 was recovered in the short search of 2026-12-15 (the result is in [BR-18](findings-register.md)): the DFP, FCA and company register inputs are the 29 in the table above, the same as in the first run.
- The 364 ENET versions: the 154 copies of 2026-11-23 and 2026-11-24 and the 210 that were missing in the first run, downloaded on 2026-12-15 by `python -m chiocca.enet_guardado` and kept in `dados-brutos` before running, with the SHA-256 in `data/enet_manifesto.csv`. The path and SHA-256 of each one are in the JSON. The second run only copies versions from this list; if the build asks for another, the check stops again before the signals.
- The rule is the same as in the first run: every leaf of `docs/resultados_numeros.json`, including the hits, must come out exactly the same. If any number differs, the check stops, what differed is reported to Roberto (which, by how much and why), and study 1 stays as it was registered.

## Result of the second run

- Ran on 2026-12-15, from `2026-12-15T18:28:50+00:00` to `2026-12-15T18:40:50+00:00`.
- The checkout was at the commit and clean, Python imported its code, and the 19 registered files had the registered SHA-256.
- The build asked for 364 ENET versions; all of them were in `dados-brutos` and were copied with the SHA-256 checked (the list is in the JSON). After the second build, nothing was left pending.
- **Everything matched:** the 3,884 compared leaves of `docs/resultados_numeros.json` came out the same, with the same type and the same value, including the hits against study 1's answer key.
- The regenerated company-by-company result (`resultados/sinais_empresa_ano.csv`, 9,474 rows, 3,771,882 bytes, SHA-256 `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`) is kept in the private repository `chiocca-dados-privados`, at `estudo-1/2026-12-15/sinais_empresa_ano.csv`, in commit `f006e91`.

## The name-free versions (BR-19, option A)

Roberto's decision in reply to the report of 2026-12-21, evening: the originals of the inputs contain personal data and stay only in `chiocca-dados-privados`; `dados-brutos` keeps the name-free version of each one, with the personal, contact and free-text columns emptied, in the same format (`chiocca/sem_nomes.py`). The monthly check accepts the name-free version through the chain in `docs/auditoria/inventario_dados_brutos.json` (the SHA-256 of the original, the script and the SHA-256 of the name-free version). Before deleting any original from `dados-brutos`, the check ran once with every input through its name-free version (`python -m chiocca.reproducao_estudo_1 conferir-sem-nomes PASTA`), with no other change.

- Ran on 2026-12-22, from `2026-12-22T00:52:56+00:00` to `2026-12-22T01:03:07+00:00`, with the 29 inputs through the name-free version.
- **Everything matched:** the 3,884 compared leaves of `docs/resultados_numeros.json` came out the same, and the company-by-company output came out with the same SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`). No number depends on the emptied columns.

## The privacy correction of the ground truth (BR-19)

As an exception decided by Roberto (item 5 of the reply to the report of 2026-12-21, evening), only the `notas` and `notas_en` columns of line 3 of `data/gabarito_casos.csv` changed: the names of two former officers gave way to the role the note itself cites. No other field or case changed, and no code reads the note columns. It is a privacy correction, with no effect on any number. The study 1 code reads the ground truth from the copy of the run commit; the check ran once with the corrected ground truth placed in that copy before any step (`python -m chiocca.reproducao_estudo_1 conferir-gabarito PASTA`), with the inputs through the name-free versions.

- SHA-256 of the ground truth: before `86660becabec078ac21c88e921f2a1bfc16b04b034db5eb01a37ef12c57b44f3` (the run commit's), after `9592d1e82baff406b6ec55b2357a3d1df5d3e8403f511b460eafdd1d68578c20`.
- Ran on 2026-12-22, from `2026-12-22T03:46:15+00:00` to `2026-12-22T03:59:40+00:00`; the ground truth read in the copy was the corrected one: yes.
- **Everything matched:** the 3,884 compared leaves of `docs/resultados_numeros.json` came out the same, and the company-by-company output came out with the same SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).

## The second privacy correction of the ground truth (BR-19)

As an exception decided by Roberto (item 1 of the reply to the report of 2026-12-22, afternoon), under the same rule of 2026-12-21, the only changes in `data/gabarito_casos.csv` and `data/gabarito_candidatos.csv` were the addresses carrying the signer's name, which now cite the proceeding by number and date (the address is only in the README of `chiocca-dados-privados`), and a commissioner's name in the notes (PT and EN), which gave way to the role the note itself cites. No other field or case changed. It is a privacy correction, with no effect on any number. No freeze record, pre-registration or timestamp carries the SHA-256 of the ground truth.

Who reads the changed columns: `fonte_principal_url` is read only by `chiocca/v2/demonstracao.py` (the case source in the demonstration route and in the site's `demo/indice.json`) and by the screen-test server (`web/tests/tela/servidor.mjs`, only the `americanas` row, which did not change); `fonte_secundaria_url`, `notas` and `notas_en` are read by no code. The study 1 code reads none of them and reads only `data/gabarito_casos.csv`, from the copy of the run commit; the check ran once with the branch's ground truth placed in that copy before any step (`python -m chiocca.reproducao_estudo_1 conferir-trocas-do-gabarito PASTA`), with the inputs through the name-free versions.

- `data/gabarito_casos.csv`: SHA-256 before `9592d1e82baff406b6ec55b2357a3d1df5d3e8403f511b460eafdd1d68578c20` (PR 25's merge), after `8842e2b42ba8edf4aa9ecc64932705231cc7402f7e6da261cc26ea887be0d03c`; 7 fields changed, on lines 5, 16, 22, 26, 34.
- `data/gabarito_candidatos.csv`: SHA-256 before `5e6401099fd89b31a8d83c8bd8f8db6547d5092e6a5f40f91abfc3d3351009df` (PR 25's merge), after `0332ee32734b52840898ef2ad90b0c400014999cd15d03e85fdabfb61a2d06fa`; 7 fields changed, on lines 3, 14, 20, 24, 32.
- Ran on 2026-12-22, from `2026-12-22T21:22:57+00:00` to `2026-12-22T21:36:28+00:00`; the ground truth read in the copy was the corrected one: yes.
- **Everything matched:** the 3,884 compared leaves of `docs/resultados_numeros.json` came out the same, and the company-by-company output came out with the same SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).

## The third correction of the ground truth: the public citation (BR-19)

As an exception decided by Roberto (item 2 of the reply to the report of 2026-12-22, evening), under the same mechanical exception of 2026-12-21, the only change in `data/gabarito_casos.csv` and `data/gabarito_candidatos.csv` was the main source of the two cases whose source the site shows as a citation (`fibam` and `jb_duarte`): the citation now carries only the proceeding by number and the date of the judgment, without the document type and without the internal note about the address, which stays in the BR-19 documents. No other field or case changed; the secondary sources swapped on 2026-12-22 stayed as they were. It is a text correction, with no effect on any number. No freeze record, pre-registration or timestamp carries the SHA-256 of the ground truth.

Who reads the changed column: `fonte_principal_url` is read only by `chiocca/v2/demonstracao.py` (the case source in the site's `demo/indice.json`, also through the gh-pages cited-sources route) and by the screen-test server (`web/tests/tela/servidor.mjs`, only the `americanas` row, which did not change). The study 1 code does not read it and reads only `data/gabarito_casos.csv`, from the copy of the run commit; the check ran once with the branch's ground truth placed in that copy before sending (`python -m chiocca.reproducao_estudo_1 conferir-citacoes-do-gabarito PASTA`), with the inputs through the name-free versions.

- `data/gabarito_casos.csv`: SHA-256 before `8842e2b42ba8edf4aa9ecc64932705231cc7402f7e6da261cc26ea887be0d03c` (the second correction's, commit 4944ba0), after `f6a5d04d460c950e69341b020195ead24fc6b50d5cc1e374e56dadfd14b22df2`; 2 fields changed, on lines 26, 34.
- `data/gabarito_candidatos.csv`: SHA-256 before `0332ee32734b52840898ef2ad90b0c400014999cd15d03e85fdabfb61a2d06fa` (the second correction's, commit 4944ba0), after `7f454cf8c2958a0be2d1a3d62dc905a2fb1ad1655b43c122a6209fb382e7c38e`; 2 fields changed, on lines 24, 32.
- Ran on 2026-12-23, from `2026-12-23T12:24:09+00:00` to `2026-12-23T12:44:56+00:00`; the ground truth read in the copy was the corrected one: yes.
- **Everything matched:** the 3,884 compared leaves of `docs/resultados_numeros.json` came out the same, and the company-by-company output came out with the same SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).
