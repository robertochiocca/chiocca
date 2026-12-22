# Varredura de nomes e contatos de pessoas físicas

Decisão de Roberto de 21/12/2026 (item 2a): antes de mudar qualquer coisa, varrer o main, o site (`gh-pages`, inclusive o texto dos PDFs gerados), o `dados-brutos` e o `estudo-2-dados` à procura de nomes e contatos de pessoas físicas (nome, CPF, e-mail ou telefone pessoal). Este documento diz só onde e quanto: arquivo, tabela, coluna e número de linhas. Nenhum nome, CPF, e-mail ou telefone aparece aqui, no JSON ou no log. Gerado de `docs/auditoria/varredura_de_nomes.json` por `python -m chiocca.varredura_de_nomes --documentos`; a varredura (`python -I -m chiocca.varredura_de_nomes varrer`) rodou em 21/12/2026, nos commits main `9a6e04e`, gh-pages `3bc7daa`, dados-brutos `af7578b`, estudo-2-dados `6d79c1b`.

## Como foi feita

- Tudo pelo Git e só para leitura: nenhum arquivo lido foi gravado.
- Nos zips da CVM, cada tabela pelo leitor versionado com o lacre (`chiocca.v2.tabelas_cvm`): os zips de exercício lacrado não foram abertos e estão na seção dos não varridos: pela regra do lacre, os da DFP e do ITR de 2024 em diante e os do FCA, do FRE e do IPE de 2025 em diante nunca são abertos. No FCA, no FRE e no IPE de 2024 e antes, as linhas entregues depois de 31/12/2024 foram descartadas logo depois de ler, antes de qualquer conta (no índice do IPE, pela data de entrega). As contagens são das linhas entregues até 31/12/2024; o arquivo tem mais linhas, não lidas. O cadastro não tem versões e foi lido inteiro.
- **O FCA de 2024.** A primeira execução, de 21/12/2026, abriu as duas cópias do `fca_cia_aberta_2024.zip` (no `dados-brutos` e no `estudo-2-dados`) pelo leitor versionado, lendo só as linhas entregues até 31/12/2024 e contando só os campos de pessoa. Ela ficou dentro do lacre verdadeiro: a regra do CLAUDE.md, que dizia que os zips da DFP e do FCA de 2024 em diante nunca são abertos, estava errada e foi corrigida em 21/12/2026 (só os da DFP e do ITR). A segunda execução, do mesmo dia, seguiu a regra errada e não abriu o FCA de 2024; os números da primeira foram descartados, e a contagem do FCA de 2024, com as linhas até 31/12/2024, é refeita na atualização seguinte desta varredura.
- **Colunas de pessoa:** as colunas de nome, CPF, e-mail e telefone de pessoa física de cada tabela (lista fixa no código, `REGRAS`); a linha conta se o campo está preenchido. Nas colunas que trazem pessoa física ou jurídica (acionista, parte relacionada, pessoa relacionada, auditor), só as linhas de pessoa física: tipo "PF" ou, sem tipo, documento de 11 dígitos (CPF). As linhas sem tipo e sem documento contam à parte, como indeterminadas. Endereço, data de nascimento e experiência profissional não entram nas colunas de pessoa (a regra fala de nome, CPF, e-mail e telefone).
- **Texto livre:** nas outras colunas com letras (menos as de nome de companhia) e nos arquivos de texto, JSON, PDF e docx. Seis sinais: nome conhecido (a sequência de palavras igual ao nome completo, com duas palavras ou mais, de uma das 31.256 pessoas físicas das colunas de nome acima, fora 767 que também aparecem dentro de um nome de companhia ou num valor de coluna de categoria, como os cargos: um piso, porque um nome escrito de outro jeito, de pessoa que não está nos dados ou que também é nome de companhia não é achado), nome possível (o detector de nomes do leitor, que erra para o lado de marcar e conta também nomes de lugares, de instituições e de autores citados: um teto), CPF, e-mail (pessoal ou da companhia, sem distinção), telefone (idem) e registro no CRC (a assinatura de contador ou de firma de auditoria). Nos arquivos, a unidade é a linha (nos JSON, o campo de texto; nos PDF, a linha do texto extraído); nas tabelas, a linha da tabela.
- O nome do autor do projeto (Roberto Chiocca), que assina a direção do projeto por decisão dele, não conta como achado; os arquivos em que ele aparece contam à parte.

## Resumo por lugar

| | main | gh-pages | dados-brutos | estudo-2-dados |
| --- | ---: | ---: | ---: | ---: |
| Arquivos da CVM varridos (zips e cadastro) | 0 | 0 | 64 | 1 |
| … com coluna de pessoa preenchida, nome conhecido ou CPF | 0 | 0 | 64 | 1 |
| Arquivos da CVM não abertos (lacre) | 0 | 0 | 6 | 4 |
| Outros arquivos com nome conhecido | 3 | 0 | 87 | 0 |
| Outros arquivos com nome possível | 534 | 1.304 | 441 | 50 |
| Outros arquivos com CPF | 3 | 0 | 0 | 0 |
| Outros arquivos com e-mail | 7 | 0 | 0 | 0 |
| Outros arquivos com telefone | 0 | 0 | 0 | 0 |
| Outros arquivos com registro no CRC | 12 | 0 | 94 | 0 |
| Arquivos com o nome do autor (não é achado) | 27 | 0 | 0 | 0 |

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
| dados-brutos | `fca_cia_aberta_auditor` | `CPF_Responsavel_Tecnico` | cpf | 16 | 11.332 | — |
| dados-brutos | `fca_cia_aberta_auditor` | `Responsavel_Tecnico` | nome | 16 | 13.292 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Contato` | nome | 16 | 9.094 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Fax` | telefone | 16 | 7.166 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `DDD_Telefone` | telefone | 16 | 9.036 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Email` | email | 16 | 9.013 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Fax` | telefone | 16 | 7.117 | — |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Telefone` | telefone | 16 | 9.036 | — |
| dados-brutos | `fca_cia_aberta_dri` | `CPF_Responsavel` | cpf | 16 | 13.256 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Fax` | telefone | 16 | 10.285 | — |
| dados-brutos | `fca_cia_aberta_dri` | `DDD_Telefone` | telefone | 16 | 13.220 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Email` | email | 16 | 13.225 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Fax` | telefone | 16 | 10.222 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Responsavel` | nome | 16 | 13.256 | — |
| dados-brutos | `fca_cia_aberta_dri` | `Telefone` | telefone | 16 | 13.219 | — |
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

## Dados da CVM: texto livre

Linhas com cada sinal nas colunas de texto livre, somadas da mesma forma; só as colunas com nome conhecido, CPF, e-mail ou telefone.

| Lugar | Tabela | Coluna | Arquivos | Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dados-brutos | `cad_cia_aberta` | `EMAIL` | 2 | 64 | 0 | 0 | 3.535 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO` | 2 | 8 | 4.956 | 0 | 0 | 0 | 0 |
| dados-brutos | `cad_cia_aberta` | `LOGRADOURO_RESP` | 2 | 6 | 4.774 | 0 | 0 | 0 | 0 |
| dados-brutos | `dfp_cia_aberta_parecer` | `TXT_PARECER_DECL` | 16 | 12.624 | 49.162 | 1.133 | 25 | 126 | 10.581 |
| dados-brutos | `fca_cia_aberta_canal_divulgacao` | `Canal_Divulgacao` | 5 | 0 | 4.475 | 0 | 13 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_departamento_acionistas` | `Logradouro` | 13 | 17 | 6.923 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_dri` | `Logradouro` | 15 | 18 | 11.475 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Email` | 16 | 484 | 0 | 0 | 21.944 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_endereco` | `Logradouro` | 15 | 38 | 19.383 | 0 | 0 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_escriturador` | `Email` | 16 | 248 | 0 | 0 | 7.339 | 0 | 0 |
| dados-brutos | `fca_cia_aberta_geral` | `Pagina_Web` | 8 | 5 | 0 | 0 | 8 | 0 | 0 |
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

## Não varridos (lacre)

Zips de exercício lacrado, guardados sem abrir; o leitor recusa antes de abrir. Pelo tipo de arquivo, têm as mesmas tabelas dos anos varridos.

| Lugar | Arquivo | Bytes |
| --- | --- | ---: |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2024.zip` | 13.397.597 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2025.zip` | 12.898.422 |
| dados-brutos | `brutos/2026-11-23/dfp_cia_aberta_2026.zip` | 243.348 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2024.zip` | 391.984 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2025.zip` | 383.613 |
| dados-brutos | `brutos/2026-11-23/fca_cia_aberta_2026.zip` | 364.798 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2024.zip` | 13.397.608 |
| estudo-2-dados | `brutos/dfp_cia_aberta_2025.zip` | 12.863.177 |
| estudo-2-dados | `brutos/fca_cia_aberta_2024.zip` | 391.984 |
| estudo-2-dados | `brutos/fca_cia_aberta_2025.zip` | 383.613 |

## Outros arquivos

Arquivos com algum sinal (fora os dados da CVM acima), por lugar. Nos lugares com muitos arquivos, a tabela agrupa por pasta, trocando os números de documento e de companhia por `N`; a lista arquivo por arquivo está no JSON.

| Lugar | Arquivo ou grupo | Arquivos | Unidade | Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dados-brutos | `README.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| dados-brutos | `brutos/N-N-N/enet/N_con.csv` | 341 | linhas | 0 | 113.219 | 0 | 0 | 0 | 18 |
| dados-brutos | `brutos/N-N-N/enet_N_relatorio.txt` | 1 | linhas | 1 | 1 | 0 | 0 | 0 | 1 |
| dados-brutos | `brutos/N-N-N/meta_cad_cia_aberta.txt` | 1 | linhas | 0 | 59 | 0 | 0 | 0 | 0 |
| dados-brutos | `brutos/N-N-N/resolNconsolid.docx` | 1 | parágrafos | 17 | 94 | 0 | 0 | 0 | 0 |
| dados-brutos | `cvm/enet/textos/N-N-N/enet_N_relatorio.txt` | 95 | linhas | 89 | 806 | 0 | 0 | 0 | 176 |
| dados-brutos | `manifesto.csv` | 1 | linhas | 0 | 69 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `contingencia/enet-N-N-N/N_con.csv` | 25 | linhas | 0 | 8.336 | 0 | 0 | 0 | 0 |
| estudo-2-dados | `enet/N_con.csv` | 25 | linhas | 0 | 8.336 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/N_jNbdzreqNm.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NcNizajcogNjN.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NczNdNmvNg_qN.js` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NfNhdNdwh.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NlzhcouqvNi.js` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NqfyNeoyh-ek.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NsNnsticNs.css` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NuNbugajNmoNt.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NvmNblNxxpt.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NwnovNfNxjy.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/NybkN-pNjjbN.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `_next/static/chunks/turbopack-NeNqnvhNhbaom.js` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/como-o-motor-foi-testado.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/empresas/N/N-N-N/en.json` | 95 | campos de texto | 0 | 162 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/empresas/N/N-N-N/pt.json` | 95 | campos de texto | 0 | 162 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/indice.json` | 1 | campos de texto | 0 | 38 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/investigacoes/N/N/N-N-N/en.json` | 267 | campos de texto | 0 | 24.348 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/investigacoes/N/N/N-N-N/en.pdf` | 267 | linhas do texto do PDF | 0 | 5.656 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/investigacoes/N/N/N-N-N/pt.json` | 267 | campos de texto | 0 | 27.006 | 0 | 0 | 0 | 0 |
| gh-pages | `demo/investigacoes/N/N/N-N-N/pt.pdf` | 267 | linhas do texto do PDF | 0 | 7.775 | 0 | 0 | 0 | 0 |
| gh-pages | `mapa/N.json` | 32 | campos de texto | 0 | 1.770 | 0 | 0 | 0 | 0 |
| main | `.github/workflows/ci.yml` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `.github/workflows/reproducao-manual.yml` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `.gitignore` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `CLAUDE.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `LICENSE` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `Makefile` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `PROMPT.md` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `README.en.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `README.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `catalogo_sinais.yaml` | 1 | linhas | 0 | 41 | 0 | 0 | 0 | 0 |
| main | `chiocca/__init__.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/americanas.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/base.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/__init__.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/analises.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/baixar.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/calculo.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/comando.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/decisao.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/ensaio.py` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/registro.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/relatorio.py` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `chiocca/confirmacao_eua/reserva.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/cvm.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/dados.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/enet.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/enet_guardado.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/depois_do_resultado.py` | 1 | linhas | 0 | 30 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/emenda_parcial.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/estudo.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/fase0.py` | 1 | linhas | 0 | 58 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/fsds.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/itens.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/mapa.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/notas.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/pre_registro.py` | 1 | linhas | 0 | 37 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/protecao.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/registro.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/relatorio.py` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/rotulos.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/sec.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/eua/taxa.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/ficha.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/grupos.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/guarda_privado.py` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `chiocca/inventario_dados_brutos.py` | 1 | linhas | 0 | 26 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/brasil/br_exp_001.py` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/brasil/br_exp_001_textos.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/eua_03.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/eua_03_textos.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_alerta.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_alerta_textos.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_calibracao.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_calibracao_textos.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_r2a.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_r2a_textos.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_sequencial.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_sequencial_textos.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/poder_textos.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_005.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_005_textos.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_006.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_006_textos.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_006_v2.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_006_v2_textos.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_007.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_007_textos.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_008.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_008_textos.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_009.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_009_textos.py` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_010.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/eua/us_exp_010_textos.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/ficha_br.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/procedencia.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/registro.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/reserva.py` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/reserva_br.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/laboratorio/saida.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/mapa_dos_arquivos.py` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `chiocca/metricas.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/montar_base.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/recuperacao.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/relatorio_base.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `chiocca/relatorio_de_sessao.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/relatorio_resultados.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/reproducao_estudo_1.py` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/dpo.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/juro_implicito.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/lucro_sem_caixa.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/mscore.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/peso_nao_recorrente.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais/resultado.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/sinais_amostra.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/textos_resultados.py` | 1 | linhas | 0 | 47 | 0 | 0 | 0 | 0 |
| main | `chiocca/textos_resumo.py` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/__init__.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/analises_pos_estudo_1.py` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/analises_pos_estudo_1_dados.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/api.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/armazem.py` | 1 | linhas | 0 | 26 | 0 | 0 | 0 | 1 |
| main | `chiocca/v2/auditoria_assunto.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/busca.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/buscar_enet.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/catalogo_web.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/comparativo.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/conferencias.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/confianca.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/contexto.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/demonstracao.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/demonstracao_estatica.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/estudo2/lista.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/estudo2/registro.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/estudo2_numeros.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/exemplos.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/exibicao.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/ficha_do_motor.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/funcionarios_fre.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/gh_pages.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/invariante.py` | 1 | linhas | 0 | 19 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/investigacao.py` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/ipe.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/lacre.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/__init__.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/baixar.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/enet_documentos.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/formulario.py` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/ler.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/nomes.py` | 1 | linhas | 0 | 3 | 1 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/parecer.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/partes_relacionadas.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/secao.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor/texto.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor_f1_2/__init__.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor_f1_2/assunto.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor_f1_2/avaliacao.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor_f1_2/ler.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitor_f1_2/partes_relacionadas.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitura_exibicao.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/leitura_secao.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/limites.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/linhagem.py` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/mapa_do_dinheiro.py` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/mapa_do_dinheiro_relatorio.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/modelos.py` | 1 | linhas | 0 | 86 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/monitor.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2/avaliacao.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2/benford.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2/lista.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2/registro.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2_br14_br15.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2_dentro_da_amostra.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/motor_v2_descricoes.py` | 1 | linhas | 0 | 29 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/na_data.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/pdf_investigacao.py` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/pdf_simples.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/relatorio_conferencias.py` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/reproducao_manual.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/tabelas_cvm.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/textos_readme.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `chiocca/v2/validade.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `chiocca/variaveis.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `data/casos_em_observacao.csv` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `data/exemplo_eua.json` | 1 | campos de texto | 0 | 23 | 0 | 0 | 0 | 0 |
| main | `data/exemplo_motor_v2.json` | 1 | campos de texto | 0 | 19 | 0 | 0 | 0 | 0 |
| main | `data/exemplo_resolvido.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `data/gabarito_candidatos.csv` | 1 | linhas | 0 | 39 | 0 | 0 | 0 | 0 |
| main | `data/gabarito_casos.csv` | 1 | linhas | 1 | 41 | 0 | 0 | 0 | 0 |
| main | `data/leitor/maiusculas_assuntos.txt` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `data/leitor/nomes_comuns.txt` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `data/leitor/vocabulario_assuntos.txt` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/analises-pos-estudo-1.md` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `docs/armazenamento-temporal.md` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/autoanalise.md` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/contagem_br14_br15.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/correcoes-propostas.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/inventario-dados-brutos.md` | 1 | linhas | 0 | 91 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/inventario_dados_brutos.json` | 1 | campos de texto | 0 | 153 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/mapa-literatura-engenharia.md` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/protecao-dos-estudos-congelados.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/registro-de-achados.md` | 1 | linhas | 0 | 82 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/relatorio.md` | 1 | linhas | 0 | 34 | 0 | 0 | 0 | 0 |
| main | `docs/auditoria/reproducao-estudo-1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/base.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/base_numeros.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/carimbos/eua-registro.txt` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/carimbos/eua-resultado.txt` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/como-reproduzir.md` | 1 | linhas | 0 | 11 | 0 | 0 | 0 | 0 |
| main | `docs/conferencias.md` | 1 | linhas | 0 | 11 | 0 | 0 | 0 | 0 |
| main | `docs/conferencias_numeros.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/confirmacao-eua-congelamento.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/confirmacao-eua-ensaio.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/contratos.md` | 1 | linhas | 0 | 58 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/findings-register.md` | 1 | linhas | 0 | 77 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/frozen-studies-protection.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/literature-engineering-map.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/proposed-corrections.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/raw-data-inventory.md` | 1 | linhas | 0 | 97 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/report.md` | 1 | linhas | 0 | 38 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/self-review.md` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `docs/en/audit/study-1-reproduction.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/base.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/brazil-lab.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/code-origin.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/contracts.md` | 1 | linhas | 0 | 41 | 0 | 0 | 0 | 0 |
| main | `docs/en/data-checks.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/en/employees-in-cvm-data.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/en/engine-card.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/engine-v2-descriptions.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/engine-v2-in-sample.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/en/engine-v2-plan.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/engine-v2-preregistration.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/file-map.md` | 1 | linhas | 0 | 31 | 0 | 0 | 0 | 0 |
| main | `docs/en/history.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/en/how-to-reproduce.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/en/inventory.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/brazil/BR-EXP-001-v1.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/brazil/results/BR-EXP-001-v1.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/EUA-03-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-005-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-006-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-006-v2.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-007-v1.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-008-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-009-v1.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/experiments/US-EXP-010-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/EUA-03-v1.md` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-005-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-006-v2.md` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-007-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-008-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-009-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/reports/US-EXP-010-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/EUA-03-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-005-v1.md` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-006-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-006-v2.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-007-v1.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-008-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-009-v1.md` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `docs/en/lab/results/US-EXP-010-v1.md` | 1 | linhas | 0 | 11 | 0 | 0 | 0 | 0 |
| main | `docs/en/money-map-coverage.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/money-map-rules.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/money-trail.md` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `docs/en/plan-v2.md` | 1 | linhas | 0 | 23 | 0 | 0 | 0 | 0 |
| main | `docs/en/post-study-1-analyses.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/reader-preregistration.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/en/reconnaissance.md` | 1 | linhas | 1 | 178 | 0 | 0 | 0 | 0 |
| main | `docs/en/references.md` | 1 | linhas | 0 | 24 | 0 | 0 | 0 | 0 |
| main | `docs/en/results.md` | 1 | linhas | 0 | 45 | 0 | 0 | 0 | 0 |
| main | `docs/en/roadmap.md` | 1 | linhas | 0 | 11 | 0 | 0 | 0 | 0 |
| main | `docs/en/signal-policy.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/en/sources.md` | 1 | linhas | 0 | 37 | 0 | 0 | 0 | 0 |
| main | `docs/en/study-2-ground-truth-part-1-search.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/en/study-2-plan.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/en/study-2-preregistration.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/temporal-storage.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-after-the-result.md` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-confirmation-freeze-checklist.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-confirmation-preregistration-draft.md` | 1 | linhas | 0 | 30 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-confirmation-rehearsal.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-lab.md` | 1 | linhas | 0 | 41 | 0 | 0 | 0 | 1 |
| main | `docs/en/us-phase-0.md` | 1 | linhas | 0 | 27 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-preregistration.md` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-procedure-notes.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/en/us-results.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/en/ux-proposal.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/estudo-2-plano.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/eua-depois-do-resultado.md` | 1 | linhas | 0 | 11 | 0 | 0 | 0 | 0 |
| main | `docs/eua-fase-0.md` | 1 | linhas | 0 | 24 | 0 | 0 | 0 | 0 |
| main | `docs/eua-notas-de-procedimento.md` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/eua-resultado.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2022-04-30_en.json` | 1 | campos de texto | 0 | 141 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2022-04-30_en.pdf` | 1 | linhas do texto do PDF | 0 | 29 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2022-04-30_pt.json` | 1 | campos de texto | 0 | 150 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2022-04-30_pt.pdf` | 1 | linhas do texto do PDF | 0 | 36 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2024-12-31_en.json` | 1 | campos de texto | 0 | 378 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2024-12-31_en.pdf` | 1 | linhas do texto do PDF | 0 | 102 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2024-12-31_pt.json` | 1 | campos de texto | 0 | 387 | 0 | 0 | 0 | 0 |
| main | `docs/exemplos/americanas_2021_em_2024-12-31_pt.pdf` | 1 | linhas do texto do PDF | 0 | 109 | 0 | 0 | 0 | 0 |
| main | `docs/ficha-do-motor.md` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/fontes.md` | 1 | linhas | 0 | 69 | 0 | 0 | 0 | 0 |
| main | `docs/funcionarios-nos-dados-da-cvm.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/gabarito-estudo-2-parte-1-busca.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/historico.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/invariante_numeros.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `docs/inventario.md` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio-brasil.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio-eua.md` | 1 | linhas | 0 | 53 | 0 | 0 | 0 | 1 |
| main | `docs/laboratorio/brasil/BR-EXP-001-v1.json` | 1 | campos de texto | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/brasil/BR-EXP-001-v1.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/brasil/resultados/BR-EXP-001-v1.md` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/EUA-03-v1.json` | 1 | campos de texto | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/EUA-03-v1.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-005-v1.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-005-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-006-v1.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-006-v1.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-006-v2.json` | 1 | campos de texto | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-006-v2.md` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-007-v1.json` | 1 | campos de texto | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-007-v1.md` | 1 | linhas | 0 | 13 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-008-v1.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-008-v1.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-009-v1.json` | 1 | campos de texto | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-009-v1.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-010-v1.json` | 1 | campos de texto | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/experimentos/US-EXP-010-v1.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/relatorios/US-EXP-008-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/relatorios/US-EXP-009-v1.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/EUA-03-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-005-v1.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-006-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-006-v2.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-007-v1.md` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-008-v1.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-009-v1.md` | 1 | linhas | 0 | 20 | 0 | 0 | 0 | 0 |
| main | `docs/laboratorio/resultados/US-EXP-010-v1.md` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `docs/leitor_desenvolvimento_f1_2.json` | 1 | campos de texto | 0 | 23 | 0 | 0 | 0 | 0 |
| main | `docs/leitor_medida_f1_2.json` | 1 | campos de texto | 0 | 144 | 0 | 0 | 0 | 0 |
| main | `docs/mapa-do-dinheiro-cobertura.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/mapa-do-dinheiro-regras.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/mapa-dos-arquivos.md` | 1 | linhas | 0 | 32 | 0 | 0 | 0 | 0 |
| main | `docs/mapa_dos_arquivos.json` | 1 | campos de texto | 0 | 37 | 0 | 0 | 0 | 0 |
| main | `docs/motor-de-confianca.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/motor-v2-dentro-da-amostra.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `docs/motor-v2-descricoes.md` | 1 | linhas | 0 | 18 | 0 | 0 | 0 | 0 |
| main | `docs/motor-v2-plano.md` | 1 | linhas | 0 | 17 | 0 | 0 | 0 | 0 |
| main | `docs/origem-do-codigo.md` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `docs/plano-v2.md` | 1 | linhas | 0 | 32 | 0 | 0 | 0 | 0 |
| main | `docs/politica-de-sinais.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro-confirmacao-eua-rascunho.md` | 1 | linhas | 0 | 28 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro-estudo-2.md` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro-eua.md` | 1 | linhas | 0 | 18 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro-leitor.md` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro-motor-v2.md` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `docs/pre-registro.md` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `docs/rastro-do-dinheiro.md` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/reconhecimento.md` | 1 | linhas | 1 | 185 | 0 | 0 | 0 | 0 |
| main | `docs/referencias.md` | 1 | linhas | 0 | 28 | 0 | 0 | 0 | 0 |
| main | `docs/resultados.md` | 1 | linhas | 0 | 51 | 0 | 0 | 0 | 0 |
| main | `docs/resultados_numeros.json` | 1 | campos de texto | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `docs/resumo.md` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `docs/roadmap.md` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `docs/summary.md` | 1 | linhas | 0 | 7 | 0 | 0 | 0 | 0 |
| main | `docs/ux-proposta.md` | 1 | linhas | 0 | 21 | 0 | 0 | 0 | 0 |
| main | `glossario_pt_en.yaml` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `pyproject.toml` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `rascunhos/ux/capturar.mjs` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `rascunhos/ux/capturar_prototipos.mjs` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `rascunhos/ux/prototipos/estilo.css` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `rascunhos/ux/prototipos/investigacao.html` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `scripts/README.md` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `scripts/envia.sh` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/README.md` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/autorizados.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/comum.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/dfc.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/emenda5.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/enet_html.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/enet_teste.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/estrutura.py` | 1 | linhas | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/grupos.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/setores.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `scripts/fase0/varredura_pas.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `scripts/gerar_lock.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/fixtures_cvm.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d11_nome_com_tratamento.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d12_nome_sem_tratamento.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d13_cpf.json` | 1 | campos de texto | 0 | 2 | 2 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d14_formulario_pessoas_fisicas.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d15_parecer_sem_ressalva_com_enfase.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d27_parecer_formato_antigo.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/d28_nomes_variados.json` | 1 | campos de texto | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/assuntos_d01_com_nome.json` | 1 | campos de texto | 0 | 53 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/assuntos_d02_sem_nome.json` | 1 | campos de texto | 0 | 21 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/e02_a_receber_a_pagar_receita_despesa.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/e03_companhia_controlada_por.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/e10_nome_de_pessoa_em_tabela.json` | 1 | campos de texto | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/e12_valores_zerados_e_subtitulos.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/desenvolvimento/f1_2/e14_tabela_com_indexador_e_vencimento.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados/g01_maiusculas_mutuo_da_controladora.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados/g10_parecer_incerteza_continuidade.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados/g11_parecer_com_ressalva_e_enfase.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados/g12_parecer_formato_antigo_com_ressalva.json` | 1 | campos de texto | 0 | 3 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados/g13_parecer_negativa_de_opiniao.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados/g14_parecer_adverso.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados/g15_pdf_sem_texto_com_formulario.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados/g16_nomes_de_pessoas_na_nota_e_no_formulario.json` | 1 | campos de texto | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados/g20_documento_completo.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados_f1_2/assuntos_h01_com_nome.json` | 1 | campos de texto | 0 | 133 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/assuntos_h02_sem_nome_eventos.json` | 1 | campos de texto | 0 | 51 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/assuntos_h03_sem_nome_companhias_e_lugares.json` | 1 | campos de texto | 0 | 43 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/assuntos_h04_sem_nome_ingles_e_siglas.json` | 1 | campos de texto | 0 | 24 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h05_tabela_de_mutuos_com_taxa_e_vencimento.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h06_tabela_de_garantias_prestadas.json` | 1 | campos de texto | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h07_tabela_com_provisao_e_baixa_de_incobraveis.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h10_tabela_toda_em_maiusculas.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h11_companhia_subsidiaria_integral_de_outra.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h16_nomes_de_pessoas_em_tabela_e_texto.json` | 1 | campos de texto | 0 | 12 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h19_parecer_com_ressalva_e_dois_paa.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados_f1_2/h20_parecer_sem_ressalva_com_enfases.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 1 |
| main | `tests/leitor/casos/guardados_f1_2/h21_pdf_sem_texto_com_formulario.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/leitor/casos/guardados_f1_2/h22_documento_completo_com_tabela_formulario_e_parecer.json` | 1 | campos de texto | 0 | 10 | 0 | 0 | 0 | 1 |
| main | `tests/referencia/gerar_exemplo_eua.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/referencia/gerar_exemplo_motor_v2.py` | 1 | linhas | 0 | 14 | 0 | 0 | 0 | 0 |
| main | `tests/referencia/gerar_exemplo_resolvido.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_base.py` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `tests/test_checagem_mensal.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_confirmacao_eua_calculo.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_confirmacao_eua_decisao.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_confirmacao_eua_equivalencia.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_confirmacao_eua_registro.py` | 1 | linhas | 0 | 2 | 0 | 1 | 0 | 0 |
| main | `tests/test_confirmacao_eua_relatorio.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `tests/test_dados.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_dependencias.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_auditoria_mapa_fsds.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_depois_do_resultado.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_estudo.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_fase0.py` | 1 | linhas | 0 | 7 | 0 | 1 | 0 | 0 |
| main | `tests/test_eua_notas.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_protecao.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_eua_relatorio.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_fase_final.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_funcionarios_fre.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `tests/test_guarda_privado.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_inventario_dados_brutos.py` | 1 | linhas | 0 | 1 | 0 | 1 | 0 | 0 |
| main | `tests/test_laboratorio_barreiras.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_br_exp_001.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_br_exp_001_ficha.py` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_poder.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_poder_alerta.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_poder_calibracao.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_poder_r2a.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_poder_sequencial.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_procedencia.py` | 1 | linhas | 0 | 2 | 0 | 1 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_006.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_006_v2.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_007.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_008.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_009.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_009_ficha.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_010.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_010_ficha.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_laboratorio_us_exp_010_margem.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_mapa_do_dinheiro.py` | 1 | linhas | 0 | 56 | 0 | 0 | 0 | 0 |
| main | `tests/test_mapa_do_dinheiro_relatorio.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_mapa_dos_arquivos.py` | 1 | linhas | 0 | 3 | 0 | 1 | 0 | 0 |
| main | `tests/test_montar_base_anos.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_politica_de_sinais.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_pre_registro_confirmacao_eua.py` | 1 | linhas | 0 | 34 | 0 | 0 | 0 | 0 |
| main | `tests/test_recuperacao.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_relatorio_base.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_relatorio_de_sessao.py` | 1 | linhas | 0 | 5 | 0 | 4 | 0 | 0 |
| main | `tests/test_relatorio_resultados.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_reproducao_estudo_1.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_resumo.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_scripts_envia.py` | 1 | linhas | 0 | 9 | 0 | 2 | 0 | 0 |
| main | `tests/test_sinais_amostra.py` | 1 | linhas | 0 | 9 | 0 | 0 | 0 | 0 |
| main | `tests/test_tabelas_cvm.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_api.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_armazem.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_catalogo_web.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_contexto.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_docs.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_estudo2_gabarito.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_estudo2_lista_lacrada.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_estudo2_script.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_exibicao.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_investigacao.py` | 1 | linhas | 0 | 15 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_ipe.py` | 1 | linhas | 0 | 23 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_leitor.py` | 1 | linhas | 0 | 28 | 1 | 0 | 0 | 0 |
| main | `tests/test_v2_leitor_f1_2.py` | 1 | linhas | 0 | 20 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_leitura_exibicao.py` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_limites.py` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_monitor.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_motor_confianca.py` | 1 | linhas | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_motor_v2.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_motor_v2_br14_br15.py` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_motor_v2_lista_lacrada.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_motor_v2_plano.py` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_pre_registro_motor_v2.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_relatorio_conferencias.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_v2_reproducao_manual.py` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `tests/test_variaveis.py` | 1 | linhas | 0 | 16 | 0 | 0 | 0 | 0 |
| main | `web/.gitignore` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/como-o-motor-foi-testado/page.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/empresa/page.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/globals.css` | 1 | linhas | 0 | 10 | 0 | 0 | 0 | 0 |
| main | `web/app/investigacao/page.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/layout.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/not-found.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/app/page.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Ajuda.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/CabecalhoEmpresa.tsx` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `web/components/FaixaPrevia.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/FatosEComunicados.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Histograma.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/InformacaoDeHoje.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/LeituraDocumental.tsx` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/components/MapaDoDinheiro.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Pecas.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Resumo.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Sinais.tsx` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/components/Topo.tsx` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/fontes/OFL-Inter.txt` | 1 | linhas | 0 | 32 | 0 | 0 | 0 | 0 |
| main | `web/fontes/OFL-SourceSerif4.txt` | 1 | linhas | 0 | 32 | 0 | 0 | 0 | 0 |
| main | `web/fontes/ORIGEM.md` | 1 | linhas | 0 | 19 | 0 | 0 | 0 | 0 |
| main | `web/lib/api.ts` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `web/lib/catalogo.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `web/lib/contrato.mjs` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/lib/glossario.ts` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `web/lib/ipe.mjs` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/lib/textos.ts` | 1 | linhas | 0 | 22 | 0 | 0 | 0 | 0 |
| main | `web/lib/trechos.mjs` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/next.config.mjs` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `web/package-lock.json` | 1 | campos de texto | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `web/package.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/scripts/demonstracao-local.mjs` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato.test.mjs` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato/como_testado.json` | 1 | campos de texto | 0 | 6 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato/investigacao.json` | 1 | campos de texto | 0 | 21 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato/leitura_documental_en.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato/leitura_documental_pt.json` | 1 | campos de texto | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/tests/contrato/mapa_100.json` | 1 | campos de texto | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/tests/ipe.test.mjs` | 1 | linhas | 0 | 1 | 0 | 0 | 0 | 0 |
| main | `web/tests/mapa.test.mjs` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
| main | `web/tests/regras.test.mjs` | 1 | linhas | 0 | 8 | 0 | 0 | 0 | 0 |
| main | `web/tests/tela/capturas.mjs` | 1 | linhas | 0 | 4 | 0 | 0 | 0 | 0 |
| main | `web/tests/tela/comum.mjs` | 1 | linhas | 0 | 3 | 0 | 0 | 0 | 0 |
| main | `web/tests/tela/servidor.mjs` | 1 | linhas | 0 | 5 | 0 | 0 | 0 | 0 |
| main | `web/tests/tela/tela.test.mjs` | 1 | linhas | 0 | 22 | 0 | 0 | 0 | 0 |
| main | `web/tests/tela/varredura-demo.mjs` | 1 | linhas | 0 | 2 | 0 | 0 | 0 | 0 |
