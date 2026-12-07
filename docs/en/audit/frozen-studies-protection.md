# Phase 0 forensic audit: protection of the frozen studies

> What is frozen, where, how each item is protected, the gaps and the date of each evaluation. Pass 1: the US study in detail and the inventory of the others; pass 2 details the protection of the Brazilian studies, engine v2 and the reader. No sealed list is in the repository, and the audit does not try to recover or describe them.

## 1. The US study

| What | Where | Protection |
| --- | --- | --- |
| Registered text | `docs/pre-registro-eua.md` and `docs/en/us-preregistration.md` (registration `a527b9e`) | timestamp `docs/carimbos/eua-registro.txt` (three Bitcoin attestations, checked); test that the text equals the generator's output and of the text's SHA-256 in the timestamp (`tests/test_eua_fase0.py`) |
| Study code (40 files of the import closure, including the frozen functions of v1, v2 and `secundaria.py`), the hand-worked example and its JSON, the DFF series, the lock and the Python version | `docs/eua_codigo_congelado.json` (freeze `dd9b662`) | `tests/test_eua_congelado.py` fails on any change and checks that the Brazilian files have the same SHA-256 as in the Brazilian registries; `estudo.confere_congelamento` before reading any data |
| Procedure notes | `docs/eua-notas-de-procedimento.md` and EN (`c276268`) | text equal to the generator's output and to the rules of the frozen code (`tests/test_eua_notas.py`) |
| Result of the single computation | `docs/eua_resultado.json` (`9be6a97`) | timestamp `docs/carimbos/eua-resultado.txt` (three Bitcoin attestations, `ots upgrade` in `a06b1f6`; the test checks the JSON's SHA-256 and the hash of the timestamped file in the `.ots`); tests of the result with aggregates only and of the recorded run, which fail, instead of skipping, if the JSON disappears with the timestamp in place (`45313f9`) |
| Result reports | `docs/eua-resultado.md` and `docs/en/us-results.md` | equal to the generator's output from the JSON (`tests/test_eua_relatorio.py`); same numbers in PT and EN (`tests/test_v2_docs.py`) |
| Refusal of a second run | `chiocca/eua/estudo.py`, `main` | requires `--calculo-unico`, the checked registry and the SEC files downloaded on the day; refuses if the result exists (`test_calculo_unico_so_com_autorizacao`); outside the registries, the refusal by the timestamp (`chiocca/eua/protecao.py`, `8d30ebc`): with the timestamp in the repository, the JSON must exist and have the timestamped SHA-256, and a second computation makes `tests/test_eua_protecao.py` fail in CI |
| Manifest of the SEC files of the computation day | `data/eua_manifesto.csv` | SHA-256 equal to those of the run recorded in the JSON (`test_resultado_so_com_agregados_e_a_execucao_registrada`, `test_manifesto_tem_os_arquivos_da_sec`) |
| Corrected AAER count (after the result, not registered) | `docs/eua_depois_do_resultado.json` and documents (`a32a1a4`) | documents equal to the script's output; registered equal to the result's; refusal of a second count (`tests/test_eua_depois_do_resultado.py`) |
| Audit counts and the EUA-06e split (after the result, not registered) | `docs/eua_depois_do_resultado_contagens.json` and `docs/eua_depois_do_resultado_minoritarios.json` (scripts committed before running) | documents equal to the generator's output (`tests/test_eua_depois_do_resultado.py`) |
| Report generator, scripts and post-result JSON files | `docs/eua_protecao_registro.json` (`f81c772`), with the timestamp as an anchor | `tests/test_eua_protecao.py` fails, never skips, if any of them changes or disappears |
| Company-year table and the day's `submissions.zip` | `resultados/eua/` and `data/eua/edgar/` (outside Git, used by the lab); the durable copy is the one in the private repository `chiocca-dados-privados` (`360bb0a`; the zip in Git LFS) | registered SHA-256 (`docs/eua_depois_do_resultado.json`, manifest and result run), checked on a fresh copy of the private repository on 2026-11-29; the table never goes to a document, a public repository or a public release |

**Gaps (EUA-05 and EUA-10): closed on 2026-11-29.** The day's copy and the company-year table are in the private repository, checked (EUA-05); the 1.6 GB checking copy was deleted after the SHA-256 matched, and the originals remain in `data/eua/` and `resultados/eua/`. The result tests fail, instead of skipping, with the timestamp in place; the refusal of a second computation also applies through the timestamp; and the report generator, the scripts and the post-result JSON files are in a SHA-256 registry (EUA-10, commits `45313f9`, `8d30ebc` and `f81c772`). The frozen `main` does not change: the refusal by the timestamp acts in CI, not inside it.

## 2. Inventory of the other frozen items (detail in pass 2)

| What | Registry or place | Main protection |
| --- | --- | --- |
| Study 1 (pre-registration, amendments and code) | `docs/pre-registro.md`; code in the study 2 registry | the v2 invariant and the existing tests |
| Product seal | `chiocca/v2/lacre.py`, `ULTIMO_EXERCICIO_LIBERADO = 2023`, with the study block | seal tests; the registries keep the seal without the study block |
| Study 2 code (v1) | `docs/estudo_2_codigo_congelado.json` | `tests/test_v2_estudo2_script.py` |
| Study 2 ground truth, part 1 | `docs/estudo_2_gabarito_parte_1_congelado.json`; timestamp `estudo-2-parte-1.txt` | registry test and timestamp |
| Study 2 sealed list (outside the repository) | `docs/estudo_2_lista_lacrada.json`; timestamp `estudo-2-lista.txt` | only the SHA-256 and the timestamp; the list stays with Roberto |
| Engine v2 (code, example, list) | `docs/motor_v2_codigo_congelado.json`; `docs/motor_v2_lista_lacrada.json`; timestamps `motor-v2-registro.txt` and `motor-v2-lista.txt` | `tests/test_v2_motor_v2_congelado.py`, `tests/test_v2_motor_v2_lista_lacrada.py` |
| Reader (f1-1 and f1-2) | `docs/leitor_congelado.json`; `docs/leitor_congelado_f1_2.json` | `tests/test_v2_leitor.py`, `tests/test_v2_leitor_f1_2.py` (with their own rules for the switch and the "up to the measure" check) |

In this pass, a script independent of the tests recomputed the SHA-256 of every file of every registry, and all of them match the current files (EUA-11).

## 3. Evaluation dates

| Evaluation | Date |
| --- | --- |
| US study, single computation | done on 2026-11-29 |
| Study 2, secondary evaluation, with the v2 arm (amendment 5) | in a session from 2027-05-31 |
| Study 2, part 2 ground truth and main evaluation | from 2030-01-01 |
| Engine v2, its own prospective test with fiscal years 2026 | with its own pre-registration, after the 2027 evaluation |

---

## 4. Pass 2: the protection of the Brazilian studies

| Item | Protection | Gap |
| --- | --- | --- |
| Product seal (`ULTIMO_EXERCICIO_LIBERADO = 2023`, maximum date 2024-12-31) | every v2 access goes through `garantir_liberado` or `so_liberados`; `comparativo.leitura_seguinte` refuses t+1 above 2023; the monitor only records metadata and a hash after 2024-12-31 (decision of 2026-11-07) | the study 1 scripts predate the seal; the `montar_base` default reads up to 2025 (BR-01: since 2026-11-30, the `montar_base_ate_2023` entry point and the warning at the top of how-to-reproduce) |
| Study block in `lacre.py` (2024 and 2025 only for the study scripts) | read only by `estudo2/abertura.py` and `motor_v2/abertura.py`; the registries keep the seal without the block | none found |
| Raw files from 2024 on, on disk (DFP 2024 to 2026; FCA 2024 to 2026; FRE and IPE 2024) | versioned manifest since 2026-11-07; read only through the paths above | the protection is by code, not by the absence of the files |
| v1 and study 2 code | `docs/estudo_2_codigo_congelado.json` and the script test | — |
| Engine v2 | registry, hand-worked example, recorded invariant, sealed list and timestamps | the invariant is only redone with the study 1 data (BR-03: the manual job for 2010 to 2023 redid the invariant in all four runs, of 2026-11-30, 2026-12-01 and 2026-12-07, and it matched; the 4th, run 17 at `903e782`, on main, passed entirely, and BR-03 is closed as resolved) |
| Reader | two registries, with the switch rule and the check up to the measure | — |
| Ground truth, part 1 | registry and timestamp | — |

The freeze tests pass in this pass, and the independent script of pass 1 confirmed the SHA-256 of every registered file.
