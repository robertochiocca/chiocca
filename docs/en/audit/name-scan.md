# Scan for names and contacts of natural persons

Roberto's decisions of 2026-12-21: before changing anything, scan what is public for names and contacts of natural persons (name, CPF, personal e-mail or phone). First the working branch, the site (`gh-pages`, including the text of the generated PDFs), `dados-brutos` and `estudo-2-dados` (item 2a); then everything the remote repository has: 14 branches and 32 tags, in the list that comes from the remote itself (reply to the evening report, item 2). This document only says where and how much: file, table, column and number of rows. No name, CPF, e-mail or phone appears here, in the JSON or in the log, and nothing changed in the scanned places. Generated from `docs/auditoria/varredura_de_nomes.json` by `python -m chiocca.varredura_de_nomes --documentos`; the scan (`python -I -m chiocca.varredura_de_nomes varrer`) ran on 2026-12-21 and 2026-12-22.

## How it was done

- Everything through Git and read-only: no file that was read was written.
- **The places:** all branches and all tags of the remote, in the list from the remote itself (`git ls-remote`). In each tag, the content of the commit, which is what goes into the release's automatic zip. Each file (blob) was read only once, even if it is in many places. The four places scanned on 2026-12-21 were not scanned again and stay at the commit of that day; what that day's report called `main` is the working branch (`claude/zen-ride-miwbut`, at commit `9a6e04e`), and here it takes that name; GitHub's `main` was scanned separately, on 2026-12-22. The release attachments were checked by the SHA-256 GitHub gives, against the scanned files.
- In the CVM zips, each table through the versioned reader with the seal (`chiocca.v2.tabelas_cvm`): the zips of sealed fiscal years were not opened and are in the section on what was not scanned: under the seal rule, the DFP and ITR zips from 2024 on and the FCA, FRE and IPE zips from 2025 on are never opened. In the FCA, FRE and IPE of 2024 and earlier, rows filed after 2024-12-31 were dropped right after reading, before any count (in the IPE index, by the filing date). The counts are of rows filed up to 2024-12-31; the file has more rows, not read. The company register has no versions and was read in full.
- **The 2024 FCA.** The first run, of 2026-12-21, opened both copies of `fca_cia_aberta_2024.zip` (in `dados-brutos` and in `estudo-2-dados`) through the versioned reader, reading only the rows filed up to 2024-12-31 and counting only the person fields. It stayed within the true seal: the CLAUDE.md rule, which said the DFP and FCA zips from 2024 on are never opened, was wrong and was corrected on 2026-12-21 (only the DFP and ITR ones). The second run, of the same day, followed the wrong rule and did not open the 2024 FCA; the numbers of the first were discarded, and the count of the 2024 FCA, with the rows up to 2024-12-31, was redone on 2026-12-22 and is the one here (the names of the 2024 FCA have been in the known-name detector since then).
- **Person columns:** the name, CPF, e-mail and phone columns of natural persons in each table (a fixed list in the code, `REGRAS`); a row counts if the field is filled. In columns that hold a natural or legal person (shareholder, related party, related person, auditor), only the natural-person rows: type "PF" or, with no type, an 11-digit document (CPF). Rows with no type and no document count separately, as undetermined. Address, date of birth and professional experience are not person columns (the rule speaks of name, CPF, e-mail and phone).
- **Free text:** in the other columns with letters (except company-name columns) and in text, JSON, PDF and docx files. Six signals: known name (a word sequence equal to the full name, with two words or more, of one of the 31,256 (2026-12-21) and 31,319 (2026-12-22) natural persons in the name columns above, except 767 and 767 that also appear inside a company name or in a value of a category column, such as job titles: a floor, because a name written another way, of a person not in the data or that is also a company name is not found), possible name (the reader's name detector, which errs on the side of flagging and also counts names of places, institutions and cited authors: a ceiling), CPF, e-mail (personal or the company's, not distinguished), phone (likewise) and CRC registration (the signature of an accountant or an audit firm). In files, the unit is the line (in JSON, the text field; in PDF, the line of the extracted text); in tables, the table row.
- The name of the project's author (Roberto Chiocca), who signs the project's direction by his own decision, does not count as a finding; the files where it appears count separately.

## Places

One place per row: CVM files scanned, with person data and not opened (seal); then the other files with each signal and with the author's name (not a finding). The last column says whether the place has person data: a CVM file with a filled person column, a known name or a CPF, or another file with a known name. CPF, e-mail, phone and CRC outside the CVM data need a diagnosis by hand (in the working branch, on 2026-12-21, they were example numbers and synthetic test addresses).

| Place | Type | Commit | Scanned on | CVM scanned | CVM with person | CVM not opened | Known name | Possible name | CPF | E-mail | Phone | CRC | Author | Person data |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| claude/zen-ride-miwbut | branch | `9a6e04e` | 2026-12-21 | 0 | 0 | 0 | 3 | 534 | 3 | 7 | 0 | 12 | 27 | **yes** |
| dados-brutos | branch | `af7578b` | 2026-12-21 | 65 | 65 | 5 | 87 | 441 | 0 | 0 | 0 | 94 | 0 | **yes** |
| estudo-2-dados | branch | `6d79c1b` | 2026-12-21 | 2 | 2 | 3 | 0 | 50 | 0 | 0 | 0 | 0 | 0 | **yes** |
| gh-pages | branch | `3bc7daa` | 2026-12-21 | 0 | 0 | 0 | 0 | 1,304 | 0 | 0 | 0 | 0 | 0 | no |
| claude/new-session-jviosu | branch | `6133996` | 2026-12-22 | 0 | 0 | 0 | 3 | 294 | 3 | 1 | 0 | 10 | 23 | **yes** |
| congelamento-v2 | branch | `6cc1d5f` | 2026-12-22 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **yes** |
| congelamento-v3 | branch | `99237fc` | 2026-12-22 | 0 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 3 | **yes** |
| congelamento-v4 | branch | `76d72e9` | 2026-12-22 | 0 | 0 | 0 | 3 | 23 | 0 | 0 | 0 | 0 | 3 | **yes** |
| congelamento-v5 | branch | `bdcfac3` | 2026-12-22 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 6 | **yes** |
| congelamento-v6 | branch | `0371868` | 2026-12-22 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 8 | **yes** |
| congelamento-v7 | branch | `69b0921` | 2026-12-22 | 0 | 0 | 0 | 3 | 45 | 0 | 0 | 0 | 0 | 8 | **yes** |
| congelamento-v8 | branch | `0a2828c` | 2026-12-22 | 0 | 0 | 0 | 3 | 55 | 0 | 0 | 0 | 0 | 8 | **yes** |
| estudo-1-final | branch | `8c9a823` | 2026-12-22 | 0 | 0 | 0 | 3 | 63 | 0 | 0 | 0 | 0 | 8 | **yes** |
| main | branch | `ceb4f92` | 2026-12-22 | 0 | 0 | 0 | 3 | 462 | 3 | 4 | 0 | 12 | 25 | **yes** |
| tags/auditoria-br-03 | tag | `80dd2f9` | 2026-12-22 | 0 | 0 | 0 | 3 | 415 | 3 | 2 | 0 | 12 | 23 | **yes** |
| tags/auditoria-fase-0 | tag | `78e9ac2` | 2026-12-22 | 0 | 0 | 0 | 3 | 337 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/confirmacao-eua-rascunho | tag | `b9ac4ef` | 2026-12-22 | 0 | 0 | 0 | 3 | 446 | 3 | 3 | 0 | 12 | 23 | **yes** |
| tags/estudo-1 | tag | `8c9a823` | 2026-12-22 | 0 | 0 | 0 | 3 | 63 | 0 | 0 | 0 | 0 | 8 | **yes** |
| tags/estudo-2-lista-lacrada | tag | `aef83bb` | 2026-12-22 | 0 | 0 | 0 | 3 | 261 | 3 | 0 | 0 | 10 | 22 | **yes** |
| tags/estudo-2-pre-abertura | tag | `3da9de3` | 2026-12-22 | 0 | 0 | 0 | 3 | 260 | 3 | 0 | 0 | 10 | 22 | **yes** |
| tags/eua-congelado | tag | `998c024` | 2026-12-22 | 0 | 0 | 0 | 3 | 311 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/eua-pre-registro | tag | `f4761cf` | 2026-12-22 | 0 | 0 | 0 | 3 | 300 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/eua-resultado | tag | `043f60f` | 2026-12-22 | 0 | 0 | 0 | 3 | 316 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/laboratorio-eua | tag | `903e782` | 2026-12-22 | 0 | 0 | 0 | 3 | 397 | 3 | 2 | 0 | 10 | 23 | **yes** |
| tags/mapa-do-dinheiro | tag | `ceb4f92` | 2026-12-22 | 0 | 0 | 0 | 3 | 462 | 3 | 4 | 0 | 12 | 25 | **yes** |
| tags/motor-v2-congelado | tag | `0470a54` | 2026-12-22 | 0 | 0 | 0 | 3 | 287 | 3 | 0 | 0 | 10 | 23 | **yes** |
| tags/motor-v2-lista-lacrada | tag | `000a80e` | 2026-12-22 | 0 | 0 | 0 | 3 | 294 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/motor-v2-pre-registro | tag | `35ae03c` | 2026-12-22 | 0 | 0 | 0 | 3 | 277 | 3 | 0 | 0 | 10 | 23 | **yes** |
| tags/pre-registro-v1 | tag | `1e00ac0` | 2026-12-22 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **yes** |
| tags/pre-registro-v2 | tag | `6cc1d5f` | 2026-12-22 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **yes** |
| tags/pre-registro-v3 | tag | `99237fc` | 2026-12-22 | 0 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 3 | **yes** |
| tags/pre-registro-v4 | tag | `76d72e9` | 2026-12-22 | 0 | 0 | 0 | 3 | 23 | 0 | 0 | 0 | 0 | 3 | **yes** |
| tags/pre-registro-v5 | tag | `bdcfac3` | 2026-12-22 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 6 | **yes** |
| tags/pre-registro-v6 | tag | `0371868` | 2026-12-22 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 8 | **yes** |
| tags/pre-registro-v7 | tag | `69b0921` | 2026-12-22 | 0 | 0 | 0 | 3 | 45 | 0 | 0 | 0 | 0 | 8 | **yes** |
| tags/pre-registro-v8 | tag | `0a2828c` | 2026-12-22 | 0 | 0 | 0 | 3 | 55 | 0 | 0 | 0 | 0 | 8 | **yes** |
| tags/v2.0.0-alpha.1 | tag | `0100fe2` | 2026-12-22 | 0 | 0 | 0 | 3 | 129 | 0 | 0 | 0 | 0 | 15 | **yes** |
| tags/v2.0.0-alpha.10 | tag | `1fb2c9b` | 2026-12-22 | 0 | 0 | 0 | 3 | 299 | 3 | 1 | 0 | 10 | 23 | **yes** |
| tags/v2.0.0-alpha.2 | tag | `a65a0a5` | 2026-12-22 | 0 | 0 | 0 | 3 | 129 | 0 | 0 | 0 | 0 | 15 | **yes** |
| tags/v2.0.0-alpha.3 | tag | `7404cca` | 2026-12-22 | 0 | 0 | 0 | 3 | 153 | 0 | 0 | 0 | 1 | 17 | **yes** |
| tags/v2.0.0-alpha.4 | tag | `898f2b3` | 2026-12-22 | 0 | 0 | 0 | 3 | 169 | 0 | 0 | 0 | 1 | 17 | **yes** |
| tags/v2.0.0-alpha.5 | tag | `05c45d6` | 2026-12-22 | 0 | 0 | 0 | 3 | 169 | 0 | 0 | 0 | 1 | 17 | **yes** |
| tags/v2.0.0-alpha.6 | tag | `2fe9990` | 2026-12-22 | 0 | 0 | 0 | 3 | 208 | 3 | 0 | 0 | 7 | 17 | **yes** |
| tags/v2.0.0-alpha.7 | tag | `f6f9167` | 2026-12-22 | 0 | 0 | 0 | 3 | 215 | 3 | 0 | 0 | 7 | 17 | **yes** |
| tags/v2.0.0-alpha.8 | tag | `ddab3ea` | 2026-12-22 | 0 | 0 | 0 | 3 | 249 | 3 | 0 | 0 | 10 | 17 | **yes** |
| tags/v2.0.0-alpha.9 | tag | `99446ed` | 2026-12-22 | 0 | 0 | 0 | 3 | 268 | 3 | 0 | 0 | 10 | 23 | **yes** |

## CVM data: person columns

Rows with the field filled, by table and column, summed over the files in each place (each year's file and each copy count). The file-by-file list is in the JSON.

| Place | Table | Column | Type | Files | Rows | Undetermined |
| --- | --- | --- | --- | ---: | ---: | ---: |
| dados-brutos | `cad_cia_aberta` | `DDD_FAX_RESP` | telefone | 2 | 3,513 | — |
| dados-brutos | `cad_cia_aberta` | `DDD_TEL_RESP` | telefone | 2 | 5,214 | — |
| dados-brutos | `cad_cia_aberta` | `EMAIL_RESP` | email | 2 | 3,586 | — |
| dados-brutos | `cad_cia_aberta` | `FAX_RESP` | telefone | 2 | 2,435 | — |
| dados-brutos | `cad_cia_aberta` | `RESP` | nome | 2 | 5,222 | — |
| dados-brutos | `cad_cia_aberta` | `TEL_RESP` | telefone | 2 | 5,212 | — |
| dados-brutos | `fca_cia_aberta_auditor` | `Auditor` | nome | 16 | 27 | 121 |
| dados-brutos | `fca_cia_aberta_auditor` | `CPF_CNPJ_Auditor` | cpf | 10 | 27 | 0 |
| dados-brutos | `fca_cia_aberta_auditor` | `CPF_Responsavel_Tecnico` | cpf | 17 | 11,688 | — |
| dados-brutos | `fca_cia_aberta_auditor` | `Responsavel_Tecnico` | nome | 17 | 14,311 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Contato` | nome | 16 | 9,094 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Fax` | telefone | 16 | 7,166 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Telefone` | telefone | 16 | 9,036 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Email` | email | 16 | 9,013 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Fax` | telefone | 16 | 7,117 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Telefone` | telefone | 16 | 9,036 | — |
| dados-brutos | `fca_cia_aberta_dri` | `CPF_Responsavel` | cpf | 17 | 14,251 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Fax` | telefone | 16 | 10,285 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Telefone` | telefone | 17 | 14,215 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Email` | email | 17 | 14,220 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Fax` | telefone | 16 | 10,222 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Responsavel` | nome | 17 | 14,251 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Telefone` | telefone | 17 | 14,214 | — |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `CPF` | cpf | 15 | 116,030 | — |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Nome` | nome | 15 | 119,340 | — |
| dados-brutos | `fre_cia_aberta_auditor` | `Auditor` | nome | 15 | 56 | 16,887 |
| dados-brutos | `fre_cia_aberta_auditor` | `CPF_Auditor` | cpf | 15 | 56 | 0 |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `CPF_Responsavel_Tecnico` | cpf | 14 | 18,041 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `DDD_Telefone` | telefone | 14 | 17,606 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Email` | email | 14 | 17,135 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Fax` | telefone | 14 | 14,572 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Responsavel_Tecnico` | nome | 14 | 18,506 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Telefone` | telefone | 14 | 17,591 | — |
| dados-brutos | `fre_cia_aberta_membro_comite` | `CPF` | cpf | 15 | 42,370 | — |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Nome` | nome | 15 | 45,041 | — |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Acionista` | nome | 15 | 102,992 | 134,999 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Acionista_Relacionado` | nome | 15 | 1,614 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Acionista` | cpf | 15 | 93,723 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Acionista_Relacionado` | cpf | 15 | 149 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Representante_legal` | cpf | 9 | 3,667 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Representante_Legal` | nome | 9 | 6,610 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `CPF_Administrador` | cpf | 15 | 16,239 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `CPF_Pessoa_Relacionada` | cpf | 15 | 16,158 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Nome_Administrador` | nome | 15 | 16,357 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Nome_Pessoa_Relacionada` | nome | 15 | 16,357 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `CPF_Administrador` | cpf | 15 | 119,451 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Documento_Pessoa_Relacionada` | cpf | 15 | 1,082 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Nome_Administrador` | nome | 15 | 122,666 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Nome_Pessoa_Relacionada` | nome | 15 | 1,550 | 0 |
| dados-brutos | `fre_cia_aberta_responsavel` | `Nome_Responsavel` | nome | 15 | 16,073 | — |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Documento_Parte_Relacionada` | cpf | 7 | 1,210 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Parte_Relacionada` | nome | 15 | 3,651 | 84,554 |
| estudo-2-dados | `cad_cia_aberta` | `DDD_FAX_RESP` | telefone | 1 | 1,756 | — |
| estudo-2-dados | `cad_cia_aberta` | `DDD_TEL_RESP` | telefone | 1 | 2,606 | — |
| estudo-2-dados | `cad_cia_aberta` | `EMAIL_RESP` | email | 1 | 1,792 | — |
| estudo-2-dados | `cad_cia_aberta` | `FAX_RESP` | telefone | 1 | 1,217 | — |
| estudo-2-dados | `cad_cia_aberta` | `RESP` | nome | 1 | 2,610 | — |
| estudo-2-dados | `cad_cia_aberta` | `TEL_RESP` | telefone | 1 | 2,605 | — |
| estudo-2-dados | `fca_cia_aberta_auditor` | `CPF_Responsavel_Tecnico` | cpf | 1 | 356 | — |
| estudo-2-dados | `fca_cia_aberta_auditor` | `Responsavel_Tecnico` | nome | 1 | 1,019 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `CPF_Responsavel` | cpf | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `DDD_Telefone` | telefone | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Email` | email | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Responsavel` | nome | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Telefone` | telefone | 1 | 995 | — |

## CVM data: free text

Rows with each signal in the free-text columns, summed the same way; only columns with a known name, CPF, e-mail or phone.

| Place | Table | Column | Files | Known name | Possible name | CPF | E-mail | Phone | CRC |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dados-brutos | `cad_cia_aberta` | `EMAIL` | 2 | 64 | 0 | 0 | 3,535 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO` | 2 | 8 | 4,956 | 0 | 0 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO_RESP` | 2 | 6 | 4,774 | 0 | 0 | 0 | 0 |
| dados-brutos | `dfp_cia_aberta_parecer` | `TXT_PARECER_DECL` | 16 | 12,624 | 49,162 | 1,133 | 25 | 126 | 10,581 |
| dados-brutos | `fca_cia_aberta_canal_divulgacao` | `Canal_Divulgacao` | 6 | 0 | 5,183 | 0 | 17 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Logradouro` | 13 | 17 | 6,923 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_dri` | `Logradouro` | 16 | 19 | 12,421 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Email` | 17 | 502 | 0 | 0 | 23,391 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Logradouro` | 16 | 42 | 20,755 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_escriturador` | `Email` | 17 | 250 | 0 | 0 | 7,869 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_geral` | `Pagina_Web` | 9 | 6 | 0 | 0 | 8 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Complemento_Cargo_Eletivo_Ocupado` | 4 | 5 | 3,897 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Experiencia_Profissional` | 15 | 37,124 | 115,271 | 1,508 | 29 | 13 | 589 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Outro_Cargo_Funcao` | 14 | 698 | 18,297 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Prazo_Mandato` | 1 | 1 | 118 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Profissao` | 1 | 1 | 1,558 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_ativo_imobilizado` | `Descricao_Bem_Ativo` | 6 | 11 | 42,662 | 0 | 0 | 0 | 6 |
| dados-brutos | `fre_cia_aberta_ativo_intangivel` | `Consequencia_Perda_Direito` | 2 | 0 | 546 | 0 | 2 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_ativo_intangivel` | `Descricao_Ativo` | 4 | 0 | 36,919 | 0 | 2 | 2 | 12 |
| dados-brutos | `fre_cia_aberta_auditor` | `Justificativa_Substituicao` | 15 | 46 | 2,837 | 31 | 2 | 0 | 5 |
| dados-brutos | `fre_cia_aberta_auditor` | `Remuneracao_Auditor` | 2 | 2 | 385 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_auditor` | `Servico_Contratado` | 8 | 8 | 4,279 | 5 | 1 | 5 | 3 |
| dados-brutos | `fre_cia_aberta_capital_social_aumento` | `Criterio_Determinacao_Preco_Emissao` | 1 | 1 | 364 | 0 | 0 | 0 | 1 |
| dados-brutos | `fre_cia_aberta_capital_social_aumento` | `Forma_Integralizacao` | 13 | 54 | 2,831 | 16 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_capital_social_reducao` | `Forma_Restituicao` | 6 | 16 | 128 | 10 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_capital_social_reducao` | `Razao_Reducao` | 3 | 3 | 96 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_grupo_economico_reestruturacao` | `Descricao_Operacao` | 7 | 358 | 7,826 | 16 | 0 | 0 | 4 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Descricao_Outros_Comites` | 2 | 2 | 3,207 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Experiencia_Profissional` | 13 | 8,762 | 25,445 | 95 | 3 | 3 | 150 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Outro_Cargo_Funcao` | 13 | 321 | 17,410 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Caracteristicas_Valores_Mobiliarios_Divida` | 14 | 82 | 18,948 | 10 | 26 | 30 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Descricao_Restricao_Circulacao` | 1 | 1 | 624 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Outras_Caracteristicas_Relevantes` | 15 | 41 | 12,857 | 7 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_participacao_sociedade` | `Descricao_Atividades` | 7 | 7 | 9,587 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_plano_recompra` | `Outras_Caracteristicas_Importantes` | 3 | 3 | 418 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao` | `Principais_Caracteristicas` | 6 | 1 | 2,079 | 0 | 14 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao` | `Vedacao_Procedimentos_Fiscalizacao` | 12 | 1 | 3,795 | 0 | 19 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao_cargo` | `Cargo_Pessoa_Vinculada` | 13 | 122 | 4,188 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Cargo_Pessoa_Relacionada` | 9 | 27 | 2,652 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Observacao` | 2 | 6 | 249 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Cargo_Administrador` | 11 | 31 | 29,488 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Cargo_Pessoa_Relacionada` | 15 | 305 | 29,028 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Observacao` | 15 | 1,569 | 7,661 | 4 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_maxima_minima_media` | `Observacao` | 13 | 177 | 5,764 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_total_orgao` | `Descricao_Outros_Remuneracoes_Fixas` | 1 | 1 | 218 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_total_orgao` | `Observacao` | 12 | 232 | 10,626 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Duracao_Transacao` | 5 | 5 | 834 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Especificacao_Posicao_Contratual_Emissor` | 3 | 3 | 690 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Garantia_Seguro` | 14 | 172 | 7,335 | 34 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Montante_Interesse_Parte_Relacionada` | 7 | 9 | 661 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Natureza_Razao_Operacao` | 15 | 80 | 18,108 | 0 | 0 | 0 | 9 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Objeto_Contrato` | 15 | 307 | 46,761 | 19 | 0 | 0 | 53 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Relacao_Emissor` | 15 | 1,795 | 18,545 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Rescisao` | 9 | 13 | 6,258 | 0 | 0 | 0 | 0 |
| dados-brutos | `ipe_cia_aberta` | `Assunto` | 15 | 2,844 | 227,820 | 12 | 2 | 0 | 108 |
| estudo-2-dados | `cad_cia_aberta` | `EMAIL` | 1 | 32 | 0 | 0 | 1,766 | 0 | 0 |
| estudo-2-dados | `cad_cia_aberta` | `LOGRADOURO` | 1 | 4 | 2,477 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `cad_cia_aberta` | `LOGRADOURO_RESP` | 1 | 3 | 2,386 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_canal_divulgacao` | `Canal_Divulgacao` | 1 | 0 | 708 | 0 | 4 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_dri` | `Logradouro` | 1 | 1 | 946 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_endereco` | `Email` | 1 | 18 | 0 | 0 | 1,447 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_endereco` | `Logradouro` | 1 | 4 | 1,372 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_escriturador` | `Email` | 1 | 2 | 0 | 0 | 530 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_geral` | `Pagina_Web` | 1 | 1 | 0 | 0 | 0 | 0 | 0 |

## Not scanned (seal)

Zips of sealed fiscal years, kept without opening; the reader refuses them before opening. By file type, they have the same tables as the scanned years.

| Place | File | Bytes |
| --- | --- | ---: |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2024.zip` | 13,397,597 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2025.zip` | 12,898,422 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2026.zip` | 243,348 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2025.zip` | 383,613 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2026.zip` | 364,798 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2024.zip` | 13,397,608 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2025.zip` | 12,863,177 |
| estudo-2-dados | `brutos/fca_cia_aberta_2025.zip` | 383,613 |

## Other files

Files with a known name, CPF, e-mail, phone or CRC (other than the CVM data above; the possible name, which is a ceiling, is only in the table of places). In the data places and the site, the table groups by folder, replacing numbers with `N`. A row joins the places where the same file (or group) has the same counts; the file-by-file and place-by-place list is in the JSON.

| File or group | Places | Files | Unit | Known name | CPF | E-mail | Phone | CRC |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| `brutos/N-N-N/enet/N_con.csv` | dados-brutos | 3 | lines | 0 | 0 | 0 | 0 | 18 |
| `brutos/N-N-N/enet_N_relatorio.txt` | dados-brutos | 1 | lines | 1 | 0 | 0 | 0 | 1 |
| `brutos/N-N-N/resolNconsolid.docx` | dados-brutos | 1 | paragraphs | 17 | 0 | 0 | 0 | 0 |
| `chiocca/v2/armazem.py` | 24 places | 1 | lines | 0 | 0 | 0 | 0 | 1 |
| `chiocca/v2/leitor/nomes.py` | 21 places | 1 | lines | 0 | 1 | 0 | 0 | 0 |
| `cvm/enet/textos/N-N-N/enet_N_relatorio.txt` | dados-brutos | 91 | lines | 89 | 0 | 0 | 0 | 176 |
| `data/gabarito_casos.csv` | 43 places | 1 | lines | 1 | 0 | 0 | 0 | 0 |
| `docs/en/reconnaissance.md` | 38 places | 1 | lines | 1 | 0 | 0 | 0 | 0 |
| `docs/en/us-lab.md` | 5 places | 1 | lines | 0 | 0 | 0 | 0 | 1 |
| `docs/laboratorio-eua.md` | 5 places | 1 | lines | 0 | 0 | 0 | 0 | 1 |
| `docs/reconhecimento.md` | 38 places | 1 | lines | 1 | 0 | 0 | 0 | 0 |
| `tests/leitor/casos/desenvolvimento/d13_cpf.json` | 21 places | 1 | text fields | 0 | 2 | 0 | 0 | 0 |
| `tests/leitor/casos/guardados/g10_parecer_incerteza_continuidade.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g11_parecer_com_ressalva_e_enfase.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g12_parecer_formato_antigo_com_ressalva.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g13_parecer_negativa_de_opiniao.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g14_parecer_adverso.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g20_documento_completo.json` | 21 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h19_parecer_com_ressalva_e_dois_paa.json` | 19 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h20_parecer_sem_ressalva_com_enfases.json` | 19 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h22_documento_completo_com_tabela_formulario_e_parecer.json` | 19 places | 1 | text fields | 0 | 0 | 0 | 0 | 1 |
| `tests/test_confirmacao_eua_registro.py` | claude/zen-ride-miwbut, main, tags/confirmacao-eua-rascunho, tags/mapa-do-dinheiro | 1 | lines | 0 | 0 | 1 | 0 | 0 |
| `tests/test_eua_fase0.py` | 13 places | 1 | lines | 0 | 0 | 1 | 0 | 0 |
| `tests/test_inventario_dados_brutos.py` | claude/zen-ride-miwbut | 1 | lines | 0 | 0 | 1 | 0 | 0 |
| `tests/test_laboratorio_procedencia.py` | 6 places | 1 | lines | 0 | 0 | 1 | 0 | 0 |
| `tests/test_mapa_dos_arquivos.py` | claude/zen-ride-miwbut | 1 | lines | 0 | 0 | 1 | 0 | 0 |
| `tests/test_relatorio_de_sessao.py` | claude/zen-ride-miwbut | 1 | lines | 0 | 0 | 4 | 0 | 0 |
| `tests/test_scripts_envia.py` | claude/zen-ride-miwbut, main, tags/mapa-do-dinheiro | 1 | lines | 0 | 0 | 2 | 0 | 0 |
| `tests/test_v2_leitor.py` | 21 places | 1 | lines | 0 | 1 | 0 | 0 | 0 |

## Releases

32 releases, one per tag. Each release's automatic zip is the content of the tag, scanned above. Only releases with attachments appear here: each attachment and the scanned file with the same SHA-256.

| Release | Attachment | Bytes | Same as |
| --- | --- | ---: | --- |
| v2.0.0-alpha.2 | `americanas_2021_em_2022-04-30_en.1.pdf` | 18,370 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2022-04-30_en.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2022-04-30_pt.1.pdf` | 18,221 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2022-04-30_pt.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2024-12-31_en.1.pdf` | 42,796 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2024-12-31_en.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2024-12-31_pt.1.pdf` | 41,429 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2024-12-31_pt.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2022-04-30_en.pdf` | 17,820 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2022-04-30_en.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2022-04-30_pt.pdf` | 17,641 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2022-04-30_pt.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2024-12-31_en.pdf` | 42,245 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2024-12-31_en.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2024-12-31_pt.pdf` | 40,848 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2024-12-31_pt.pdf` |

## The branches, main's history and the PRs

Whether each branch's commit is in `main`'s history (so deleting the branch removes nothing public, because `main` keeps the same commits) and the PRs that came from it. Of the 32 tags, 32 are in `main`'s history.

| Branch | Commit | In main's history | PRs from it |
| --- | --- | --- | --- |
| claude/zen-ride-miwbut | `9a6e04e` | no | #16, #17, #18, #19, #20, #21, #22, #23, #24 |
| dados-brutos | `af7578b` | no | — |
| estudo-2-dados | `6d79c1b` | no | — |
| gh-pages | `3bc7daa` | no | — |
| claude/new-session-jviosu | `6133996` | yes | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14, #15 |
| congelamento-v2 | `6cc1d5f` | yes | — |
| congelamento-v3 | `99237fc` | yes | — |
| congelamento-v4 | `76d72e9` | yes | — |
| congelamento-v5 | `bdcfac3` | yes | — |
| congelamento-v6 | `0371868` | yes | — |
| congelamento-v7 | `69b0921` | yes | — |
| congelamento-v8 | `0a2828c` | yes | — |
| estudo-1-final | `8c9a823` | yes | — |
| main | `ceb4f92` | yes | — |

## The new history of `dados-brutos` (2026-12-25)

As Roberto's exception to the never-rewrite rule, for this branch only and that time only, the history of `dados-brutos` was remade on 2026-12-25 without the 167 originals with personal data (BR-19, in the [findings register](findings-register.md)). Before the push, the same scan ran over the 11 new commits in full, file by file, and over their messages, with the 31,319 known names: no filled person column and no known name, CPF, e-mail or phone. The files with CRC are ENET tables with the account "Repasse CRC ao Governo" (a transfer to the state government), which is not an accountant's registration. The possible name is a ceiling and marks account names.

The `dados-brutos` in the table of places was scanned at commit `af7578b`, from before the rewrite, which is no longer in the branch; `c670ef6` took its place.

| Old commit | New commit | Files before | Files after | CVM scanned | CVM with person | Known name | Possible name | CPF | E-mail | Phone | CRC | Signals in the message |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `939c2fb` | `2334bbf` | 231 | 160 | 0 | 0 | 0 | 141 | 0 | 0 | 0 | 1 | 0 |
| `a3837c1` | `fd5714e` | 232 | 160 | 0 | 0 | 0 | 141 | 0 | 0 | 0 | 1 | 0 |
| `c7eb794` | `5fec1e8` | 232 | 160 | 0 | 0 | 0 | 142 | 0 | 0 | 0 | 1 | 0 |
| `ebda3ff` | `a119a3b` | 442 | 370 | 0 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `f375369` | `180fa65` | 442 | 370 | 0 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `c03ff57` | `4f9cf01` | 444 | 372 | 0 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `d3cf4a6` | `350c7a7` | 540 | 373 | 0 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `af7578b` | `c670ef6` | 542 | 375 | 0 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `cc37cce` | `da2b2ab` | 571 | 404 | 29 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `35cf354` | `610a938` | 404 | 404 | 29 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |
| `deb3bf7` | `2aa2ebc` | 404 | 404 | 29 | 0 | 0 | 344 | 0 | 0 | 0 | 3 | 0 |

## Who cites the places with person data

For each place with person data: the registries (freezes, sealed lists, timestamps, pre-registrations and amendments, in the working branch) and the releases that cite the place's name, the paths of the files with person data or only their SHA-256. For the SHA-256, the data files and documents those registries cite by path (such as the study 2 manifest, registered by the sealed list) also count. The name is searched as a word: "main" also counts when the text uses the English word. One row joins the places with the same citations.

| Places | Files with person data | Cite the name | Cite the paths | Cite the SHA-256 |
| --- | ---: | --- | --- | --- |
| claude/new-session-jviosu, claude/zen-ride-miwbut, congelamento-v4, congelamento-v5, congelamento-v6, congelamento-v7, congelamento-v8, tags/auditoria-br-03, tags/auditoria-fase-0, tags/confirmacao-eua-rascunho, tags/estudo-2-lista-lacrada, tags/estudo-2-pre-abertura, tags/eua-congelado, tags/eua-pre-registro, tags/mapa-do-dinheiro, tags/motor-v2-congelado, tags/motor-v2-lista-lacrada, tags/motor-v2-pre-registro, tags/pre-registro-v4, tags/pre-registro-v5, tags/pre-registro-v6, tags/pre-registro-v7, tags/pre-registro-v8, tags/v2.0.0-alpha.10, tags/v2.0.0-alpha.2, tags/v2.0.0-alpha.3, tags/v2.0.0-alpha.5, tags/v2.0.0-alpha.6, tags/v2.0.0-alpha.7, tags/v2.0.0-alpha.8, tags/v2.0.0-alpha.9 | 3 | none | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| congelamento-v2, congelamento-v3, tags/pre-registro-v1, tags/pre-registro-v2, tags/pre-registro-v3 | 1 | none | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| dados-brutos | 152 | none | none | `data/estudo_2_manifesto.csv`, `data/manifesto_brutos.csv`, `docs/ipe_numeros.json` |
| estudo-1-final, tags/estudo-1 | 3 | `releases/v2.0.0-alpha.1` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| estudo-2-dados | 2 | `docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`, `docs/pre-registro-estudo-2.md`, `releases/estudo-2-lista-lacrada` | none | `data/estudo_2_manifesto.csv` |
| main | 3 | `releases/laboratorio-eua`, `releases/pre-registro-v5` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| tags/eua-resultado, tags/laboratorio-eua | 3 | `docs/pre-registro-confirmacao-eua-rascunho.md` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| tags/v2.0.0-alpha.1 | 3 | `releases/v2.0.0-alpha.2` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
| tags/v2.0.0-alpha.4 | 3 | `releases/v2.0.0-alpha.5` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | none |
