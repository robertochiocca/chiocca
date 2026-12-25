# Varredura de nomes e contatos de pessoas físicas

Decisões de Roberto de 21/12/2026: antes de mudar qualquer coisa, varrer o que é público à procura de nomes e contatos de pessoas físicas (nome, CPF, e-mail ou telefone pessoal). Primeiro o ramo de trabalho, o site (`gh-pages`, inclusive o texto dos PDFs gerados), o `dados-brutos` e o `estudo-2-dados` (item 2a); depois, tudo o que o repositório remoto tem: 14 branches e 32 tags, na lista que sai do próprio remoto (resposta ao relatório da noite, item 2). Este documento diz só onde e quanto: arquivo, tabela, coluna e número de linhas. Nenhum nome, CPF, e-mail ou telefone aparece aqui, no JSON ou no log, e nada mudou nos lugares varridos. Gerado de `docs/auditoria/varredura_de_nomes.json` por `python -m chiocca.varredura_de_nomes --documentos`; a varredura (`python -I -m chiocca.varredura_de_nomes varrer`) rodou em 21/12/2026 e 22/12/2026.

## Como foi feita

- Tudo pelo Git e só para leitura: nenhum arquivo lido foi gravado.
- **Os lugares:** todos os branches e todas as tags do remoto, na lista do próprio remoto (`git ls-remote`). Em cada tag, o conteúdo do commit, que é o que vai no zip automático da release. Cada arquivo (blob) foi lido uma vez só, mesmo que esteja em muitos lugares. Os quatro lugares varridos em 21/12/2026 não foram varridos de novo e ficam no commit de então; o que o relatório daquele dia chamou de `main` é o ramo de trabalho (`claude/zen-ride-miwbut`, no commit `9a6e04e`), e aqui leva esse nome; o `main` do GitHub foi varrido à parte, em 22/12/2026. Os anexos das releases foram conferidos pelo SHA-256 que o GitHub dá, contra os arquivos varridos.
- Nos zips da CVM, cada tabela pelo leitor versionado com o lacre (`chiocca.v2.tabelas_cvm`): os zips de exercício lacrado não foram abertos e estão na seção dos não varridos: pela regra do lacre, os da DFP e do ITR de 2024 em diante e os do FCA, do FRE e do IPE de 2025 em diante nunca são abertos. No FCA, no FRE e no IPE de 2024 e antes, as linhas entregues depois de 31/12/2024 foram descartadas logo depois de ler, antes de qualquer conta (no índice do IPE, pela data de entrega). As contagens são das linhas entregues até 31/12/2024; o arquivo tem mais linhas, não lidas. O cadastro não tem versões e foi lido inteiro.
- **O FCA de 2024.** A primeira execução, de 21/12/2026, abriu as duas cópias do `fca_cia_aberta_2024.zip` (no `dados-brutos` e no `estudo-2-dados`) pelo leitor versionado, lendo só as linhas entregues até 31/12/2024 e contando só os campos de pessoa. Ela ficou dentro do lacre verdadeiro: a regra do CLAUDE.md, que dizia que os zips da DFP e do FCA de 2024 em diante nunca são abertos, estava errada e foi corrigida em 21/12/2026 (só os da DFP e do ITR). A segunda execução, do mesmo dia, seguiu a regra errada e não abriu o FCA de 2024; os números da primeira foram descartados, e a contagem do FCA de 2024, com as linhas até 31/12/2024, foi refeita em 22/12/2026 e é a que está aqui (os nomes do FCA de 2024 entram no detector de nome conhecido desde então).
- **Colunas de pessoa:** as colunas de nome, CPF, e-mail e telefone de pessoa física de cada tabela (lista fixa no código, `REGRAS`); a linha conta se o campo está preenchido. Nas colunas que trazem pessoa física ou jurídica (acionista, parte relacionada, pessoa relacionada, auditor), só as linhas de pessoa física: tipo "PF" ou, sem tipo, documento de 11 dígitos (CPF). As linhas sem tipo e sem documento contam à parte, como indeterminadas. Endereço, data de nascimento e experiência profissional não entram nas colunas de pessoa (a regra fala de nome, CPF, e-mail e telefone).
- **Texto livre:** nas outras colunas com letras (menos as de nome de companhia) e nos arquivos de texto, JSON, PDF e docx. Seis sinais: nome conhecido (a sequência de palavras igual ao nome completo, com duas palavras ou mais, de uma das 31.256 (21/12/2026) e 31.319 (22/12/2026) pessoas físicas das colunas de nome acima, fora 767 e 767 que também aparecem dentro de um nome de companhia ou num valor de coluna de categoria, como os cargos: um piso, porque um nome escrito de outro jeito, de pessoa que não está nos dados ou que também é nome de companhia não é achado), nome possível (o detector de nomes do leitor, que erra para o lado de marcar e conta também nomes de lugares, de instituições e de autores citados: um teto), CPF, e-mail (pessoal ou da companhia, sem distinção), telefone (idem) e registro no CRC (a assinatura de contador ou de firma de auditoria). Nos arquivos, a unidade é a linha (nos JSON, o campo de texto; nos PDF, a linha do texto extraído); nas tabelas, a linha da tabela.
- O nome do autor do projeto (Roberto Chiocca), que assina a direção do projeto por decisão dele, não conta como achado; os arquivos em que ele aparece contam à parte.

## Lugares

Um lugar por linha: arquivos da CVM varridos, com dado de pessoa e não abertos (lacre); depois, os outros arquivos com cada sinal e com o nome do autor (que não é achado). A última coluna diz se o lugar tem dado de pessoa: arquivo da CVM com coluna de pessoa preenchida, nome conhecido ou CPF, ou outro arquivo com nome conhecido. CPF, e-mail, telefone e CRC fora dos dados da CVM pedem diagnóstico à mão (no ramo de trabalho, em 21/12/2026, eram números de exemplo e endereços sintéticos dos testes).

| Lugar | Tipo | Commit | Varrido em | CVM varridos | CVM com pessoa | CVM não abertos | Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC | Autor | Dado de pessoa |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| claude/zen-ride-miwbut | branch | `9a6e04e` | 21/12/2026 | 0 | 0 | 0 | 3 | 534 | 3 | 7 | 0 | 12 | 27 | **sim** |
| dados-brutos | branch | `af7578b` | 21/12/2026 | 65 | 65 | 5 | 87 | 441 | 0 | 0 | 0 | 94 | 0 | **sim** |
| estudo-2-dados | branch | `6d79c1b` | 21/12/2026 | 2 | 2 | 3 | 0 | 50 | 0 | 0 | 0 | 0 | 0 | **sim** |
| gh-pages | branch | `3bc7daa` | 21/12/2026 | 0 | 0 | 0 | 0 | 1.304 | 0 | 0 | 0 | 0 | 0 | não |
| claude/new-session-jviosu | branch | `6133996` | 22/12/2026 | 0 | 0 | 0 | 3 | 294 | 3 | 1 | 0 | 10 | 23 | **sim** |
| congelamento-v2 | branch | `6cc1d5f` | 22/12/2026 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **sim** |
| congelamento-v3 | branch | `99237fc` | 22/12/2026 | 0 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 3 | **sim** |
| congelamento-v4 | branch | `76d72e9` | 22/12/2026 | 0 | 0 | 0 | 3 | 23 | 0 | 0 | 0 | 0 | 3 | **sim** |
| congelamento-v5 | branch | `bdcfac3` | 22/12/2026 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 6 | **sim** |
| congelamento-v6 | branch | `0371868` | 22/12/2026 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 8 | **sim** |
| congelamento-v7 | branch | `69b0921` | 22/12/2026 | 0 | 0 | 0 | 3 | 45 | 0 | 0 | 0 | 0 | 8 | **sim** |
| congelamento-v8 | branch | `0a2828c` | 22/12/2026 | 0 | 0 | 0 | 3 | 55 | 0 | 0 | 0 | 0 | 8 | **sim** |
| estudo-1-final | branch | `8c9a823` | 22/12/2026 | 0 | 0 | 0 | 3 | 63 | 0 | 0 | 0 | 0 | 8 | **sim** |
| main | branch | `ceb4f92` | 22/12/2026 | 0 | 0 | 0 | 3 | 462 | 3 | 4 | 0 | 12 | 25 | **sim** |
| tags/auditoria-br-03 | tag | `80dd2f9` | 22/12/2026 | 0 | 0 | 0 | 3 | 415 | 3 | 2 | 0 | 12 | 23 | **sim** |
| tags/auditoria-fase-0 | tag | `78e9ac2` | 22/12/2026 | 0 | 0 | 0 | 3 | 337 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/confirmacao-eua-rascunho | tag | `b9ac4ef` | 22/12/2026 | 0 | 0 | 0 | 3 | 446 | 3 | 3 | 0 | 12 | 23 | **sim** |
| tags/estudo-1 | tag | `8c9a823` | 22/12/2026 | 0 | 0 | 0 | 3 | 63 | 0 | 0 | 0 | 0 | 8 | **sim** |
| tags/estudo-2-lista-lacrada | tag | `aef83bb` | 22/12/2026 | 0 | 0 | 0 | 3 | 261 | 3 | 0 | 0 | 10 | 22 | **sim** |
| tags/estudo-2-pre-abertura | tag | `3da9de3` | 22/12/2026 | 0 | 0 | 0 | 3 | 260 | 3 | 0 | 0 | 10 | 22 | **sim** |
| tags/eua-congelado | tag | `998c024` | 22/12/2026 | 0 | 0 | 0 | 3 | 311 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/eua-pre-registro | tag | `f4761cf` | 22/12/2026 | 0 | 0 | 0 | 3 | 300 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/eua-resultado | tag | `043f60f` | 22/12/2026 | 0 | 0 | 0 | 3 | 316 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/laboratorio-eua | tag | `903e782` | 22/12/2026 | 0 | 0 | 0 | 3 | 397 | 3 | 2 | 0 | 10 | 23 | **sim** |
| tags/mapa-do-dinheiro | tag | `ceb4f92` | 22/12/2026 | 0 | 0 | 0 | 3 | 462 | 3 | 4 | 0 | 12 | 25 | **sim** |
| tags/motor-v2-congelado | tag | `0470a54` | 22/12/2026 | 0 | 0 | 0 | 3 | 287 | 3 | 0 | 0 | 10 | 23 | **sim** |
| tags/motor-v2-lista-lacrada | tag | `000a80e` | 22/12/2026 | 0 | 0 | 0 | 3 | 294 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/motor-v2-pre-registro | tag | `35ae03c` | 22/12/2026 | 0 | 0 | 0 | 3 | 277 | 3 | 0 | 0 | 10 | 23 | **sim** |
| tags/pre-registro-v1 | tag | `1e00ac0` | 22/12/2026 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **sim** |
| tags/pre-registro-v2 | tag | `6cc1d5f` | 22/12/2026 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 3 | **sim** |
| tags/pre-registro-v3 | tag | `99237fc` | 22/12/2026 | 0 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 3 | **sim** |
| tags/pre-registro-v4 | tag | `76d72e9` | 22/12/2026 | 0 | 0 | 0 | 3 | 23 | 0 | 0 | 0 | 0 | 3 | **sim** |
| tags/pre-registro-v5 | tag | `bdcfac3` | 22/12/2026 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 6 | **sim** |
| tags/pre-registro-v6 | tag | `0371868` | 22/12/2026 | 0 | 0 | 0 | 3 | 26 | 0 | 0 | 0 | 0 | 8 | **sim** |
| tags/pre-registro-v7 | tag | `69b0921` | 22/12/2026 | 0 | 0 | 0 | 3 | 45 | 0 | 0 | 0 | 0 | 8 | **sim** |
| tags/pre-registro-v8 | tag | `0a2828c` | 22/12/2026 | 0 | 0 | 0 | 3 | 55 | 0 | 0 | 0 | 0 | 8 | **sim** |
| tags/v2.0.0-alpha.1 | tag | `0100fe2` | 22/12/2026 | 0 | 0 | 0 | 3 | 129 | 0 | 0 | 0 | 0 | 15 | **sim** |
| tags/v2.0.0-alpha.10 | tag | `1fb2c9b` | 22/12/2026 | 0 | 0 | 0 | 3 | 299 | 3 | 1 | 0 | 10 | 23 | **sim** |
| tags/v2.0.0-alpha.2 | tag | `a65a0a5` | 22/12/2026 | 0 | 0 | 0 | 3 | 129 | 0 | 0 | 0 | 0 | 15 | **sim** |
| tags/v2.0.0-alpha.3 | tag | `7404cca` | 22/12/2026 | 0 | 0 | 0 | 3 | 153 | 0 | 0 | 0 | 1 | 17 | **sim** |
| tags/v2.0.0-alpha.4 | tag | `898f2b3` | 22/12/2026 | 0 | 0 | 0 | 3 | 169 | 0 | 0 | 0 | 1 | 17 | **sim** |
| tags/v2.0.0-alpha.5 | tag | `05c45d6` | 22/12/2026 | 0 | 0 | 0 | 3 | 169 | 0 | 0 | 0 | 1 | 17 | **sim** |
| tags/v2.0.0-alpha.6 | tag | `2fe9990` | 22/12/2026 | 0 | 0 | 0 | 3 | 208 | 3 | 0 | 0 | 7 | 17 | **sim** |
| tags/v2.0.0-alpha.7 | tag | `f6f9167` | 22/12/2026 | 0 | 0 | 0 | 3 | 215 | 3 | 0 | 0 | 7 | 17 | **sim** |
| tags/v2.0.0-alpha.8 | tag | `ddab3ea` | 22/12/2026 | 0 | 0 | 0 | 3 | 249 | 3 | 0 | 0 | 10 | 17 | **sim** |
| tags/v2.0.0-alpha.9 | tag | `99446ed` | 22/12/2026 | 0 | 0 | 0 | 3 | 268 | 3 | 0 | 0 | 10 | 23 | **sim** |

## Dados da CVM: colunas de pessoa

Linhas com o campo preenchido, por tabela e coluna, somadas sobre os arquivos de cada lugar (o arquivo de cada ano e cada cópia contam). A lista arquivo por arquivo está no JSON.

| Lugar | Tabela | Coluna | Tipo | Arquivos | Linhas | Indeterminadas |
| --- | --- | --- | --- | ---: | ---: | ---: |
| dados-brutos | `cad_cia_aberta` | `DDD_FAX_RESP` | telefone | 2 | 3.513 | — |
| dados-brutos | `cad_cia_aberta` | `DDD_TEL_RESP` | telefone | 2 | 5.214 | — |
| dados-brutos | `cad_cia_aberta` | `EMAIL_RESP` | email | 2 | 3.586 | — |
| dados-brutos | `cad_cia_aberta` | `FAX_RESP` | telefone | 2 | 2.435 | — |
| dados-brutos | `cad_cia_aberta` | `RESP` | nome | 2 | 5.222 | — |
| dados-brutos | `cad_cia_aberta` | `TEL_RESP` | telefone | 2 | 5.212 | — |
| dados-brutos | `fca_cia_aberta_auditor` | `Auditor` | nome | 16 | 27 | 121 |
| dados-brutos | `fca_cia_aberta_auditor` | `CPF_CNPJ_Auditor` | cpf | 10 | 27 | 0 |
| dados-brutos | `fca_cia_aberta_auditor` | `CPF_Responsavel_Tecnico` | cpf | 17 | 11.688 | — |
| dados-brutos | `fca_cia_aberta_auditor` | `Responsavel_Tecnico` | nome | 17 | 14.311 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Contato` | nome | 16 | 9.094 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Fax` | telefone | 16 | 7.166 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Telefone` | telefone | 16 | 9.036 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Email` | email | 16 | 9.013 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Fax` | telefone | 16 | 7.117 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Telefone` | telefone | 16 | 9.036 | — |
| dados-brutos | `fca_cia_aberta_dri` | `CPF_Responsavel` | cpf | 17 | 14.251 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Fax` | telefone | 16 | 10.285 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Telefone` | telefone | 17 | 14.215 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Email` | email | 17 | 14.220 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Fax` | telefone | 16 | 10.222 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Responsavel` | nome | 17 | 14.251 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Telefone` | telefone | 17 | 14.214 | — |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `CPF` | cpf | 15 | 116.030 | — |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Nome` | nome | 15 | 119.340 | — |
| dados-brutos | `fre_cia_aberta_auditor` | `Auditor` | nome | 15 | 56 | 16.887 |
| dados-brutos | `fre_cia_aberta_auditor` | `CPF_Auditor` | cpf | 15 | 56 | 0 |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `CPF_Responsavel_Tecnico` | cpf | 14 | 18.041 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `DDD_Telefone` | telefone | 14 | 17.606 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Email` | email | 14 | 17.135 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Fax` | telefone | 14 | 14.572 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Responsavel_Tecnico` | nome | 14 | 18.506 | — |
| dados-brutos | `fre_cia_aberta_auditor_responsavel` | `Telefone` | telefone | 14 | 17.591 | — |
| dados-brutos | `fre_cia_aberta_membro_comite` | `CPF` | cpf | 15 | 42.370 | — |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Nome` | nome | 15 | 45.041 | — |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Acionista` | nome | 15 | 102.992 | 134.999 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Acionista_Relacionado` | nome | 15 | 1.614 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Acionista` | cpf | 15 | 93.723 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Acionista_Relacionado` | cpf | 15 | 149 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `CPF_CNPJ_Representante_legal` | cpf | 9 | 3.667 | 0 |
| dados-brutos | `fre_cia_aberta_posicao_acionaria` | `Representante_Legal` | nome | 9 | 6.610 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `CPF_Administrador` | cpf | 15 | 16.239 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `CPF_Pessoa_Relacionada` | cpf | 15 | 16.158 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Nome_Administrador` | nome | 15 | 16.357 | — |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Nome_Pessoa_Relacionada` | nome | 15 | 16.357 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `CPF_Administrador` | cpf | 15 | 119.451 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Documento_Pessoa_Relacionada` | cpf | 15 | 1.082 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Nome_Administrador` | nome | 15 | 122.666 | — |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Nome_Pessoa_Relacionada` | nome | 15 | 1.550 | 0 |
| dados-brutos | `fre_cia_aberta_responsavel` | `Nome_Responsavel` | nome | 15 | 16.073 | — |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Documento_Parte_Relacionada` | cpf | 7 | 1.210 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Parte_Relacionada` | nome | 15 | 3.651 | 84.554 |
| estudo-2-dados | `cad_cia_aberta` | `DDD_FAX_RESP` | telefone | 1 | 1.756 | — |
| estudo-2-dados | `cad_cia_aberta` | `DDD_TEL_RESP` | telefone | 1 | 2.606 | — |
| estudo-2-dados | `cad_cia_aberta` | `EMAIL_RESP` | email | 1 | 1.792 | — |
| estudo-2-dados | `cad_cia_aberta` | `FAX_RESP` | telefone | 1 | 1.217 | — |
| estudo-2-dados | `cad_cia_aberta` | `RESP` | nome | 1 | 2.610 | — |
| estudo-2-dados | `cad_cia_aberta` | `TEL_RESP` | telefone | 1 | 2.605 | — |
| estudo-2-dados | `fca_cia_aberta_auditor` | `CPF_Responsavel_Tecnico` | cpf | 1 | 356 | — |
| estudo-2-dados | `fca_cia_aberta_auditor` | `Responsavel_Tecnico` | nome | 1 | 1.019 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `CPF_Responsavel` | cpf | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `DDD_Telefone` | telefone | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Email` | email | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Responsavel` | nome | 1 | 995 | — |
| estudo-2-dados | `fca_cia_aberta_dri` | `Telefone` | telefone | 1 | 995 | — |

## Dados da CVM: texto livre

Linhas com cada sinal nas colunas de texto livre, somadas da mesma forma; só as colunas com nome conhecido, CPF, e-mail ou telefone.

| Lugar | Tabela | Coluna | Arquivos | Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dados-brutos | `cad_cia_aberta` | `EMAIL` | 2 | 64 | 0 | 0 | 3.535 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO` | 2 | 8 | 4.956 | 0 | 0 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO_RESP` | 2 | 6 | 4.774 | 0 | 0 | 0 | 0 |
| dados-brutos | `dfp_cia_aberta_parecer` | `TXT_PARECER_DECL` | 16 | 12.624 | 49.162 | 1.133 | 25 | 126 | 10.581 |
| dados-brutos | `fca_cia_aberta_canal_divulgacao` | `Canal_Divulgacao` | 6 | 0 | 5.183 | 0 | 17 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Logradouro` | 13 | 17 | 6.923 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_dri` | `Logradouro` | 16 | 19 | 12.421 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Email` | 17 | 502 | 0 | 0 | 23.391 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Logradouro` | 16 | 42 | 20.755 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_escriturador` | `Email` | 17 | 250 | 0 | 0 | 7.869 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_geral` | `Pagina_Web` | 9 | 6 | 0 | 0 | 8 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Complemento_Cargo_Eletivo_Ocupado` | 4 | 5 | 3.897 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Experiencia_Profissional` | 15 | 37.124 | 115.271 | 1.508 | 29 | 13 | 589 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Outro_Cargo_Funcao` | 14 | 698 | 18.297 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Prazo_Mandato` | 1 | 1 | 118 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_administrador_membro_conselho_fiscal` | `Profissao` | 1 | 1 | 1.558 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_ativo_imobilizado` | `Descricao_Bem_Ativo` | 6 | 11 | 42.662 | 0 | 0 | 0 | 6 |
| dados-brutos | `fre_cia_aberta_ativo_intangivel` | `Consequencia_Perda_Direito` | 2 | 0 | 546 | 0 | 2 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_ativo_intangivel` | `Descricao_Ativo` | 4 | 0 | 36.919 | 0 | 2 | 2 | 12 |
| dados-brutos | `fre_cia_aberta_auditor` | `Justificativa_Substituicao` | 15 | 46 | 2.837 | 31 | 2 | 0 | 5 |
| dados-brutos | `fre_cia_aberta_auditor` | `Remuneracao_Auditor` | 2 | 2 | 385 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_auditor` | `Servico_Contratado` | 8 | 8 | 4.279 | 5 | 1 | 5 | 3 |
| dados-brutos | `fre_cia_aberta_capital_social_aumento` | `Criterio_Determinacao_Preco_Emissao` | 1 | 1 | 364 | 0 | 0 | 0 | 1 |
| dados-brutos | `fre_cia_aberta_capital_social_aumento` | `Forma_Integralizacao` | 13 | 54 | 2.831 | 16 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_capital_social_reducao` | `Forma_Restituicao` | 6 | 16 | 128 | 10 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_capital_social_reducao` | `Razao_Reducao` | 3 | 3 | 96 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_grupo_economico_reestruturacao` | `Descricao_Operacao` | 7 | 358 | 7.826 | 16 | 0 | 0 | 4 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Descricao_Outros_Comites` | 2 | 2 | 3.207 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Experiencia_Profissional` | 13 | 8.762 | 25.445 | 95 | 3 | 3 | 150 |
| dados-brutos | `fre_cia_aberta_membro_comite` | `Outro_Cargo_Funcao` | 13 | 321 | 17.410 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Caracteristicas_Valores_Mobiliarios_Divida` | 14 | 82 | 18.948 | 10 | 26 | 30 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Descricao_Restricao_Circulacao` | 1 | 1 | 624 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_outro_valor_mobiliario` | `Outras_Caracteristicas_Relevantes` | 15 | 41 | 12.857 | 7 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_participacao_sociedade` | `Descricao_Atividades` | 7 | 7 | 9.587 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_plano_recompra` | `Outras_Caracteristicas_Importantes` | 3 | 3 | 418 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao` | `Principais_Caracteristicas` | 6 | 1 | 2.079 | 0 | 14 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao` | `Vedacao_Procedimentos_Fiscalizacao` | 12 | 1 | 3.795 | 0 | 19 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_politica_negociacao_cargo` | `Cargo_Pessoa_Vinculada` | 13 | 122 | 4.188 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Cargo_Pessoa_Relacionada` | 9 | 27 | 2.652 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_familiar` | `Observacao` | 2 | 6 | 249 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Cargo_Administrador` | 11 | 31 | 29.488 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Cargo_Pessoa_Relacionada` | 15 | 305 | 29.028 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_relacao_subordinacao` | `Observacao` | 15 | 1.569 | 7.661 | 4 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_maxima_minima_media` | `Observacao` | 13 | 177 | 5.764 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_total_orgao` | `Descricao_Outros_Remuneracoes_Fixas` | 1 | 1 | 218 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_remuneracao_total_orgao` | `Observacao` | 12 | 232 | 10.626 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Duracao_Transacao` | 5 | 5 | 834 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Especificacao_Posicao_Contratual_Emissor` | 3 | 3 | 690 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Garantia_Seguro` | 14 | 172 | 7.335 | 34 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Montante_Interesse_Parte_Relacionada` | 7 | 9 | 661 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Natureza_Razao_Operacao` | 15 | 80 | 18.108 | 0 | 0 | 0 | 9 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Objeto_Contrato` | 15 | 307 | 46.761 | 19 | 0 | 0 | 53 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Relacao_Emissor` | 15 | 1.795 | 18.545 | 0 | 0 | 0 | 0 |
| dados-brutos | `fre_cia_aberta_transacao_parte_relacionada` | `Rescisao` | 9 | 13 | 6.258 | 0 | 0 | 0 | 0 |
| dados-brutos | `ipe_cia_aberta` | `Assunto` | 15 | 2.844 | 227.820 | 12 | 2 | 0 | 108 |
| estudo-2-dados | `cad_cia_aberta` | `EMAIL` | 1 | 32 | 0 | 0 | 1.766 | 0 | 0 |
| estudo-2-dados | `cad_cia_aberta` | `LOGRADOURO` | 1 | 4 | 2.477 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `cad_cia_aberta` | `LOGRADOURO_RESP` | 1 | 3 | 2.386 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_canal_divulgacao` | `Canal_Divulgacao` | 1 | 0 | 708 | 0 | 4 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_dri` | `Logradouro` | 1 | 1 | 946 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_endereco` | `Email` | 1 | 18 | 0 | 0 | 1.447 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_endereco` | `Logradouro` | 1 | 4 | 1.372 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_escriturador` | `Email` | 1 | 2 | 0 | 0 | 530 | 0 | 0 |
| estudo-2-dados | `fca_cia_aberta_geral` | `Pagina_Web` | 1 | 1 | 0 | 0 | 0 | 0 | 0 |

## Não varridos (lacre)

Zips de exercício lacrado, guardados sem abrir; o leitor recusa antes de abrir. Pelo tipo de arquivo, têm as mesmas tabelas dos anos varridos.

| Lugar | Arquivo | Bytes |
| --- | --- | ---: |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2024.zip` | 13.397.597 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2025.zip` | 12.898.422 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2026.zip` | 243.348 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2025.zip` | 383.613 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2026.zip` | 364.798 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2024.zip` | 13.397.608 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2025.zip` | 12.863.177 |
| estudo-2-dados | `brutos/fca_cia_aberta_2025.zip` | 383.613 |

## Outros arquivos

Arquivos com nome conhecido, CPF, e-mail, telefone ou CRC (fora os dados da CVM acima; o nome possível, que é um teto, fica só na tabela dos lugares). Nos lugares de dados e no site, a tabela agrupa por pasta, trocando os números por `N`. Uma linha junta os lugares em que o mesmo arquivo (ou grupo) tem as mesmas contagens; a lista arquivo por arquivo e lugar por lugar está no JSON.

| Arquivo ou grupo | Lugares | Arquivos | Unidade | Nome conhecido | CPF | E-mail | Telefone | CRC |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| `brutos/N-N-N/enet/N_con.csv` | dados-brutos | 3 | linhas | 0 | 0 | 0 | 0 | 18 |
| `brutos/N-N-N/enet_N_relatorio.txt` | dados-brutos | 1 | linhas | 1 | 0 | 0 | 0 | 1 |
| `brutos/N-N-N/resolNconsolid.docx` | dados-brutos | 1 | parágrafos | 17 | 0 | 0 | 0 | 0 |
| `chiocca/v2/armazem.py` | 24 lugares | 1 | linhas | 0 | 0 | 0 | 0 | 1 |
| `chiocca/v2/leitor/nomes.py` | 21 lugares | 1 | linhas | 0 | 1 | 0 | 0 | 0 |
| `cvm/enet/textos/N-N-N/enet_N_relatorio.txt` | dados-brutos | 91 | linhas | 89 | 0 | 0 | 0 | 176 |
| `data/gabarito_casos.csv` | 43 lugares | 1 | linhas | 1 | 0 | 0 | 0 | 0 |
| `docs/en/reconnaissance.md` | 38 lugares | 1 | linhas | 1 | 0 | 0 | 0 | 0 |
| `docs/en/us-lab.md` | 5 lugares | 1 | linhas | 0 | 0 | 0 | 0 | 1 |
| `docs/laboratorio-eua.md` | 5 lugares | 1 | linhas | 0 | 0 | 0 | 0 | 1 |
| `docs/reconhecimento.md` | 38 lugares | 1 | linhas | 1 | 0 | 0 | 0 | 0 |
| `tests/leitor/casos/desenvolvimento/d13_cpf.json` | 21 lugares | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 |
| `tests/leitor/casos/guardados/g10_parecer_incerteza_continuidade.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g11_parecer_com_ressalva_e_enfase.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g12_parecer_formato_antigo_com_ressalva.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g13_parecer_negativa_de_opiniao.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g14_parecer_adverso.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados/g20_documento_completo.json` | 21 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h19_parecer_com_ressalva_e_dois_paa.json` | 19 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h20_parecer_sem_ressalva_com_enfases.json` | 19 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/leitor/casos/guardados_f1_2/h22_documento_completo_com_tabela_formulario_e_parecer.json` | 19 lugares | 1 | campos de texto | 0 | 0 | 0 | 0 | 1 |
| `tests/test_confirmacao_eua_registro.py` | claude/zen-ride-miwbut, main, tags/confirmacao-eua-rascunho, tags/mapa-do-dinheiro | 1 | linhas | 0 | 0 | 1 | 0 | 0 |
| `tests/test_eua_fase0.py` | 13 lugares | 1 | linhas | 0 | 0 | 1 | 0 | 0 |
| `tests/test_inventario_dados_brutos.py` | claude/zen-ride-miwbut | 1 | linhas | 0 | 0 | 1 | 0 | 0 |
| `tests/test_laboratorio_procedencia.py` | 6 lugares | 1 | linhas | 0 | 0 | 1 | 0 | 0 |
| `tests/test_mapa_dos_arquivos.py` | claude/zen-ride-miwbut | 1 | linhas | 0 | 0 | 1 | 0 | 0 |
| `tests/test_relatorio_de_sessao.py` | claude/zen-ride-miwbut | 1 | linhas | 0 | 0 | 4 | 0 | 0 |
| `tests/test_scripts_envia.py` | claude/zen-ride-miwbut, main, tags/mapa-do-dinheiro | 1 | linhas | 0 | 0 | 2 | 0 | 0 |
| `tests/test_v2_leitor.py` | 21 lugares | 1 | linhas | 0 | 1 | 0 | 0 | 0 |

## Releases

32 releases, uma por tag. O zip automático de cada release é o conteúdo da tag, varrido acima. Só as releases com anexo aparecem aqui: cada anexo e o arquivo varrido com o mesmo SHA-256.

| Release | Anexo | Bytes | Igual a |
| --- | --- | ---: | --- |
| v2.0.0-alpha.2 | `americanas_2021_em_2022-04-30_en.1.pdf` | 18.370 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2022-04-30_en.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2022-04-30_pt.1.pdf` | 18.221 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2022-04-30_pt.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2024-12-31_en.1.pdf` | 42.796 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2024-12-31_en.pdf` |
| v2.0.0-alpha.2 | `americanas_2021_em_2024-12-31_pt.1.pdf` | 41.429 | `tags/v2.0.0-alpha.2:docs/exemplos/americanas_2021_em_2024-12-31_pt.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2022-04-30_en.pdf` | 17.820 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2022-04-30_en.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2022-04-30_pt.pdf` | 17.641 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2022-04-30_pt.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2024-12-31_en.pdf` | 42.245 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2024-12-31_en.pdf` |
| v2.0.0-alpha.1 | `americanas_2021_em_2024-12-31_pt.pdf` | 40.848 | `tags/v2.0.0-alpha.1:docs/exemplos/americanas_2021_em_2024-12-31_pt.pdf` |

## Os branches, o histórico do main e os PRs

Se o commit de cada branch está no histórico do `main` (então apagar o branch não tira nada do que é público, porque o `main` continua com os mesmos commits) e os PRs que saíram dele. Das 32 tags, 32 estão no histórico do `main`.

| Branch | Commit | No histórico do main | PRs que saíram dele |
| --- | --- | --- | --- |
| claude/zen-ride-miwbut | `9a6e04e` | não | #16, #17, #18, #19, #20, #21, #22, #23, #24 |
| dados-brutos | `af7578b` | não | — |
| estudo-2-dados | `6d79c1b` | não | — |
| gh-pages | `3bc7daa` | não | — |
| claude/new-session-jviosu | `6133996` | sim | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14, #15 |
| congelamento-v2 | `6cc1d5f` | sim | — |
| congelamento-v3 | `99237fc` | sim | — |
| congelamento-v4 | `76d72e9` | sim | — |
| congelamento-v5 | `bdcfac3` | sim | — |
| congelamento-v6 | `0371868` | sim | — |
| congelamento-v7 | `69b0921` | sim | — |
| congelamento-v8 | `0a2828c` | sim | — |
| estudo-1-final | `8c9a823` | sim | — |
| main | `ceb4f92` | sim | — |

## O histórico novo do `dados-brutos` (25/12/2026)

Por exceção de Roberto à regra de nunca reescrever, só para este branch e só daquela vez, o histórico do `dados-brutos` foi refeito em 25/12/2026 sem os 167 originais com dado de pessoa (BR-19, no [registro de achados](registro-de-achados.md)). Antes do envio, a mesma varredura rodou nos 11 commits novos inteiros, arquivo por arquivo, e nas mensagens deles, com os 31.319 nomes conhecidos: nenhuma coluna de pessoa preenchida e nenhum nome conhecido, CPF, e-mail ou telefone. Os arquivos com CRC são tabelas do ENET com a conta "Repasse CRC ao Governo", que não é registro de contador. O nome possível é um teto e marca nomes de contas.

O `dados-brutos` da tabela dos lugares foi varrido no commit `af7578b`, de antes da reescrita, que não está mais no branch; no lugar dele ficou o `c670ef6`.

| Commit antigo | Commit novo | Arquivos antes | Arquivos depois | CVM varridos | CVM com pessoa | Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC | Sinais na mensagem |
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

## Quem cita os lugares com dado de pessoa

Para cada lugar com dado de pessoa: os registros (congelamentos, listas lacradas, carimbos, pré-registros e emendas, no ramo de trabalho) e as releases que citam o nome do lugar, os caminhos dos arquivos com dado de pessoa ou só o SHA-256 deles. Para o SHA-256 contam também os arquivos de dados e documentos que esses registros citam pelo caminho (como o manifesto do estudo 2, registrado pela lista lacrada). O nome é procurado como palavra: "main" conta também quando o texto usa a palavra inglesa. Uma linha junta os lugares com as mesmas citações.

| Lugares | Arquivos com dado de pessoa | Citam o nome | Citam os caminhos | Citam o SHA-256 |
| --- | ---: | --- | --- | --- |
| claude/new-session-jviosu, claude/zen-ride-miwbut, congelamento-v4, congelamento-v5, congelamento-v6, congelamento-v7, congelamento-v8, tags/auditoria-br-03, tags/auditoria-fase-0, tags/confirmacao-eua-rascunho, tags/estudo-2-lista-lacrada, tags/estudo-2-pre-abertura, tags/eua-congelado, tags/eua-pre-registro, tags/mapa-do-dinheiro, tags/motor-v2-congelado, tags/motor-v2-lista-lacrada, tags/motor-v2-pre-registro, tags/pre-registro-v4, tags/pre-registro-v5, tags/pre-registro-v6, tags/pre-registro-v7, tags/pre-registro-v8, tags/v2.0.0-alpha.10, tags/v2.0.0-alpha.2, tags/v2.0.0-alpha.3, tags/v2.0.0-alpha.5, tags/v2.0.0-alpha.6, tags/v2.0.0-alpha.7, tags/v2.0.0-alpha.8, tags/v2.0.0-alpha.9 | 3 | ninguém | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| congelamento-v2, congelamento-v3, tags/pre-registro-v1, tags/pre-registro-v2, tags/pre-registro-v3 | 1 | ninguém | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| dados-brutos | 152 | ninguém | ninguém | `data/estudo_2_manifesto.csv`, `data/manifesto_brutos.csv`, `docs/ipe_numeros.json` |
| estudo-1-final, tags/estudo-1 | 3 | `releases/v2.0.0-alpha.1` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| estudo-2-dados | 2 | `docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`, `docs/pre-registro-estudo-2.md`, `releases/estudo-2-lista-lacrada` | ninguém | `data/estudo_2_manifesto.csv` |
| main | 3 | `releases/laboratorio-eua`, `releases/pre-registro-v5` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| tags/eua-resultado, tags/laboratorio-eua | 3 | `docs/pre-registro-confirmacao-eua-rascunho.md` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| tags/v2.0.0-alpha.1 | 3 | `releases/v2.0.0-alpha.2` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
| tags/v2.0.0-alpha.4 | 3 | `releases/v2.0.0-alpha.5` | `docs/estudo_2_gabarito_parte_1_congelado.json`, `docs/pre-registro-estudo-2.md`, `docs/pre-registro-motor-v2.md`, `releases/pre-registro-v1`, `releases/pre-registro-v2`, `releases/pre-registro-v7`, `releases/pre-registro-v8` | ninguém |
