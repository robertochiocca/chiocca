# Sources

*English version of [`docs/fontes.md`](../fontes.md). If the two ever differ, the Portuguese file prevails.*

External facts used by the project, with URL and date consulted (rule 3 of `PROMPT.md`).

## Phase 0 · reconnaissance · consulted on 2026-11-05, from 02:12 UTC onwards (2026-11-04, 23:12 in Brasília)

All files come from CVM's Open Data Portal. They were downloaded to a temporary folder, outside the repository. "Generated on" is the date the server listing showed when consulted. CVM regenerates these files, so the hash identifies the copy used.

### Data dictionaries

| File | URL | Generated on | SHA-256 |
| --- | --- | --- | --- |
| `meta_dfp_cia_aberta_txt.zip` | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip | 2026-11-01 | `1c0066a38257c11c6f602a6676f00b11095bba0ffe3b4d4220fec912a466342e` |
| `meta_cad_cia_aberta.txt` | https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/META/meta_cad_cia_aberta.txt | 2026-11-04 | `3bb4c788ad8e9cefd024e4d241fcde41270116fd37fb31ad53a4a6984ab43255` |

### Listed company registry

| File | URL | Generated on | SHA-256 |
| --- | --- | --- | --- |
| `cad_cia_aberta.csv` | https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/cad_cia_aberta.csv | 2026-11-04 | `76857def1654defbdd398f5898f2d07cebb7d3e33c93db8ee652b23dd8c9ce59` |

### Registration Form (FCA)

Source of each year's sector (Amendment 5). The 2012 file was downloaded on 2026-11-05 at 02:12 UTC; the others on the same day at 20:43 UTC (17:43 in Brasília). Both 2012 downloads gave the same hash.

Listing: https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/ · URL of each file: `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/fca_cia_aberta_AAAA.zip`

| Year | Generated on | SHA-256 |
| --- | --- | --- |
| 2010 | 2024-03-04 | `9a9b933fa02c96f7cf632dbb1f7b004bb78696c81c989792b1eb60f70b001021` |
| 2011 | 2024-03-04 | `f5c7aaa2a4464b4232a05d77c288d33bca5474edd72199a9295d6fa2a34012e8` |
| 2012 | 2024-03-04 | `ba68b8e8c12b74fc56bf76a75ae582aa53e5adef1d61d940d5191c55b9be2e06` |
| 2013 | 2024-03-04 | `d62ef489d8c1208ef3d41cfd25a093b8fcb5f6b47640e59288aece45d4962cce` |
| 2014 | 2024-03-04 | `1f70b5e3a544535affb47b04a0c60a618bef872bc783e6909940d2e7dad89e3f` |
| 2015 | 2024-03-04 | `74326a566c405d703b56af257c9fade687f112f372ae68b8624719becc8215f2` |
| 2016 | 2024-03-04 | `229b2cfc8c0ac5e60083932381364bbdb6666f028422c13a1ac5f6dccc9e3e6c` |
| 2017 | 2024-03-04 | `48127cf15d8baf4d31b9544b266f9511962db158d591fc9803e335a8ab081d45` |
| 2018 | 2024-03-04 | `b20056b00927c5261ba587b668e52e4cdfe2d989e7d794491b2bb127fbd0a8cd` |
| 2019 | 2024-03-04 | `09f84e5f5485217c8b36f8379c36f718dbdcd6d6908b4e96b68861394e76fe97` |
| 2020 | 2024-12-29 | `ccf2ac081747da9ccefa50349a5494c263763d5dd8bb961565fd2ae64c264b20` |
| 2021 | 2025-12-28 | `65ba4b0225e9b2106901cdf348215933be8affba79925fc71361e2f6818c7999` |
| 2022 | 2026-11-01 | `1cf67f61d3fae38ae09e4bc333c9dada9eb30617abf4128350a23d5b0e4edeea` |
| 2023 | 2026-11-01 | `62b09231d90e9140f1fa17b36432c24e50e80eaf684ba8cdbadc74626b8956a7` |
| 2024 | 2026-11-01 | `fac9d73d0a6bd817aea969db48a71b18471f17d1a283b359f92479c22a2a25d5` |
| 2025 | 2026-11-01 | `a1923e812ae255ea195d91baf30a5771e73cf39b7a03463a139d2883a9be14b9` |
| 2026 | 2026-11-01 | `7cc2ed67a931f1056be04856fb20de2fb5184820bbadb05b82dab5dffb879c2f` |

### DFP (Standardized Financial Statements)

Listing: https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/ · URL of each file: `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_AAAA.zip`

| Year | Generated on | SHA-256 |
| --- | --- | --- |
| 2010 | 2024-08-05 | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` |
| 2011 | 2024-08-05 | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` |
| 2012 | 2024-08-05 | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| 2013 | 2024-08-05 | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| 2014 | 2024-08-05 | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| 2015 | 2024-08-05 | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| 2016 | 2024-08-05 | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| 2017 | 2024-08-05 | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| 2018 | 2024-08-05 | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` |
| 2019 | 2024-08-05 | `bc82a1162b44686e8953b521e3424a5938b6661ff4655f832db4ea9488296a0d` |
| 2020 | 2024-12-29 | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` |
| 2021 | 2025-12-28 | `64b8693b709538a0357c5179ae02231cb380d0000956ee57a873a21d4efda2e4` |
| 2022 | 2026-11-01 | `0a40fd3cf0f151e0e2f8b608426768958324308e3dfc9c462c35d5a212036c9e` |
| 2023 | 2026-11-01 | `76502c1044a51fa688a748aeca1a0325b47c670da99f2c7044e5accdad2c3cca` |
| 2024 | 2026-11-01 | `2071e7908c2d1fa945b21b3d6a982eb41b1550360f19e5185cb5eb6fbf9a8fb9` |
| 2025 | 2026-11-01 | `85f53d6aba99557ebb8a5f8b247c0610973230c1a0f97ab267da2216816a8ab6` |
| 2026 | 2026-11-01 | `0b4f99dca3b8ad5d460fcf1f324381717f8642eafa65827145b6e7280046a4c5` |

### CVM's ENET system (versions of each filing)

- Link format, taken from the `LINK_DOC` column of the DFP index: `http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=<n>&NumeroSequencialDocumento=<n>`.
- Download test run on 2026-11-05 with a company outside the ground truth (DFP 2019, versions 1 and 2). Both downloads arrived truncated in all three attempts, and the contents of the `.dfp` file were not confirmed (see `reconnaissance.md`, part 3).

## 2026-11-05 · authorizations and expanded ground truth (after the freeze)

### CVM's ENET system, second test

- Old-version packages, through the DFP index's `LINK_DOC`: tested on 2026-11-05 at 20:00–21:00 UTC, with curl and with `scripts/fase0/enet_teste.py`. None arrived whole (see `reconnaissance.md`, part 5.4).
- HTML view of each filing: `https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=<n>&CodigoTipoInstituicao=2`. It responded with HTTP 200 for all three filings tested.

### CVM decisions and material fact notices read for `data/gabarito_candidatos.csv`

Consulted on 2026-11-05. Each case in the file carries its main source and, where available, a secondary one. Documents read in full text (PDF):

| Case | Document | URL |
| --- | --- | --- |
| Banco Panamericano | Decision extract, PAS CVM 01/2011 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/012011_Banco_Panamericanocx.pdf |
| Via Varejo | Material fact notice of 2019-12-12 | https://api.mziq.com/mzfilemanager/v2/d/ce9bff9f-fb19-49b9-9588-c4c6b7052c9c/ff43ced3-e5c7-a49a-f33d-57fa4a9fdb4c?origin=1 |
| Taurus | Vote, PAS CVM RJ2014/13977 | decided on 2020-01-28; address only in the private repository's README, because it carries a person's name |
| OGX | Decision extract, PAS CVM RJ2014/12838 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ201412838__COMPLETO.pdf |
| OSX | Decision extract, PAS CVM RJ2015/1421 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/20190625_PAS_RJ20151421.pdf |
| Metalúrgica Duque | Decision extract, PAS CVM RJ2014/4077 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20144077__COMPLETO.pdf |
| Mundial (2016) | Decision extract, PAS CVM RJ2013/6224 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2016/20160513_PAS_RJ20136224.pdf |
| Mundial (2017) and Hércules | Decision extract, PAS CVM RJ2017/565 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2017/RJ2017565_Mundial_SA.pdf |
| Teka | Decision extract, PAS CVM RJ2015/6229 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20156229_TEKA.pdf |
| IGB Eletrônica | Decision extract, PAS CVM RJ2015/6280 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20156280_IGB_Eletronica_.pdf |
| Tecnosolo | Decision extract, PAS CVM RJ2015/2651 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2017/RJ20152651_Tecnosolo_vf.pdf |
| Schlosser | Decision extract, PAS CVM RJ2014/12056 | http://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2017/RJ201412056_Cia_Industrial_Schlosser.pdf |
| Brasil Brokers | Vote, PAS CVM 19957.009415/2019-96 | decided on 2021-03-16; address only in the private repository's README, because it carries a person's name |
| Oi (2014 financial statements) | Decision extract, PAS CVM 19957.004416/2016-00 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2023/SEI_19957004416_2016_00_1.pdf |
| Oi (2015 and 2016 financial statements), not included | Report, PAS CVM 19957.004207/2021-15 | report of 2026-08-25; address only in the private repository's README, because it carries a person's name |
| IRB (2019 accounts), existing case | Rapporteur's vote, PAS CVM 19957.003588/2023-87 | vote of 2026-10-06; address only in the private repository's README, because it carries a person's name |

Proceedings read and set aside because they do not concern the content of the financial statements or concern only late filing: RJ2014/5099 (WLM), 19957.003052/2018-02 (GPC Participações), 19957.003549/2018-12 (J&F), 19957.008462/2019-12, 19957.001933/2021-86 (Intrader DTVM), 19957.010135/2018-40 (Companhia Aurífera Brasileira), RJ2016/5786 (J.B. Duarte report, without the decision) and decision 1510/19 on the receivables fund linked to Banco Cruzeiro do Sul, all on CVM's sanctioning-proceedings and decisions portal (`conteudo.cvm.gov.br`).

## 2026-11-06 · sweep of sanctioning proceedings and ENET HTML-route test (after freeze v4)

### Decided sanctioning proceedings (CVM portal)

- Date search, year by year from 2010 to 2026 and page by page: `https://conteudo.cvm.gov.br/sancionadores/index.html?lastName=&dataInicio=01/01/<year>&dataFim=31/12/<year>&buscado=true&pasta=sancionador&contCategoriasCheck=1&filtro=todos&vimDaCategoria=/sancionadores/sancionador/&searchPage=<n>`. The portal refuses Python's default agent, so the script sends a generic User-Agent.
- Then each proceeding's page (`https://conteudo.cvm.gov.br/sancionadores/sancionador/<year>/...html`), with the full summary and the PDF links.
- Consulted on 2026-11-06, around 17:30–18:00 UTC, with `scripts/fase0/varredura_pas.py`. Result: 776 proceedings decided from 2010 to 2025 (see `reconnaissance.md`, part 7.1).

### CVM sanctioning-proceedings dataset

- `https://dados.cvm.gov.br/dados/PROCESSO/SANCIONADOR/DADOS/processo_sancionador.zip`, consulted on 2026-11-06 at 17:29 UTC. SHA256 `19e9400d0c8e77f30b1aa927c45147152cbcceffa0a6b936df9cff8e43482b42`.
- Dictionary: `https://dados.cvm.gov.br/dados/PROCESSO/SANCIONADOR/META/meta_processo_sancionador.zip`.
- 584 proceedings, opened from 2013-03 onwards. The dataset gives number, subject, opening date and stage, not the outcome. Used to check the portal's coverage and for Fibam's `data_publica`.

### CVM decisions read for `data/gabarito_candidatos.csv`

Main source of each new or corrected row. In every case I read the session summary or the vote (PDF).

| Case | Proceeding | URL |
| --- | --- | --- |
| `inepar_2013` | CVM proceeding RJ2014/7072 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20147072_INEPAR.pdf |
| `docas_imbituba` | CVM proceeding RJ2016/5649 (SEI 19957.003408/2016-38) | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20165649__Completo.pdf |
| `inepar_equipamentos` | CVM proceeding RJ2014/7351 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ20147351__Completo.pdf |
| `petrobras` | CVM proceeding SP2017/294 (SEI 19957.005789/2017-71) | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2020/SEI_19957005789_2017_71.pdf |
| `recrusul` | CVM proceeding SEI 19957.007552/2016-43 (RJ2016/7929) | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2020/SEI_19957007552_2016_43.pdf |
| `springer` | CVM proceeding SEI 19957.010686/2017-22 (RJ2017/5122) | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2020/SEI_19957010686_2017_22.pdf |
| `brazal` | CVM proceeding RJ2015/13326 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/RJ201513326COMPLETO.pdf |
| `ceb` | CVM proceeding SEI 19957.009292/2017-21 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2021/SEI_19957009292_2017_21.pdf |
| `fibam` | CVM proceeding SEI 19957.009140/2018-18 | decided on 2022-06-21; address only in the private repository's README, because it carries a person's name |
| `marina_iracema` | CVM proceeding RJ2014/918 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2014/20141104_PAS_RJ2014918.pdf |
| `metalgrafica_iguacu` | CVM proceeding RJ2012/15235 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2016/20160322_PAS_RJ201215235.pdf |
| `sultepa_2013` | CVM proceeding RJ2015/1823 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2016/20160802_PAS_RJ20151823.pdf |
| `cafe_soluvel_brasilia` | CVM proceeding RJ2014/1442 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2015/20150602_PAS_RJ20141442.pdf |
| `comercial_quintella` | CVM proceeding RJ2015/4456 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2017/RJ20154456_Comercial_Quintella.pdf |
| `cobrasma` | CVM proceeding RJ2016/2159 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2017/RJ20162159_Cobrasma.pdf |
| `bahema` | CVM proceeding SP2017/493 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/SP2017-493.pdf |
| `jb_duarte` | CVM proceeding SEI 19957.003864/2016-88 (RJ2016/5786) | decided on 2021-06-22; address only in the private repository's README, because it carries a person's name |
| `brasil_telecom` | CVM proceeding 03/2011 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/03-2011.pdf |
| `sanepar` | CVM proceeding 08/2012 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2014/20141216_PAS_082012.pdf |
| `jc_barretto` | CVM proceeding RJ2013/1402 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2014/20140722_PAS_RJ20131402.pdf |
| `mendes_junior` | CVM proceeding 14/2009 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2015/20150811_PAS_142009.pdf |
| `sultepa_2003` | CVM proceeding 16/2010 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/162010__COMPLETO.pdf |
| `beter` | CVM proceeding RJ2010/14248 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2012/20121030_PAS_RJ201014248.pdf |
| `inepar_2006` | CVM sanctioning proceeding 17/2006 | https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2013/20131022_PAS_172006.pdf |

Other sources used:
- Petrobras, final outcome (2010 only): https://istoedinheiro.com.br/cvm-condena-ex-diretores-da-petrobras-nos-casos-da-refinaria-abreu-lima-e-comperj
- Fibam: https://www.gov.br/cvm/pt-br/assuntos/noticias/2022/cvm-julga-processos-envolvendo-fibam-companhia-industrial and a CVM commissioner's separate vote in the same decision (CVM proceeding SEI 19957.009140/2018-18, decided on 2022-06-21; address only in the private repository's README, because it carries a person's name).
- J.B. Duarte, report: CVM proceeding SEI 19957.003864/2016-88, decided on 2021-06-22 (address only in the private repository's README, because it carries a person's name)
- Verolme-Ishibrás, set aside: https://conteudo.cvm.gov.br/sancionadores/sancionador/2019/20191105-PAS-13-2014.html
- CVM codes and CNPJs came from the listed-company registry. J.B. Duarte (now Blue Tech Solutions EQI S.A.) came from the 2012, 2015 and 2016 FCA and the registry. J. C. Barretto Fertilizantes was not found in the registry or the FCA.

### CVM's ENET system, HTML route

- Filing page: `https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=<n>&CodigoTipoInstituicao=2`, opened in a cookie session.
- Tables: `https://www.rad.cvm.gov.br/ENET/frmDemonstracaoFinanceiraITR.aspx?...`, with the address taken from the filing page and that page as the Referer.
- Parameters: `Demonstracao` (2 balance sheet assets, 3 liabilities, 4 income statement, 99 cash flow) and `Informacao` (2 consolidated, 1 individual).
- Consulted on 2026-11-06, around 17:50 UTC, with `scripts/fase0/enet_html.py`. Filings of the 2023 DFPs of codes 27499, 27766 and 20125, and IRB's (24180) 2019 DFP, version 1, for row counts only.

## 2026-11-07 · Phase 1: download and point-in-time base

- **CVM open data:** annual DFP from 2010 to 2026, FCA from 2010 to 2026, the listed-company registry and the DFP, FCA and registry dictionaries, downloaded by `python -m chiocca.dados baixar` on 2026-11-07. URL, size, SHA256 and time of each file are in [`data/manifesto_brutos.csv`](../../data/manifesto_brutos.csv). Compared with the Phase 0 download (2026-11-05), only the registry changed.
- **FCA dictionary:** `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/META/fca_cia_aberta.zip`.
- **ENET, HTML route (consolidated only, amendment 8):** `https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=<n>&CodigoTipoInstituicao=2` and the tables in `frmDemonstracaoFinanceiraITR.aspx`, consulted on 2026-11-07 by `python -m chiocca.enet`. The list of filings is in `data/cache/enet/pendentes.txt` and the tables in `data/cache/enet/` (outside git). How many filings and the outcome are in [`base.md`](base.md).

## 2026-11-07 · Phase 2: CDI rate for implied interest

- **Series:** Banco Central do Brasil, SGS, code **4389**, "Taxa de juros - CDI anualizada base 252" (CDI rate annualized on a 252-business-day basis), daily, in % a year.
- **URL:** `https://api.bcb.gov.br/dados/serie/bcdata.sgs.4389/dados?formato=json&dataInicial=01/01/2009&dataFinal=31/12/2025`, in five-year blocks, consulted on 2026-11-07 at 04:46 UTC by `python -m chiocca.cdi`.
- **Versioned snapshot:** [`data/cdi_sgs4389.csv`](../../data/cdi_sgs4389.csv), 4,269 days from 2009-01-02 to 2025-12-31, SHA256 `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb`.
- **Series check:** the SGS metadata page (`www3.bcb.gov.br/sgspub/consultarmetadados/...hdOidSerieMetadados=4389`) returned error 502 in all three attempts on 2026-11-07. The series was identified from the data itself: on 2015-01-05, series 4389 is 11.57% a year, equal to series 12 (CDI, % a day) annualized over 252 business days, and different from the annualized Selic rate (series 1178, 11.65% a year).
- **Use:** "average CDI of the year" is the simple average of the daily rates over the 12 months ending on the DFP reference date (`chiocca/cdi.py`).

## 2026-11-07 · Explanation after the result: Lojas Americanas combined into B2W

Used only in descriptive analysis (a) of [`docs/en/results.md`](results.md), done after seeing the results and labeled "explanation after the result, not a test".

- **CVM IPE index for 2021:** `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/IPE/DADOS/ipe_cia_aberta_2021.zip`, consulted on 2026-11-07. SHA256 `b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7`. The documents below come from ENET, through the `Link_Download` of the rows for CVM code 20990 (B2W – Companhia Digital, CNPJ 00.776.574/0006-60, later Americanas S.A.).
- **Material fact notice of 2021-02-19** (filing 833599): potential operational combination of the Lojas Americanas and B2W businesses. SHA256 `b908c6b35f161c86fc632faf0e4750fed6813be06c4cae7d1591c359cce1e877`.
- **Material fact notice of 2021-04-28** (filing 858751, version 2): protocol for the partial spin-off of Lojas Americanas with the spun-off assets transferred to B2W; "todos os ativos operacionais de Lojas Americanas e passivos a eles relacionados" (all operating assets of Lojas Americanas and the related liabilities) transferred at book value as of 2020-12-31, and the equity changes of those items "apuradas a partir da mesma data base" (measured from the same base date) taken by B2W (unofficial translation). SHA256 `298cc4babae20cc142626d33ad1b01ec38ba17b3f87b1a4a58802d32eabbd638`.
- **Minutes of the B2W extraordinary shareholders' meeting of 2021-06-10** (filing 875411): approval of the partial spin-off with the spun-off assets merged "linha a linha" (line by line) and of the new name "americanas s.a."; the new shares "participarão integralmente dos resultados do exercício social em curso" (fully share in the results of the current fiscal year; unofficial translation). SHA256 `fbd901da26543fe9d1aeee4e829ac88fd2ec7db8c28da31d70a883ba1bb71b7c`.
- **Figures used:** the 2020 and 2021 DFPs of CVM code 20990 and the 2020 DFP of code 8087, from the point-in-time base (Phase 1). For the two readings, the 2022 DFP of code 20990 (version 1, filed on 2023-11-16), from the open data already listed in the manifest.

## 2026-11-11 · Phase F1: explanatory notes, auditor's report and Reference Form

- **Explanatory notes (ENET):** not in the DFP open data. They come from ENET, on the document page (`https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=<n>&CodigoTipoInstituicao=2`), through the "Notas Explicativas" group (ASP.NET postback), which returns `frmExibirArquivoFRE.aspx` with the PDF attached by the company in base64. It is the same file as in the document package (`frmDownloadDocumento.aspx`): same SHA256 (`a8a14bde47a708a265bcf406a3916b006777f96fa80609bf6055e6714c807f6f`) in Americanas' 2021 DFP (document 112049). The 10 MB package was cut by the server in the three attempts of 2026-11-11; that is why the route is the document page.
- **Auditor's report (ENET):** the "Pareceres e Declarações" group of the same page has the text of each version, with the type in the item title ("Relatório do Auditor Independente - Sem Ressalva").
- **Reference Form (open data):** `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_<ano>.zip`, from 2010 to 2024, downloaded by `python -m chiocca.dados baixar-fre` on 2026-11-11, with size and SHA256 in the manifest (`data/manifesto_brutos.csv`). The file `fre_cia_aberta_transacao_parte_relacionada_<ano>.csv` only has each company's last version in the year; stray quotes inside fields prevent reading with quotes, and every physical line has the header's number of fields.
- **Registry for the name exceptions:** `data/leitor/companhias_cadastro.txt`, generated from `cad_cia_aberta.csv` (the manifest SHA256 goes in the file header).

## 2026-11-12 · Phase F2a: material facts, market notices and monitor

- **IPE (open data):** `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/IPE/DADOS/ipe_cia_aberta_<ano>.zip`, from 2010 to 2024, downloaded by `python -m chiocca.dados baixar-ipe` on 2026-11-12, with size and SHA256 in the manifest (`data/manifesto_brutos.csv`). Each file has `ipe_cia_aberta_<ano>.csv`, with one line per filing (protocol and version) made in the year: CVM code without leading zeros, category, type, subject, filing date, protocol, version and the document link on ENET. Only this metadata is used; the content of the documents is not downloaded.
- **DFP and ITR indexes for the monitor:** `dfp_cia_aberta_<ano>.csv` and `itr_cia_aberta_<ano>.csv`, read by byte ranges (HTTP Range) from inside `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/<DFP|ITR>/DADOS/<dfp|itr>_cia_aberta_<ano>.zip`; the server answered with `accept-ranges: bytes` on 2026-11-12.

## 2026-12-25 · The material fact notices of the autopsy draft and the kept Python environment

- **Material fact notices of Americanas (CVM code 20990):** from ENET, through the address the CVM's IPE index gives for each filing, downloaded on 2026-12-25 for the autopsy draft (item 9 of Roberto's plan of 2026-12-25), which first came out as a preview, at `/previa-autopsia/`, and became the site's `/autopsia-da-americanas/` page by Roberto's decision of the same date. Its numbers and the quotations checked against these documents are in [`autopsia_americanas_numeros.json`](../autopsia_americanas_numeros.json). All were filed by 2024-12-31, inside the seal. The PDFs carry people's names: they stay only in `chiocca-dados-privados`, in `cvm/ipe-documentos/2026-12-25/`, with one row each in the `dados-brutos` manifest.
  - 2023-01-11, filing 1049072: SHA256 `9b99e2874f697a72c109a7651f30116c9b5baa52a98adafb495fb3ede91f0980`.
  - 2023-01-19, filing 1050925: SHA256 `c2e365d36c36e3eee84e4ec2d88736bd430212ae3aad91cbca9a0915b4b08673`.
  - 2023-06-13, filing 1112823, version 2: SHA256 `7a7101757391bf289d0eb159bab719d279bcf5cd3f80e9e9a917f9c5e5cf9117`.
  - 2024-07-16, filing 1260378, version 2: SHA256 `8a12832b0183b19f82a759b3f9ced9ccb825c24c6c257c0c83cc44fe85f7ec49`.
- **Python 3.13.18:** the official source code, with its signature (`https://www.python.org/ftp/python/3.13.18/`), and the ready-made distribution the environment uses, from the python-build-standalone project, checked against the SHA-256 list the project itself publishes. Downloaded on 2026-12-25.
- **The 38 packages of `requirements-lock.txt`:** from PyPI, downloaded on 2026-12-25, each with a SHA-256 equal to the one PyPI publishes. Python and the packages are in `chiocca-dados-privados`, in `ferramentas/2026-12-25/`; the address, time and SHA-256 of each file are in the `dados-brutos` manifest, and the rehearsal is in the [inventory](audit/raw-data-inventory.md).

## 2026-12-25 · The new data: the ITR from 2011 to 2023 and the sample of explanatory notes

The count is in [`new-data.md`](new-data.md).

- **ITR (open data, the quarterly statements):** `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/ITR/DADOS/itr_cia_aberta_<ano>.zip`, from 2011 to 2023, all 13 files downloaded on 2026-12-25, between 15:01 and 15:05 UTC, with no refusal (`python -m chiocca.dados baixar-itr`; item 5 of Roberto's decision of 2026-12-25). Those of 2024 onwards are neither downloaded nor opened. The original carries people's names (in the text of the auditor's report and, in 2013, in the name of one account) and stays only in `chiocca-dados-privados`, in `cvm/dados-abertos/itr/2026-12-25/`. `dados-brutos` keeps the name-free version, in `cvm/sem-nomes/itr/2026-12-25/`: the text of the auditor's report is empty and, among account names, only those of the CVM's standard accounts remain; the code and the value of every account stay. The address, time and SHA-256 of each file are in the folder manifests and in the one of `dados-brutos`; the [scan](../auditoria/varredura_itr.json) that came first is the one in `chiocca/varredura_itr.py`.
- **The filing deadlines of the DFP and the ITR:** from the consolidated text of CVM Instruction 480 (art. 28, II, "a": the DFP within 3 months; arts. 29, II, and 65: the ITR within 45 days, in 2011 too) and, for 2020, from CVM Deliberations 849, of 2020-03-31, and 852, of 2020-04-15, which gave the wording in force (items III and IV: 2 more months for the DFP of fiscal years ended from 2019-12-31 to 2020-03-31 and 45 more days for the ITR of the first quarter, or of the third, for those whose fiscal year ends mid-year), and 862, of 2020-07-23 (15 more days for the second-quarter ITR). CVM Resolution 80, which replaced the instruction in 2022, has the same deadlines (arts. 30, II, "a", and 31, II). Downloaded from the CVM's site on 2026-12-25; they stay only in `chiocca-dados-privados`, in `cvm/legislacao/2026-12-25/`.
  - `inst480consolid.pdf`: SHA256 `727e7ba4fae51c926a7102851bf5ca685119ad8633e0680a07198924c600291b`.
  - `deli849.pdf`: SHA256 `05e80ebb11c5f5f00572eb053103f07627b7135c8fbbb40cf6ccac20137567ae`.
  - `deli852.pdf`: SHA256 `f6c3cdd3b9c4a75641bc886f0676587cd030ef896c1da9fd1e20d858d9498942`.
  - `deli862.pdf`: SHA256 `92db032861b1ca2ccd355a9cc5b7936e9d028806754c98eb05275e1e81c5e50a`.
- **Explanatory notes, the sample of 100 DFPs:** from ENET, through `python -m chiocca.v2.dados_novos_notas baixar`, on 2026-12-25, between 16h08 and 17h20 UTC. The site refused about two in every three connections at once; with pauses and new attempts, all 100 came (195,987,538 bytes). The rule and the seed of the draw are in the module itself (`chiocca/v2/dados_novos_notas.py`), sent before the draw; the list of those drawn is in [`dados_novos_notas.json`](../dados_novos_notas.json), and the SHA-256 of each PDF, in [`enet_manifesto.csv`](../../data/enet_manifesto.csv). Only the notes, without the auditor's report (finding BR-21). The PDFs stay only in `chiocca-dados-privados`, in `cvm/enet-documentos/<date>/`.

## 2026-12-25 and 2026-12-26 · The reason for each correction: the page of the DFP filed again and the explanatory notes

The count is in [`reasons.md`](reasons.md), and the rule, in [`reasons-rule.md`](reasons-rule.md).

- **The field "Motivo de Reapresentação" (reason for filing again):** the first page of 217 DFPs filed again, on ENET, through `python -m chiocca.v2.motivos baixar dfp`: the pages were requested on 2026-12-25 and on 2026-12-26. Fewer than 5 did not come: the site refused them in every attempt. ENET sometimes delivers the page without this field; it counts as a refusal and is requested again, with a pause and in a new session.
- **The explanatory notes of the document that brought the corrected number:** 311 documents (DFP and ITR), on ENET, through `python -m chiocca.v2.motivos baixar correcoes`: 89 PDFs on 2026-12-25 or before and 222 on 2026-12-26. Only the notes, without the auditor's report (finding BR-21).
- **Where they are:** the pages and the notes may carry people's names and stay only in `chiocca-dados-privados`, in `cvm/enet-motivos/<date>/` and in `cvm/enet-documentos/<date>/`. The address, time and SHA-256 of each file are in the manifest of each folder. The class and the passage of each case also stay only there, in `resultados/motivos/<date>/`.
- **Part of it was downloaded twice:** the environment stopped on the night of 2026-12-25, with pages and notes not yet kept in the private repository. Since the rule is to keep each file on the same day, those copies were not used, and the same documents were downloaded again on 2026-12-26.
- **The rules cited as a cause:** four CVM Deliberations of 2012 and the B3 Novo Mercado listing rules, in force since 2018-01-02, downloaded on 2026-12-26. The B3 site refused automated access, and the listing rules came from a copy kept at another address. The PDFs stay only in `chiocca-dados-privados`, in `referencias/2026-12-26/`; the address and time of each one are in the `dados-brutos` manifest.
  - `cvm-deliberacao-694-2012-cpc-19-r2.pdf`: SHA256 `d61666c7e23a17d129af69a2379f575603e8ccf1b977ca4d556786251d2fcdbe`.
  - `cvm-deliberacao-695-2012-cpc-33-r1.pdf`: SHA256 `1fa29c72869db205a3c637aa90cb84a6ca0157a1819ef1ed0e208ade154e647c`.
  - `cvm-deliberacao-696-2012-cpc-18-r2.pdf`: SHA256 `7796494f9fddcf55ddfaf7c3c17b484b3cb86e51835e12d585639f2f8929efc3`.
  - `cvm-deliberacao-698-2012-cpc-36-r3.pdf`: SHA256 `a830bf1bea3006777b19bd2276692ebd56f4b19078acd53542cd37d1231af834`.
  - `regulamento-do-novo-mercado-em-vigor-desde-2018-01-02.pdf`: SHA256 `1ba1259992334dad102afd39dcec9cfc4c31a1e99011ed2d05435b036226f16d`.
