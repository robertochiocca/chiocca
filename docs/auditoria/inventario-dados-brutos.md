# Inventário dos dados brutos (15/12/2026)

Decisão de Roberto de 14/12/2026. O projeto registrava o SHA-256 de cada arquivo baixado, mas não guardava os bytes, e a CVM serve só a versão do dia: as cópias de 07/11/2026 de cinco entradas do BR-EXP-001 se perderam assim. Este inventário diz, para cada SHA-256 citado no repositório, onde está a cópia ou se ela se perdeu, e o que cada perdido afeta. Gerado de `docs/auditoria/inventario_dados_brutos.json` por `python -m chiocca.inventario_dados_brutos --documentos`; a varredura foi feita no commit `86b176043a33b704099c871069e6bbda03d02a32`, em todos os arquivos versionados, menos os dos testes (`tests/` e `web/tests/`, com dados sintéticos) e os binários.

## O arquivo dos dados brutos

- **Branch órfão `dados-brutos`** (commit `ebda3ff363849bfb015ea72d031d7ed5991a236a`): só se acrescenta, nada é substituído nem apagado, e o envio é sem force push. Os arquivos guardados até 15/12/2026 ficam em `brutos/<data do download>/<nome>`; os de agora em diante, na estrutura por fonte e conjunto do [mapa dos arquivos](../mapa-dos-arquivos.md): os dados abertos da CVM em `cvm/dados-abertos/<conjunto>/<data do download>/` e as tabelas e os textos do ENET em `cvm/enet/tabelas/<data do download>/` e `cvm/enet/textos/<data do download>/`, cada pasta de conjunto com o seu manifesto. O manifesto da raiz (`manifesto.csv`: nome, endereço, data e hora do download, tamanho, SHA-256, onde está e onde já está registrado) é o índice de tudo. Tem 440 arquivos, 369.869.739 bytes; o maior é `brutos/2026-12-08/dfp_cia_aberta_2023.zip`, com 13.563.575 bytes. Na primeira entrada, de 15/12/2026, todos foram copiados sem abrir, com o SHA-256 conferido depois da cópia; os exercícios lacrados foram guardados sem abrir.
- Por data do download: 07/11/2026: 1, 23/11/2026: 185, 24/11/2026: 37, 08/12/2026: 5, 14/12/2026: 1, 15/12/2026: 211.
- Das 68 cópias de `data/manifesto_brutos.csv` que estavam no ambiente (baixadas de novo em 23/11/2026), 52 têm os mesmos bytes da cópia registrada; as outras 16 têm bytes diferentes, e a cópia registrada está na lista dos perdidos.
- **Repositório privado**: nenhum PDF entra no Git público, nem os dados da SEC. Os 75 arquivos (5.519.369.270 bytes) com linha no manifesto do `dados-brutos`, os PDFs da Resolução CVM 80, os recuperados (seção abaixo) e os dados da SEC (abaixo), estão no repositório privado `chiocca-dados-privados` (commit `8181f996d07961e9b2e8265cf61e3d05d3d8c14d`), e o manifesto diz onde.
- **Dados da SEC**: no `chiocca-dados-privados`, pelo Git LFS, por decisão de Roberto. São 69 arquivos, 7.077.215.137 bytes: os 68 trimestres do FSDS (5.498.729.366 bytes), guardados em 15/12/2026, e o histórico de entregas do EDGAR de 29/11/2026 (1.578.485.771 bytes), guardado antes. O pacote Python do manifesto dos EUA (3.026.591 bytes), que não é dado da SEC, foi guardado junto com os trimestres. Nenhum workflow do GitHub Actions lê o repositório privado nem o seu LFS.
- **Daqui em diante**: todo download é guardado no `dados-brutos` no mesmo dia, antes de ser usado (um download novo do mesmo arquivo entra numa pasta de data nova, ao lado do antigo).

## Resumo

| Situação da cópia | SHA-256 citados |
| --- | ---: |
| guardada no `dados-brutos` | 66 |
| guardada no `estudo-2-dados` | 29 |
| no `chiocca-dados-privados` | 85 |
| versionada no Git (o próprio arquivo) | 207 |
| só no ambiente de trabalho | 18 |
| com Roberto (lista lacrada) | 2 |
| não guardada (gerada pelo código) | 3 |
| perdida | 24 |
| **Total** | **434** |

## Os perdidos

Arquivos baixados cuja cópia não está em lugar nenhum. Ficam na lista fixa de exceções da trava, que só diminui.

### Entradas da CVM

| Arquivo | Baixado em | SHA-256 | Citado em | O que afeta |
| --- | --- | --- | --- | --- |
| `cad_cia_aberta.csv` | 07/11/2026 | `0068866ab4488bd6110209d05243006085ee34234eef4d5b4bc0207d750f874c` | `data/leitor/companhias_cadastro.txt` e mais 5 | Entrada do estudo 1 (base e sinais de 07/11/2026) e da ficha do BR-EXP-001 como aprovada; é também o SHA-256 antigo do BR-03 no manifesto da mudança 5. A cópia de 23/11/2026, guardada, tem bytes diferentes: as contas do estudo 1 com este arquivo não podem ser refeitas byte a byte. É também a origem registrada da lista `data/leitor/companhias_cadastro.txt`. |
| `dfp_cia_aberta_2022.zip` | 07/11/2026 | `0a40fd3cf0f151e0e2f8b608426768958324308e3dfc9c462c35d5a212036c9e` | `data/manifesto_brutos.csv` e mais 6 | Entrada do estudo 1 (base e sinais de 07/11/2026) e da ficha do BR-EXP-001 como aprovada; é também o SHA-256 antigo do BR-03 no manifesto da mudança 5. A cópia de 23/11/2026, guardada, tem bytes diferentes: as contas do estudo 1 com este arquivo não podem ser refeitas byte a byte. |
| `dfp_cia_aberta_2026.zip` | 07/11/2026 | `0b4f99dca3b8ad5d460fcf1f324381717f8642eafa65827145b6e7280046a4c5` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. |
| `fre_cia_aberta_2022.zip` | 11/11/2026 | `13da4710a902a1ef0062991312573987d588a386cc28fa2ea89e0c90bbcf9b99` | `data/manifesto_brutos.csv` | Formulário de Referência baixado em 11/11/2026 para o leitor (Fase F1). A cópia de 23/11/2026, guardada, tem bytes diferentes: as leituras feitas com esta cópia não podem ser refeitas byte a byte. |
| `processo_sancionador.zip` | 06/11/2026 | `19e9400d0c8e77f30b1aa927c45147152cbcceffa0a6b936df9cff8e43482b42` | `docs/fontes.md` e mais 1 | Base dos processos sancionadores consultada para o gabarito (`data/gabarito_candidatos.csv`, versionado); a consulta não pode ser refeita byte a byte. |
| `meta_dfp_cia_aberta_txt.zip` | 07/11/2026 | `1c0066a38257c11c6f602a6676f00b11095bba0ffe3b4d4220fec912a466342e` | `data/manifesto_brutos.csv` e mais 2 | Dicionário de dados, sem valores: nenhum número registrado depende dele. A cópia de 23/11/2026, guardada, tem bytes diferentes. |
| `fca_cia_aberta_2022.zip` | 07/11/2026 | `1cf67f61d3fae38ae09e4bc333c9dada9eb30617abf4128350a23d5b0e4edeea` | `data/manifesto_brutos.csv` e mais 6 | Entrada do estudo 1 (base e sinais de 07/11/2026) e da ficha do BR-EXP-001 como aprovada; é também o SHA-256 antigo do BR-03 no manifesto da mudança 5. A cópia de 23/11/2026, guardada, tem bytes diferentes: as contas do estudo 1 com este arquivo não podem ser refeitas byte a byte. |
| `fca_cia_aberta.zip` | 07/11/2026 | `1f3838c2c2e037c5c819c0eee4bee52fe64f2545160e390a55dcd995de684337` | `data/manifesto_brutos.csv` | Dicionário de dados, sem valores: nenhum número registrado depende dele. A cópia de 23/11/2026, guardada, tem bytes diferentes. |
| `dfp_cia_aberta_2024.zip` | 07/11/2026 | `2071e7908c2d1fa945b21b3d6a982eb41b1550360f19e5185cb5eb6fbf9a8fb9` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. Os metadados do índice (quem entregou e quando) foram lidos, sem valores, como registra `docs/pre-registro-estudo-2.md`. |
| `fca_cia_aberta_2023.zip` | 07/11/2026 | `62b09231d90e9140f1fa17b36432c24e50e80eaf684ba8cdbadc74626b8956a7` | `data/manifesto_brutos.csv` e mais 6 | Entrada do estudo 1 (base e sinais de 07/11/2026) e da ficha do BR-EXP-001 como aprovada; é também o SHA-256 antigo do BR-03 no manifesto da mudança 5. A cópia de 23/11/2026, guardada, tem bytes diferentes: as contas do estudo 1 com este arquivo não podem ser refeitas byte a byte. |
| `dfp_cia_aberta_2023.zip` | 07/11/2026 | `76502c1044a51fa688a748aeca1a0325b47c670da99f2c7044e5accdad2c3cca` | `data/manifesto_brutos.csv` e mais 6 | Entrada do estudo 1 (base e sinais de 07/11/2026) e da ficha do BR-EXP-001 como aprovada; é também o SHA-256 antigo do BR-03 no manifesto da mudança 5. A cópia de 23/11/2026, guardada, tem bytes diferentes: as contas do estudo 1 com este arquivo não podem ser refeitas byte a byte. |
| `cad_cia_aberta.csv (reconhecimento)` | 04/11/2026 | `76857def1654defbdd398f5898f2d07cebb7d3e33c93db8ee652b23dd8c9ce59` | `docs/fontes.md` e mais 1 | Cadastro consultado no reconhecimento da Fase 0 (`docs/fontes.md`); não é entrada de estudo, e o que foi contado com ele no reconhecimento não pode ser refeito byte a byte. |
| `fca_cia_aberta_2026.zip` | 07/11/2026 | `7cc2ed67a931f1056be04856fb20de2fb5184820bbadb05b82dab5dffb879c2f` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. |
| `dfp_cia_aberta_2025.zip` | 07/11/2026 | `85f53d6aba99557ebb8a5f8b247c0610973230c1a0f97ab267da2216816a8ab6` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. Os metadados do índice (quem entregou e quando) foram lidos, sem valores, como registra `docs/pre-registro-estudo-2.md`. |
| `fre_cia_aberta_2023.zip` | 11/11/2026 | `a17a86a9a262962f15934f07c75904809809d9628c6dd60e4e15146ff10602bf` | `data/manifesto_brutos.csv` | Formulário de Referência baixado em 11/11/2026 para o leitor (Fase F1). A cópia de 23/11/2026, guardada, tem bytes diferentes: as leituras feitas com esta cópia não podem ser refeitas byte a byte. |
| `fca_cia_aberta_2025.zip` | 07/11/2026 | `a1923e812ae255ea195d91baf30a5771e73cf39b7a03463a139d2883a9be14b9` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. |
| `fre_cia_aberta_2024.zip` | 11/11/2026 | `e5b7159b0122d8d0ea035519af68adad0ff0329a4b87cd1013978e0b59ec2c7c` | `data/manifesto_brutos.csv` | Formulário de Referência baixado em 11/11/2026 para o leitor (Fase F1). A cópia de 23/11/2026, guardada, tem bytes diferentes: as leituras feitas com esta cópia não podem ser refeitas byte a byte. |
| `fca_cia_aberta_2024.zip` | 07/11/2026 | `fac9d73d0a6bd817aea969db48a71b18471f17d1a283b359f92479c22a2a25d5` | `data/manifesto_brutos.csv` e mais 2 | Exercício lacrado: nenhum valor dele entra em número registrado. |

### Outros downloads

| Arquivo | Baixado em | SHA-256 | Citado em | O que afeta |
| --- | --- | --- | --- | --- |
| `Inter[opsz,wght].ttf` | — | `29160a80ff49ddcab2c97711247e08b1fab27a484a329ce8b813d820dc559031` | `web/fontes/ORIGEM.md` | Fonte tipográfica baixada para o site (`web/fontes/ORIGEM.md`); não é entrada de dados. O recorte usado está versionado; o arquivo baixado não foi guardado. |
| `edgar/submissions.zip (Fase 0 dos EUA)` | 23/11/2026 | `399ad6356833045b3687152e80a87055131a65addbb91099a66bec926fb5e044` | `docs/eua_fase0_numeros.json` | Histórico de entregas do EDGAR da Fase 0 dos EUA (`docs/eua_fase0_numeros.json`); só contagens da Fase 0 dependem dele, e a cópia não foi guardada. |
| `zip do repositório Calahonda` | — | `54425da6af99d21d5247ced946a5c36bcd09279d3c173ac921da1def8496afcf` | `docs/inventario.md` e mais 1 | Zip de outro repositório inspecionado no inventário de código (`docs/inventario.md`); não é entrada de dados. O código trazido está versionado com o cabeçalho de origem; o zip não foi guardado. |
| `zip do repositório DireitoAberto` | — | `55c3799c1212a2b33834c78ed5bdf7d379a8c3d51b755733c64a82ec19269527` | `docs/inventario.md` e mais 1 | Zip de outro repositório inspecionado no inventário de código (`docs/inventario.md`); não é entrada de dados. O código trazido está versionado com o cabeçalho de origem; o zip não foi guardado. |
| `zip do repositório Carchuna` | — | `67b76d50b9fe8dbee5c8f62600e7cab7f7bda61111263e31c39b0e8ec9bc35ee` | `docs/inventario.md` e mais 1 | Zip de outro repositório inspecionado no inventário de código (`docs/inventario.md`); não é entrada de dados. O código trazido está versionado com o cabeçalho de origem; o zip não foi guardado. |
| `SourceSerif4[opsz,wght].ttf` | — | `97b2d4da6e3cb494b5a1e66ae176914d852ccabef49e0c02c0df25f3e39aca0b` | `web/fontes/ORIGEM.md` | Fonte tipográfica baixada para o site (`web/fontes/ORIGEM.md`); não é entrada de dados. O recorte usado está versionado; o arquivo baixado não foi guardado. |

## Os recuperados

Perdidos que não mudam com o tempo, baixados de novo em 15/12/2026 por decisão de Roberto do mesmo dia (`python -m chiocca.recuperacao`): 5 de 6 saíram com os mesmos bytes, isto é, com o SHA-256 registrado, e foram guardados no mesmo dia, o texto no `dados-brutos` e os PDFs no `chiocca-dados-privados`; saíram da lista de exceções. Os documentos do IPE foram baixados pelo endereço do índice do IPE de 2021 guardado no `dados-brutos`, com os mesmos bytes do de 07/11/2026; os do ENET, pelo leitor versionado. O `submissions.zip` do EDGAR da Fase 0 continua perdido: a SEC regera o arquivo todo dia, e em 15/12/2026 o servidor anunciou 1.585.419.910 bytes, não os 1.577.451.757 da cópia registrada; ele não foi baixado. Uma base que muda com o tempo não conta como recuperação: uma cópia nova dela entra com a data do dia, como cópia nova.

| Arquivo | Recuperado em | SHA-256 | Onde está | Citado em |
| --- | --- | --- | --- | --- |
| `fato relevante (protocolo 858751, versão 2)` | 15/12/2026 | `298cc4babae20cc142626d33ad1b01ec38ba17b3f87b1a4a58802d32eabbd638` | no `chiocca-dados-privados`: `cvm/2026-12-15/ipe_858751_v2.pdf` | `docs/fontes.md` e mais 1 |
| `notas explicativas (ENET)` | 15/12/2026 | `a8a14bde47a708a265bcf406a3916b006777f96fa80609bf6055e6714c807f6f` | no `chiocca-dados-privados`: `cvm/2026-12-15/enet_112049_notas.pdf` | `docs/exemplos/americanas_2021_em_2022-04-30_en.json` e mais 5 |
| `relatório do auditor (ENET)` | 15/12/2026 | `aa25acf7fd620df9090c9683853be37693384f7492e939836f9bc9bc2059d787` | guardada no `dados-brutos`: `brutos/2026-12-15/enet_112049_relatorio.txt` | `docs/exemplos/americanas_2021_em_2022-04-30_en.json` e mais 3 |
| `fato relevante (protocolo 833599)` | 15/12/2026 | `b908c6b35f161c86fc632faf0e4750fed6813be06c4cae7d1591c359cce1e877` | no `chiocca-dados-privados`: `cvm/2026-12-15/ipe_833599.pdf` | `docs/fontes.md` e mais 1 |
| `ata de assembleia (protocolo 875411)` | 15/12/2026 | `fbd901da26543fe9d1aeee4e829ac88fd2ec7db8c28da31d70a883ba1bb71b7c` | no `chiocca-dados-privados`: `cvm/2026-12-15/ipe_875411.pdf` | `docs/fontes.md` e mais 1 |

## Os dados da SEC, no repositório privado

Os trimestres do FSDS e o pacote Python têm uma linha cada no manifesto do `dados-brutos`, que diz onde estão, e saíram da lista de exceções. O `submissions.zip` de 29/11/2026 está no mesmo repositório, mas sem linha no manifesto do `dados-brutos`, e continua na lista.

| Arquivo | Baixado em | SHA-256 | Citado em | O que afeta |
| --- | --- | --- | --- | --- |
| `fsds/2009q2.zip` | 29/11/2026 | `09d38a3fdea044be2728488ecb000fef8b5220fda805c601d2337afd1da333a8` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2012q2.zip` | 29/11/2026 | `0dbb10aa316c674f07849a28e67a25a0a59bd6ef2bc214cd1800c8a2d2a05df6` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2011q4.zip` | 29/11/2026 | `0f674f68094cc65c83da3c142775dcfd091250e293783c3e8211ee4e97bc083f` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2021q3.zip` | 29/11/2026 | `0fae2ceb149c0fe7e83b35b19157f910c864dee7e25d5ecf8b93dc42ee261b99` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2011q2.zip` | 29/11/2026 | `10a6f98f14d2a341e938a379ea32beb4857b01d59facf04e6e7b3c68558a95d1` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2015q4.zip` | 29/11/2026 | `1723b41ef2a1d3ea6595f6052ef229a80e03cd183391ca9e297a894f9e589d83` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2009q1.zip` | 29/11/2026 | `181327faaa37c2a3b47cb6727004960b762954d908697b252d12bea245b9d26e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2019q4.zip` | 29/11/2026 | `1f997c123b6d2fe892eeca0a5f12687e718ab5ae031f148b4a5d82f2689daec3` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2010q2.zip` | 29/11/2026 | `25f416b020fd3e62a67dbf8c6522c9f239e716099b61cf5d05a59a91ffdef1f1` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2010q1.zip` | 29/11/2026 | `2a4db2340ab1662d5135d7e17be1a58352c5959017350f0ef2174135f9996125` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2025q4.zip` | 29/11/2026 | `2b36ac3850c022cf19edd882e31c3c453c7666677b9fdd2e1f7748fdb5768c6e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2022q1.zip` | 29/11/2026 | `2ebeef77727a383f878bc28ff22498fd292a8dbab04216877b4b130ca00c1520` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2018q3.zip` | 29/11/2026 | `30030056223c456d5cb7a42722ffa990345fda12deb5cfff723b1ae47dc9bf8d` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2021q4.zip` | 29/11/2026 | `30d21449c0488e71dfb88ba8f85644a0e72194864e95111b3c1c120b3514c594` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2013q1.zip` | 29/11/2026 | `329f4e3e40c0351001037ad1dea3fd28c07100f6f6d6d64d5998ea01b060a790` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2010q4.zip` | 29/11/2026 | `3dc43a8559cba9e1a9bb5a283a99e1fdfd2b0eaa7a9460887d5b4c70d69cef63` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2012q1.zip` | 29/11/2026 | `42ed1a5ecac978d4338bd51cd4bc15bf60cc821291eea492f8172fc4e803d5f6` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2025q1.zip` | 29/11/2026 | `4386e7057cc216b6fc729d8f957998acb831d29be7b16f6d8ed0f6b1ab74eba5` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2011q3.zip` | 29/11/2026 | `43b9beb243c6686a29df5cf817ed2cb3a7c86a7398bbc56e2fb4d0cf4784ac28` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2023q1.zip` | 29/11/2026 | `479638c1be4088fa2ae42d2947468913eaff5ad0f093c412ba4340af8a8f791e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2020q1.zip` | 29/11/2026 | `48ed9834c66d565c21130d087eae941b25770e2d7cc8351d17652612289fcd67` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2019q1.zip` | 29/11/2026 | `49f6f0a00b6f1792d22893a3e261f7a329377048eb826079f1a16c7895b76d9d` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2022q3.zip` | 29/11/2026 | `4bbfdc953177acf1a430a9f0a624dd8244bc81292d42872107d0446d06167c26` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2019q3.zip` | 29/11/2026 | `4c57e36f04b54a2b9917537e12974cba68353f765affbf168bd506478780e13e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2016q3.zip` | 29/11/2026 | `4d014b8ee4476887aba067c59bfef967d4b12c905d4b1b3f89e8ff7ff7310156` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2014q3.zip` | 29/11/2026 | `4d10510a2f17a6da8012d83f66bed7fbb434bca2529f7b2a92043c522d2c52b1` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2010q3.zip` | 29/11/2026 | `52014faf614ca0d7b8040e364f5b3e99f28d5e96b711aa922b490056e2c1d7b5` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2021q2.zip` | 29/11/2026 | `528b91432896eba74661c20481edb327809f3a0bf00e01d81821fe8e6078bc33` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2017q3.zip` | 29/11/2026 | `5aa58d799c4fb3f5f98974eb713696d1aebe747a01a794e7ac58517631b5735d` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2016q1.zip` | 29/11/2026 | `5c89a6badede1b47ab540913c7484795c7fc4c2a4672ac601b34b8c0afe5a698` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2017q2.zip` | 29/11/2026 | `63a590d7deaac8f82d22f08cb2ada46f199341ecc7e7a8a0a7d6a181cec1d53b` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2024q2.zip` | 29/11/2026 | `698796e9f0946501d3dc74e7696a6c8c71cf32b66026e053722a784236b37761` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2020q3.zip` | 29/11/2026 | `6a402070d4b1f12db0d2256533b38705735684ecb58bc12ce53a61dd12abe26e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2021q1.zip` | 29/11/2026 | `6a776a9fa3d974476101efa9a4bfc531b7cdc2763abd45a6f70dd240a223843b` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2019q2.zip` | 29/11/2026 | `765e42efd43687b4ac4ea59c83213857a52dca0a4bd5c490034bd5bea2b6fac3` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2013q4.zip` | 29/11/2026 | `7781ac25ddbd4f6eb8eb85e838656181fb06e8bc16b1dd5efccb9e21f8f5baa7` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2020q4.zip` | 29/11/2026 | `7cabec2c9b90511983623e6db3869b24c7a894466bd409f060a8da32790ae68e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2013q2.zip` | 29/11/2026 | `7cc764386ea9cb01d62e1a9f4fac38dc9c741e96886a953ddaad2def4eb489c7` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2025q2.zip` | 29/11/2026 | `81bf19bdb5606d5ee0164a8de8b7e96d5546170e42e59bcbf95b652ca83ac5d7` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2022q4.zip` | 29/11/2026 | `83bdc7a9545479eb64d118688c888ba8e7554ebc774f3ab8a8b0cc1decb87f28` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2022q2.zip` | 29/11/2026 | `8939a4cafeabf7c94bde48be0e8c444f6332e4a9663698a89242eddd1036d27e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2015q3.zip` | 29/11/2026 | `9301fa2e346aa6b3a48a36cafab80d1aab5d7970e60bfd168d53ba852a4deca9` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2024q1.zip` | 29/11/2026 | `94c7894b00903f8ff7186c4250ba1c1daa1bde8b3a0b26fae68f72608b2ffc9b` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2018q2.zip` | 29/11/2026 | `99daaf8af1fb1ba94b100613536d9dbee5e9a356f0736190963a3a68af623d54` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2024q4.zip` | 29/11/2026 | `9a2cbbaf39c94aa642b33d512f4def92b198d3bfd12d2267bcd27abe55b9902d` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2012q3.zip` | 29/11/2026 | `a5b705fab7948837fc890d820c2b809d4afdb0ff1836129ad5a16127275f0ebf` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2014q2.zip` | 29/11/2026 | `ab03600231a08369a980a31dde8bb78b6cd49f56d39ab7b90ca5bc0cfd52aa7f` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2009q4.zip` | 29/11/2026 | `ad23b114ecb430c3a05ee2f2be799e966a67591ef098c44311b2f1f632d3ea82` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2023q4.zip` | 29/11/2026 | `ad23c5505e59b7305e16bfebb8bb839476689330b85a3e1ce216f809b18d1521` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2012q4.zip` | 29/11/2026 | `af6629de7547f5d75c85abf170550b9466768071fcd419d5fdf1a1d026436e98` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2024q3.zip` | 29/11/2026 | `b1823f2d65189f0d5ecbb1968d683c59df762129ae1b23bda0394093a69e0da9` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2016q4.zip` | 29/11/2026 | `b8a9550c386ea95eefcc95fc3b3c19f2b1428c0a7f46d5d547a671c3f9284e26` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2015q1.zip` | 29/11/2026 | `baa9e434480b8299593b781e8156f855e0c4548677329f166f495cbae287e52e` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2020q2.zip` | 29/11/2026 | `bd796ea10c88e21205da013f9c3f6a20b2b14d3de94f0075e9f529e0ef9a3543` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2017q4.zip` | 29/11/2026 | `be03bfd71f356a7f53d82a40ee907bb51aec4f61d6ce97f059f2df785bc37658` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2014q1.zip` | 29/11/2026 | `bf55481c6e0088fb45e8efeb2d8de6912a9c3533da918376a24ca5f84144680f` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2014q4.zip` | 29/11/2026 | `c82395b7df380a95b30d652784372a5439dea9ed750d89784822bb643cbc4930` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2013q3.zip` | 29/11/2026 | `c9134387b650a9194f14b3f832f16aa1a72255c20a0e0b954001a643933cc849` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2015q2.zip` | 29/11/2026 | `d3cac325930af6ef145d26fb7e035d7933e900ce174a11adaabb33abd87fbfa1` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2009q3.zip` | 29/11/2026 | `dca07de82a7c40d28108cd3ba4fbce4225a9c5bd2bd9deea7167ff4992c8ddfa` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2011q1.zip` | 29/11/2026 | `e63b781a5e57e55d68e110a06d3f697e942a60e17f093bbdc1a16ac7152a7df5` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2016q2.zip` | 29/11/2026 | `e91daef1f83ab3a6a7a25425f1f09ac6c100be8e42ac7a54e539e1b0c303449c` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `eua/2026-11-29/submissions.zip` | 29/11/2026 | `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd` | `data/eua_manifesto.csv` e mais 22 | Histórico de entregas do EDGAR do dia do cálculo único dos EUA, entrada do estudo dos EUA; guardado no `chiocca-dados-privados` (achado EUA-05), fora do `dados-brutos` até a decisão de Roberto sobre os dados da SEC. |
| `fsds/2025q3.zip` | 29/11/2026 | `ebe25fa74c3655f4738ed9eb144af3953c3981c80f57d74829fb9ad68b114710` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2018q4.zip` | 29/11/2026 | `ecc103d0979dacdf6cfcc7f0b2273f7b6046c41a3aa7f2e2aacfb8ccd45bc122` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2023q2.zip` | 29/11/2026 | `f028f1e8d24313e7619aa87c7c683a459452e7e81a8e5ba72d7ce39ddf62bda9` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2023q3.zip` | 29/11/2026 | `f075d721dde4393dabd49c1746578294ada4665ec29c85c2b3184f44f6f09187` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2018q1.zip` | 29/11/2026 | `f7f0083d28779ff373cd097ded88d5408eae9cc178f89014ca3ed8b24dc84185` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `fsds/2017q1.zip` | 29/11/2026 | `ffb6989983c4c9f87e2f39166b20e4a21f024f0fe1adccc199e08da5fc94a915` | `data/eua_manifesto.csv` e mais 1 | Trimestre do FSDS da SEC, entrada do estudo dos EUA e das fichas do laboratório dos EUA. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |
| `era_py/era_py-0.0.37-py3-none-any.whl` | 23/11/2026 | `5f79fc223a17af9147b65a9a24f918355fc8a31f9341cd7fed8c0267b3591c0c` | `data/eua_manifesto.csv` e mais 5 | Pacote Python listado no manifesto dos EUA (`data/eua_manifesto.csv`); não é dado da SEC. Guardado pelo Git LFS no `chiocca-dados-privados` em 15/12/2026, por decisão de Roberto do mesmo dia. |

## Gerados pelo código e listas lacradas

Não são arquivos baixados: saem do código a partir das entradas, ou são as listas que ficam com Roberto. A trava aceita um SHA-256 desses só se ele estiver declarado aqui, e nunca num manifesto de download.

| Arquivo | Situação | SHA-256 | O que é |
| --- | --- | --- | --- |
| `eua/2026-11-29/empresa_anos.csv.gz` | no `chiocca-dados-privados` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` | Tabela por empresa-ano do cálculo único dos EUA, guardada no `chiocca-dados-privados`; tem alerta por companhia e nunca vai para o repositório público. |
| `lista_motor_v2.csv` | com Roberto (lista lacrada) | `0af834468287c89b5187f400b616baf2fab60cfbaa20a089c3a7b6bacc8eca7e` | Lista lacrada do motor v2: fica com Roberto, e a cópia do ambiente foi apagada. |
| `resultados/laboratorio/US-EXP-005-v1/2026-11-30/US-EXP-005-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `0d6d77a407eaebb0ed1f1e540e29c936c055a43f663d8a4c4e05cb05eb5a0ab1` | Tabela por empresa-ano do US-EXP-005 v1, gerada pelo laboratório dos EUA na execução de 2026-11-30 (commit e664e85); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `resultados/laboratorio/US-EXP-008-v1/2026-11-30/US-EXP-008-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `131df1e69db1e24b9f945b8fb0e92b50a1c0369d334774f11ea8c8e05197a0cf` | Tabela por empresa-ano do US-EXP-008 v1, gerada pelo laboratório dos EUA na execução de 2026-11-30 (commit ed70cc4); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `lista dos arquivos do IPE usados pelo leitor` | não guardada (gerada pelo código) | `135f6c092550559b85d1274b5cbf1abc15a8822d74416b493adf743424b0f234` | SHA-256 da lista dos arquivos do IPE usados pelo leitor (nome e SHA-256 de cada um), no cabeçalho de `data/leitor/maiusculas_assuntos.txt`; a lista não foi guardada como arquivo. |
| `amostra de textos do assunto da auditoria` | não guardada (gerada pelo código) | `165dc53d53a7fc75bae452fa261d90e356966896e664dbf3f86b4485121f6003` | SHA-256 da amostra de textos de `docs/assunto_auditoria.json`, gerada pelo código; não foi guardada como arquivo. |
| `data/base/contas_2010.csv.gz` | só no ambiente de trabalho | `2cf42c7f7af8f9f61bfe4d8071f1680f86baf2e5e0a87a3bf5a46a4f40c3bee2` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2020.csv.gz` | só no ambiente de trabalho | `3c43f586e969a3477b6b8b50f8f54b35827f3d37feb87c33c7ed34c73ef13c2b` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/armazem_mudanca5/contas.parquet` | só no ambiente de trabalho | `4095dee9b9061fae61c926cb5ea809803135e48c1b3dd5ae50eac86f45b52f02` | Tabela de contas do armazém da mudança 5, gerada pelo código a partir das cópias guardadas; a cópia está só no ambiente de trabalho. |
| `data/base/contas_2012.csv.gz` | só no ambiente de trabalho | `4572cae5dd978ef6a207288b94b3927d048094c26cfdb88ea0882a69a5341786` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `resultados/laboratorio/US-EXP-009-v1/2026-12-14/US-EXP-009-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `49d920d3ae194bae67f8373bbd6a962faa73aa05b69c5138894fe72d6b3c4731` | Tabela por empresa-ano do US-EXP-009 v1, gerada pelo laboratório dos EUA na execução de 2026-12-14 (commit 8835f62); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `data/base/contas_2018.csv.gz` | só no ambiente de trabalho | `52f675e09a92f9fad730148c7768db522e8789a90360ba323ecfa36575e09dbd` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2017.csv.gz` | só no ambiente de trabalho | `5855f698eed471fb522d3a2db827fb4f9c0bf5057b18e29533836b6c947f93e8` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `lista_estudo_2.csv` | com Roberto (lista lacrada) | `63a066928adcf31249e0147b825275f6c0944555e24b75258662ce2e30490bc6` | Lista lacrada do estudo 2: fica com Roberto, e a cópia do ambiente foi apagada. |
| `resultados/laboratorio/US-EXP-007-v1/2026-12-07/US-EXP-007-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `67fa6cf107a55f2e85f4a00e4518ecc80ec747da44b971f6b45c27afdc950030` | Tabela por empresa-ano do US-EXP-007 v1, gerada pelo laboratório dos EUA na execução de 2026-12-07 (commit 9f68208); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `data/base/contas_2021.csv.gz` | só no ambiente de trabalho | `6bf7bbdb0699a4a6526ca80f35c7b1a20811764970ce3da5477d55028a4be3d4` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `entrada fsds das fichas dos EUA` | só no ambiente de trabalho | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` | SHA-256 das 68 linhas dos trimestres do FSDS no manifesto dos EUA, juntas: o identificador da entrada `fsds` das fichas do laboratório dos EUA. Os trimestres estão só no ambiente de trabalho. |
| `resultados/laboratorio/EUA-03-v1/2026-11-30/EUA-03-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `8a1d3353813ead2a4a912a9d7da19f3cbfc553dd5f6e6569b386f3a0e8b3dcff` | Tabela por empresa-ano do EUA-03 v1, gerada pelo laboratório dos EUA na execução de 2026-11-30 (commit b1c36f4); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `data/base/contas_2014.csv.gz` | só no ambiente de trabalho | `98eb1c80120365e5c8362b7592781d44b9e505487111d8b4cc742cdc8c8ada5a` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2023.csv.gz` | só no ambiente de trabalho | `9a4ed2087601beb8998c635163c947df814b54f9847b6521c0328aad83f19001` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/armazem_mudanca5/manifesto.json` | só no ambiente de trabalho | `9db00fb532ee8ff43facf85d32f384bfb045018440c779b10547f7f6e83105c7` | Manifesto do armazém da mudança 5, gerado pelo código; a cópia está só no ambiente de trabalho. |
| `data/base/contas_2013.csv.gz` | só no ambiente de trabalho | `ab15df25f7b439c46e6390c545c136c0e5c01e1036f8626cc782b86c4d555d3a` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2022.csv.gz` | só no ambiente de trabalho | `add3eea48ea3936434487b99e925926f69a6c26e6a5612c4fb3c2dd9fee834b7` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2011.csv.gz` | só no ambiente de trabalho | `b00f4ed13d875b186a4e4d1790fc0232c3cf1cdf476df5f9428bfdd145603417` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2015.csv.gz` | só no ambiente de trabalho | `b47b9f2cc337473aa95929ae35c4f943fc4bf356e2c3bc65e79885f7b37b8074` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/contas_2016.csv.gz` | só no ambiente de trabalho | `b72f7fdaa79a28e112ab2673587b4784c6cb66a3756f3e056b57a05f5445df2b` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `data/base/empresa_ano.csv` | só no ambiente de trabalho | `c2bd7873f1da1a1c24b3dac12363a8161a7b9ace2387cef9fe13e2d06fbd30bb` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu este mesmo arquivo, byte a byte. |
| `data/base/contas_2019.csv.gz` | só no ambiente de trabalho | `c3502b0f17910a14357560643a6010f00482b0953440d1577c4add2e27c12537` | Arquivo da base do Brasil de 2010 a 2023, gerado em 15/12/2026 por `python -m chiocca.montar_base_ate_2023` a partir das cópias guardadas e lido pelo BR-EXP-001 v1 na execução de 20/12/2026; a cópia está só no ambiente de trabalho. Regerável pelo mesmo comando, como diz o mapa dos arquivos: montada de novo na conferência de reprodução do estudo 1, a base deu o mesmo conteúdo descomprimido, com outro SHA-256, porque o gzip grava a hora no cabeçalho. |
| `estudo-1/2026-12-15/sinais_empresa_ano.csv` | no `chiocca-dados-privados` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` | Resultado empresa a empresa do estudo 1, regerado pela conferência de reprodução de 15/12/2026 (a segunda execução, que bateu em tudo) e guardado no `chiocca-dados-privados`; tem alerta por companhia e nunca vai para o repositório público. |
| `população de textos do assunto da auditoria` | não guardada (gerada pelo código) | `ca2fcbc5d63263a8e4cb643f7e8c836f1784c1a673cf30d1c1e38616533b6181` | SHA-256 da população de textos de `docs/assunto_auditoria.json`, gerada pelo código; não foi guardada como arquivo. |
| `resultados/laboratorio/US-EXP-006-v1/2026-12-01/US-EXP-006-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `cca0fc261ef3f2ac9cebe6ab41a0069a9de269d324d6569de7179eb267fead77` | Tabela por empresa-ano do US-EXP-006 v1, gerada pelo laboratório dos EUA na execução de 2026-12-01 (commit 728b21f); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `resultados/laboratorio/BR-EXP-001-v1/2026-12-20/BR-EXP-001-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `e58fbbcc8006ddcadda0b9699e09b7e413bff5bf43a8065128b4a021da02c220` | Tabela por empresa-ano do BR-EXP-001 v1 (os valores limpos dos sinais, m, a proporção de fornecedores e o motivo de cada mecânica), gerada pelo laboratório do Brasil na execução de 2026-12-20 (commit 038caf1); guardada no mesmo dia. |
| `resultados/laboratorio/US-EXP-010-v1/2026-12-14/US-EXP-010-v1_empresa_anos.csv` | no `chiocca-dados-privados` | `ef6dd2ff58470b50dae921b687bb7387bbe93f0f8dca52e61c997a52e79d41ba` | Tabela por empresa-ano do US-EXP-010 v1, gerada pelo laboratório dos EUA na execução de 2026-12-14 (commit e60f1e5); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |
| `resultados/laboratorio/US-EXP-006-v2/2026-12-06/US-EXP-006-v2_empresa_anos.csv` | no `chiocca-dados-privados` | `f62e14372407441f117d82be181633aabbaba1a4a559677305b1b7e0c259604c` | Tabela por empresa-ano do US-EXP-006 v2, gerada pelo laboratório dos EUA na execução de 2026-12-06 (commit c8e40fe); guardada no chiocca-dados-privados em 2026-12-20 (mudança f do mapa dos arquivos), com a data de gravação dentro da execução registrada. |

Desde a mudança d do mapa dos arquivos (decisão de Roberto de 15/12/2026), o que os comandos congelados gravam no ambiente é guardado no mesmo dia pelo `python -m chiocca.guarda_privado`, que copia para a pasta de função do `chiocca-dados-privados` e confere o SHA-256 da cópia: os downloads da SEC em `sec/<conjunto>/<data do download>/`, pelo Git LFS, com uma linha no manifesto do `dados-brutos` que diz onde estão; o resultado por companhia em `resultados/<estudo, conferência ou experimento>/<data da execução>/`, com o SHA-256 posto nesta tabela pelo próprio comando. Desde a mudança e, os PDFs da CVM vão para `cvm/ipe-documentos/<data do download>/` e `cvm/enet-documentos/<data do download>/`, cada pasta com o seu manifesto. Na mudança f, as 8 tabelas por empresa-ano do laboratório dos EUA rodadas até 14/12/2026 foram guardadas em `resultados/laboratorio/<experimento>/<data da execução>/` pelo `python -m chiocca.guarda_privado laboratorio`, que só aceita arquivo gravado dentro da execução registrada no JSON do experimento. Os guardados antes continuam nas pastas de antes (`eua/`, `estudo-1/` e `cvm/<data>/`).

## A trava

O teste `tests/test_inventario_dados_brutos.py` falha se um arquivo versionado (menos os dos testes) citar um SHA-256 que não esteja no manifesto do `dados-brutos` nem nos do `estudo-2-dados`, a não ser que: (1) seja de um arquivo versionado no próprio Git (código, listas, documentos); (2) esteja na lista fixa de exceções de antes de 14/12/2026, que só diminui (o teste compara com cada versão anterior do JSON) e tem hoje 25: os perdidos e o `submissions.zip` da SEC; ou (3) esteja declarado neste inventário como gerado pelo código ou como lista lacrada. Nos manifestos de download (`data/*manifesto*.csv`), a declaração (3) não vale. O teste lê os manifestos dos dois branches pelo Git; sem eles no clone, falha.

Desde 15/12/2026 (achado BR-18, decisão de Roberto), a trava cobre também os documentos do ENET, que antes não tinham SHA-256 citado em lugar nenhum e por isso escapavam dela. Todo download do ENET passa pelo `python -m chiocca.enet_guardado`, que guarda cada tabela, relatório ou PDF de notas no mesmo dia, antes do uso, e registra o SHA-256 no manifesto versionado `data/enet_manifesto.csv`. O teste falha se uma linha desse manifesto não estiver no manifesto do `dados-brutos` com o mesmo caminho, SHA-256, bytes e hora, se a pasta não for a da data do download ou se o arquivo não tiver entrado no branch no dia do download. E falha se, fora do código registrado, algum arquivo chamar o download do ENET sem estar na lista fixa de rotas (`ROTAS_DO_ENET` em `chiocca/inventario_dados_brutos.py`), que só diminui. Desde a mudança c do mapa dos arquivos, a busca do armazém (`chiocca.v2.buscar_enet`) passa pelo download guardado e saiu da lista, e o job manual do BR-03 copia as tabelas guardadas em vez de baixá-las; o passo do leitor do job ainda baixa sem guardar e fica como ponto aberto para Roberto.

## Os outros SHA-256 citados

Cada SHA-256 citado que tem cópia guardada, por situação.

<details>
<summary>guardada no `dados-brutos`: 66</summary>

| Arquivo | Baixado em | SHA-256 | Citado em |
| --- | --- | --- | --- |
| `brutos/2026-11-23/ipe_cia_aberta_2012.zip` | 23/11/2026 | `0118951a04a1eb90b58914e133fd0bef7e98350c1df49d502e10455011a70b80` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2019.zip` | 23/11/2026 | `09f84e5f5485217c8b36f8379c36f718dbdcd6d6908b4e96b68861394e76fe97` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-12-08/cad_cia_aberta.csv` | 08/12/2026 | `0aa3e3ee51068406686160681762de63421d304ae53bfb7e985ac0044f14de80` | `data/mudanca5_manifesto.csv` |
| `brutos/2026-11-23/fre_cia_aberta_2020.zip` | 23/11/2026 | `17d2d911201f64dc8ff501104ce8fe343cd4ab3bdb41ea03eb6bfc2c4f6b80ab` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/ipe_cia_aberta_2019.zip` | 23/11/2026 | `1ece808881dc17f09dfaaa5cd81ee5ff9f96cb705f23787f269ebce24450ee55` | `data/manifesto_brutos.csv` e mais 8 |
| `brutos/2026-11-23/fca_cia_aberta_2014.zip` | 23/11/2026 | `1f70b5e3a544535affb47b04a0c60a618bef872bc783e6909940d2e7dad89e3f` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/dfp_cia_aberta_2017.zip` | 23/11/2026 | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2015.zip` | 23/11/2026 | `21be79d408fcc08e9edafcee941f02a339c5664e96b3ad83afd84f27ed838d60` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/fca_cia_aberta_2016.zip` | 23/11/2026 | `229b2cfc8c0ac5e60083932381364bbdb6666f028422c13a1ac5f6dccc9e3e6c` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/dfp_cia_aberta_2018.zip` | 23/11/2026 | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2024.zip` | 23/11/2026 | `2a18357545e0a807544e769e9c3385d94bafe6540a559a314eef75fd0de98065` | `docs/funcionarios_fre_numeros.json` |
| `brutos/2026-11-23/enet/123489_con.csv` | 23/11/2026 | `2a3d4f89455e34a3362922b418c90ca3c1b07cd63b9e15b3e4687ce8ef3c2888` | `data/estudo_2_manifesto.csv` e mais 1 |
| `brutos/2026-11-23/fre_cia_aberta_2013.zip` | 23/11/2026 | `2c746f2cf0636236972a06be1d4e15dabaac15281e88753505acae9385a76f79` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/fre_cia_aberta_2019.zip` | 23/11/2026 | `30f461d5d3b3cdbab84faac20c158c6a41cea1ee0223c40d988db9845e2c6a51` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/ipe_cia_aberta_2015.zip` | 23/11/2026 | `35442297cf883e17194d026ec459b406ed14162048f88d8373333ac691404154` | `data/manifesto_brutos.csv` e mais 8 |
| `brutos/2026-11-23/ipe_cia_aberta_2013.zip` | 23/11/2026 | `369ed51fbb1bccf3d4820dc63882b8aad09762aaab084658cd5de9462a874fcd` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/dfp_cia_aberta_2015.zip` | 23/11/2026 | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/dfp_cia_aberta_2012.zip` | 23/11/2026 | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/meta_cad_cia_aberta.txt` | 23/11/2026 | `3bb4c788ad8e9cefd024e4d241fcde41270116fd37fb31ad53a4a6984ab43255` | `data/manifesto_brutos.csv` e mais 2 |
| `brutos/2026-12-08/dfp_cia_aberta_2022.zip` | 08/12/2026 | `3c6b78563339129c968c6e8dcf926813dfa6b3dd56819fdb270edee9a7f96626` | `data/mudanca5_manifesto.csv` e mais 1 |
| `brutos/2026-11-23/ipe_cia_aberta_2022.zip` | 23/11/2026 | `44e4a5bf88efa6696b9150f4b7fde3693cbf7ec79d511b65a62c0135ac674c5d` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2017.zip` | 23/11/2026 | `48127cf15d8baf4d31b9544b266f9511962db158d591fc9803e335a8ab081d45` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/fre_cia_aberta_2022.zip` | 23/11/2026 | `4e0f7ef48ec8785ba43f35d250dd24f73f240314648fbe8c373ba36e56653e56` | `docs/funcionarios_fre_numeros.json` |
| `brutos/2026-11-23/dfp_cia_aberta_2023.zip` | 23/11/2026 | `504b124cb4073ff9e156ffca977565f10cd62589dbf9b1a716d433cddfc6651d` | `docs/auditoria/contagem_br14_br15.json` |
| `brutos/2026-11-23/ipe_cia_aberta_2010.zip` | 23/11/2026 | `5a59cfe177e36263fe7ba2e722cf45f2f82b5453e516d15d30871e65cfa58be8` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/ipe_cia_aberta_2017.zip` | 23/11/2026 | `5bdcc18b2c1ef7c5d593633a50d7737e35c22b610fe170dc16384c2d20a1a16b` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/dfp_cia_aberta_2021.zip` | 23/11/2026 | `64b8693b709538a0357c5179ae02231cb380d0000956ee57a873a21d4efda2e4` | `data/manifesto_brutos.csv` e mais 10 |
| `brutos/2026-11-23/ipe_cia_aberta_2024.zip` | 23/11/2026 | `65878657e487ba86b717e93f112a11cf08faf0356ae245ef6e0e72b0fbac80e2` | `data/manifesto_brutos.csv` e mais 4 |
| `brutos/2026-11-23/fca_cia_aberta_2021.zip` | 23/11/2026 | `65ba4b0225e9b2106901cdf348215933be8affba79925fc71361e2f6818c7999` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/fca_cia_aberta_2015.zip` | 23/11/2026 | `74326a566c405d703b56af257c9fade687f112f372ae68b8624719becc8215f2` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/ipe_cia_aberta_2020.zip` | 23/11/2026 | `757704676e462302d7c5234bd48f8ea5fa7a4b2dda7f15b1f882f3025429b910` | `data/manifesto_brutos.csv` e mais 8 |
| `brutos/2026-11-23/dfp_cia_aberta_2016.zip` | 23/11/2026 | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2018.zip` | 23/11/2026 | `7a349acbce124fdb0846c371b3e68e5ff06781ead4b8713d6080eabf6737d082` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/fre_cia_aberta_2011.zip` | 23/11/2026 | `7ef45a3f8fa9d62f396cc11a692566e9d16137cc6d0ffccaaff8d8d507b4cad8` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/dfp_cia_aberta_2011.zip` | 23/11/2026 | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2014.zip` | 23/11/2026 | `8797e5b66f4c126d9266746ab704bdb0d787ed5d92dca917ceffa2749b150a50` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/fre_cia_aberta_2021.zip` | 23/11/2026 | `882e4c19c0719b7ac75f8e906c264fdd69b899cf0a2942ad00c4eb14a1b855bd` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-12-08/dfp_cia_aberta_2023.zip` | 08/12/2026 | `8a1d3fcbe713bb6ea7dbb028605f9a83ee2a94e4157d3b198e04732ad22705ec` | `data/mudanca5_manifesto.csv` e mais 1 |
| `brutos/2026-11-23/ipe_cia_aberta_2018.zip` | 23/11/2026 | `8bc30f64ec4e2b2ec6805de1fa97afd10d8790d2334a6350b71221661ccdf9ea` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/dfp_cia_aberta_2020.zip` | 23/11/2026 | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2010.zip` | 23/11/2026 | `9a9b933fa02c96f7cf632dbb1f7b004bb78696c81c989792b1eb60f70b001021` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/dfp_cia_aberta_2022.zip` | 23/11/2026 | `9eb49d92587a031b72017678630cecd438e85ac59fdb38fae62a35fe4960899d` | `docs/auditoria/contagem_br14_br15.json` |
| `brutos/2026-11-23/fre_cia_aberta_2010.zip` | 23/11/2026 | `a83d0dd42ed2fc57d83245ef75561585179eaff68351454a9c804dac2611970b` | `data/manifesto_brutos.csv` e mais 1 |
| `relatório do auditor (ENET)` | — | `aa25acf7fd620df9090c9683853be37693384f7492e939836f9bc9bc2059d787` | `docs/exemplos/americanas_2021_em_2022-04-30_en.json` e mais 3 |
| `brutos/2026-11-07/cdi_sgs4389.csv` | 07/11/2026 | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` | `docs/estudo_2_codigo_congelado.json` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2018.zip` | 23/11/2026 | `b20056b00927c5261ba587b668e52e4cdfe2d989e7d794491b2bb127fbd0a8cd` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/ipe_cia_aberta_2016.zip` | 23/11/2026 | `b216fc82aa83206d8c7ded8f7841f1ca70572f0d2b10f0655971854ceab179d7` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2023.zip` | 23/11/2026 | `b4a26fffd69c933eb1c30348e9b1c72141d1661c2a7ce520837b484865e17513` | `docs/funcionarios_fre_numeros.json` |
| `brutos/2026-11-23/ipe_cia_aberta_2021.zip` | 23/11/2026 | `b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7` | `data/manifesto_brutos.csv` e mais 8 |
| `brutos/2026-11-23/dfp_cia_aberta_2014.zip` | 23/11/2026 | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2012.zip` | 23/11/2026 | `ba68b8e8c12b74fc56bf76a75ae582aa53e5adef1d61d940d5191c55b9be2e06` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/dfp_cia_aberta_2019.zip` | 23/11/2026 | `bc82a1162b44686e8953b521e3424a5938b6661ff4655f832db4ea9488296a0d` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/cad_cia_aberta.csv` | 23/11/2026 | `bfa32041402a430b8cc1e5237d377554035369f511d0c9c2169a0182b4105d8c` | `data/estudo_2_manifesto.csv` |
| `brutos/2026-11-23/fre_cia_aberta_2016.zip` | 23/11/2026 | `bfd0513d903cb3e5a43360dcb1673b3c9ac1f23396974726cca764df64d481cc` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/dfp_cia_aberta_2010.zip` | 23/11/2026 | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fre_cia_aberta_2017.zip` | 23/11/2026 | `cb90963d1e7d6b2416265eb7aa0a463b98d067ade096f47b724467184273b0ab` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/fca_cia_aberta_2020.zip` | 23/11/2026 | `ccf2ac081747da9ccefa50349a5494c263763d5dd8bb961565fd2ae64c264b20` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-11-23/fre_cia_aberta_2012.zip` | 23/11/2026 | `cd48dd32bab6d410dc523a3de0d27ca3bb7ebd8c403e6fa1de647b1454fbd069` | `data/manifesto_brutos.csv` e mais 1 |
| `brutos/2026-11-23/ipe_cia_aberta_2011.zip` | 23/11/2026 | `d499177fb7ac34708db372582d6a885f11d264cb8add760da2f930958b9cf63d` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2013.zip` | 23/11/2026 | `d62ef489d8c1208ef3d41cfd25a093b8fcb5f6b47640e59288aece45d4962cce` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-12-08/fca_cia_aberta_2023.zip` | 08/12/2026 | `d6baba0e4daa8ad720500e74e53d131075f7326448d3c090a8df21e32268332f` | `data/mudanca5_manifesto.csv` |
| `brutos/2026-11-23/ipe_cia_aberta_2014.zip` | 23/11/2026 | `ec6ac4b2ef19cf69058a4a16fc64efd14bca6c40b50d1ae63ce5647c2ed208bd` | `data/manifesto_brutos.csv` e mais 8 |
| `brutos/2026-11-23/ipe_cia_aberta_2023.zip` | 23/11/2026 | `ef1093983df55399b8ec02255eaa822d941ea797f881d00b8f61f23fb63fb1b0` | `data/manifesto_brutos.csv` e mais 4 |
| `brutos/2026-11-23/dfp_cia_aberta_2013.zip` | 23/11/2026 | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` | `data/manifesto_brutos.csv` e mais 6 |
| `brutos/2026-11-23/fca_cia_aberta_2011.zip` | 23/11/2026 | `f5c7aaa2a4464b4232a05d77c288d33bca5474edd72199a9295d6fa2a34012e8` | `data/manifesto_brutos.csv` e mais 5 |
| `brutos/2026-12-08/fca_cia_aberta_2022.zip` | 08/12/2026 | `fedf73afd737811009403f7dac6e4023a6824b1ac78b4bfe825bf239b92b34cc` | `data/mudanca5_manifesto.csv` |

</details>

<details>
<summary>guardada no `estudo-2-dados`: 29</summary>

| Arquivo | Baixado em | SHA-256 | Citado em |
| --- | --- | --- | --- |
| `dfp_cia_aberta_2024.zip` | 20/11/2026 | `0a1e41edc81900df6605448acb2fcf6fae36f9a8ac4756a7d658cd7c718a1501` | `data/estudo_2_manifesto.csv` |
| `enet/146029_con.csv` | 21/11/2026 | `162772b2af6a20a766332c61c2f31f447d865f27ca0fd9ea0e45e7207f2d73cf` | `data/estudo_2_manifesto.csv` e mais 1 |
| `fca_cia_aberta_2024.zip` | 20/11/2026 | `169e209876b9e1c11568019e74bbd1b9a4cfc91d37b361b1138ab43707c96cbe` | `data/estudo_2_manifesto.csv` |
| `enet/146154_con.csv` | 20/11/2026 | `18518711c39a5f3539deee51ec0efa33f627378974586eaeab7030b52bd5aec6` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145889_con.csv` | 21/11/2026 | `189260865053fc1c3334e99654277a73f7f4cea59ed14950c367d5e53ef46514` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145801_con.csv` | 20/11/2026 | `28d9d600a1dc08d68dc2137f2c8583c56a6cf69a88057d437d43407b84be30f4` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145968_con.csv` | 20/11/2026 | `31f5ab1639e2334c763dbef73fb89d780a35aad12121c76da8acb6e26a3a9aa9` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/138015_con.csv` | 20/11/2026 | `39b42c3a0d40432fede186b26033aaa2735664c12fa27a8d38ec8df685cd88db` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/155969_con.csv` | 21/11/2026 | `474ccf9ee6399fd7debf7623a62b0b9469ba75405fd898d541a111b962608959` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145948_con.csv` | 20/11/2026 | `4f734c89e6e061941af7246d93cb5b607b1cc603e93cb9262796a44fb3c7268d` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145711_con.csv` | 20/11/2026 | `579bd0a5ce40e8ca802306b36bbd0677ac9bd2e0643f804aee86ef21abc41000` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/146245_con.csv` | 20/11/2026 | `58ef75bf14ef109c2ee219b6b0a8e008932c4c5f9e83615712ac7b0bb5189263` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145588_con.csv` | 20/11/2026 | `65394703a12c0a4c39fed91da1b5914797b65b2f9f797257166064626ec4d594` | `data/estudo_2_manifesto.csv` e mais 1 |
| `dfp_cia_aberta_2025.zip` | 20/11/2026 | `6b24bc65a614605e2c1e45ae1fa237ebbe72672467e87f7761cca94f3e6bc040` | `data/estudo_2_manifesto.csv` |
| `enet/145888_con.csv` | 21/11/2026 | `86c66a6eec10950d3d6164ed144afea47f377d9d55cb51ae11d0f18cb10e653b` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/144598_con.csv` | 20/11/2026 | `8d95d43d2c722208529c7a6e1e005f85a91f0dc5bd1b6d2a15b91d0f9dfcfbda` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/156095_con.csv` | 20/11/2026 | `96d38b0a27edc7a86195db0eec1b86f7acbdc418ed1a0fb7fcab31b0543f9e4b` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/141578_con.csv` | 20/11/2026 | `99bee9897e076c32b6cdfc58ce55cfc901918375f9da6afe6dfa19bfb22507fa` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/155516_con.csv` | 20/11/2026 | `9f23d1fd905f2054f719b4e8083968709fbaa0615d9410eee5d6b554b2d206ac` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145896_con.csv` | 20/11/2026 | `b4669af717ee698d308663e660e17c87ead470059de9c39e8f76dda80b6fa468` | `data/estudo_2_manifesto.csv` e mais 1 |
| `fca_cia_aberta_2025.zip` | 20/11/2026 | `b7d2e3b98b99e9e595efa0d3575cd40a55c5dbf15d8d4087c5c3f4afec08f1d4` | `data/estudo_2_manifesto.csv` |
| `enet/146070_con.csv` | 21/11/2026 | `c228d4bfc4b0c9feefa3c4e06e97654cbea4f0a11babfdf30dd6432aea412cf1` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/146383_con.csv` | 20/11/2026 | `d5c608703106596c04d5d0e00334b487825bd05f7bf60b5c0e13586b7c3d8d34` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/155446_con.csv` | 20/11/2026 | `df787bea09e0dd96446c88e8efea4f486596725467ceb1a2d034c446f408a532` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145626_con.csv` | 20/11/2026 | `e752375e9a56c2017a9d16363594b1d7e386dd94c8f28a751853dd11f7e3b2a7` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/154846_con.csv` | 21/11/2026 | `f901c2a88862f6c88173ccf8d56601d1f168fb6c01695e062605557f3b6a555c` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145462_con.csv` | 20/11/2026 | `f924d0cbdde3e34396a9a88ff09a2b61d00c1ad2d9c2cbef947690a80c9e0dce` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/146064_con.csv` | 20/11/2026 | `f9a33700552f1b4c6d8e8ea10372af944fa9729f11f6f265f80c77ac84f08515` | `data/estudo_2_manifesto.csv` e mais 1 |
| `enet/145225_con.csv` | 20/11/2026 | `fef782aadd8c8f03eafaed32d28f08d8b85c56bbb7c8565ca44a48dd1549c898` | `data/estudo_2_manifesto.csv` e mais 1 |

</details>

<details>
<summary>no `chiocca-dados-privados`: 4</summary>

| Arquivo | Baixado em | SHA-256 | Citado em |
| --- | --- | --- | --- |
| `fato relevante (protocolo 858751, versão 2)` | 07/11/2026 | `298cc4babae20cc142626d33ad1b01ec38ba17b3f87b1a4a58802d32eabbd638` | `docs/fontes.md` e mais 1 |
| `notas explicativas (ENET)` | — | `a8a14bde47a708a265bcf406a3916b006777f96fa80609bf6055e6714c807f6f` | `docs/exemplos/americanas_2021_em_2022-04-30_en.json` e mais 5 |
| `fato relevante (protocolo 833599)` | 07/11/2026 | `b908c6b35f161c86fc632faf0e4750fed6813be06c4cae7d1591c359cce1e877` | `docs/fontes.md` e mais 1 |
| `ata de assembleia (protocolo 875411)` | 07/11/2026 | `fbd901da26543fe9d1aeee4e829ac88fd2ec7db8c28da31d70a883ba1bb71b7c` | `docs/fontes.md` e mais 1 |

</details>

<details>
<summary>versionada no Git (o próprio arquivo): 207</summary>

| Arquivo no Git | SHA-256 | Citado em |
| --- | --- | --- |
| `tests/leitor/casos/guardados_f1_2/h22_documento_completo_com_tabela_formulario_e_parecer.json` | `00fdb9a763917797a3fe64c224bcf16b294c1f39a04c4750940c5ea2676a2d39` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados/g13_parecer_negativa_de_opiniao.json` | `0152cd11e16209c82a7f109dbeb13cbd2ca80c55242ff00b1b121febb13ba1e7` | `docs/leitor_medida.json` |
| `docs/pre-registro-eua.md` | `03f68f9a65bb7f20f0d60952bc4a5c83f8224b499d3eae9acf0c1e02a5eb297b` | `docs/carimbos/eua-registro.txt` |
| `tests/leitor/casos/guardados/g06_subsidiaria_integral_e_fundo_de_pensao.json` | `04a8ac172b1b25b2144e433496720c7585690595f77fd0d5c062c2e35e387944` | `docs/leitor_medida.json` |
| `tests/referencia/gerar_exemplo_motor_v2.py` | `04fa04bcebe471cf9620d6a23e45d6e4a035d78ea6eec5b434c74119e1520ef5` | `docs/motor_v2_codigo_congelado.json` |
| `tests/leitor/casos/guardados_f1_2/h10_tabela_toda_em_maiusculas.json` | `060cda78696b63af0401a77e5c570c530afe7c4f4eb82bdb4d40a6b06c1b260d` | `docs/leitor_medida_f1_2.json` |
| `chiocca/eua/sec.py` | `062b883a45b0ed57f975bbcea71df76c732d9dfb87bd3023ee5d45a285569de4` | `docs/eua_codigo_congelado.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e12_valores_zerados_e_subtitulos.json` | `0882eafc1d9f3390ba5da96ad63c122fd581f1166c02ed3a20be36babfc104a7` | `docs/leitor_desenvolvimento_f1_2.json` |
| `chiocca/laboratorio/eua/us_exp_005.py` | `08eddf85c501b0b4b98875af9fc03554dd53def97a4d02b3e3d11d3c34920c72` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `chiocca/v2/motor_v2/__init__.py` | `0c2cf370a80f01312b6da91854be5acca94f1a00bd18c75efbc789304b6ddd4e` | `docs/eua_codigo_congelado.json` e mais 1 |
| `chiocca/v2/leitor_f1_2/ler.py` | `0fc6b78b2d2570f2e4a4c75bf8f68b0cc88cb355adb7e94c918725df9089e733` | `docs/leitor_congelado_f1_2.json` |
| `tests/leitor/casos/guardados_f1_2/h20_parecer_sem_ressalva_com_enfases.json` | `1133176e9570b1f5aa18ac091027785b38c45e3161370179c8f5d8a02488f1cc` | `docs/leitor_medida_f1_2.json` |
| `data/leitor/vocabulario_assuntos.txt` | `13a20c1b9697cd8bac5bc13f710affcd55b7aca760624041eb76ee2c46585705` | `docs/leitor_congelado_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d05_garantias_pcld.json` | `14cb64ee9f279573665332eacb7a25992a2b7e8e45386d0c581d720904080a8c` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/d14_formulario_pessoas_fisicas.json` | `15871eea096af4c129b1b4d246763659f3d1b5e6b02859be2923622ff096612f` | `docs/leitor_desenvolvimento.json` |
| `data/estudo_2_manifesto.csv` | `183780ee9145529c52cc775a8eed4f571df56009ae92621a38ee6da7bf406971` | `docs/carimbos/estudo-2-lista.txt` e mais 3 |
| `chiocca/v2/estudo2/abertura.py` | `1a296215b9cdb123eb6461ca43e8eb1adfcff3ed8445bc266d6ed860041e84d0` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/desenvolvimento/f1_2/e13_nao_e_controlada_e_companhia_como_controladora.json` | `1a356217c353d39ead0e3ea9f3a4c032c9f4989a350e1935a69238518addfaee` | `docs/leitor_desenvolvimento_f1_2.json` |
| `chiocca/v2/motor_v2/avaliacao.py` | `1d0a0668f0cb9103ffaaaefaea7d6dfa3576515bf0bfcfa37b8ebd6897c5c4b1` | `docs/motor_v2_codigo_congelado.json` |
| `tests/leitor/casos/guardados/g15_pdf_sem_texto_com_formulario.json` | `1d5483e58b1fc8e238574467e41bf624e08a8251a163770c4d0e5299f2eebbb4` | `docs/leitor_medida.json` |
| `chiocca/v2/motor_v2/motor.py` | `1df648b878439fd6686f2edb684d99d73a45bf3bdab737a5e2ac8de1a374796a` | `docs/eua_codigo_congelado.json` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d25_risco_sacado_sinonimos.json` | `1e4111dec53fa893d99c08fe47503b56e00ec91db29afbfe309c8eda4b5343e1` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e05_na_qualidade_de_controladora_com_tabela.json` | `23cd4bc8ab504e495ad290c3272a54e955f0d6dc3d4c0ce702c3da37487ab6dd` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/guardados/g16_nomes_de_pessoas_na_nota_e_no_formulario.json` | `240317c218582e1f86406c1d5f7961378238eb5e8b4b90499ef05d3a4dabc8c7` | `docs/leitor_medida.json` |
| `tests/leitor/casos/guardados_f1_2/h01_tabela_ativo_passivo_resultado.json` | `2568a8e2f46f2b6fe4bc3c45a0b45660207e52a1845717cd21fb385207ab6364` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados/g04_controlada_em_conjunto.json` | `2591b2e9a8b812a3f30773195e8a51a994032aeb077316506175072c69d4e753` | `docs/leitor_medida.json` |
| `chiocca/v2/leitor/ler.py` | `280e4e7b18d5e582bc8adce53e80dfebe2e68f191e9d8499b51dc1b2b01089ad` | `docs/leitor_congelado.json` e mais 1 |
| `tests/leitor/casos/guardados_f1_2/h12_controle_compartilhado_e_empreendimento_em_conjunto.json` | `28ca30dfa9231eb8c0fa770061a62357c3927d6784cac6fbb761cada37109ffe` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e03_companhia_controlada_por.json` | `293ab59d05bd57e0c7d1c0092c5857225403542349df7be0a0abd2887eb83aa5` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/guardados_f1_2/h02_tabela_com_colunas_por_tipo_de_parte.json` | `2a7725190e9c1a60ca3bb44592cb578d5d2008143d8679b7ef792615d081c30e` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d02_nota_em_duas_paginas.json` | `2ca6651b885fc4727b6d86c23c7dffc258e7c3eb10bdf5783d4c3b0141910117` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/d27_parecer_formato_antigo.json` | `2d69a9a1ceac3a81ffd2420c5fa21f92c11d39c5edd1b354348b6cbfd648f5da` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados/g18_sem_nota_de_partes_relacionadas.json` | `2dbb88acfa618d3e6807c2410d607539ccbcace9d4968def2dd3f4d61632f444` | `docs/leitor_medida.json` |
| `chiocca/texto.py` | `2dbcb32d01d486fd28850d26d68e97192b336520e0bff1c0e5926c5544b2a620` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `docs/confirmacao_eua_referencia_cobertura.json` | `2e9b901cda19867fd2ec1643b699f899519a70ecb6d5764ba4375f83a2876998` | `docs/confirmacao-eua-ensaio.md` e mais 2 |
| `web/fontes/chiocca-serif-700.woff2` | `2ee7b4aaf2f9aff4ecf943449eda02e8a64500a1ee68408780a6410cc9321f52` | `web/fontes/ORIGEM.md` |
| `data/leitor/nomes_comuns.txt` | `2f310ca150ec4be23410c15b34badbb83306fffbc4fd6e5f30de619b228be7a0` | `docs/leitor_congelado_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d19_pdf_sem_texto.json` | `2f78c55e1b3cb7454ba37735849bd3149481967ff67d2873e7a26058225e569e` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h13_na_condicao_de_controladora.json` | `30a8fc10368544a901ca60d94ae37c4b13bf2eed00f2baae0c7ea54078f241c8` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/leitor_f1_2/assunto.py` | `31853dc24874e8fd914aeef7b26717e943df335935a2a2e225eed9498d2afe29` | `docs/leitor_congelado_f1_2.json` |
| `chiocca/v2/leitor/secao.py` | `31c2446b4f41f85ce4811c0a4f6790f64b3656d93063be6f3423228972de5e5f` | `docs/leitor_congelado.json` |
| `tests/leitor/casos/guardados/g11_parecer_com_ressalva_e_enfase.json` | `33ce0937d98c25c174909901d1b034f95fe3455f966938f4d4bd5811c9800310` | `docs/leitor_medida.json` |
| `chiocca/eua/itens.py` | `33e827bf1a7739ca9d680616bdbda5b159daff80be004016d2bb3c4b46a6ee53` | `docs/eua_codigo_congelado.json` e mais 2 |
| `chiocca/cdi.py` | `357dc4565f4a8f2077c4c0119bd5346b68badc8091a4baff757c08c1b748ada8` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados/g03_politica_investimentos_e_instrumentos.json` | `37565711f81c334fdfee7ea5ffb10c8127fc77844fbb07dfef91b4b0e0ba46f8` | `docs/leitor_medida.json` |
| `chiocca/laboratorio/eua/poder_r2a.py` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `tests/leitor/casos/guardados/g01_maiusculas_mutuo_da_controladora.json` | `39d005730294217551a7b448c41a0710595f94b32b5bb47b44cfa1e2a6f76ef1` | `docs/leitor_medida.json` |
| `tests/leitor/casos/desenvolvimento/d26_condicoes_e_familia.json` | `3aa194f6b2df5c501e2d6334f1187b05e3685ecd192f58d06c42ff10e677cd3d` | `docs/leitor_desenvolvimento.json` |
| `chiocca/eua/fsds.py` | `3dd6a72d748392c46a200a7607945fbf76b9364a97e023b2740ae10f2e44915d` | `docs/eua_codigo_congelado.json` |
| `chiocca/v2/estudo2/__init__.py` | `3f70b6ba9d9577c7e15d619938f62900af5f0b31921bccf53b3e8119f2ba2843` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/v2/leitor_f1_2/partes_relacionadas.py` | `40aa3b03e7ba778277370062a25ef99ccea454282c38850ec67b424e56805372` | `docs/leitor_congelado_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d12_nome_sem_tratamento.json` | `40de75d43104fcbc6dec3e2b40210733888761e2e09fe4db7e330868925b9bfc` | `docs/leitor_desenvolvimento.json` |
| `data/eua_manifesto.csv` | `42566ad170dff6f1c8948ee3d59aa1d4c62565eb1c8108a13bff62abe96d843c` | `docs/auditoria/contagem_eua_19.json` |
| `chiocca/v2/estudo2/registro.py` | `44662a5ba04163cf8d464cd2b8ebdc01820219056eb258bd7f725ac5f22cd2fb` | `docs/estudo_2_codigo_congelado.json` e mais 1 |
| `web/fontes/chiocca-serif-600.woff2` | `4813617d9626c1f945fbcfe7efb09ce9d1640475bae841f5df0c1d6ae0d3b9f2` | `web/fontes/ORIGEM.md` |
| `chiocca/v2/conferencias.py` | `4833c1f9400d2f648e60d62dfebdbe5bbf2894c885541f5dfe535b1ee219aefd` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/v2/estudo2/gabarito.py` | `48db08b38bebff7d208f5d567b810a6cb7c42576a92a23675110be57c53048b5` | `docs/estudo_2_codigo_congelado.json` |
| `chiocca/v2/motor_v2/escore.py` | `4b7a8e2864fbb6c81089d8714513e0e951944e4d15e59731ab3c6fa9251ac657` | `docs/eua_codigo_congelado.json` e mais 1 |
| `tests/leitor/casos/guardados_f1_2/h11_companhia_subsidiaria_integral_de_outra.json` | `4bda92ad8b1e609218ef620121c887807ea16829d796a63a90c2e3866e691906` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/motor_v2/registro.py` | `4bfc007375fc467f7e599ac1c6f025598c94e79c444d38cb0ce1eb081e594467` | `docs/motor_v2_codigo_congelado.json` |
| `chiocca/grupos.py` | `4fb68397b0b4b657fd3ae4c6c079063f98b955fe55a1128cbd3ddbb9695c4bf1` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/v2/leitor/baixar.py` | `512aa581b32fa3ae350e4e54731c9277e650e983424812eeb4be3d1df5f97785` | `docs/leitor_congelado.json` |
| `chiocca/laboratorio/eua/us_exp_006_v2.py` | `527b7f2c449028a5d1ba5f6bb4eccd9a595df3f9967010fe4eea42fc14506a1c` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `chiocca/eua/depois_do_resultado.py` | `52fd482c15216b43cee241e33023525947be02da0343b00f56ee4da9e9d75b79` | `docs/eua_protecao_registro.json` |
| `tests/leitor/casos/guardados/g12_parecer_formato_antigo_com_ressalva.json` | `53a2cd5492362c90a632e028a16e6d8ab54e7b759da301857a6b0cb6a6529b98` | `docs/leitor_medida.json` |
| `chiocca/enet.py` | `53b1612568a9bdd71a0f137da543b98c1d14f21311a27328fc35704f39b423b1` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `data/gabarito_estudo_2_parte_1.csv` | `541396895deaa4aa5e5223c392c60e248aa7ef1093a430c7b556cbefb092983c` | `docs/carimbos/estudo-2-parte-1.txt` e mais 1 |
| `tests/leitor/casos/guardados_f1_2/h04_tabela_em_duas_paginas_com_continuacao.json` | `56584d6b8f1b893646d5a2434f17052f20e2ddf52454589f595be257620e54dd` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/leitor/excecoes.py` | `567e5e84a553ef95f5c32905bc4d020d31f778855de4d097617afe0d8d7bf2ce` | `docs/leitor_congelado.json` |
| `chiocca/sinais/mscore.py` | `5817e274eff1b943a43766d5db16e312e87dfd9624d7e8ff1b636446ad915359` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/laboratorio/eua/us_exp_008.py` | `5a87c5c3acfe63fdf440703329fc78ef6e263d773fbfd920bce9b827592b4de4` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `web/fontes/OFL-Inter.txt` | `5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57` | `web/fontes/ORIGEM.md` |
| `chiocca/eua/registro.py` | `5f6316bbdbf4a00527ac0c8626bb4a19bfec61cc5bae01b4898a43f44b65818b` | `docs/eua_codigo_congelado.json` |
| `web/fontes/OFL-SourceSerif4.txt` | `5f94c3fd3a23131a417ab5a0c8452de57e70c3cfb9f604d88241f7065ebf9fd9` | `web/fontes/ORIGEM.md` |
| `chiocca/v2/leitor/partes_relacionadas.py` | `615d9ff15332cee9fd41564a4c5b1bfce6ee052bfd7e1b2981df82067b1a7f85` | `docs/leitor_congelado.json` e mais 1 |
| `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` | `61ee64a991aa447d5e31c409278795bbe16495ed09b1e4aaec0faf3df3340e84` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `tests/leitor/casos/guardados_f1_2/h21_pdf_sem_texto_com_formulario.json` | `6423bc59b58a1d32bc166397e147bdee452431e3203ab77d9ac9562c5b64a358` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/estudo2/lista.py` | `6426e7f8bbf30c81214276a8ad6a15eb8c17362f90eaa8cea74d8bd408b9c85d` | `docs/estudo_2_codigo_congelado.json` e mais 1 |
| `chiocca/eua/estudo.py` | `6440c49a6ede796e51f2b6c3d7e1c2b63201bd939afe1507feb87c652b0f4ffa` | `docs/eua-notas-de-procedimento.md` e mais 4 |
| `tests/leitor/casos/desenvolvimento/d08_risco_sacado_negado.json` | `648780660c65f80924ba6463fb6c8ab65df2d41178935a1dc4e4928a5ab9f2ee` | `docs/leitor_desenvolvimento.json` |
| `docs/eua_depois_do_resultado_contagens.json` | `64e9d70547490129e3a1ff65194827b950171468a7b97bd55d14a2f3e4294041` | `docs/eua_protecao_registro.json` |
| `web/fontes/inter-700.woff2` | `65835e1933d1ee98c25501995b070ccb9d4e01d99d2c4f7b54a78332b9556b08` | `web/fontes/ORIGEM.md` |
| `chiocca/montar_base.py` | `671fc0ca85c6e674536af6d6d4125f23dbceb32bbd794a1d4240726dfddfa9cd` | `docs/estudo_2_codigo_congelado.json` e mais 1 |
| `chiocca/v2/leitor_f1_2/__init__.py` | `68c9503da27205e6c50e2055ff3f74a8a6ba29d4212ad87af40158596b7c6196` | `docs/leitor_congelado_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e02_a_receber_a_pagar_receita_despesa.json` | `6a8e8d207205a8f80a995291eb058d18f92edb75fc5f0cdcef018faabb295385` | `docs/leitor_desenvolvimento_f1_2.json` |
| `data/exemplo_motor_v2.json` | `6d0037e0fb16277ecaf71bbbbc1b3d1112bd2e570b82377b8b27dbfdcb268775` | `docs/motor_v2_codigo_congelado.json` |
| `tests/leitor/casos/guardados_f1_2/h07_tabela_com_provisao_e_baixa_de_incobraveis.json` | `6d13bab8838aa90b3bdf1169bce2b061c2546c259c6374ea0af52c05ed302406` | `docs/leitor_medida_f1_2.json` |
| `chiocca/base.py` | `6dccafaa201c3d85e2c311670096aeeed66cddcc8c947dffc84237cb6dc33168` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados/g17_controladora_como_titulo_de_tabela.json` | `7041e616946cd9c21ba7bd76eaa4b0f045ee28bdf97e58cc2aae4f1404708656` | `docs/leitor_medida.json` |
| `chiocca/v2/leitor/__init__.py` | `7291eabb9dce623e1dc9606d9017c1c2ade77bac930cd6b2df9f172c7c2f0cc2` | `docs/leitor_congelado.json` e mais 1 |
| `tests/leitor/casos/desenvolvimento/f1_2/e07_remuneracao_pessoal_chave_cabecalho_em_tres_linhas.json` | `736f42c21d4be424117230bcb83e389ce2840bddeff6fe8440f360c007788d66` | `docs/leitor_desenvolvimento_f1_2.json` |
| `chiocca/v2/comparativo.py` | `74f16fdf9d74eed4db778750bf223cca3c6d8032f65d1044a59b4e9f29c1dc66` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/v2/leitor/parecer.py` | `761e23a0098776e36dafd5a1a65a8a44f446dc8cfc15c6fb77b4421cd1470de6` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/eua/relatorio.py` | `76653a7360b47b8771f980cd4767dac2ec3c88ef5bb02cc5daf6e28e5fcfc989` | `docs/eua_protecao_registro.json` |
| `chiocca/v2/estudo2/secundaria.py` | `78dc24103da04f150112750d2e965371441baa2698334e33f40f876646531329` | `docs/estudo_2_codigo_congelado.json` e mais 4 |
| `data/leitor/maiusculas_assuntos.txt` | `790cbd09929f1aac2158f65d5f2416d5659bdcd1eed1779afe7b367eaa5c04ad` | `docs/leitor_congelado_f1_2.json` |
| `chiocca/v2/lacre.py` | `794430b4b86a380ba050627cb756ef493d5dd9f451c37c819ec8395652d53ea6` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados/g10_parecer_incerteza_continuidade.json` | `7a0341ade4867dd6850ed505f67173f074e5dc0cfef0667363427dfcf8f69488` | `docs/leitor_medida.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e11_nota_em_duas_paginas_com_tabela.json` | `7aa9d3d7738062b6c7e1c1e48012a3c754d68f526fb94c4d4758f7d55194e758` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d21_coluna_controladora.json` | `7be282659d4f8ea01d8d1880e52ce890a9638dc1e6c969d65ec5397005bcffd8` | `docs/leitor_desenvolvimento.json` |
| `docs/eua_depois_do_resultado.json` | `7d9c7c27575046e4742606eee53cc5fb6b3a7bd8bee4484d713cecc61bbfbbc8` | `docs/eua_protecao_registro.json` |
| `tests/leitor/casos/desenvolvimento/d23_numeral_romano_e_maiusculas.json` | `7dd9a5964d4154c02ddfd4a0a5e9bc9bb8d20093ec218ab8d29ced8c385ef4c9` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h14_montante_e_prazo_em_frases_variadas.json` | `7e5079eb8da5fa1814490ac7a6df8a0ee4964ed7c0c3661684805ff6e1d49134` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados_f1_2/h08_tabela_com_acionistas_pessoal_chave_e_outras_partes.json` | `7f31cc65410dd3dd09c4d6b7d69f0e509cbb6cd014ee956e2ec44c895c488dd1` | `docs/leitor_medida_f1_2.json` |
| `docs/confirmacao_eua_ensaio.json` | `7f9a5b82e127d11528d2a8da5529ae869bfff3a68051607492c374fde9fc7867` | `docs/confirmacao_eua_ensaio.json` |
| `tests/leitor/casos/guardados_f1_2/h18_antecipacao_a_fornecedores_e_cessao_de_recebiveis.json` | `802079753c312aa27aa62849ae204efb3bb5b3e090ad3940f48f8b453ba864ea` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/__init__.py` | `812435a338dfaf6872ebce0fdfbb8d21aece1bf4a4490999e7e411381c3f5eaa` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados_f1_2/h09_duas_tabelas_com_cabecalho_repetido.json` | `81ad68dda8535291ca4979e99c557afd9bdcf91a518b3fa0a33817a3f6fd3a97` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados/g19_controle_conjunto_sobre_a_companhia.json` | `82a877d99a1ff85cdf6bd1c99bc53bd3e04d6071662eee6dd1a225db8489846c` | `docs/leitor_medida.json` |
| `requirements-lock.txt` | `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148` | `docs/estudo_2_codigo_congelado.json` e mais 46 |
| `chiocca/sinais/resultado.py` | `8c42c47ccc04fc7e8823e89de9633ce2ae8709cf022b018ce5d3560b760f846a` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `docs/eua_depois_do_resultado_minoritarios.json` | `90047e907e125e7e9f3966adce1e40c2774c7755211dbff70f090303e63a7324` | `docs/eua_protecao_registro.json` |
| `docs/eua_codigo_congelado.json` | `90144581d635f8c9a30529a5e7f4565e534567fc334fbc48ce6b80d525e3d355` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `tests/leitor/casos/guardados_f1_2/assuntos_h03_sem_nome_companhias_e_lugares.json` | `9049435d2f928e4e034d98489f9e69e53be46783fe9914e03d105f5f6722c459` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados/g09_forfait_e_negacao_na_mesma_pagina.json` | `917ff913a2f78fc234b016f753193356f08c9d148c4422d29bfcf9eda103fcea` | `docs/leitor_medida.json` |
| `tests/leitor/casos/desenvolvimento/d01_nota_simples.json` | `926844688725c3faf6c82b7f553bb48e6c6d871ee7473d482ea7693f84c551f4` | `docs/leitor_desenvolvimento.json` |
| `chiocca/v2/leitor_f1_2/avaliar.py` | `934d6a2192ebcda9c4683925782727ca6fa6e43e775e54027a92628d1ab65ac6` | `docs/leitor_congelado_f1_2.json` |
| `chiocca/laboratorio/eua/poder_alerta.py` | `94eb5911d14ccdefcf753ad9ffe1625a8f87526404a7d13614b062efeee0fb25` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d07_risco_sacado_presente.json` | `954ceaba5f290a54cf63f4170d8ec31ca1e5d04c7a6ddf2775343efb395f4853` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h03_remuneracao_em_nota_propria_cabecalho_em_tres_linhas.json` | `96303bd9ab31cc8acc8c24a6492075da5a3e028bab4c279ad00325a5352eb5f9` | `docs/leitor_medida_f1_2.json` |
| `tests/referencia/gerar_exemplo_eua.py` | `96eebb05f393bb6aa2b93bc228e2f802f58f3b95e0e3d2cc4b2dd258ec302bde` | `docs/eua_codigo_congelado.json` |
| `chiocca/sinais/juro_implicito.py` | `9775c327dc12461be5442653fcfe19df3a0f88013240504c1cac6a5538b9a402` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/eua/mapa.py` | `978ac768d29f1b0a44c7b7bd9fb20c16b1cd201045a8a7bd8516dac42fe8c374` | `docs/eua_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados/g08_risco_sacado_frase_afirmativa_com_nao.json` | `9822ae030fc67553765d6b85853d9a2d46780fc7329db32ef08efca2be5b31e7` | `docs/leitor_medida.json` |
| `chiocca/v2/pdf_simples.py` | `983269061ee2cef9a869c4b01c543c88e0dd8c43583439d17e8adf4c477f4cfa` | `docs/leitor_congelado.json` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d15_parecer_sem_ressalva_com_enfase.json` | `99ba8e476ddf7d14f216b936753f07f4f2d716bb4bb21bae6430c1a863d5d8a2` | `docs/leitor_desenvolvimento.json` |
| `web/fontes/inter-600.woff2` | `9b501e428a23a46f8d72f2b3af1ae0be53268b4819ea563c1ad5deeead7f29a2` | `web/fontes/ORIGEM.md` |
| `chiocca/v2/leitor/texto.py` | `9b858f5aff56b9cc2dfc82995aee25ef84382b35ab4e7ffc97e7a433d84e7210` | `docs/leitor_congelado.json` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d11_nome_com_tratamento.json` | `9c354d21730597e0737b0b59ff987ed675e0456469a0026cf7f5a95f510280b7` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h06_tabela_de_garantias_prestadas.json` | `9cb97304636ab1af2c6b8d28f0b92492a76b0a50d6a5f884dec1a502e9e02efd` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/guardados_f1_2/h15_politica_e_tabela_de_investimentos_fora_da_nota.json` | `9d200b010617c73c40b03f77d1bfc1166229861d172ef8c797a1c08fee39b760` | `docs/leitor_medida_f1_2.json` |
| `chiocca/v2/leitor/formulario.py` | `9d78bef59822a6f4c8ae761b7a05a5698f86312512447fdb4f1fbd4fce7db56c` | `docs/leitor_congelado.json` e mais 1 |
| `docs/en/study-2-ground-truth-part-1-search.md` | `9e048e93c3d440259825da6827690761e8e416b5224180c45c3f9ae82d8728f8` | `docs/carimbos/estudo-2-parte-1.txt` e mais 1 |
| `chiocca/v2/motor_v2/benford.py` | `9ec97f04de1751ba94ac4e3a36d65434041dca75225cd9563c2a984efc81d11f` | `docs/eua_codigo_congelado.json` e mais 1 |
| `tests/leitor/casos/guardados/g07_influencia_significativa_e_pcld.json` | `a01056ce9248cd96f7b61db70ac1972d51010c91d617d3eed72384b34cc2671d` | `docs/leitor_medida.json` |
| `data/leitor/companhias_cadastro.txt` | `a0b3e0fabd2ca219283c02e221a7fdc7f36a0e9f3a836c99dfb01b38817e62e3` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/variaveis.py` | `a22b5a44fe065b1353821527d12770d0bf608b87d92414af2b11630e9af4552e` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/desenvolvimento/d06_hifenizacao.json` | `a37a4446a0e380fbd38f83dd1595103fb7be2e75c2d998b4c73e78316ef62ef6` | `docs/leitor_desenvolvimento.json` |
| `docs/eua_resultado.json` | `a57182a515438c4c0c8a850e47b0fcb2b06950ba485d198ece372e96a7ec26de` | `docs/carimbos/eua-resultado.txt` |
| `chiocca/eua/__init__.py` | `a5b107f31c7e110706d9714169bc27270c2005df4a0b9149edff3ba18586c8ef` | `docs/eua_codigo_congelado.json` |
| `chiocca/sinais_amostra.py` | `a674b345a4df1777797b042b2cd9257d885c6987886384bdbbff2392264abb8f` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados_f1_2/assuntos_h04_sem_nome_ingles_e_siglas.json` | `a892e283ea71affdf5b6093cfaa0dff22ff8aeb4f958fd86253ecb1ec31eda3f` | `docs/leitor_medida_f1_2.json` |
| `docs/pre-registro-estudo-2.md` | `ac48b8d24ca04417d43ce501542d3f88af949992d2bb55303fa6dd83812a02da` | `docs/carimbos/motor-v2-registro.txt` |
| `tests/leitor/casos/desenvolvimento/f1_2/e01_tabela_controladora_consolidado_dois_anos.json` | `ad276830e3f68d3bc370e99f68ea57cda4be26c9b27ff99abcaff6bcf0e4fcef` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d22_sumario_e_nota_com_prefixo.json` | `ae139ddeb361dc1302d0c3a608ede021379c33a53931ae0f448f3333953f27af` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h05_tabela_de_mutuos_com_taxa_e_vencimento.json` | `ae87f2db35a092904a4b52c0212be5ba9ba8baf70e66f0f06afd63f74b27b67a` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/assuntos_d02_sem_nome.json` | `aeae6dcdaa0fa3b84938acd9d5db0c077c10b4efda9069cd3b887d9f5ff815ec` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/guardados/g20_documento_completo.json` | `af2675c9e9c0cc88efbd5e379ca016dc9c4f0e0b74cbb8790e70bd820a29f2fe` | `docs/leitor_medida.json` |
| `chiocca/v2/leitor/trechos.py` | `af89ea256744c9b7e6f2bf6d93812c18a5a731134941d692cf377709542686db` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/v2/leitor/nomes.py` | `b01bae881640686bcc7ff97c74b9a18c1ed4baf4dc30b22b00173432f86a6f97` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/v2/leitor/avaliar.py` | `b1841a51996a0e911986ec41e6d1097c031880cf7ca31637e1b37a361ff7a472` | `docs/leitor_congelado.json` |
| `tests/leitor/casos/desenvolvimento/d24_nota_de_remuneracao_separada.json` | `b1d925b08b0a92aab0760d2999270b806766aac1c95323f548ea3a30c5b5b40a` | `docs/leitor_desenvolvimento.json` |
| `chiocca/v2/leitor/enet_documentos.py` | `b286e0942de859bcbb17a3a45882e306717b9c7e7760177f4457192fd18ce6fd` | `docs/leitor_congelado.json` |
| `chiocca/sinais/dpo.py` | `b3457b25faf601818c97bff98299c83e7d79a101149b5b73d6abbe4834a74600` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/__init__.py` | `b7b8174d5466ac14d362776fa3effb75ef93fa5aa0d472940ed56e674029f58b` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/desenvolvimento/f1_2/e06_montante_e_prazo_em_frase.json` | `ba3a3d9b6c8e95691fade51afd9ac0d41aac0c14a8cbd0011a9d0c41b782b875` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e14_tabela_com_indexador_e_vencimento.json` | `bbdf91ca7cdfe2cfe4903e792e485e479543e011b166b117e2b51e39565be83e` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e10_nome_de_pessoa_em_tabela.json` | `c039585f4d866dc602e04e3f079af51be5d0555f75064ee1bab0324c7479c292` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/guardados_f1_2/h17_risco_sacado_em_tabela_e_negacao_noutra_nota.json` | `c14d1ce9d95509781d2a891774a997cb066b88209f470e76fa45703680438ecb` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d18_parecer_abstencao_sem_tipo_no_titulo.json` | `c289c68137ea153f2ee0d2bfbe7169df5d9b339aa6ee9a20dbc7e1ee12ef5a3d` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/assuntos_d01_com_nome.json` | `c383d277c0002e7dfccff5c1c5879f6e157f954c5946abe838187a767d46fa89` | `docs/leitor_desenvolvimento_f1_2.json` |
| `web/fontes/inter-400.woff2` | `c542343b3d3c9c91b283d0ac70638758a484af46879ce93251c0b107f6abb28f` | `web/fontes/ORIGEM.md` |
| `tests/leitor/casos/guardados/g02_nota_em_duas_paginas_com_subitens.json` | `c5c6fb5a6c1ca52cc39ec4c3accbddd663861ddbc090878292f61b12aa20a45b` | `docs/leitor_medida.json` |
| `docs/pre-registro-motor-v2.md` | `c635504b26a9a8bef6bb7b37a826b7eb8980769189d9ec7be32d966e4cb378fe` | `docs/carimbos/motor-v2-registro.txt` |
| `chiocca/v2/ipe.py` | `c6e81e30b29f0df74683ee3461b4c654b70c884eade9d3fbde9249d5320b8611` | `docs/leitor_congelado_f1_2.json` |
| `chiocca/v2/motor_v2/lista.py` | `c88c335d7e4c7be2d23d15469bc12ff440941e4cbcbdedb90c65711489438cf7` | `docs/motor_v2_codigo_congelado.json` |
| `docs/motor_v2_codigo_congelado.json` | `c8b6b8332fe56bfb64c7752171f0eaa80ee0c51302372a6f9816f5b9b04f4c4e` | `docs/carimbos/motor-v2-lista.txt` e mais 3 |
| `chiocca/v2/leitor/risco_sacado.py` | `c9c5207239c7cd859b2fc08c42c612c8eb32ae9817963423222efc8841c14121` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/v2/validade.py` | `c9eeb0dd2c534d82947f160ad68b0c272e5671fb8d72b0cdde1d14ab31d054f3` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/eua/rotulos.py` | `ca96ae05b2b4d1017c641bc0d89f50553ca2bcda05765e996139d9969e92e246` | `docs/eua_codigo_congelado.json` |
| `tests/leitor/casos/guardados_f1_2/assuntos_h02_sem_nome_eventos.json` | `cbaf679cf9e3553f8ab8255d3b2abd32a2560c8602c94b1cb07656cabe1ced16` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d16_parecer_com_ressalva.json` | `cc17846eab335903edd04ea21435abb6d774a97254f6bc491710194f69297bc5` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e08_ativo_circulante_nao_circulante_datas.json` | `cef4bc6ea0930a680450f56efaf1eec5af9868bcb639ed389fa367d202b1e251` | `docs/leitor_desenvolvimento_f1_2.json` |
| `chiocca/laboratorio/eua/poder.py` | `cf8ac7495bd7c4fa04d3584ac04acf37dc1794099eba7c8353bc29f989503ed4` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `chiocca/sinais/peso_nao_recorrente.py` | `d3f2c65dff0b87fbf3ca97e7efd6d8d9270d02a21a0420c62ae1f3333a463669` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/desenvolvimento/d28_nomes_variados.json` | `d61e1cee0e9c792d0d99f9a5a70f0dbfbdbf1ae0b7f2150a1c176609d6db320d` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h19_parecer_com_ressalva_e_dois_paa.json` | `d62c5283b44a208c8fc1a9dc6a726377c583cc453c11dcfae09bdc0bd0cddff7` | `docs/leitor_medida_f1_2.json` |
| `chiocca/cvm.py` | `d7ac86c92c01aadb634addea84b1da29c562966a5bb4a4bd0d4f9b297bcf58fb` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/v2/leitor_f1_2/avaliacao.py` | `d8247fac0bdf1e68878e34f54fba126317c35e53a83fd9374702fb2bec0a0998` | `docs/leitor_congelado_f1_2.json` |
| `chiocca/sinais/lucro_sem_caixa.py` | `da8aba5815960199bc89cd439f5a5d21bc7d58b58a7d2a7f86f66c2922210dc0` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/guardados/g14_parecer_adverso.json` | `db460039cc97c110c3b900e8bca82c4793ea9f19f51bd3929a147f6a36b6a664` | `docs/leitor_medida.json` |
| `tests/leitor/casos/desenvolvimento/d04_pessoal_chave.json` | `dbfc4c1efb08cf3c98d72e2ef282aea3932b06cbdb5d92f13815585e164c853b` | `docs/leitor_desenvolvimento.json` |
| `data/exemplo_eua.json` | `dc0da0d000157e58da273826f8e2cb4da6cd4622c33b7bf00646ab883e92d297` | `docs/eua_codigo_congelado.json` |
| `data/eua_dff.csv` | `dde81ce4ff14adbff6fa161e0059bdafad19f047810a83d407b3dec72629602f` | `data/eua_manifesto.csv` e mais 6 |
| `chiocca/eua/contagens_depois.py` | `e21755a04877d2e16a892bc3e68f466701f827928724db730a972a01a6cb1a9a` | `docs/eua_protecao_registro.json` |
| `docs/estudo_2_codigo_congelado.json` | `e2cc43d657370351821c8820218d6e1bb4e6fcbd105888dcbc6e998b0a8f20bf` | `docs/estudo_2_lista_lacrada.json` e mais 3 |
| `chiocca/v2/motor_v2/dva.py` | `e39d569b7da8b19e044758b07bbbf3a1814b2cc50ee801212fca46e63f01fd0a` | `docs/eua_codigo_congelado.json` e mais 1 |
| `chiocca/sinais/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `chiocca/eua/emenda_parcial.py` | `e7b56534b814e6e203ec8415076953ffb9ba1c8894f5411137855f9326493086` | `docs/auditoria/contagem_eua_19.json` |
| `tests/leitor/casos/desenvolvimento/d17_parecer_adverso_e_continuidade.json` | `e7ec93dff90cc1039434ea109d8a5b3cd36a5a8cf899d47cf225edc190b0ec10` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/h16_nomes_de_pessoas_em_tabela_e_texto.json` | `e7eeee4f520b0ba7f621f62cd1257c7cff49fa6c047a93aa9a136f86e1468396` | `docs/leitor_medida_f1_2.json` |
| `chiocca/corte.py` | `ed5ae566ffbba1aad5c10eca9934a46a5b895b80eef46f1fa8a8644b8ed7fb80` | `docs/estudo_2_codigo_congelado.json` e mais 2 |
| `tests/leitor/casos/desenvolvimento/d03_politica_e_nota.json` | `ee4ecea119613fe460ce54dbe735d3ded21b55f4510399005aa4ba3b380bb7a9` | `docs/leitor_desenvolvimento.json` |
| `docs/carimbos/eua-resultado.txt` | `eeff06183cadea88b233a8ae3fab8e728c4d1b6c264be9ede2af6e3f63abb8b4` | `docs/eua_protecao_registro.json` |
| `docs/gabarito-estudo-2-parte-1-busca.md` | `ef4bcdf38505204e3db7f55e8886b0cab835a68f390f71279252acbdaa66aba6` | `docs/carimbos/estudo-2-parte-1.txt` e mais 1 |
| `chiocca/v2/motor_v2/abertura.py` | `f0f4c35a57b1845548ca187f2de0971b97f5710cc2ca1366438d46f7e43eaae9` | `docs/eua_codigo_congelado.json` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d10_sem_mencao_a_risco.json` | `f4b3e92bcc2e31a25d8b5c2ba7644463ba98563c72c10d4bfffac559d4a209d4` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados/g05_companhia_na_qualidade_de_controladora.json` | `f55530b967d23c04b64a1f2ba0a5c2177c579abf28a8a003312e91c2c7a2ab72` | `docs/leitor_medida.json` |
| `tests/leitor/casos/desenvolvimento/d09_convenio_em_tabela.json` | `f69bc3a966e74052aa2a9580e19e1ff17bf3205b2d2cbe84992f4f4579e570f9` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/guardados_f1_2/assuntos_h01_com_nome.json` | `f931f9d4e0458540cfcaa36c847bc7d6610a174343dec44c199fc46d76ce78a0` | `docs/leitor_medida_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e09_contas_a_receber_contas_a_pagar_resultado.json` | `fa2eed70300887cb68b7fc5370b4f9aad0beb156b3541f68f7cab36ef9e2c64e` | `docs/leitor_desenvolvimento_f1_2.json` |
| `tests/leitor/casos/desenvolvimento/d13_cpf.json` | `fb1ccfa5337c76013c4cfc8f5be9e5462981d6f8bf4ca4b1674dbbb3996d38ba` | `docs/leitor_desenvolvimento.json` |
| `chiocca/laboratorio/eua/poder_sequencial.py` | `fb1e54f2d8eeefe7696230b6df70d16323c360bc561ff8b3cee5e75cbf40dd68` | `docs/pre-registro-confirmacao-eua-rascunho.md` e mais 1 |
| `tests/leitor/casos/desenvolvimento/d20_titulo_sem_numero_e_joint_venture.json` | `fd18ef4912be9096e6a6b5b006122124afb5938887a0a3b7ae2ab47c3f306a5d` | `docs/leitor_desenvolvimento.json` |
| `tests/leitor/casos/desenvolvimento/f1_2/e04_controle_conjunto_sobre_a_companhia.json` | `fd69296bfe2fb2b535d5fbb1c66eb77aae29a301fdca323fa962be58e6ebebb1` | `docs/leitor_desenvolvimento_f1_2.json` |
| `chiocca/v2/leitor/avaliacao.py` | `fdff6c0a5c702a706de45ed76d9e1e6994701fe49d4c907aab7004d112475476` | `docs/leitor_congelado.json` e mais 1 |
| `chiocca/eua/contagem_eua_19.py` | `ff675ffc3a7a6fe9c30eebee32a2f4fefd03986d87164a2b2328b6fbff7897a6` | `docs/auditoria/contagem_eua_19.json` |

</details>
