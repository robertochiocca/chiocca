# Conferência de reprodução do estudo 1

> Decisão de Roberto de 15/12/2026. Não é um experimento do laboratório: é uma conferência de reprodução. Roda sozinha, antes do BR-EXP-001, com comando e commit próprios, sem nada do módulo do BR-EXP-001. A regra abaixo foi escrita e enviada antes de rodar; o resultado entra na última seção. Gerado de `docs/auditoria/reproducao_estudo_1.json` por `python -m chiocca.reproducao_estudo_1 --documentos`.

## Por quê

O resultado empresa a empresa do estudo 1, de 07/11/2026 (`resultados/sinais_empresa_ano.csv`), nunca foi versionado nem teve SHA-256 registrado, e não está guardado em lugar nenhum. Das 68 cópias do manifesto do estudo 1 (`data/manifesto_brutos.csv`), 52 estão no `dados-brutos` com os mesmos bytes, e as outras se perderam ([inventário](inventario-dados-brutos.md)). A conferência refaz o estudo 1 com o que está guardado e confere se os números registrados saem iguais.

## O código

- O do commit `891d5994a47645ba2f6b1da87db3bcd0bc5aac96`, o da execução registrada em `docs/resultados_numeros.json` (`execucao.commit`), num checkout à parte (`git worktree`), sem nenhuma linha mudada. O código do estudo 1 é o mesmo na tag `estudo-1`, que depois disso só mudou documentos.
- Antes de rodar, o comando confere que o checkout está nesse commit e limpo, e que os 19 arquivos do estudo 1 registrados em `docs/estudo_2_codigo_congelado.json` (o código fora de `chiocca/v2/` e o CDI versionado) têm o SHA-256 registrado.
- Python 3.13, com as dependências do `requirements-lock.txt` (pandas e numpy nas versões do estudo).

## As entradas

- 29 arquivos, a DFP e o FCA de 2010 a 2023 e o cadastro, copiados do `dados-brutos` com o SHA-256 conferido:
  - 24 com os mesmos bytes das cópias de 07/11/2026;
  - 5 trocados pelas cópias de 23/11/2026, porque os de 07/11/2026 se perderam: a DFP de 2022, a DFP de 2023, o FCA de 2022, o FCA de 2023 e o cadastro. O cadastro de 23/11/2026 tem os bytes registrados em 20/11/2026 no manifesto do estudo 2.
- As outras 28 cópias iguais às registradas não são lidas pelo código do estudo 1: o dicionário do cadastro, o FRE (baixado em 11/11/2026) e o IPE (baixado em 12/11/2026), os dois depois da execução.
- Nenhum arquivo de exercício de 2024 em diante entra na pasta, nem o FRE e o IPE. A montagem roda só de 2010 a 2023.
- As versões da época que vêm do ENET são as que a montagem pedir na lista de pendências do próprio código, tiradas das cópias de 23/11/2026 e 24/11/2026 do `dados-brutos`, com o SHA-256 conferido. As cópias do ENET de 07/11/2026 nunca tiveram SHA-256 registrado. O código congelado não baixa nada; se faltar alguma versão, a conferência para antes dos sinais.

| Arquivo | Cópia | SHA-256 | Igual à de 07/11/2026 |
|---|---|---|---|
| `dfp_cia_aberta_2010.zip` | `brutos/2026-11-23/dfp_cia_aberta_2010.zip` | `c6a9c95c2510e8a7` | sim |
| `dfp_cia_aberta_2011.zip` | `brutos/2026-11-23/dfp_cia_aberta_2011.zip` | `858423fba40124d7` | sim |
| `dfp_cia_aberta_2012.zip` | `brutos/2026-11-23/dfp_cia_aberta_2012.zip` | `3aff7a726d324d29` | sim |
| `dfp_cia_aberta_2013.zip` | `brutos/2026-11-23/dfp_cia_aberta_2013.zip` | `ef379ac9aab95674` | sim |
| `dfp_cia_aberta_2014.zip` | `brutos/2026-11-23/dfp_cia_aberta_2014.zip` | `b8795dba13475447` | sim |
| `dfp_cia_aberta_2015.zip` | `brutos/2026-11-23/dfp_cia_aberta_2015.zip` | `39a7001be9eaa91a` | sim |
| `dfp_cia_aberta_2016.zip` | `brutos/2026-11-23/dfp_cia_aberta_2016.zip` | `772f06a73c5fe805` | sim |
| `dfp_cia_aberta_2017.zip` | `brutos/2026-11-23/dfp_cia_aberta_2017.zip` | `1ff8185d61759e49` | sim |
| `dfp_cia_aberta_2018.zip` | `brutos/2026-11-23/dfp_cia_aberta_2018.zip` | `280dcf5acd7bdb52` | sim |
| `dfp_cia_aberta_2019.zip` | `brutos/2026-11-23/dfp_cia_aberta_2019.zip` | `bc82a1162b44686e` | sim |
| `dfp_cia_aberta_2020.zip` | `brutos/2026-11-23/dfp_cia_aberta_2020.zip` | `8fb97d1887aed1e1` | sim |
| `dfp_cia_aberta_2021.zip` | `brutos/2026-11-23/dfp_cia_aberta_2021.zip` | `64b8693b709538a0` | sim |
| `dfp_cia_aberta_2022.zip` | `brutos/2026-11-23/dfp_cia_aberta_2022.zip` | `9eb49d92587a031b` | não |
| `dfp_cia_aberta_2023.zip` | `brutos/2026-11-23/dfp_cia_aberta_2023.zip` | `504b124cb4073ff9` | não |
| `fca_cia_aberta_2010.zip` | `brutos/2026-11-23/fca_cia_aberta_2010.zip` | `9a9b933fa02c96f7` | sim |
| `fca_cia_aberta_2011.zip` | `brutos/2026-11-23/fca_cia_aberta_2011.zip` | `f5c7aaa2a4464b42` | sim |
| `fca_cia_aberta_2012.zip` | `brutos/2026-11-23/fca_cia_aberta_2012.zip` | `ba68b8e8c12b74fc` | sim |
| `fca_cia_aberta_2013.zip` | `brutos/2026-11-23/fca_cia_aberta_2013.zip` | `d62ef489d8c1208e` | sim |
| `fca_cia_aberta_2014.zip` | `brutos/2026-11-23/fca_cia_aberta_2014.zip` | `1f70b5e3a544535a` | sim |
| `fca_cia_aberta_2015.zip` | `brutos/2026-11-23/fca_cia_aberta_2015.zip` | `74326a566c405d70` | sim |
| `fca_cia_aberta_2016.zip` | `brutos/2026-11-23/fca_cia_aberta_2016.zip` | `229b2cfc8c0ac5e6` | sim |
| `fca_cia_aberta_2017.zip` | `brutos/2026-11-23/fca_cia_aberta_2017.zip` | `48127cf15d8baf4d` | sim |
| `fca_cia_aberta_2018.zip` | `brutos/2026-11-23/fca_cia_aberta_2018.zip` | `b20056b00927c526` | sim |
| `fca_cia_aberta_2019.zip` | `brutos/2026-11-23/fca_cia_aberta_2019.zip` | `09f84e5f5485217c` | sim |
| `fca_cia_aberta_2020.zip` | `brutos/2026-11-23/fca_cia_aberta_2020.zip` | `ccf2ac081747da9c` | sim |
| `fca_cia_aberta_2021.zip` | `brutos/2026-11-23/fca_cia_aberta_2021.zip` | `65ba4b0225e9b210` | sim |
| `fca_cia_aberta_2022.zip` | `brutos/2026-11-23/fca_cia_aberta_2022.zip` | `653e2e4c5dfe58a1` | não |
| `fca_cia_aberta_2023.zip` | `brutos/2026-11-23/fca_cia_aberta_2023.zip` | `35f134a03febcb16` | não |
| `cad_cia_aberta.csv` | `brutos/2026-11-23/cad_cia_aberta.csv` | `bfa32041402a430b` | não |

## Os passos

No checkout, pelo comando `python -m chiocca.reproducao_estudo_1 rodar PASTA`:

1. a montagem da base com a função congelada `montar_base.monta` e os exercícios de 2010 a 2023 (`range(2010, 2024)`), o mesmo que faz hoje o ponto de entrada `chiocca.montar_base_ate_2023`, que não existia no commit;
2. as versões do ENET pedidas, copiadas do `dados-brutos`;
3. a mesma montagem de novo, conferindo que nada ficou pendente;
4. `python -m chiocca.sinais_amostra`, `python -m chiocca.emenda5`, `python -m chiocca.americanas` e `python -m chiocca.relatorio_resultados`, que regera `docs/resultados_numeros.json` no checkout.

## O que é comparado e a regra

- Cada folha de `docs/resultados_numeros.json`: 3.886 folhas (números, sim e não, textos, valores vazios e listas vazias) em 22 seções. Entram os casos do gabarito e os acertos (`casos`, `acerto`, `alarmes`, `robustez`, `secundaria`, `emenda_1`, `emenda_3`, `observacao` e `previsoes`), a amostra, as marcas, as taxas, os sinais, a emenda 5, a Americanas e a ficha de exemplo.
- A regra: cada folha tem de sair exatamente igual, com o mesmo tipo e o mesmo valor, sem tolerância nenhuma, e nenhuma folha pode faltar nem sobrar. `execucao.commit` tem de sair o commit acima, e `execucao.codigo_sem_alteracao_local`, verdadeiro.
- Só 2 folhas ficam fora, por serem a hora da execução e não um resultado: `execucao.inicio_utc`, `execucao.fim_utc`.
- Se tudo bater: este documento diz isso, e o resultado empresa a empresa regerado (`resultados/sinais_empresa_ano.csv`) vai para o repositório privado `chiocca-dados-privados`, nunca para um lugar público (ele tem alerta por companhia), com o SHA-256 registrado aqui e no inventário.
- Se algum número não bater: a conferência para; os números que não bateram são relatados a Roberto (quais, quanto e por quê, se der para saber) e registrados como achado. O estudo 1 continua como foi registrado, e nada é substituído.

## Resultado

- Rodou em 15/12/2026, de `2026-12-15T11:49:33+00:00` a `2026-12-15T11:52:13+00:00`.
- O checkout estava no commit e limpo, o Python importou o código dele, e os 19 arquivos registrados tinham o SHA-256 registrado.
- **Parou antes dos sinais, como a regra manda:** a montagem pediu 364 versões do ENET; 154 estavam no `dados-brutos` e 210 não estavam. Nenhuma versão foi copiada, nenhum sinal foi calculado e nenhum número foi comparado. A lista das 210 versões que faltam está no JSON. O estudo 1 continua como foi registrado, e nada foi substituído.

## Emenda de 15/12/2026 (decisão de Roberto), antes da segunda execução

A primeira execução parou no ENET, como a regra manda. A emenda foi escrita e enviada num commit próprio, antes da segunda execução. Nas palavras de Roberto:

> - as entradas são as cópias guardadas: as de 07/11 que sobraram ou foram recuperadas; no lugar das outras, as de 23/11; as 154 versões do ENET de 23 e 24/11; e as 210 de 15/12
> - o que o teste mostra: se as cópias guardadas hoje reproduzem cada número registrado do estudo 1, e não que as cópias de 07/11 reproduziriam
> - a evidência a favor de os documentos do ENET não mudarem: no item 3, o documento 112049 do ENET e os três do IPE voltaram com os mesmos bytes. É evidência, não prova.

- O item 3 é o da recuperação dos documentos citados, de 15/12/2026, que está no [inventário](inventario-dados-brutos.md).
- Nenhuma cópia de 07/11/2026 foi recuperada na busca curta de 15/12/2026 (o resultado está no [BR-18](registro-de-achados.md)): as entradas da DFP, do FCA e do cadastro são as 29 da tabela acima, as mesmas da primeira execução.
- As 364 versões do ENET: as 154 cópias de 23/11/2026 e 24/11/2026 e as 210 que faltaram na primeira execução, baixadas em 15/12/2026 por `python -m chiocca.enet_guardado` e guardadas no `dados-brutos` antes de rodar, com o SHA-256 em `data/enet_manifesto.csv`. O caminho e o SHA-256 de cada uma estão no JSON. A segunda execução só copia versões dessa lista; se a montagem pedir outra, a conferência para de novo antes dos sinais.
- A regra é a mesma da primeira execução: cada folha de `docs/resultados_numeros.json`, inclusive os acertos, tem de sair exatamente igual. Se algum número diferir, a conferência para, o que diferiu é relatado a Roberto (qual, quanto e por quê), e o estudo 1 continua como foi registrado.

## Resultado da segunda execução

- Rodou em 15/12/2026, de `2026-12-15T18:28:50+00:00` a `2026-12-15T18:40:50+00:00`.
- O checkout estava no commit e limpo, o Python importou o código dele, e os 19 arquivos registrados tinham o SHA-256 registrado.
- A montagem pediu 364 versões do ENET; todas estavam no `dados-brutos` e foram copiadas com o SHA-256 conferido (a lista está no JSON). Depois da segunda montagem, nada ficou pendente.
- **Bateu em tudo:** as 3.884 folhas comparadas de `docs/resultados_numeros.json` saíram iguais, com o mesmo tipo e o mesmo valor, inclusive os acertos com o gabarito do estudo 1.
- O resultado empresa a empresa regerado (`resultados/sinais_empresa_ano.csv`, 9.474 linhas, 3.771.882 bytes, SHA-256 `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`) está guardado no repositório privado `chiocca-dados-privados`, em `estudo-1/2026-12-15/sinais_empresa_ano.csv`, no commit `f006e91`.

## As versões sem nomes (BR-19, opção A)

Decisão de Roberto em resposta ao relatório de 21/12/2026, à noite: os originais das entradas têm dado de pessoa física e ficam só no `chiocca-dados-privados`; no `dados-brutos` fica a versão sem nomes de cada um, com as colunas de pessoa, de contato e de texto livre esvaziadas, no mesmo formato (`chiocca/sem_nomes.py`). A checagem mensal aceita a versão sem nomes pela cadeia de `docs/auditoria/inventario_dados_brutos.json` (o SHA-256 do original, o script e o SHA-256 da versão sem nomes). Antes de apagar qualquer original do `dados-brutos`, a checagem rodou uma vez com todas as entradas pela versão sem nomes (`python -m chiocca.reproducao_estudo_1 conferir-sem-nomes PASTA`), sem nenhuma outra mudança.

- Rodou em 22/12/2026, de `2026-12-22T00:52:56+00:00` a `2026-12-22T01:03:07+00:00`, com as 29 entradas pela versão sem nomes.
- **Tudo bateu:** as 3.884 folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída empresa a empresa saiu com o mesmo SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`). Nenhum número depende das colunas esvaziadas.

## A correção de privacidade do gabarito (BR-19)

Por exceção decidida por Roberto (item 5 da resposta ao relatório de 21/12/2026, à noite), só as colunas `notas` e `notas_en` da linha 3 de `data/gabarito_casos.csv` mudaram: os nomes de dois ex-diretores deram lugar ao cargo que a própria nota cita. Nenhum outro campo nem caso mudou, e nenhum código lê as colunas de notas. É uma correção de privacidade, sem efeito em nenhum número. O código do estudo 1 lê o gabarito da cópia do commit da execução; a checagem rodou uma vez com o gabarito corrigido posto nessa cópia antes de qualquer passo (`python -m chiocca.reproducao_estudo_1 conferir-gabarito PASTA`), com as entradas pela versão sem nomes.

- SHA-256 do gabarito: antes `86660becabec078ac21c88e921f2a1bfc16b04b034db5eb01a37ef12c57b44f3` (o do commit da execução), depois `9592d1e82baff406b6ec55b2357a3d1df5d3e8403f511b460eafdd1d68578c20`.
- Rodou em 22/12/2026, de `2026-12-22T03:46:15+00:00` a `2026-12-22T03:59:40+00:00`; o gabarito lido na cópia era o corrigido: sim.
- **Tudo bateu:** as 3.884 folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída empresa a empresa saiu com o mesmo SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).

## A segunda correção de privacidade do gabarito (BR-19)

Por exceção decidida por Roberto (item 1 da resposta ao relatório de 22/12/2026, à tarde), pela mesma regra de 21/12/2026, só mudaram, em `data/gabarito_casos.csv` e `data/gabarito_candidatos.csv`, os endereços com o nome de quem assina, que passaram a citar o processo pelo número e pela data (o endereço fica só no README do `chiocca-dados-privados`), e o nome de um diretor nas notas (PT e EN), que passou ao cargo que a própria nota cita. Nenhum outro campo nem caso mudou. É uma correção de privacidade, sem efeito em nenhum número. Nenhum registro de congelamento, pré-registro ou carimbo traz o SHA-256 do gabarito.

Quem lê as colunas que mudaram: `fonte_principal_url` só é lida por `chiocca/v2/demonstracao.py` (a fonte do caso na rota da demonstração e no `demo/indice.json` do site) e pelo servidor do teste de tela (`web/tests/tela/servidor.mjs`, só a linha `americanas`, que não mudou); `fonte_secundaria_url`, `notas` e `notas_en` não são lidas por nenhum código. O código do estudo 1 não lê nenhuma delas e só lê `data/gabarito_casos.csv`, da cópia do commit da execução; a checagem rodou uma vez com o gabarito do ramo posto nessa cópia antes de qualquer passo (`python -m chiocca.reproducao_estudo_1 conferir-trocas-do-gabarito PASTA`), com as entradas pela versão sem nomes.

- `data/gabarito_casos.csv`: SHA-256 antes `9592d1e82baff406b6ec55b2357a3d1df5d3e8403f511b460eafdd1d68578c20` (o do merge do PR 25), depois `8842e2b42ba8edf4aa9ecc64932705231cc7402f7e6da261cc26ea887be0d03c`; 7 campos mudaram, nas linhas 5, 16, 22, 26, 34.
- `data/gabarito_candidatos.csv`: SHA-256 antes `5e6401099fd89b31a8d83c8bd8f8db6547d5092e6a5f40f91abfc3d3351009df` (o do merge do PR 25), depois `0332ee32734b52840898ef2ad90b0c400014999cd15d03e85fdabfb61a2d06fa`; 7 campos mudaram, nas linhas 3, 14, 20, 24, 32.
- Rodou em 22/12/2026, de `2026-12-22T21:22:57+00:00` a `2026-12-22T21:36:28+00:00`; o gabarito lido na cópia era o corrigido: sim.
- **Tudo bateu:** as 3.884 folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída empresa a empresa saiu com o mesmo SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).

## A terceira correção do gabarito: a citação pública (BR-19)

Por exceção decidida por Roberto (item 2 da resposta ao relatório de 22/12/2026, à noite), pela mesma exceção mecânica de 21/12/2026, só mudou, em `data/gabarito_casos.csv` e `data/gabarito_candidatos.csv`, a fonte principal dos dois casos cuja fonte o site mostra como citação (`fibam` e `jb_duarte`): a citação passou a trazer só o processo pelo número e a data do julgamento, sem o tipo do documento e sem a nota interna sobre o endereço, que fica nos documentos do BR-19. Nenhum outro campo nem caso mudou; as fontes secundárias trocadas em 22/12/2026 ficaram como estavam. É uma correção de texto, sem efeito em nenhum número. Nenhum registro de congelamento, pré-registro ou carimbo traz o SHA-256 do gabarito.

Quem lê a coluna que mudou: `fonte_principal_url` só é lida por `chiocca/v2/demonstracao.py` (a fonte do caso no `demo/indice.json` do site, também pela rota das fontes citadas do gh-pages) e pelo servidor do teste de tela (`web/tests/tela/servidor.mjs`, só a linha `americanas`, que não mudou). O código do estudo 1 não a lê e só lê `data/gabarito_casos.csv`, da cópia do commit da execução; a checagem rodou uma vez com o gabarito do ramo posto nessa cópia antes do envio (`python -m chiocca.reproducao_estudo_1 conferir-citacoes-do-gabarito PASTA`), com as entradas pela versão sem nomes.

- `data/gabarito_casos.csv`: SHA-256 antes `8842e2b42ba8edf4aa9ecc64932705231cc7402f7e6da261cc26ea887be0d03c` (o da segunda correção, commit 4944ba0), depois `f6a5d04d460c950e69341b020195ead24fc6b50d5cc1e374e56dadfd14b22df2`; 2 campos mudaram, nas linhas 26, 34.
- `data/gabarito_candidatos.csv`: SHA-256 antes `0332ee32734b52840898ef2ad90b0c400014999cd15d03e85fdabfb61a2d06fa` (o da segunda correção, commit 4944ba0), depois `7f454cf8c2958a0be2d1a3d62dc905a2fb1ad1655b43c122a6209fb382e7c38e`; 2 campos mudaram, nas linhas 24, 32.
- Rodou em 23/12/2026, de `2026-12-23T12:24:09+00:00` a `2026-12-23T12:44:56+00:00`; o gabarito lido na cópia era o corrigido: sim.
- **Tudo bateu:** as 3.884 folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída empresa a empresa saiu com o mesmo SHA-256 (`c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`).
